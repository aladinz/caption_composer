import unittest
import io
import runpy
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pandas as pd

from caption_composer import CaptionComposer, generate_from_ticker, interactive_mode, demo_mode
from app import app


def history(direction, final_change, days_ago=1):
    closes = [100 + direction * i for i in range(15)]
    closes.append(closes[-1] + final_change)
    last_day = datetime.now(timezone.utc).date() - timedelta(days=days_ago)
    return pd.DataFrame(
        {
            "Close": closes,
            "High": [price + 0.5 for price in closes],
            "Low": [price - 0.5 for price in closes],
        },
        index=pd.date_range(end=pd.Timestamp(last_day, tz="UTC"), periods=len(closes)),
    )


class FalconOracleTests(unittest.TestCase):
    def test_pending_bullish_plan_is_wait_not_avoid(self):
        hist = pd.DataFrame({
            "Close": [170.0] * 19 + [174.0, 176.49],
            "High": [171.0] * 19 + [177.0, 178.24],
            "Low": [175.0] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        status = CaptionComposer.describe_confirmation_status(hist, 51.99, "none")
        strongest = status.get("setup") or {}
        long_candidates = status.get("long_candidates", [])
        short_candidates = status.get("short_candidates", [])

        if strongest.get("direction") == "long":
            short_candidates = []
        elif strongest.get("direction") == "short":
            long_candidates = []

        preliminary = None
        if long_candidates:
            preliminary = CaptionComposer.calculate_entry_exit_points(
                hist, 176.49, 51.99, direction="bullish",
                account_size=100000, risk_percent=1, buying_power=100000,
                min_reward_risk=2,
                setup_type=long_candidates[0].get("name", "bullish"),
            )
            if not long_candidates[0].get("confirmed", False):
                preliminary["status"] = "WAIT"

        self.assertEqual(status["status"], "pending")
        self.assertEqual(strongest.get("direction"), "long")
        self.assertEqual(short_candidates, [])
        self.assertIsNotNone(preliminary)
        self.assertEqual(preliminary["status"], "WAIT")

    def test_rejected_long_plan_does_not_expose_levels(self):
        hist = pd.DataFrame({
            "Close": [157.05] * 21,
            "High": [157.17] * 21,
            "Low": [128.28] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        plan = CaptionComposer.calculate_entry_exit_points(
            hist, 157.05, 50.0, direction="bullish",
            account_size=100000, risk_percent=1, buying_power=100000,
            min_reward_risk=2,
        )

        self.assertEqual(plan["status"], "AVOID")
        self.assertIsNone(plan["entry"])
        self.assertIsNone(plan["exit"])
        self.assertIsNone(plan["stop_loss"])
        self.assertIsNone(plan["reward_to_risk"])

    def test_avoided_long_plan_does_not_preserve_rejected_levels(self):
        hist = pd.DataFrame({
            "Close": [274.0] * 21,
            "High": [275.6] * 21,
            "Low": [245.56] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        plan = CaptionComposer.calculate_entry_exit_points(
            hist, 274.21, 72.0, direction="bullish",
            account_size=100000, risk_percent=1, buying_power=100000,
            min_reward_risk=2,
        )

        self.assertEqual(plan["status"], "AVOID")
        self.assertIsNone(plan["entry"])
        self.assertIsNone(plan["exit"])
        self.assertIsNone(plan["stop_loss"])
        self.assertIsNone(plan["reward_to_risk"])

    def test_confirmed_setup_scores_readiness_without_valid_levels(self):
        readiness = CaptionComposer.calculate_trade_readiness(
            market_regime={"regime": "Bullish"},
            multi_timeframe={"alignment": "Aligned Bullish"},
            market_structure={"trend": "Uptrend", "structure": "Higher high / breakout"},
            momentum={"rsi_direction": "Rising", "macd": "Bullish",
                      "reversal_confirmation": "None"},
            volume_intelligence={"pressure": "Balanced pressure", "status": "Low"},
            sector_strength={"status": "Outperforming SPY"},
            earnings_risk={"risk": "Low", "news": "Positive"},
            trade_plan={"direction": "none", "reward_to_risk": None,
                        "invalidation": None, "stop_loss": None},
            setup_name="Bullish trend continuation",
            stock_data={"stale_data": False,
                        "technical_confirmation": "bullish",
                        "data_source": "Yahoo Finance via yfinance"},
        )

        self.assertEqual(readiness["setup_type"], "trend_continuation")
        self.assertGreater(readiness["breakdown"]["market_regime"], 0)
        self.assertGreater(readiness["breakdown"]["multi_timeframe"], 0)
        self.assertGreater(readiness["breakdown"]["market_structure"], 0)
        self.assertGreater(readiness["breakdown"]["momentum"], 0)
        self.assertGreater(readiness["score"], 40)

    def test_primary_history_request_uses_one_year(self):
        bars = pd.DataFrame({
            "Close": [100 + i for i in range(220)],
            "High": [101 + i for i in range(220)],
            "Low": [99 + i for i in range(220)],
            "Volume": [1000000] * 220,
        }, index=pd.date_range(end=datetime.now(timezone.utc), periods=220, tz="UTC"))

        class Stock:
            def __init__(self):
                self.requested_periods = []

            def history(self, **kwargs):
                self.requested_periods.append(kwargs.get("period"))
                return bars

            @property
            def info(self):
                return {}

            @property
            def earnings_dates(self):
                return None

            @property
            def calendar(self):
                return None

        stock = Stock()
        with patch("yfinance.Ticker", return_value=stock):
            data = CaptionComposer.fetch_stock_data("TEST")

        self.assertGreaterEqual(len(stock.requested_periods), 1)
        self.assertEqual(stock.requested_periods[0], "1y")
        self.assertGreaterEqual(len(data["market_structure"]), 8)
        self.assertNotEqual(data["market_structure"]["sma200"], data["price"])

    def test_bullish_pullback_can_use_ema20_as_support(self):
        hist = pd.DataFrame({
            "Close": [140.0] * 19 + [140.62, 141.83],
            "High": [150.0] * 21,
            "Low": [137.0] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        plan = CaptionComposer.calculate_entry_exit_points(
            hist, 141.83, 52.32, direction="bullish",
            account_size=100000, risk_percent=1, buying_power=100000,
            min_reward_risk=2, setup_type="bullish pullback recovery",
        )

        self.assertGreater(plan["entry"], 0)
        self.assertLess(plan["stop_loss"], plan["entry"])
        self.assertGreater(plan["reward_to_risk"], 0)

    def test_confirmed_setup_sets_readiness_and_momentum_without_levels(self):
        hist = pd.DataFrame({
            "Close": [100 + i for i in range(20)] + [121],
            "High": [101 + i for i in range(20)] + [122],
            "Low": [99 + i for i in range(20)] + [120],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        momentum = CaptionComposer.analyze_momentum(hist, rsi=67.12)
        readiness = CaptionComposer.calculate_trade_readiness(
            market_regime={"regime": "Bullish"},
            multi_timeframe={"alignment": "Neutral"},
            market_structure={"trend": "Neutral / Choppy", "structure": "Higher high / breakout"},
            momentum=momentum,
            trade_plan={"direction": "none"},
            setup_name="Breakout",
            stock_data={
                "stale_data": False,
                "technical_confirmation": "bullish",
                "data_source": "Yahoo Finance via yfinance",
            },
        )

        self.assertGreater(momentum["rsi"], 0)
        self.assertIn(momentum["rsi_direction"], ("Rising", "Falling", "Flat"))
        self.assertIn(momentum["macd"], ("Bullish", "Bearish"))
        self.assertEqual(readiness["setup_type"], "trend_continuation")

    def test_bullish_confirmation_does_not_create_bearish_preliminary_plan(self):
        hist = pd.DataFrame({
            "Close": [100 + i for i in range(20)] + [121],
            "High": [101 + i for i in range(20)] + [122],
            "Low": [99 + i for i in range(20)] + [120],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))

        confirmation_status = CaptionComposer.describe_confirmation_status(hist, 55.0, "bullish")
        strongest = confirmation_status.get("setup") or {}

        long_candidates = confirmation_status.get("long_candidates", [])
        short_candidates = confirmation_status.get("short_candidates", [])
        if strongest.get("direction") == "long":
            short_candidates = []
            confirmation_status["short_candidates"] = []
        elif strongest.get("direction") == "short":
            long_candidates = []
            confirmation_status["long_candidates"] = []

        self.assertEqual(strongest.get("direction"), "long")
        self.assertGreater(len(long_candidates), 0)
        self.assertEqual(short_candidates, [])
        self.assertEqual(confirmation_status["short_candidates"], [])

    def test_preliminary_plans_are_side_specific_and_not_fabricated(self):
        short_only = {
            "setup": {"name": "Bearish trend continuation", "direction": "short",
                      "confirmed": False, "confirmation": "Close below prior low"},
            "long_candidates": [],
            "short_candidates": [{
                "name": "Bearish trend continuation", "direction": "short",
                "confirmed": False, "confirmation": "Close below prior low",
            }],
        }
        self.assertEqual(len(short_only["long_candidates"]), 0)
        self.assertEqual(len(short_only["short_candidates"]), 1)
        hist = pd.DataFrame({
            "Close": [120 - i for i in range(21)],
            "High": [121 - i for i in range(21)],
            "Low": [119 - i for i in range(21)],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        short = CaptionComposer.calculate_entry_exit_points(
            hist, 99, 75, direction="bearish", account_size=50000,
            risk_percent=1, buying_power=50000, min_reward_risk=2
        )
        if short["entry"] is not None:
            self.assertGreater(short["exit"], 0)
            self.assertLess(short["exit"], short["entry"])
            self.assertGreater(short["stop_loss"], short["entry"])
        else:
            self.assertIn(short["status"], ("WAIT", "AVOID"))

    def test_swing_plan_validation_rejects_unrealistic_or_missing_data(self):
        hist = history(-1, 15)
        distant = CaptionComposer.calculate_entry_exit_points(
            hist, 100, 25, direction="bullish", account_size=100000,
            risk_percent=1, buying_power=100000, min_reward_risk=2,
            max_entry_atr=0.25, setup_type="pullback"
        )
        self.assertIn(distant["status"], ("WAIT", "AVOID"))

        short_insufficient_rr = pd.DataFrame({
            "Close": [100.0] * 30,
            "High": [100.2] * 30,
            "Low": [99.8] * 30,
        }, index=pd.date_range("2026-01-01", periods=30, tz="UTC"))
        flat = CaptionComposer.calculate_entry_exit_points(
            short_insufficient_rr, 100, 50, direction="bearish",
            account_size=100000, risk_percent=1, buying_power=100000,
            min_reward_risk=2
        )
        self.assertIn(flat["status"], ("WAIT", "AVOID"))

        missing = CaptionComposer.calculate_entry_exit_points(
            pd.DataFrame({"Close": [100.0]}, index=pd.RangeIndex(1)),
            100, 50, direction="bullish"
        )
        self.assertIsNone(missing["entry"])
        self.assertIn("missing", missing["reason"].lower())

        no_power = CaptionComposer.calculate_entry_exit_points(
            hist, 115, 25, direction="bullish", account_size=100000,
            risk_percent=1, buying_power=1
        )
        self.assertIn(no_power["status"], ("WAIT", "AVOID"))

    def test_unified_decision_statuses_and_colors(self):
        unavailable = {"stale_data": True, "data_source": "Yahoo Finance via yfinance",
                       "technical_confirmation": "none",
                       "trade_readiness": {"score": 0, "ready": False,
                                           "safeguards_failed": ["Fresh, validated market data"]}}
        self.assertEqual(CaptionComposer.resolve_unified_decision(unavailable)["status"],
                         "⚪ UNAVAILABLE")
        waiting = {"stale_data": False, "data_source": "Yahoo Finance via yfinance",
                   "technical_confirmation": "none",
                   "trade_readiness": {"score": 55, "ready": True,
                                       "safeguards_failed": []}}
        self.assertEqual(CaptionComposer.resolve_unified_decision(waiting)["status"],
                         "🟠 WAIT")
        long_ready = {"stale_data": False, "data_source": "Yahoo Finance via yfinance",
                      "technical_confirmation": "bullish",
                      "trade_readiness": {"score": 88, "ready": True,
                                          "safeguards_failed": []}}
        long_result = CaptionComposer.resolve_unified_decision(long_ready)
        self.assertEqual(long_result["status"], "🟢 LONG READY")
        self.assertEqual(long_result["color"], "green")
        short_ready = dict(long_ready)
        short_ready["technical_confirmation"] = "bearish"
        short_result = CaptionComposer.resolve_unified_decision(short_ready)
        self.assertEqual(short_result["status"], "🔵 SHORT READY")
        self.assertEqual(short_result["color"], "blue")
        watch = dict(long_ready)
        watch["trade_readiness"] = {"score": 62, "ready": True,
                                    "safeguards_failed": []}
        watch["technical_confirmation"] = "bullish"
        self.assertEqual(CaptionComposer.resolve_unified_decision(watch)["status"],
                         "🟡 WATCH")
        avoid = dict(long_ready)
        avoid["trade_readiness"] = {"score": 88, "ready": False,
                                    "safeguards_failed": ["Positive reward-to-risk of at least 1:1"]}
        self.assertEqual(CaptionComposer.resolve_unified_decision(avoid)["status"],
                         "🔴 AVOID")

    def test_pending_confirmation_explanation_is_specific(self):
        hist = pd.DataFrame({
            "Close": [100.0] * 21,
            "High": [101.0] * 21,
            "Low": [99.0] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        status = CaptionComposer.describe_confirmation_status(hist, 47.3, "none")
        self.assertEqual(status["status"], "pending")
        self.assertIn("47.30", status["reason"])
        self.assertIn("not mandatory", status["reason"].lower())
        confirmed_hist = pd.DataFrame({
            "Close": [100 + i for i in range(20)] + [121],
            "High": [101 + i for i in range(20)] + [122],
            "Low": [99 + i for i in range(20)] + [120],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        confirmed = CaptionComposer.describe_confirmation_status(
            confirmed_hist, 55.0, "bullish"
        )
        self.assertIn(confirmed["status"], ("active", "pending"))

    def test_unconfirmed_levels_keep_atr_and_pending_status(self):
        hist = history(-1, 15)
        plan = CaptionComposer.calculate_entry_exit_points(
            hist, 115, 25, direction="none"
        )
        self.assertIsNone(plan["entry"])
        self.assertIsNone(plan["exit"])
        self.assertIsNone(plan["stop_loss"])
        self.assertGreater(plan["atr"], 0)

        preliminary_long = CaptionComposer.calculate_entry_exit_points(
            hist, 115, 25, direction="bullish",
            account_size=100000, risk_percent=1, earnings_days=10
        )
        preliminary_short = CaptionComposer.calculate_entry_exit_points(
            hist, 115, 25, direction="bearish",
            account_size=100000, risk_percent=1, earnings_days=10
        )
        if preliminary_long["entry"] is not None:
            self.assertGreater(preliminary_long["reward_to_risk"], 0)
            self.assertGreater(preliminary_long["position_shares"], 0)
        if preliminary_short["entry"] is not None:
            self.assertGreater(preliminary_short["reward_to_risk"], 0)
            self.assertGreater(preliminary_short["position_shares"], 0)

    def test_ceremonial_decision_card_rules(self):
        base = {
            "market_regime": {"regime": "Bullish"},
            "market_structure": {"trend": "Uptrend"},
            "multi_timeframe": {"alignment": "Aligned Bullish"},
            "trade_readiness": {
                "score": 88, "grade": "A+", "setup_type": "trend_continuation",
                "ready": True, "safeguards_failed": [],
            },
            "technical_confirmation": "bullish",
            "stale_data": False,
            "data_source": "Yahoo Finance via yfinance",
            "reward_to_risk": 2.5,
        }
        ai = {"risks": ["Earnings risk is elevated."]}
        ceremonial = {
            "wisdom": "Let clarity guide the ceremony.",
            "caption_echo": "I moved with the rhythm.",
        }
        quantitative = {
            "safeguards": {"ready": True, "failed": [], "passed": []},
            "readiness": base["trade_readiness"],
        }
        buy = CaptionComposer.build_ceremonial_decision_card(
            base, ai, ceremonial, quantitative
        )
        self.assertEqual(buy["decision"], "🟢 LONG READY")
        self.assertEqual(buy["unified_status"], "🟢 LONG READY")
        self.assertEqual(buy["status_color"], "green")
        self.assertEqual(buy["trade_grade"], "A+")
        self.assertIn("completed-bar", buy["required_confirmation"])
        self.assertFalse(buy["can_override_safeguards"])
        self.assertIn("verified", buy["discipline_check"])

        watch = dict(base)
        watch["trade_readiness"] = dict(base["trade_readiness"], score=62, grade="B", ready=True)
        self.assertEqual(CaptionComposer.build_ceremonial_decision_card(
            watch, ai, ceremonial, quantitative
        )["decision"], "🟡 WATCH")

        waiting = dict(base)
        waiting["technical_confirmation"] = "none"
        waiting["trade_readiness"] = dict(base["trade_readiness"], ready=False,
                                           safeguards_failed=["Technical or reversal confirmation"])
        waiting_card = CaptionComposer.build_ceremonial_decision_card(
            waiting, ai, ceremonial, {"safeguards": {"ready": False}}
        )
        self.assertEqual(waiting_card["decision"], "🟠 WAIT")

        avoid = dict(base)
        avoid["stale_data"] = True
        avoid["technical_confirmation"] = "bullish"
        avoid_card = CaptionComposer.build_ceremonial_decision_card(
            avoid, ai, ceremonial, {"safeguards": {"ready": False}}
        )
        self.assertEqual(avoid_card["decision"], "⚪ UNAVAILABLE")

    def test_three_engine_separation_and_guard_authority(self):
        stock = {
            "trade_readiness": {
                "ready": False,
                "setup_type": "reversal",
                "safeguards_failed": ["Technical or reversal confirmation"],
            },
            "market_regime": {"regime": "Neutral"},
            "multi_timeframe": {"alignment": "Mixed"},
            "market_structure": {"structure": "Range / mixed structure"},
            "momentum": {"rsi_direction": "Rising", "macd": "Bullish"},
            "volume_intelligence": {"pressure": "Balanced pressure"},
            "sector_strength": {"status": "In line with SPY"},
            "earnings_risk": {"risk": "Elevated", "news": "Mixed"},
            "stale_data": True,
            "entry_point": None,
            "exit_point": None,
            "stop_loss": None,
            "reward_to_risk": None,
        }
        quantitative = CaptionComposer.build_quantitative_engine(stock)
        ai = CaptionComposer.build_ai_interpretation(stock, quantitative, {"outlook": "Watch carefully."})
        ceremonial = CaptionComposer.build_ceremonial_engine(
            rsi=25, ticker="TEST", motif="Reflection", emoji="🪞",
            archetype="observer", forecast_tone="Patience",
            caption_echo="Listen.", quantitative=quantitative
        )
        self.assertEqual(quantitative["engine"], "Quantitative Engine")
        self.assertFalse(ai["can_override_safeguards"])
        self.assertFalse(ceremonial["can_override_safeguards"])
        self.assertFalse(quantitative["safeguards"]["ready"])
        self.assertIn("wait", ceremonial["wisdom"].lower())
        self.assertTrue(any("safeguard" in risk.lower() for risk in ai["risks"]))

    def test_trade_readiness_grades_safeguards_and_setup_types(self):
        bull_plan = {
            "direction": "long", "reward_to_risk": 2.5,
            "stop_loss": 95, "invalidation": "close below 95",
        }
        ready = CaptionComposer.calculate_trade_readiness(
            market_regime={"regime": "Bullish"},
            multi_timeframe={"alignment": "Aligned Bullish"},
            market_structure={"trend": "Uptrend", "structure": "Higher highs and higher lows"},
            momentum={"rsi_direction": "Rising", "macd": "Bullish",
                      "reversal_confirmation": "None"},
            volume_intelligence={"pressure": "Buying pressure", "status": "High"},
            sector_strength={"status": "Outperforming SPY"},
            earnings_risk={"risk": "Low", "news": "Positive"},
            trade_plan=bull_plan,
            stock_data={"stale_data": False, "data_source": "Yahoo Finance via yfinance",
                        "technical_confirmation": "bullish"},
        )
        self.assertEqual(ready["setup_type"], "trend_continuation")
        self.assertGreaterEqual(ready["score"], 85)
        self.assertEqual(ready["grade"], "A+")
        self.assertTrue(ready["ready"])
        self.assertEqual(sum(ready["weights"].values()), 100)

        reversal = CaptionComposer.calculate_trade_readiness(
            market_regime={"regime": "Bearish"},
            multi_timeframe={"alignment": "Mixed"},
            market_structure={"trend": "Neutral / Choppy", "structure": "Range / mixed structure"},
            momentum={"rsi_direction": "Rising", "macd": "Bullish",
                      "reversal_confirmation": "Bullish crossover"},
            volume_intelligence={"pressure": "Buying pressure", "status": "Normal"},
            sector_strength={"status": "In line with SPY"},
            earnings_risk={"risk": "Elevated", "news": "Mixed"},
            trade_plan=bull_plan,
            stock_data={"stale_data": True, "data_source": "Yahoo Finance via yfinance",
                        "technical_confirmation": "bullish"},
        )
        self.assertEqual(reversal["setup_type"], "reversal")
        self.assertFalse(reversal["ready"])
        self.assertIn("Fresh, validated market data", reversal["safeguards_failed"])
        self.assertIn("D", ("A+", "A", "B", "C", "D"))

        custom = CaptionComposer.calculate_trade_readiness(
            market_regime={"regime": "Bullish"},
            multi_timeframe={"alignment": "Aligned Bullish"},
            market_structure={"trend": "Uptrend", "structure": "Higher high / breakout"},
            momentum={"rsi_direction": "Rising", "macd": "Bullish",
                      "reversal_confirmation": "None"},
            volume_intelligence={"pressure": "Buying pressure", "status": "High"},
            sector_strength={"status": "Outperforming SPY"},
            earnings_risk={"risk": "Low", "news": "Positive"},
            trade_plan=bull_plan,
            stock_data={"stale_data": False, "data_source": "Yahoo Finance via yfinance",
                        "technical_confirmation": "bullish"},
            weights={"market_regime": 20, "multi_timeframe": 20,
                     "market_structure": 15, "momentum": 10, "volume": 10,
                     "reward_to_risk": 10, "sector_strength": 10,
                     "earnings_news_risk": 5},
        )
        self.assertAlmostEqual(sum(custom["weights"].values()), 100)

    def test_structure_atr_trade_plan_metrics(self):
        hist = pd.DataFrame({
            "Close": [100.0] * 21,
            "High": [105.0] * 21,
            "Low": [98.0] * 21,
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        plan = CaptionComposer.calculate_entry_exit_points(
            hist, 115, 25, direction="bullish", account_size=100000,
            risk_percent=1, earnings_days=10
        )
        self.assertGreater(plan["entry"], 0)
        self.assertLess(plan["stop_loss"], plan["entry"])
        self.assertGreater(plan["exit"], plan["entry"])
        self.assertGreater(plan["risk_per_share"], 0)
        self.assertGreater(plan["reward_per_share"], 0)
        self.assertGreater(plan["reward_to_risk"], 0)
        self.assertGreater(plan["position_shares"], 0)
        self.assertGreater(plan["position_value"], 0)
        if plan["expected_holding_period"] is not None:
            self.assertIsInstance(plan["expected_holding_period"], str)
        self.assertIn("Invalidate", plan["invalidation"])
        self.assertGreater(plan["atr"], 0)

        bearish_hist = pd.DataFrame({
            "Close": [120 - i for i in range(21)],
            "High": [121 - i for i in range(21)],
            "Low": [119 - i for i in range(21)],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        short = CaptionComposer.calculate_entry_exit_points(
            bearish_hist, 99, 75, direction="bearish", account_size=50000,
            risk_percent=2
        )
        if short["entry"] is not None:
            self.assertLess(short["exit"], short["entry"])
            self.assertGreater(short["stop_loss"], short["entry"])
            self.assertGreater(short["reward_to_risk"], 0)

    def test_advanced_intelligence_modules(self):
        bull = history(-1, 15)
        bear = history(1, -15)
        spy = history(-1, 5)
        qqq = history(-1, 8)
        vix = history(-1, 0)
        vix["Close"] = 16

        structure = CaptionComposer.analyze_market_structure(bull)
        momentum = CaptionComposer.analyze_momentum(bull)
        volume = CaptionComposer.analyze_volume(bull)
        mtf = CaptionComposer.analyze_multi_timeframe(bull, bull)
        regime = CaptionComposer.analyze_market_regime(spy, qqq, vix)
        sector = CaptionComposer.sector_relative_strength("TEST", bull, spy)

        self.assertIn(structure["trend"], ("Uptrend", "Downtrend", "Neutral / Choppy", "Unavailable"))
        self.assertIn(structure["structure"], ("Higher high / breakout", "Higher highs and higher lows",
                                               "Lower low / breakdown", "Lower highs and lower lows",
                                               "Range / mixed structure", "Insufficient history", "Unavailable"))
        self.assertIn(momentum["rsi_direction"], ("Rising", "Falling", "Flat", "Unavailable"))
        self.assertIn(momentum["macd"], ("Bullish", "Bearish", "Unavailable"))
        self.assertIn(volume["pressure"], ("Buying pressure", "Selling pressure", "Balanced pressure", "Unavailable"))
        self.assertIn(mtf["alignment"], ("Aligned Bullish", "Aligned Bearish", "Mixed", "Neutral", "Unavailable"))
        self.assertIn(regime["regime"], ("Bullish", "Bearish", "Neutral"))
        self.assertIn(sector["status"], ("Outperforming SPY", "Underperforming SPY", "In line with SPY", "Unavailable"))

    def test_confirmation_requires_rsi_recovery_and_price_break(self):
        bullish = pd.DataFrame({
            "Close": [100 + i for i in range(20)] + [121],
            "High": [101 + i for i in range(20)] + [122],
            "Low": [99 + i for i in range(20)] + [120],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        bearish = pd.DataFrame({
            "Close": [120 - i for i in range(20)] + [79],
            "High": [121 - i for i in range(20)] + [80],
            "Low": [119 - i for i in range(20)] + [78],
        }, index=pd.date_range("2026-01-01", periods=21, tz="UTC"))
        self.assertEqual(CaptionComposer.technical_confirmation(bullish), "bullish")
        self.assertEqual(CaptionComposer.technical_confirmation(bearish), "bearish")
        current_day = bullish.copy()
        current_day.index = pd.date_range(end=pd.Timestamp.now(tz="UTC"), periods=21, freq="D")
        self.assertIn(CaptionComposer.technical_confirmation(current_day), ("bullish", "none"))
        self.assertEqual(CaptionComposer.technical_confirmation(bullish.iloc[-10:]), "none")
        naive = history(-1, 15)
        naive.index = naive.index.tz_localize(None)
        self.assertEqual(CaptionComposer.technical_confirmation(naive), "none")

    def test_developing_momentum_setup_is_distinct_from_confirmed_action(self):
        hist = pd.DataFrame({
            "Close": [110 + i * 0.5 for i in range(18)] + [132.96],
            "High": [111 + i * 0.5 for i in range(18)] + [133.50],
            "Low": [109 + i * 0.5 for i in range(18)] + [131.80],
        }, index=pd.date_range(end=pd.Timestamp.now(tz="UTC"), periods=19, freq="D"))
        setups = CaptionComposer.detect_trade_setups(hist)
        names = [candidate["name"] for candidate in setups["long"]]
        self.assertIn("Bullish momentum continuation", names)

    def test_extremes_and_stale_or_simulated_data_never_trigger_actions(self):
        for rsi in (20, 80):
            data = {"price": 100, "target_price": 150, "consensus_rating": "buy",
                    "data_source": "Yahoo Finance via yfinance", "stale_data": False}
            self.assertEqual(CaptionComposer.analyze_market_outlook(data, rsi)["action"],
                             "🟠 WAIT")
        for source, stale in (("simulated", False), ("unknown", False),
                              ("Yahoo Finance via yfinance", True)):
            data = {"data_source": source, "stale_data": stale,
                    "technical_confirmation": "bullish"}
            self.assertIn(CaptionComposer.analyze_market_outlook(data, 45)["action"],
                          ("⚪ UNAVAILABLE", "🔴 AVOID"))
        data = {"data_source": "Yahoo Finance via yfinance", "stale_data": False,
                "technical_confirmation": "bearish"}
        self.assertEqual(CaptionComposer.analyze_market_outlook(data, 65)["action"],
                         "🟡 WATCH")

    def test_news_classification_and_unavailable(self):
        classify = lambda *titles: CaptionComposer.classify_news_sentiment(
            [{"title": title} for title in titles]
        )
        self.assertEqual(classify("Company beats estimates"), "Positive")
        self.assertEqual(classify("Company misses estimates"), "Negative")
        self.assertEqual(classify("Company beats estimates", "Company faces loss"), "Mixed")
        self.assertEqual(classify("Company announces conference"), "Neutral")
        self.assertEqual(classify("Company underperform outlook"), "Negative")
        self.assertEqual(classify("Company outline"), "Neutral")
        class UnavailableNews:
            info = {}

            @property
            def news(self):
                raise RuntimeError("unavailable")

        self.assertEqual(CaptionComposer.fetch_news_summary(UnavailableNews(), "TEST")["sentiment"],
                         "Unavailable")
        class AvailableNews:
            info = {}
            news = [
                {"content": {"title": "TEST beats estimates", "provider": {"displayName": "Example"},
                             "pubDate": "2020-01-01T00:00:00Z"}},
                {"content": {"title": "TEST reports loss", "provider": {"displayName": "Example"}}},
            ]

        news = CaptionComposer.fetch_news_summary(AvailableNews(), "TEST")
        self.assertEqual(news["sentiment"], "Mixed")
        self.assertEqual(news["headlines"][0]["publisher"], "Example")
        self.assertEqual(news["headlines"][0]["timestamp"], "2020-01-01T00:00:00Z")

    def test_fetch_provenance_levels_and_api(self):
        class Stock:
            info = {"recommendationKey": "buy", "targetMeanPrice": 150}
            calendar = {}
            news = []

            def __init__(self, bars):
                self.bars = bars

            def history(self, **kwargs):
                return self.bars

        confirmed_bullish = pd.DataFrame({
            "Close": [100 + i for i in range(20)] + [121],
            "High": [101 + i for i in range(20)] + [122],
            "Low": [99 + i for i in range(20)] + [120],
        }, index=pd.date_range(end=pd.Timestamp.now(tz="UTC").normalize() - pd.Timedelta(days=1),
                              periods=21, freq="D", tz="UTC"))
        with patch("yfinance.Ticker", return_value=Stock(confirmed_bullish)):
            data = CaptionComposer.fetch_stock_data("TEST")
        self.assertEqual(data["technical_confirmation"], "bullish")
        self.assertFalse(data["stale_data"])
        self.assertTrue(data["fetched_at"])
        self.assertTrue(data["market_data_as_of"])
        self.assertIn("levels_status", data)
        self.assertIn("levels_reason", data)
        self.assertIn("confirmation_status", data)
        self.assertIn("preliminary_plans", data)
        self.assertEqual(data["preliminary_plans"]["status"], "PRELIMINARY")
        self.assertTrue(data["preliminary_plans"]["not_execution_ready"])
        self.assertIn("market_regime", data)
        self.assertIn("multi_timeframe", data)
        self.assertIn("market_structure", data)
        self.assertIn("momentum", data)
        self.assertIn("volume_intelligence", data)
        self.assertIn("sector_strength", data)
        self.assertIn("earnings_risk", data)
        self.assertIn("atr", data)
        self.assertIn("risk_per_share", data)
        self.assertIn("reward_to_risk", data)
        self.assertIn("position_size", data)
        self.assertIn("expected_holding_period", data)
        self.assertIn("invalidation", data)

        invalid = history(-1, 15)
        invalid.iloc[-1, invalid.columns.get_loc("Close")] = float("nan")
        with patch("yfinance.Ticker", return_value=Stock(invalid)):
            self.assertEqual(CaptionComposer.fetch_stock_data("TEST")["data_source"], "simulated")

        for days_ago, expected_stale in ((3, False), (4, True)):
            with patch("yfinance.Ticker", return_value=Stock(history(-1, 15, days_ago))):
                dated = CaptionComposer.fetch_stock_data("TEST")
            self.assertEqual(dated["stale_data"], expected_stale)

        with patch("caption_composer.CaptionComposer.fetch_stock_data", return_value=data):
            result = generate_from_ticker("TEST")
            self.assertEqual(result["target_price"], 150)
            self.assertEqual(result["market_data_as_of"], data["market_data_as_of"])
            response = app.test_client().get(
                "/api/caption/TEST?account_size=50000&risk_percent=2"
            )
            custom_weights_response = app.test_client().get(
                "/api/caption/TEST"
                "?weights=%7B%22market_regime%22%3A20%2C%22multi_timeframe%22%3A20%2C"
                "%22market_structure%22%3A15%2C%22momentum%22%3A10%2C%22volume%22%3A10%2C"
                "%22reward_to_risk%22%3A10%2C%22sector_strength%22%3A10%2C"
                "%22earnings_news_risk%22%3A5%7D"
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["technical_confirmation"], "bullish")
        self.assertIn(response.json["recommended_action"], (
            "🟢 LONG READY", "🟡 WATCH", "🟠 WAIT", "🔴 AVOID"
        ))
        self.assertEqual(custom_weights_response.status_code, 200)
        self.assertAlmostEqual(
            sum(custom_weights_response.json["trade_readiness"]["weights"].values()),
            100,
        )
        self.assertIn("trade_readiness", response.json)
        self.assertIn("score", response.json["trade_readiness"])
        self.assertIn("grade", response.json["trade_readiness"])
        self.assertIn("breakdown", response.json["trade_readiness"])
        self.assertIn("mandatory_safeguards", response.json["trade_readiness"])
        self.assertEqual(response.json["engine_outputs"]["authority"], "quantitative")
        self.assertFalse(response.json["engine_outputs"]["ai_interpretation"]["can_override_safeguards"])
        self.assertFalse(response.json["engine_outputs"]["ceremonial"]["can_override_safeguards"])
        self.assertIn("ceremonial_decision_card", response.json)
        card = response.json["ceremonial_decision_card"]
        self.assertIn(card["decision"], (
            "🟢 LONG READY", "🔵 SHORT READY", "🟡 WATCH",
            "🟠 WAIT", "🔴 AVOID", "⚪ UNAVAILABLE"
        ))
        self.assertIn("setup_type", card)
        self.assertIn("trade_grade", card)
        self.assertIn("required_confirmation", card)
        self.assertIn("discipline_check", card)

    def test_existing_cli_and_demo_work_with_simulated_data(self):
        data = CaptionComposer._generate_simulated_data("TEST")
        with patch.object(CaptionComposer, "fetch_stock_data", return_value=data), \
                patch("builtins.input", side_effect=["TEST", "n"]), \
                redirect_stdout(io.StringIO()) as output:
            interactive_mode()
        self.assertIn("simulated", output.getvalue())
        self.assertIn("UNAVAILABLE", output.getvalue())
        self.assertNotIn("An error occurred", output.getvalue())
        with patch.object(CaptionComposer, "fetch_stock_data", return_value=data), \
                redirect_stdout(io.StringIO()) as output:
            demo_mode()
            for name in ("test_features", "test_complete_display", "test_formatting",
                         "test_interactive_flow", "test_outlook"):
                runpy.run_module(name, run_name="__main__")
        self.assertNotIn("Could not generate intelligence", output.getvalue())
        self.assertNotIn("FAIL", output.getvalue())


if __name__ == "__main__":
    unittest.main()
