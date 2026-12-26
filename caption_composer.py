"""
Caption Composer - Poetic Echo Generator for TradeGPT-Aladdin

A ceremonial module that transforms trading signals into poetic caption echoes,
weaving together RSI levels, forecast tones, and archetypal motifs.

Part of the TradeGPT-Aladdin mythic trading assistant.
"""

from typing import Dict, Tuple, Optional
import random
from datetime import datetime, timedelta, timezone
import re


class CaptionComposer:
    """Generates poetic caption echoes based on trading motifs and market rhythm."""
    
    # Motif thresholds and definitions
    MOTIFS = {
        "Reflection": {"threshold": 30, "emoji": "🪞", "archetype": "observer"},
        "Patience": {"threshold": 50, "emoji": "🧘", "archetype": "seeker"},
        "Clarity": {"threshold": 70, "emoji": "🧭", "archetype": "navigator"},
        "Momentum": {"threshold": float('inf'), "emoji": "🔥", "archetype": "warrior"}
    }
    
    # Caption templates organized by motif and tone resonance
    CAPTION_TEMPLATES = {
        "Reflection": [
            "I stepped back to hear the market's whisper.",
            "I didn't enter. I listened to the silence between candles.",
            "I found strength in stillness, not in the storm.",
            "I turned away from noise to find the signal.",
            "I reflected not on loss, but on lessons waiting.",
            "I paused to let the market reveal its truth."
        ],
        "Patience": [
            "I waited not for price, but for peace.",
            "I held my ground while others chased shadows.",
            "I trusted the process, not the impulse.",
            "I planted seeds in silence, awaiting the harvest.",
            "I let time become my ally, not my adversary.",
            "I breathed through the uncertainty, anchored in discipline."
        ],
        "Clarity": [
            "I didn't chase the breakout. I became the rhythm.",
            "I entered with vision, not with validation.",
            "I saw the pattern before it became obvious.",
            "I moved with precision, guided by alignment.",
            "I trusted the signal that others couldn't see.",
            "I found my edge in strategic stillness."
        ],
        "Momentum": [
            "I entered with fire, not fear.",
            "I rode the wave that others doubted.",
            "I seized the moment when clarity met courage.",
            "I didn't predict the surge. I embodied it.",
            "I moved with conviction, powered by confluence.",
            "I became the momentum I was seeking."
        ]
    }
    
    # Tone-based caption modifiers for enhanced resonance
    TONE_RESONANCE = {
        "strategic": ["precision", "alignment", "vision", "pattern"],
        "cinematic": ["rhythm", "scene", "moment", "wave"],
        "clarity": ["signal", "truth", "vision", "pattern"],
        "momentum": ["surge", "fire", "power", "conviction"],
        "discipline": ["ground", "process", "anchor", "stillness"],
        "reflection": ["whisper", "silence", "stillness", "lesson"]
    }
    
    @staticmethod
    def fetch_stock_data(ticker: str, account_size: float = 100000.0,
                         risk_percent: float = 1.0,
                         scoring_weights: Optional[Dict] = None,
                         buying_power: Optional[float] = None,
                         min_reward_risk: float = 2.0,
                         max_entry_atr: float = 1.25) -> Optional[Dict]:
        """
        Fetch comprehensive stock data including price, RSI, analyst ratings,
        price targets, earnings date, and technical levels.
        
        Uses daily stock data from yfinance, which may be delayed.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary with comprehensive trading intelligence
        """
        try:
            # Try using yfinance
            import yfinance as yf
            import pandas as pd
            import time
            
            # Create ticker (newer version handles session automatically)
            stock = yf.Ticker(ticker)
            
            # Fetch historical data with retry logic
            max_retries = 2
            hist = None
            for attempt in range(max_retries):
                try:
                    # Try different periods if 3mo fails
                    periods = ["1y", "6mo", "3mo", "1mo", "5d"] if attempt == 0 else ["6mo", "3mo", "1mo", "5d"]
                    for period in periods:
                        hist = stock.history(period=period, interval="1d")
                        if not hist.empty:
                            print(f"✅ Got {len(hist)} days of data for {ticker} (period={period})")
                            break
                    if hist is not None and not hist.empty:
                        break
                    time.sleep(1)
                except Exception as e:
                    if attempt < max_retries - 1:
                        print(f"⚠️  Retry {attempt + 1}/{max_retries} for {ticker}...")
                        time.sleep(1)
                    else:
                        print(f"⚠️  Failed after retries: {e}")

            if hist is None or hist.empty:
                print(f"⚠️  No data found for {ticker}. Using simulated data...")
                return CaptionComposer._generate_simulated_data(ticker)
            
            if len(hist) < 16:
                raise ValueError("At least 16 daily bars are required for RSI and confirmation")

            rsi = CaptionComposer.calculate_rsi(hist['Close'])
            if pd.isna(rsi):
                raise ValueError("RSI is unavailable for the retrieved price history")

            # Get the most recent price (could be today's close or last available)
            current_price = hist['Close'].iloc[-1]
            if not pd.notna(current_price) or not 0 < float(current_price) < float('inf'):
                raise ValueError("Latest daily price is unavailable or invalid")
            last_date = hist.index[-1].strftime('%Y-%m-%d')
            print(f"💰 Current price for {ticker}: ${current_price:.2f} (as of {last_date})")
            
            fetched_at = datetime.now(timezone.utc)
            bar_date = hist.index[-1].date()
            local_today = fetched_at.astimezone(hist.index.tz).date() if hist.index.tz else None
            stale = local_today is None or (local_today - bar_date).days > 3 or bar_date > local_today
            confirmation = CaptionComposer.technical_confirmation(hist)
            confirmation_status = CaptionComposer.describe_confirmation_status(
                hist, float(rsi), confirmation
            )
            market_structure = CaptionComposer.analyze_market_structure(hist)
            momentum = CaptionComposer.analyze_momentum(hist, rsi=float(rsi))
            volume_intelligence = CaptionComposer.analyze_volume(hist)

            spy_hist = None
            qqq_hist = None
            vix_hist = None
            intraday_hist = None
            try:
                spy_hist = yf.Ticker("SPY").history(period="1y", interval="1d")
                qqq_hist = yf.Ticker("QQQ").history(period="1y", interval="1d")
                vix_hist = yf.Ticker("^VIX").history(period="3mo", interval="1d")
            except Exception as e:
                print(f"⚠️  Could not fetch complete market regime data: {e}")
            try:
                intraday_hist = stock.history(period="60d", interval="60m")
            except Exception as e:
                print(f"⚠️  Intraday history unavailable for {ticker}: {e}")

            market_regime = CaptionComposer.analyze_market_regime(spy_hist, qqq_hist, vix_hist)
            multi_timeframe = CaptionComposer.analyze_multi_timeframe(hist, intraday_hist)
            sector_strength = CaptionComposer.sector_relative_strength(ticker, hist, spy_hist)

            # Get analyst recommendations (with error handling)
            consensus_rating = None
            target_price = None
            num_analysts = 0

            try:
                info = stock.info
                if info and len(info) > 1:  # Check if info has actual data
                    consensus_rating = info.get('recommendationKey')
                    target_price = info.get('targetMeanPrice', None)
                    num_analysts = info.get('numberOfAnalystOpinions', 0)
                    print(f"📊 Analyst data: {consensus_rating}, target=${target_price}, analysts={num_analysts}")
            except Exception as e:
                print(f"⚠️  Could not fetch analyst data (will use defaults): {str(e)[:100]}")
            
            # Get earnings date
            earnings_date = None
            days_to_earnings = None
            try:
                calendar = stock.calendar
                if calendar is not None and 'Earnings Date' in calendar:
                    earnings_dates = calendar.get('Earnings Date')
                    if earnings_dates is not None and len(earnings_dates) > 0:
                        next_earnings = earnings_dates[0]
                        
                        # Convert to pandas Timestamp for consistent date handling
                        if hasattr(next_earnings, 'strftime'):
                            earnings_date = next_earnings.strftime('%Y-%m-%d')
                            
                            # Convert both dates to pandas Timestamp for calculation
                            next_earnings_ts = pd.Timestamp(next_earnings)
                            now_ts = pd.Timestamp.now()
                            days_to_earnings = (next_earnings_ts - now_ts).days
                            print(f"📅 Earnings: {earnings_date} ({days_to_earnings} days)")
            except Exception as e:
                print(f"⚠️  Error getting earnings data: {str(e)[:100]}")

            earnings_risk = {
                "holding_period_days": 30,
                "risk": "Unavailable",
                "date": earnings_date,
            }
            if earnings_date:
                if days_to_earnings is not None:
                    if 0 <= days_to_earnings <= 30:
                        earnings_risk["risk"] = "High" if days_to_earnings <= 7 else "Elevated"
                    elif days_to_earnings > 30:
                        earnings_risk["risk"] = "Low"
                else:
                    earnings_risk["risk"] = "Unknown"

            # Fetch recent news
            news_summary = CaptionComposer.fetch_news_summary(stock, ticker)
            earnings_risk["news"] = news_summary.get("sentiment", "Unavailable")
            
            # Calculate support and resistance levels (simple pivot points)
            no_trade_plan = CaptionComposer.calculate_entry_exit_points(
                hist, current_price, rsi, direction="none",
                account_size=account_size, risk_percent=risk_percent,
                earnings_days=days_to_earnings,
                buying_power=buying_power,
                min_reward_risk=min_reward_risk,
                max_entry_atr=max_entry_atr
            )
            long_candidates = confirmation_status.get("long_candidates", [])
            short_candidates = confirmation_status.get("short_candidates", [])
            strongest_setup = confirmation_status.get("setup") or {}
            strongest_direction = strongest_setup.get("direction")
            if strongest_direction == "long":
                short_candidates = []
                confirmation_status["short_candidates"] = []
            elif strongest_direction == "short":
                long_candidates = []
                confirmation_status["long_candidates"] = []
            if long_candidates:
                preliminary_long = CaptionComposer.calculate_entry_exit_points(
                    hist, current_price, rsi, direction="bullish",
                    account_size=account_size, risk_percent=risk_percent,
                    earnings_days=days_to_earnings,
                    buying_power=buying_power,
                    min_reward_risk=min_reward_risk,
                    max_entry_atr=max_entry_atr,
                    setup_type=long_candidates[0].get("name", "bullish")
                )
            else:
                preliminary_long = {"entry": None, "exit": None, "stop_loss": None,
                                    "reward_to_risk": None, "position_shares": 0,
                                    "position_value": None, "expected_holding_period": None,
                                    "status": "NOT_CREDIBLE",
                                    "reason": "No credible long setup or confirmation requirement identified"}
            if short_candidates:
                preliminary_short = CaptionComposer.calculate_entry_exit_points(
                    hist, current_price, rsi, direction="bearish",
                    account_size=account_size, risk_percent=risk_percent,
                    earnings_days=days_to_earnings,
                    buying_power=buying_power,
                    min_reward_risk=min_reward_risk,
                    max_entry_atr=max_entry_atr,
                    setup_type=short_candidates[0].get("name", "bearish")
                )
            else:
                preliminary_short = {"entry": None, "exit": None, "stop_loss": None,
                                     "reward_to_risk": None, "position_shares": 0,
                                     "position_value": None, "expected_holding_period": None,
                                     "status": "NOT_CREDIBLE",
                                     "reason": "No credible short setup or confirmation requirement identified"}
            preliminary_plans = {
                "status": "PRELIMINARY",
                "not_execution_ready": True,
                "long": preliminary_long,
                "short": preliminary_short,
            }
            entry_exit = CaptionComposer.calculate_entry_exit_points(
                hist, current_price, rsi, direction=confirmation,
                account_size=account_size, risk_percent=risk_percent,
                earnings_days=days_to_earnings,
                buying_power=buying_power,
                min_reward_risk=min_reward_risk,
                max_entry_atr=max_entry_atr,
                setup_type=(confirmation_status.get("setup") or {}).get("name") or confirmation
            ) if confirmation in ("bullish", "bearish") and not stale else {
                "entry": None, "exit": None, "stop_loss": None,
                "upside_potential": None, "downside_potential": None,
                "risk_per_share": None, "reward_per_share": None,
                "reward_to_risk": None, "position_size": None,
                "position_shares": 0, "position_value": None,
                "expected_holding_period": None, "invalidation": None,
                "atr": no_trade_plan["atr"], "direction": "none"
            }
            if confirmation in ("bullish", "bearish") and entry_exit.get("status") in ("WAIT", "AVOID"):
                levels_status = f"🟠 WAIT" if entry_exit["status"] == "WAIT" else "🔴 AVOID"
                levels_reason = entry_exit.get("reason", "No credible execution-ready setup")
            else:
                if stale:
                    levels_status = "Unavailable — stale or incomplete market data"
                    levels_reason = "Strategic levels are held until fresh daily data is available."
                elif confirmation not in ("bullish", "bearish"):
                    levels_status = "Pending confirmation"
                    levels_reason = confirmation_status["reason"]
                else:
                    levels_status = "Confirmation active"
                    levels_reason = f"{confirmation.title()} setup; levels are illustrative and not orders."
            trade_readiness = CaptionComposer.calculate_trade_readiness(
                market_regime=market_regime,
                multi_timeframe=multi_timeframe,
                market_structure=market_structure,
                momentum=momentum,
                volume_intelligence=volume_intelligence,
                sector_strength=sector_strength,
                earnings_risk=earnings_risk,
                trade_plan=entry_exit,
                setup_name=(confirmation_status.get("setup") or {}).get("name"),
                stock_data={
                    "stale_data": stale,
                    "technical_confirmation": confirmation,
                    "data_source": "Yahoo Finance via yfinance",
                    "confirmation_status": confirmation_status,
                },
                weights=scoring_weights,
            )
            
            return {
                "ticker": ticker.upper(),
                "price": round(float(current_price), 2),
                "rsi": round(float(rsi), 2),
                "consensus_rating": consensus_rating,
                "target_price": round(float(target_price), 2) if target_price else None,
                "num_analysts": num_analysts,
                "earnings_date": earnings_date,
                "days_to_earnings": days_to_earnings,
                "entry_point": entry_exit["entry"],
                "exit_point": entry_exit["exit"],
                "stop_loss": entry_exit["stop_loss"],
                "upside_potential": entry_exit["upside_potential"],
                "downside_potential": entry_exit["downside_potential"],
                "risk_per_share": entry_exit["risk_per_share"],
                "reward_per_share": entry_exit["reward_per_share"],
                "reward_to_risk": entry_exit["reward_to_risk"],
                "position_size": entry_exit["position_size"],
                "position_shares": entry_exit["position_shares"],
                "position_value": entry_exit["position_value"],
                "expected_holding_period": entry_exit["expected_holding_period"],
                "invalidation": entry_exit["invalidation"],
                "atr": entry_exit["atr"],
                "trade_direction": entry_exit["direction"],
                "execution_status": entry_exit.get("status", "WAIT"),
                "execution_reason": entry_exit.get("reason"),
                "levels_status": levels_status,
                "levels_reason": levels_reason,
                "confirmation_status": confirmation_status,
                "preliminary_plans": preliminary_plans,
                "news_summary": news_summary,
                "data_source": "Yahoo Finance via yfinance",
                "fetched_at": fetched_at.isoformat(),
                "market_data_as_of": last_date,
                "stale_data": stale,
                "technical_confirmation": confirmation,
                "market_regime": market_regime,
                "multi_timeframe": multi_timeframe,
                "market_structure": market_structure,
                "momentum": momentum,
                "volume_intelligence": volume_intelligence,
                "sector_strength": sector_strength,
                "earnings_risk": earnings_risk,
                "trade_readiness": trade_readiness,
            }
            
        except ImportError:
            # Fallback: yfinance not installed, use simulated data
            print("⚠️  yfinance not installed. Install with: pip install yfinance")
            print("📊 Using simulated data for demonstration...")
            return CaptionComposer._generate_simulated_data(ticker)
            
        except Exception as e:
            print(f"⚠️  Error fetching data for {ticker}: {e}")
            print("📊 Using simulated data...")
            return CaptionComposer._generate_simulated_data(ticker)
    
    @staticmethod
    def fetch_news_summary(stock, ticker: str) -> Dict:
        """
        Fetch recent news headlines for the stock and create a summary.
        Filters for ticker-specific news only.

        Args:
            stock: yfinance Ticker object
            ticker: Stock ticker symbol

        Returns:
            Dictionary with news summary data
        """
        try:
            # Get company name for better filtering
            company_name = None
            try:
                info = stock.info
                company_name = (info.get('shortName') or
                               info.get('longName') or
                               info.get('name', '')).lower()
                if company_name:
                    # Remove common suffixes for better matching
                    company_name = company_name.replace(' inc.', '').replace(' corp.', '').replace(' ltd.', '').replace(' plc', '').strip()
                    print(f"📰 Company name for filtering: {company_name}")
            except Exception as e:
                print(f"⚠️  Company name unavailable for news filtering: {e}")

            # Try to get news
            news = stock.news

            # Debug: Check what we got
            if news:
                print(f"📰 Raw news data type for {ticker}: {type(news)}, length: {len(news) if hasattr(news, '__len__') else 'N/A'}")

            if not news or len(news) == 0:
                print(f"📰 No recent news found for {ticker}")
                return {
                    "headlines": [],
                    "summary": f"No recent news available for {ticker}",
                    "sentiment": "Unavailable"
                }

            # Get headlines and filter for relevance
            headlines = []
            ticker_upper = ticker.upper()
            ticker_lower = ticker.lower()

            for item in news[:15]:  # Check more items to find relevant ones
                # News data might be nested in 'content'
                content = item.get('content') if isinstance(item.get('content'), dict) else item

                # Handle different possible key names
                title = (content.get('title') or
                        content.get('headline') or
                        content.get('text') or
                        item.get('title') or
                        item.get('headline') or
                        'News Update')

                publisher = content.get('provider') or content.get('publisher') or item.get('publisher')

                # Extract publisher name if it's a dict
                if isinstance(publisher, dict):
                    publisher = publisher.get('displayName', 'Market Source')
                elif not publisher:
                    publisher = 'Market Source'

                link = (content.get('canonicalUrl', {}).get('url') if isinstance(content.get('canonicalUrl'), dict) else
                       content.get('link') or
                       content.get('url') or
                       item.get('link') or
                       item.get('url') or '')

                # Check if this news is relevant to the ticker
                title_lower = title.lower() if title else ''
                is_relevant = False

                # Check for ticker symbol or company name in title
                if ticker_upper in title or ticker_lower in title_lower:
                    is_relevant = True
                elif company_name and any(word in title_lower for word in company_name.split() if len(word) > 3):
                    is_relevant = True
                elif any(keyword in title_lower for keyword in [
                    'dow futures', 'stock index', 'market futures', 'nasdaq futures',
                    's&p futures', 'general market', 'broad market'
                ]):
                    # Explicitly exclude general market news
                    is_relevant = False

                # Only add if we have a valid title and it's relevant
                if title and title != 'News Update' and len(title) > 10 and is_relevant:
                    headline = {
                        "title": title,
                        "publisher": publisher,
                        "link": link,
                        "timestamp": content.get('pubDate') or content.get('providerPublishTime') or item.get('providerPublishTime')
                    }
                    headlines.append(headline)
                    print(f"✅ Added relevant headline: {title[:60]}... from {publisher}")

                    # Stop after finding 5 relevant headlines
                    if len(headlines) >= 5:
                        break

            if len(headlines) == 0:
                print(f"📰 No {ticker}-specific headlines found (only general market news)")
                return {
                    "headlines": [],
                    "summary": f"No {ticker}-specific news available (only general market updates found)",
                    "sentiment": "Unavailable"
                }

            # Create a brief summary from headlines
            if len(headlines) >= 3:
                summary = f"Latest: {headlines[0]['title'][:80]}..."
            elif len(headlines) >= 1:
                summary = f"{headlines[0]['title'][:100]}..."
            else:
                summary = "No recent news available"

            sentiment = CaptionComposer.classify_news_sentiment(headlines)

            print(f"📰 Found {len(headlines)} {ticker}-specific news items (sentiment: {sentiment})")

            return {
                "headlines": headlines,
                "summary": summary,
                "sentiment": sentiment,
                "count": len(headlines)
            }

        except Exception as e:
            print(f"⚠️  Error fetching news for {ticker}: {str(e)[:100]}")
            return {
                "headlines": [],
                "summary": "Recent news data unavailable",
                "sentiment": "Unavailable"
            }

    @staticmethod
    def classify_news_sentiment(headlines) -> str:
        """Classify headline keywords; this is a heuristic, not language understanding."""
        positive = {'surge', 'surges', 'gain', 'gains', 'growth', 'profit', 'profits',
                    'beat', 'beats', 'strong', 'buy', 'upgrade', 'upgraded', 'rally',
                    'bullish', 'rise', 'rises', 'jump', 'jumps', 'soar', 'outperform'}
        negative = {'fall', 'falls', 'fell', 'drop', 'drops', 'loss', 'losses', 'miss',
                    'misses', 'weak', 'sell', 'downgrade', 'downgraded', 'decline',
                    'declines', 'bearish', 'concern', 'risk', 'warning', 'plunge',
                    'tumble', 'crash', 'underperform'}
        words = set(re.findall(r"\b[a-z]+\b", " ".join(
            headline['title'].lower() for headline in headlines
        )))
        has_positive, has_negative = bool(words & positive), bool(words & negative)
        if has_positive and has_negative:
            return "Mixed"
        if has_positive:
            return "Positive"
        if has_negative:
            return "Negative"
        return "Neutral"

    @staticmethod
    def _generate_simulated_data(ticker: str) -> Dict:
        """Generate simulated data when real data is unavailable."""
        import hashlib
        hash_val = int(hashlib.md5(ticker.encode()).hexdigest(), 16)
        simulated_rsi = 20 + (hash_val % 60)  # RSI between 20-80
        simulated_price = 50 + (hash_val % 500)  # Price between 50-550
        
        return {
            "ticker": ticker.upper(),
            "price": round(simulated_price, 2),
            "rsi": round(simulated_rsi, 2),
            "consensus_rating": None,
            "target_price": None,
            "num_analysts": 0,
            "earnings_date": "N/A",
            "days_to_earnings": None,
            "entry_point": None,
            "exit_point": None,
            "stop_loss": None,
            "upside_potential": None,
            "downside_potential": None,
            "risk_per_share": None,
            "reward_per_share": None,
            "reward_to_risk": None,
            "position_size": None,
            "position_shares": 0,
            "position_value": None,
            "expected_holding_period": None,
            "invalidation": None,
            "atr": None,
            "trade_direction": "none",
            "levels_status": "Unavailable — simulated data",
            "levels_reason": "No live confirmation; strategic levels are disabled.",
            "preliminary_plans": {
                "status": "PRELIMINARY",
                "not_execution_ready": True,
                "long": None,
                "short": None,
            },
            "confirmation_status": {
                "status": "pending",
                "summary": "Pending confirmation",
                "reason": "Simulated data does not represent a completed market bar or confirmed setup.",
            },
            "risk_per_share": None,
            "reward_per_share": None,
            "reward_to_risk": None,
            "position_size": None,
            "position_shares": 0,
            "position_value": None,
            "expected_holding_period": None,
            "invalidation": None,
            "data_source": "simulated",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "market_data_as_of": None,
            "stale_data": True,
            "technical_confirmation": "none",
            "market_regime": {"regime": "Unavailable", "SPY": "Unavailable",
                              "QQQ": "Unavailable", "VIX": "Unavailable", "vix": None},
            "multi_timeframe": {"alignment": "Unavailable", "timeframes": {
                "Weekly": "Unavailable", "Daily": "Unavailable",
                "4H": "Unavailable", "1H": "Unavailable"}},
            "market_structure": {"trend": "Unavailable", "structure": "Unavailable",
                                 "ema20": None, "sma50": None, "sma200": None,
                                 "swing_high": None, "swing_low": None,
                                 "support": None, "resistance": None},
            "momentum": {"rsi_direction": "Unavailable", "macd": "Unavailable",
                         "reversal_confirmation": "None", "rsi": None},
            "volume_intelligence": {"relative_volume": None, "pressure": "Unavailable",
                                    "status": "Unavailable"},
            "sector_strength": {"status": "Unavailable", "ticker_20d": None,
                                "spy_20d": None, "relative": None},
            "earnings_risk": {"holding_period_days": 30, "risk": "Unavailable",
                              "date": None},
            "trade_readiness": {
                "score": 0,
                "grade": "D",
                "setup_type": "none",
                "weights": {
                    "market_regime": 15, "multi_timeframe": 20,
                    "market_structure": 15, "momentum": 10, "volume": 10,
                    "reward_to_risk": 15, "sector_strength": 10,
                    "earnings_news_risk": 5,
                },
                "breakdown": {},
                "mandatory_safeguards": [],
                "safeguards_passed": [],
                "safeguards_failed": ["Fresh, validated market data",
                                      "Technical or reversal confirmation",
                                      "Defined stop-loss and invalidation",
                                      "Positive reward-to-risk of at least 1:1"],
                "ready": False,
            },
        }

    @staticmethod
    def technical_confirmation(hist) -> str:
        """Return the strongest independent confirmed setup direction."""
        setups = CaptionComposer.detect_trade_setups(hist)
        if setups["strongest"]["confirmed"]:
            return "bullish" if setups["strongest"]["direction"] == "long" else "bearish"
        return "none"

    @staticmethod
    def is_daily_bar_completed(hist) -> bool:
        """Determine whether the latest daily bar is a completed exchange bar."""
        if hist is None or hist.empty:
            return False
        import pandas as pd

        if hist.index[-1].tz is None:
            return False

        exchange_tz = hist.index[-1].tz
        now = datetime.now(exchange_tz)
        latest = hist.index[-1]
        if latest.date() < now.date():
            return True
        if latest.date() > now.date():
            return False

        close_times = {
            "America/New_York": (16, 0),
            "America/Chicago": (15, 15),
            "America/Los_Angeles": (13, 30),
            "Europe/London": (16, 30),
            "Europe/Berlin": (17, 30),
            "Europe/Frankfurt": (17, 30),
            "Asia/Tokyo": (15, 0),
            "Asia/Hong_Kong": (16, 0),
            "Australia/Sydney": (16, 0),
        }
        tz_name = getattr(exchange_tz, "zone", str(exchange_tz))
        close_hour, close_minute = close_times.get(tz_name, (16, 0))
        return now >= now.replace(hour=close_hour, minute=close_minute, second=0, microsecond=0)

    @staticmethod
    def detect_trade_setups(hist) -> Dict:
        """Detect independent long and short setup candidates without RSI-only rules."""
        import pandas as pd

        empty = {
            "strongest": {"name": "No credible setup", "direction": "none",
                          "confirmed": False, "score": 0,
                          "confirmation": "Missing sufficient market data"},
            "long": [],
            "short": [],
        }
        if (hist is None or len(hist) < 14 or
                not {"Close", "High", "Low"}.issubset(hist.columns)):
            return empty

        numeric = hist[["Close", "High", "Low"]].apply(pd.to_numeric, errors="coerce")
        if numeric.isna().any().any() or (numeric <= 0).any().any():
            return empty
        close = numeric["Close"]
        high = numeric["High"]
        low = numeric["Low"]
        current = float(close.iloc[-1])
        previous = float(close.iloc[-2])
        ema20 = CaptionComposer.ema(close, 20)
        sma50 = CaptionComposer.sma(close, 50)
        ema20_now = float(ema20.iloc[-1])
        sma50_now = float(sma50.iloc[-1]) if len(close) >= 50 and pd.notna(sma50.iloc[-1]) else ema20_now
        recent20 = hist.tail(20)
        recent_high = float(recent20["High"].max())
        prior_high = float(recent20.iloc[:-1]["High"].max())
        recent_low = float(recent20["Low"].min())
        prior_low = float(recent20.iloc[:-1]["Low"].min())
        rsi = CaptionComposer.calculate_rsi(close)
        rsi = float(rsi) if pd.notna(rsi) else None
        prior_rsi = CaptionComposer.calculate_rsi(close.iloc[:-1])
        prior_rsi = float(prior_rsi) if pd.notna(prior_rsi) else None
        completed = CaptionComposer.is_daily_bar_completed(hist)

        long_candidates = []
        short_candidates = []

        if current > ema20_now > sma50_now:
            confirmed = completed and current > prior_high
            long_candidates.append({
                "name": "Bullish trend continuation",
                "direction": "long",
                "confirmed": confirmed,
                "score": 78,
                "confirmation": "Close above the prior 20-bar high while price remains above the 20 EMA and 50 SMA",
                "reason": "20 EMA is above 50 SMA and price is above both.",
            })
        if current < ema20_now < sma50_now:
            confirmed = completed and current < prior_low
            short_candidates.append({
                "name": "Bearish trend continuation",
                "direction": "short",
                "confirmed": confirmed,
                "score": 78,
                "confirmation": "Close below the prior 20-bar low while price remains below the 20 EMA and 50 SMA",
                "reason": "20 EMA is below 50 SMA and price is below both.",
            })

        pullback_low = float(low.tail(5).min())
        if current > ema20_now and pullback_low <= ema20_now:
            confirmed = completed and current > float(close.iloc[-2]) and current > ema20_now
            long_candidates.append({
                "name": "Bullish pullback recovery",
                "direction": "long",
                "confirmed": confirmed,
                "score": 72,
                "confirmation": "Close above the 20 EMA and above the prior close after touching support",
                "reason": "Price pulled below or near the 20 EMA and recovered above it.",
            })

        pullback_high = float(high.tail(5).max())
        if current < ema20_now and pullback_high >= ema20_now:
            confirmed = completed and current < previous and current < ema20_now
            short_candidates.append({
                "name": "Bearish failed rally",
                "direction": "short",
                "confirmed": confirmed,
                "score": 72,
                "confirmation": "Close below the 20 EMA and prior close after a failed rally",
                "reason": "Price reached or exceeded the 20 EMA without holding above it.",
            })

        ema20_previous = float(ema20.iloc[-2])
        if current > ema20_now and ema20_now > ema20_previous and rsi is not None and rsi >= 65:
            confirmed = completed and current > prior_high
            long_candidates.append({
                "name": "Bullish momentum continuation",
                "direction": "long",
                "confirmed": confirmed,
                "score": 70,
                "confirmation": "Completed close above the prior 20-bar high while price and the 20 EMA are rising",
                "reason": "Price is above a rising 20 EMA and momentum is elevated.",
            })
        if current < ema20_now and ema20_now < ema20_previous and rsi is not None and rsi <= 35:
            confirmed = completed and current < prior_low
            short_candidates.append({
                "name": "Bearish momentum continuation",
                "direction": "short",
                "confirmed": confirmed,
                "score": 70,
                "confirmation": "Completed close below the prior 20-bar low while price and the 20 EMA are falling",
                "reason": "Price is below a falling 20 EMA and momentum is weak.",
            })

        if rsi is not None and rsi < 35 and prior_rsi is not None and rsi > prior_rsi:
            confirmed = completed and current > ema20_now
            long_candidates.append({
                "name": "Oversold reversal",
                "direction": "long",
                "confirmed": confirmed,
                "score": 68,
                "confirmation": "RSI is rising and a completed close reclaiming the 20 EMA occurs",
                "reason": "RSI is below 35 and improving.",
            })
        if rsi is not None and rsi > 65 and prior_rsi is not None and rsi < prior_rsi:
            confirmed = completed and current < ema20_now
            short_candidates.append({
                "name": "Overbought reversal",
                "direction": "short",
                "confirmed": confirmed,
                "score": 68,
                "confirmation": "RSI is falling and a completed close below the 20 EMA occurs",
                "reason": "RSI is above 65 and weakening.",
            })

        if completed and current > prior_high:
            long_candidates.append({
                "name": "Breakout",
                "direction": "long",
                "confirmed": True,
                "score": 74,
                "confirmation": "Completed close above the prior 20-bar high",
                "reason": "Price cleared the prior 20-bar resistance.",
            })
        if completed and current < prior_low:
            short_candidates.append({
                "name": "Breakdown",
                "direction": "short",
                "confirmed": True,
                "score": 74,
                "confirmation": "Completed close below the prior 20-bar low",
                "reason": "Price broke the prior 20-bar support.",
            })

        long_candidates.sort(key=lambda item: item["score"], reverse=True)
        short_candidates.sort(key=lambda item: item["score"], reverse=True)
        candidates = long_candidates + short_candidates
        candidates.sort(key=lambda item: item["score"], reverse=True)
        strongest = candidates[0] if candidates else empty["strongest"]
        return {"strongest": strongest, "long": long_candidates, "short": short_candidates}

    @staticmethod
    def describe_confirmation_status(hist, rsi: float, confirmation: str) -> Dict:
        """Explain why a trade-level confirmation is active or pending."""
        import pandas as pd

        setups = CaptionComposer.detect_trade_setups(hist)
        strongest = setups["strongest"]
        if strongest["confirmed"]:
            direction = "bullish" if strongest["direction"] == "long" else "bearish"
            return {
                "status": "active",
                "summary": f"{direction.title()} confirmation is active: {strongest['name']}.",
                "reason": (
                    strongest["confirmation"] + f" The strongest developing setup is {strongest['name']}."
                ),
                "setup": strongest,
                "long_candidates": setups["long"],
                "short_candidates": setups["short"],
            }

        if hist is None or len(hist) < 16:
            return {
                "status": "pending",
                "summary": "Pending confirmation",
                "reason": "Not enough completed daily history is available for RSI and confirmation.",
            }

        index_tz = hist.index.tz
        if index_tz is not None:
            today = datetime.now(index_tz).date()
            latest_date = hist.index[-1].date()
            if latest_date >= today:
                bar_reason = "The latest bar is today's bar and may still be incomplete."
            else:
                bar_reason = f"The latest completed bar is {latest_date.strftime('%Y-%m-%d')}."
        else:
            bar_reason = "The exchange timezone is unavailable, so bar completion cannot be verified."

        if rsi < 30:
            rule = ("For a bullish confirmation, RSI must recover from below 30 to at least 30 "
                    "and the completed-bar close must exceed the prior high.")
        elif rsi > 70:
            rule = ("For a bearish confirmation, RSI must fall from above 70 to at most 70 "
                    "and the completed-bar close must fall below the prior low.")
        else:
            rule = ("RSI is neither in the oversold nor overbought reversal zone: bullish "
                    "confirmation requires recovery from below 30, while bearish confirmation "
                    "requires a fall from above 70.")

        previous_rsi = CaptionComposer.calculate_rsi(hist['Close'].iloc[:-1])
        current_rsi = CaptionComposer.calculate_rsi(hist['Close'])
        return {
            "status": "pending",
            "summary": "Pending confirmation",
            "reason": (f"{bar_reason} Current RSI is {rsi:.2f}. "
                       f"The strongest setup is {strongest['name'] if strongest else 'No credible setup'}; "
                       f"required confirmation: {strongest['confirmation'] if strongest else 'No current technical rule has reached confirmation'}. "
                       "RSI is not mandatory for every setup."),
            "previous_rsi": round(float(previous_rsi), 2) if pd.notna(previous_rsi) else None,
            "current_rsi": round(float(current_rsi), 2) if pd.notna(current_rsi) else None,
            "setup": strongest,
            "long_candidates": setups["long"],
            "short_candidates": setups["short"],
        }
    
    @staticmethod
    def calculate_entry_exit_points(hist, current_price: float, rsi: float,
                                     direction: str = "bullish",
                                     account_size: float = 100000.0,
                                     risk_percent: float = 1.0,
                                     earnings_days: Optional[int] = None,
                                     buying_power: Optional[float] = None,
                                     min_reward_risk: float = 2.0,
                                     max_entry_atr: float = 1.25,
                                     setup_type: Optional[str] = None) -> Dict:
        """Build a structure-, support/resistance-, and ATR-based trade plan."""
        import pandas as pd

        def rejected(reason, entry=None, exit=None, stop_loss=None,
                     risk_per_share=None, reward_per_share=None,
                     reward_to_risk=None, atr_value_override=None,
                     invalidation=None, expected_holding_period=None):
            return {"entry": entry, "exit": exit, "stop_loss": stop_loss,
                    "upside_potential": (
                        ((exit - entry) / entry * 100)
                        if entry is not None and exit is not None and entry > 0 else None
                    ),
                    "downside_potential": (
                        ((stop_loss - entry) / entry * 100)
                        if entry is not None and stop_loss is not None and entry > 0 else None
                    ),
                    "risk_per_share": risk_per_share,
                    "reward_per_share": reward_per_share,
                    "reward_to_risk": reward_to_risk,
                    "position_size": None,
                    "position_shares": 0, "position_value": None,
                    "expected_holding_period": expected_holding_period,
                    "invalidation": invalidation,
                    "atr": atr_value_override, "direction": "none",
                    "status": "AVOID" if "risk" in reason.lower() or "reward" in reason.lower() else "WAIT",
                    "reason": reason}

        if (hist is None or len(hist) < 14 or
                not {"Close", "High", "Low"}.issubset(hist.columns)):
            return rejected("Missing or insufficient OHLC history")

        frame = hist[["Close", "High", "Low"]].apply(pd.to_numeric, errors="coerce")
        if frame.isna().any().any() or (frame <= 0).any().any():
            return rejected("One or more OHLC price inputs are missing or invalid")
        if not pd.api.types.is_datetime64_any_dtype(hist.index):
            return rejected("Market history has no valid timestamp index")

        recent = frame.tail(20)
        close = frame["Close"]
        recent_high = float(recent["High"].max())
        recent_low = float(recent["Low"].min())
        current = float(current_price)
        if not pd.notna(current) or current <= 0 or not pd.notna(close.iloc[-1]):
            return rejected("Latest validated price is unavailable")
        current = float(close.iloc[-1])

        high_low = recent["High"] - recent["Low"]
        recent_close = recent["Close"]
        high_close = abs(recent["High"] - recent_close.shift())
        low_close = abs(recent["Low"] - recent_close.shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1, sort=False).max(axis=1)
        atr_series = true_range.rolling(14).mean()
        atr_value = float(atr_series.iloc[-1]) if pd.notna(atr_series.iloc[-1]) else float("nan")
        if not pd.notna(atr_value) or atr_value <= 0:
            return rejected("ATR could not be validated from OHLC history")

        account_size = float(account_size) if pd.notna(account_size) else 0.0
        risk_percent = float(risk_percent) if pd.notna(risk_percent) else 1.0
        account_size = max(account_size, 0.0)
        risk_percent = min(max(risk_percent, 0.1), 5.0)
        buying_power = account_size if buying_power is None else float(buying_power)
        if not pd.notna(buying_power):
            return rejected("Buying power is unavailable")
        buying_power = max(float(buying_power), 0.0)
        min_reward_risk = max(float(min_reward_risk), 1.0)
        max_entry_atr = max(float(max_entry_atr), 0.25)

        ema20 = close.ewm(span=20, adjust=False).mean().iloc[-1]
        sma50 = close.rolling(50).mean().iloc[-1] if len(close) >= 50 else ema20

        direction_label = "long" if direction in ("bullish", "long") else (
            "short" if direction in ("bearish", "short") else "none"
        )
        if direction_label == "none":
            return {
                "entry": None, "exit": None, "stop_loss": None,
                "upside_potential": None, "downside_potential": None,
                "risk_per_share": None, "reward_per_share": None,
                "reward_to_risk": None, "position_size": None,
                "position_shares": 0, "position_value": None,
                "expected_holding_period": None, "invalidation": None,
                "atr": round(atr_value, 2), "direction": "none",
                "status": "WAIT", "reason": "No directional setup was selected",
            }

        setup_label = (setup_type or "").lower()
        entry = round(current, 2)

        if direction_label == "long":
            if "pullback" in setup_label:
                pullback_entry = float(ema20)
                if abs(pullback_entry - current) <= max_entry_atr * atr_value:
                    entry = round(pullback_entry, 2)
                else:
                    entry = round(current, 2)
            supports = []
            for level in (recent_low, float(ema20), float(sma50)):
                if pd.notna(level) and level > 0:
                    supports.append(float(level))
            supports = sorted(set(supports), reverse=True)
            usable_support = None
            ema_pullback_support = False
            for support in supports:
                distance = entry - support
                if 0.25 * atr_value <= distance <= 2.5 * atr_value:
                    usable_support = support
                    break
            if usable_support is None and "pullback" in setup_label:
                if abs(entry - float(ema20)) <= atr_value * 0.10:
                    usable_support = float(ema20)
                    ema_pullback_support = True
            if usable_support is None:
                return rejected("No meaningful support level within ATR-adjusted risk limits")
            stop_buffer = 0.25 * atr_value if ema_pullback_support else 0.10 * atr_value
            stop = round(usable_support - stop_buffer - (0.01 if ema_pullback_support else 0.0), 2)
            if not stop < entry:
                return rejected("Calculated long stop is not below entry")

            resistances = sorted(set([
                recent_high,
                float(recent["High"].max()),
            ] + [float(value) for value in recent["High"].tail(10).to_list()
                 if pd.notna(value)]), reverse=False)
            target = None
            risk_per_share = entry - stop
            for resistance in resistances:
                candidate = round(resistance + (0.10 * atr_value), 2)
                reward = candidate - entry
                if reward > 0 and risk_per_share > 0:
                    rr = reward / risk_per_share
                    if rr >= min_reward_risk:
                        target = candidate
                        break
            if target is None:
                nearest_candidate = None
                for resistance in resistances:
                    candidate = round(resistance + (0.10 * atr_value), 2)
                    if candidate > entry:
                        nearest_candidate = candidate
                        break
                if nearest_candidate is not None:
                    nearest_reward = nearest_candidate - entry
                    nearest_rr = nearest_reward / risk_per_share if risk_per_share > 0 else 0
                    nearest_invalidation = (
                        f"Invalidate below ${stop:.2f} or the 20-bar swing low "
                        f"${recent_low:.2f}; no trade if the structure breaks."
                    )
                    daily_moves = close.diff().abs().dropna().tail(20)
                    estimated_holding = None
                    if len(daily_moves) >= 10:
                        median_move = float(daily_moves.median())
                        if median_move > 0:
                            estimated_days = max(1, int(round(abs(nearest_candidate - entry) / median_move)))
                            estimated_days = min(estimated_days, 60)
                            if earnings_days is not None and 0 <= earnings_days <= estimated_days:
                                estimated_holding = f"At or before earnings: {earnings_days} trading day(s)"
                            else:
                                estimated_holding = f"{estimated_days} trading day(s), historical median move estimate"
                    if estimated_holding is None:
                        estimated_holding = "1 trading day(s), historical median move estimate"
                    return rejected(
                        f"No realistic resistance target provides at least {min_reward_risk:.1f}:1 reward-to-risk",
                        entry=entry, exit=nearest_candidate, stop_loss=stop,
                        risk_per_share=risk_per_share,
                        reward_per_share=nearest_reward,
                        reward_to_risk=nearest_rr,
                        atr_value_override=round(atr_value, 2),
                        invalidation=nearest_invalidation,
                        expected_holding_period=estimated_holding,
                    )
                return rejected(
                    f"No realistic resistance target provides at least {min_reward_risk:.1f}:1 reward-to-risk"
                )
            reward_per_share = target - entry
            reward_to_risk = reward_per_share / risk_per_share
            upside = ((target - entry) / entry * 100) if entry > 0 else 0
            downside = ((stop - entry) / entry * 100) if entry > 0 else 0
            invalidation = (f"Invalidate below ${stop:.2f} or the 20-bar swing low "
                            f"${recent_low:.2f}; no trade if the structure breaks.")
        else:
            if "pullback" in setup_label or "failed rally" in setup_label:
                pullback_entry = float(ema20)
                if abs(pullback_entry - current) <= max_entry_atr * atr_value:
                    entry = round(pullback_entry, 2)
                else:
                    entry = round(current, 2)

            resistances = sorted(set([
                recent_high,
                float(sma50) if pd.notna(sma50) else recent_high,
                float(ema20),
            ]), reverse=False)
            usable_resistance = None
            for resistance in resistances:
                distance = resistance - entry
                if 0.25 * atr_value <= distance <= 2.5 * atr_value:
                    usable_resistance = resistance
                    break
            if usable_resistance is None:
                usable_resistance = recent_high
            stop = round(usable_resistance + (0.10 * atr_value), 2)
            if not entry < stop:
                return rejected("Calculated short stop is not above entry")

            supports = sorted(set([
                recent_low,
                float(ema20) if pd.notna(ema20) else recent_low,
                float(sma50) if pd.notna(sma50) else recent_low,
            ] + [float(value) for value in recent["Low"].tail(10).to_list()
                 if pd.notna(value)]), reverse=True)
            target = None
            risk_per_share = stop - entry
            for support in supports:
                candidate = round(support - (0.10 * atr_value), 2)
                reward = entry - candidate
                if reward > 0 and risk_per_share > 0:
                    rr = reward / risk_per_share
                    if rr >= min_reward_risk:
                        target = candidate
                        break
            if target is None:
                return rejected(
                    f"No realistic support target provides at least {min_reward_risk:.1f}:1 reward-to-risk"
                )
            reward_per_share = entry - target
            reward_to_risk = reward_per_share / risk_per_share
            upside = ((entry - target) / entry * 100) if entry > 0 else 0
            downside = ((stop - entry) / entry * 100) if entry > 0 else 0
            invalidation = (f"Invalidate above ${stop:.2f} or the 20-bar swing high "
                            f"${recent_high:.2f}; no trade if the structure breaks.")

        if abs(entry - current) > max_entry_atr * atr_value:
            return rejected(
                f"Entry ${entry:.2f} is more than {max_entry_atr:.2f} ATR from validated price ${current:.2f}"
            )
        if not 0.25 * atr_value <= risk_per_share <= 2.5 * atr_value:
            return rejected("Calculated stop risk is outside ATR-adjusted limits")
        if reward_to_risk < min_reward_risk:
            return rejected(
                f"Reward-to-risk {reward_to_risk:.2f}:1 is below the configured minimum "
                f"{min_reward_risk:.1f}:1"
            )

        risk_budget = account_size * risk_percent / 100
        affordable_shares = int(max(min(account_size, buying_power), 0.0) // max(entry, 0.01))
        risk_shares = int(risk_budget // max(risk_per_share, 0.01))
        position_shares = max(0, min(affordable_shares, risk_shares))
        position_value = position_shares * entry
        if position_shares == 0:
            return rejected("Available capital or buying power is insufficient for whole shares")
        position_size = (f"{position_shares:,} shares at ${entry:.2f} "
                         f"(~${position_value:,.2f}; {risk_percent:.1f}% risk budget)")

        daily_moves = close.diff().abs().dropna().tail(20)
        if len(daily_moves) >= 10:
            median_move = float(daily_moves.median())
            target_distance = abs(target - entry)
            estimated_days = max(1, int(round(target_distance / median_move))) if median_move > 0 else None
            if estimated_days is not None:
                estimated_days = min(estimated_days, 60)
                if earnings_days is not None and 0 <= earnings_days <= estimated_days:
                    expected_holding = f"At or before earnings: {earnings_days} trading day(s)"
                else:
                    expected_holding = f"{estimated_days} trading day(s), historical median move estimate"
            else:
                expected_holding = None
        else:
            expected_holding = None

        return {
            "entry": round(entry, 2),
            "exit": round(target, 2),
            "stop_loss": round(stop, 2),
            "upside_potential": round(upside, 2),
            "downside_potential": round(downside, 2),
            "risk_per_share": round(risk_per_share, 2),
            "reward_per_share": round(reward_per_share, 2),
            "reward_to_risk": round(reward_to_risk, 2),
            "position_size": position_size,
            "position_shares": position_shares,
            "position_value": round(position_value, 2),
            "expected_holding_period": expected_holding,
            "invalidation": invalidation,
            "atr": round(atr_value, 2),
            "direction": direction_label,
            "status": "READY",
            "reason": "Realistic technical plan validated",
        }

    @staticmethod
    def calculate_trade_readiness(market_regime=None, multi_timeframe=None,
                                  market_structure=None, momentum=None,
                                  volume_intelligence=None, sector_strength=None,
                                  earnings_risk=None, trade_plan=None,
                                  stock_data=None, weights=None,
                                  setup_name=None) -> Dict:
        """Calculate a transparent 100-point trade-readiness score."""
        default_weights = {
            "market_regime": 15,
            "multi_timeframe": 20,
            "market_structure": 15,
            "momentum": 10,
            "volume": 10,
            "reward_to_risk": 15,
            "sector_strength": 10,
            "earnings_news_risk": 5,
        }
        active_weights = dict(default_weights)
        if weights:
            active_weights.update({
                key: float(value) for key, value in weights.items()
                if key in active_weights
            })
        weight_total = sum(active_weights.values())
        if weight_total <= 0:
            active_weights = dict(default_weights)
        elif abs(weight_total - 100) > 0.01:
            factor = 100.0 / weight_total
            active_weights = {key: value * factor for key, value in active_weights.items()}

        market_regime = market_regime or {}
        multi_timeframe = multi_timeframe or {}
        market_structure = market_structure or {}
        momentum = momentum or {}
        volume_intelligence = volume_intelligence or {}
        sector_strength = sector_strength or {}
        earnings_risk = earnings_risk or {}
        trade_plan = trade_plan or {}
        stock_data = stock_data or {}

        direction = trade_plan.get("direction", "none")
        if direction == "none":
            confirmation = stock_data.get("technical_confirmation", "none")
            if confirmation == "bullish":
                direction = "long"
            elif confirmation == "bearish":
                direction = "short"
        setup_type = "none"
        if direction != "none":
            trend = market_structure.get("trend", "")
            structure = market_structure.get("structure", "")
            mtf = multi_timeframe.get("alignment", "")
            if direction == "long":
                continuation = trend == "Uptrend" or "higher" in structure.lower() or "Aligned Bullish" in mtf
                setup_type = "trend_continuation" if continuation else "reversal"
            else:
                continuation = trend == "Downtrend" or "lower" in structure.lower() or "Aligned Bearish" in mtf
                setup_type = "trend_continuation" if continuation else "reversal"
        elif stock_data.get("technical_confirmation") in ("bullish", "bearish"):
            setup_label = (setup_name or "").lower()
            setup_type = "reversal" if any(
                token in setup_label
                for token in ("reversal", "pullback", "failed rally")
            ) else "trend_continuation"

        def proportion(value, weight):
            return round(weight * max(0.0, min(1.0, float(value))), 1)

        breakdown = {}

        regime = market_regime.get("regime", "Unavailable")
        regime_factor = 1.0 if (
            (direction == "long" and regime == "Bullish") or
            (direction == "short" and regime == "Bearish")
        ) else 0.5 if regime == "Neutral" else 0.2 if regime not in ("Unavailable", "unknown") else 0.0
        breakdown["market_regime"] = proportion(regime_factor, active_weights["market_regime"])

        alignment = multi_timeframe.get("alignment", "Unavailable")
        mtf_factor = 1.0 if (
            (direction == "long" and alignment == "Aligned Bullish") or
            (direction == "short" and alignment == "Aligned Bearish")
        ) else 0.5 if alignment in ("Neutral", "Mixed") else 0.0
        breakdown["multi_timeframe"] = proportion(mtf_factor, active_weights["multi_timeframe"])

        trend = market_structure.get("trend", "Unavailable")
        structure = market_structure.get("structure", "Unavailable")
        if direction == "long":
            structure_factor = 1.0 if trend == "Uptrend" or "higher" in structure.lower() else 0.5
        elif direction == "short":
            structure_factor = 1.0 if trend == "Downtrend" or "lower" in structure.lower() else 0.5
        else:
            structure_factor = 0.0
        breakdown["market_structure"] = proportion(structure_factor, active_weights["market_structure"])

        rsi_direction = momentum.get("rsi_direction", "Unavailable")
        macd = momentum.get("macd", "Unavailable")
        crossover = momentum.get("reversal_confirmation", "None")
        if setup_type == "reversal":
            momentum_factor = 1.0 if (
                (direction == "long" and crossover == "Bullish crossover") or
                (direction == "short" and crossover == "Bearish crossover")
            ) else 0.7
        else:
            momentum_factor = 1.0 if (
                (direction == "long" and rsi_direction == "Rising" and macd == "Bullish") or
                (direction == "short" and rsi_direction == "Falling" and macd == "Bearish")
            ) else 0.5 if macd != "Unavailable" else 0.0
        breakdown["momentum"] = proportion(momentum_factor, active_weights["momentum"])

        pressure = volume_intelligence.get("pressure", "Unavailable")
        volume_status = volume_intelligence.get("status", "Unavailable")
        if direction == "long":
            volume_factor = 1.0 if pressure == "Buying pressure" else 0.7 if pressure == "Balanced pressure" else 0.3
        elif direction == "short":
            volume_factor = 1.0 if pressure == "Selling pressure" else 0.7 if pressure == "Balanced pressure" else 0.3
        else:
            volume_factor = 0.0
        if volume_status == "Low":
            volume_factor *= 0.8
        breakdown["volume"] = proportion(volume_factor, active_weights["volume"])

        rr = trade_plan.get("reward_to_risk")
        rr = float(rr) if rr is not None else 0.0
        if rr >= 3:
            rr_factor = 1.0
        elif rr >= 2:
            rr_factor = 0.8
        elif rr >= 1.5:
            rr_factor = 0.6
        elif rr >= 1:
            rr_factor = 0.4
        else:
            rr_factor = 0.0
        breakdown["reward_to_risk"] = proportion(rr_factor, active_weights["reward_to_risk"])

        sector = sector_strength.get("status", "Unavailable")
        if (direction == "long" and sector == "Outperforming SPY") or (
                direction == "short" and sector == "Underperforming SPY"):
            sector_factor = 1.0
        elif sector == "In line with SPY":
            sector_factor = 0.5
        elif sector == "Unavailable":
            sector_factor = 0.0
        else:
            sector_factor = 0.2
        breakdown["sector_strength"] = proportion(sector_factor, active_weights["sector_strength"])

        earnings = earnings_risk.get("risk", "Unavailable")
        news = earnings_risk.get("news", "Unavailable")
        risk_factor = 1.0 if earnings in ("Low", "Unavailable") else 0.6 if earnings == "Elevated" else 0.3
        if news == "Positive":
            news_factor = 1.0
        elif news == "Mixed":
            news_factor = 0.6
        elif news == "Negative":
            news_factor = 0.3
        else:
            news_factor = 0.7
        combined_risk_factor = (risk_factor + news_factor) / 2
        breakdown["earnings_news_risk"] = proportion(combined_risk_factor, active_weights["earnings_news_risk"])

        score = round(sum(breakdown.values()), 1)
        if score >= 85:
            grade = "A+"
        elif score >= 70:
            grade = "A"
        elif score >= 55:
            grade = "B"
        elif score >= 40:
            grade = "C"
        else:
            grade = "D"

        mandatory_safeguards = [
            "Fresh, validated market data",
            "Technical or reversal confirmation",
            "Defined stop-loss and invalidation",
            "Positive reward-to-risk of at least 1:1",
        ]
        safeguards_passed = []
        safeguards_failed = []
        if stock_data.get("stale_data", True) or stock_data.get("data_source") == "simulated":
            safeguards_failed.append("Fresh, validated market data")
        else:
            safeguards_passed.append("Fresh, validated market data")
        if stock_data.get("technical_confirmation") not in ("bullish", "bearish"):
            safeguards_failed.append("Technical or reversal confirmation")
        else:
            safeguards_passed.append("Technical or reversal confirmation")
        if trade_plan.get("invalidation") and trade_plan.get("stop_loss"):
            safeguards_passed.append("Defined stop-loss and invalidation")
        else:
            safeguards_failed.append("Defined stop-loss and invalidation")
        if rr >= 1:
            safeguards_passed.append("Positive reward-to-risk of at least 1:1")
        else:
            safeguards_failed.append("Positive reward-to-risk of at least 1:1")

        return {
            "score": score,
            "grade": grade,
            "setup_type": setup_type,
            "weights": active_weights,
            "breakdown": breakdown,
            "mandatory_safeguards": mandatory_safeguards,
            "safeguards_passed": safeguards_passed,
            "safeguards_failed": safeguards_failed,
            "ready": len(safeguards_failed) == 0,
        }
    
    @staticmethod
    def calculate_rsi(prices, period=14):
        """
        Calculate Relative Strength Index (RSI).
        
        Args:
            prices: Series of closing prices
            period: RSI period (default 14)
            
        Returns:
            Current RSI value
        """
        import pandas as pd
        
        # Calculate price changes
        delta = prices.diff()
        
        # Separate gains and losses
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # Calculate RS and RSI
        if gain.iloc[-1] == 0 and loss.iloc[-1] == 0:
            return 50.0
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1]

    @staticmethod
    def ema(values, period):
        return values.ewm(span=period, adjust=False).mean()

    @staticmethod
    def sma(values, period):
        return values.rolling(window=period).mean()

    @staticmethod
    def analyze_market_structure(hist) -> Dict:
        """Identify trend, swing structure, and meaningful support/resistance."""
        if hist is None or len(hist) < 20:
            return {
                "trend": "Unavailable",
                "structure": "Insufficient history",
                "swing_high": None,
                "swing_low": None,
                "support": None,
                "resistance": None,
            }
        close = hist["Close"]
        ema20 = CaptionComposer.ema(close, 20).iloc[-1]
        sma50 = CaptionComposer.sma(close, 50).iloc[-1] if len(hist) >= 50 else close.iloc[-1]
        sma200 = CaptionComposer.sma(close, 200).iloc[-1] if len(hist) >= 200 else close.iloc[-1]
        price = float(close.iloc[-1])
        if price > ema20 > sma50:
            trend = "Uptrend"
        elif price < ema20 < sma50:
            trend = "Downtrend"
        else:
            trend = "Neutral / Choppy"

        recent = hist.tail(20)
        prior = hist.iloc[:-5].tail(20) if len(hist) > 25 else hist.iloc[:-1]
        recent_high = float(recent["High"].max())
        recent_low = float(recent["Low"].min())
        prior_high = float(prior["High"].max())
        prior_low = float(prior["Low"].min())
        if price >= prior_high:
            structure = "Higher high / breakout"
        elif price <= prior_low:
            structure = "Lower low / breakdown"
        elif recent_high > prior_high and recent_low > prior_low:
            structure = "Higher highs and higher lows"
        elif recent_high < prior_high and recent_low < prior_low:
            structure = "Lower highs and lower lows"
        else:
            structure = "Range / mixed structure"

        return {
            "trend": trend,
            "structure": structure,
            "ema20": round(float(ema20), 2),
            "sma50": round(float(sma50), 2),
            "sma200": round(float(sma200), 2),
            "swing_high": round(recent_high, 2),
            "swing_low": round(recent_low, 2),
            "support": round(recent_low, 2),
            "resistance": round(recent_high, 2),
        }

    @staticmethod
    def analyze_momentum(hist, rsi: Optional[float] = None) -> Dict:
        import pandas as pd
        if hist is None or len(hist) < 15:
            if rsi is not None and pd.notna(rsi):
                return {"rsi_direction": "Unavailable", "macd": "Unavailable",
                        "reversal_confirmation": "None", "rsi": round(float(rsi), 2)}
            return {"rsi_direction": "Unavailable", "macd": "Unavailable",
                    "reversal_confirmation": "None", "rsi": None}
        close = hist["Close"]
        rsi_series = []
        period = 14
        for index in range(period, len(close)):
            rsi_series.append(CaptionComposer.calculate_rsi(close.iloc[:index + 1], period))
        current_rsi = float(rsi_series[-1]) if rsi_series else float(CaptionComposer.calculate_rsi(close))
        prior_rsi = float(rsi_series[-2]) if len(rsi_series) > 1 else current_rsi
        rsi_direction = "Rising" if current_rsi > prior_rsi else "Falling" if current_rsi < prior_rsi else "Flat"

        ema12 = CaptionComposer.ema(close, 12)
        ema26 = CaptionComposer.ema(close, 26)
        macd_line = ema12 - ema26
        signal = macd_line.ewm(span=9, adjust=False).mean()
        macd_state = "Bullish" if macd_line.iloc[-1] > signal.iloc[-1] else "Bearish"
        if len(macd_line) > 1:
            crossover = "Bullish crossover" if macd_line.iloc[-1] > signal.iloc[-1] and macd_line.iloc[-2] <= signal.iloc[-2] else (
                "Bearish crossover" if macd_line.iloc[-1] < signal.iloc[-1] and macd_line.iloc[-2] >= signal.iloc[-2] else "None"
            )
        else:
            crossover = "None"

        return {
            "rsi": round(current_rsi, 2),
            "rsi_direction": rsi_direction,
            "macd": macd_state,
            "macd_value": round(float(macd_line.iloc[-1]), 4),
            "macd_signal": round(float(signal.iloc[-1]), 4),
            "reversal_confirmation": crossover,
        }

    @staticmethod
    def analyze_volume(hist) -> Dict:
        if hist is None or len(hist) < 20 or "Volume" not in hist:
            return {"relative_volume": None, "pressure": "Unavailable", "status": "Unavailable"}
        recent = hist.tail(20)
        avg_volume = float(recent["Volume"].iloc[:-1].mean()) if len(recent) > 1 else float(recent["Volume"].mean())
        current_volume = float(recent["Volume"].iloc[-1])
        relative_volume = current_volume / avg_volume if avg_volume > 0 else 0
        row = recent.iloc[-1]
        spread = float(row["High"] - row["Low"])
        if spread > 0:
            close_location = (float(row["Close"]) - float(row["Low"])) / spread
        else:
            close_location = 0.5
        if close_location >= 0.67:
            pressure = "Buying pressure"
        elif close_location <= 0.33:
            pressure = "Selling pressure"
        else:
            pressure = "Balanced pressure"
        return {
            "relative_volume": round(relative_volume, 2),
            "pressure": pressure,
            "status": "High" if relative_volume >= 1.5 else "Normal" if relative_volume >= 0.8 else "Low",
        }

    @staticmethod
    def sector_relative_strength(ticker: str, hist, spy_hist) -> Dict:
        if hist is None or spy_hist is None or len(hist) < 20 or len(spy_hist) < 20:
            return {"status": "Unavailable", "ticker_20d": None, "spy_20d": None, "relative": None}
        ticker_return = float(hist["Close"].pct_change(20).iloc[-1])
        spy_return = float(spy_hist["Close"].pct_change(20).iloc[-1])
        relative = ticker_return - spy_return
        if relative > 0.02:
            status = "Outperforming SPY"
        elif relative < -0.02:
            status = "Underperforming SPY"
        else:
            status = "In line with SPY"
        return {
            "status": status,
            "ticker_20d": round(ticker_return * 100, 2),
            "spy_20d": round(spy_return * 100, 2),
            "relative": round(relative * 100, 2),
        }

    @staticmethod
    def timeframe_signal(hist) -> str:
        if hist is None or len(hist) < 20:
            return "Unavailable"
        close = hist["Close"]
        ema20 = CaptionComposer.ema(close, 20).iloc[-1]
        sma50 = CaptionComposer.sma(close, 50).iloc[-1] if len(hist) >= 50 else close.iloc[-1]
        price = float(close.iloc[-1])
        if price > ema20 and ema20 > sma50:
            return "Bullish"
        if price < ema20 and ema20 < sma50:
            return "Bearish"
        return "Neutral"

    @staticmethod
    def analyze_multi_timeframe(hist, intraday_hist) -> Dict:
        weekly_rules = {"Close": "last"}
        if "High" in hist:
            weekly_rules["High"] = "max"
        if "Low" in hist:
            weekly_rules["Low"] = "min"
        if "Volume" in hist:
            weekly_rules["Volume"] = "sum"
        weekly = hist.resample("W").agg(weekly_rules).dropna()
        daily = hist
        signals = {
            "Weekly": CaptionComposer.timeframe_signal(weekly),
            "Daily": CaptionComposer.timeframe_signal(daily),
        }
        if intraday_hist is not None and not intraday_hist.empty:
            if len(intraday_hist) >= 4:
                four_rules = {"Close": "last"}
                if "High" in intraday_hist:
                    four_rules["High"] = "max"
                if "Low" in intraday_hist:
                    four_rules["Low"] = "min"
                if "Volume" in intraday_hist:
                    four_rules["Volume"] = "sum"
                four_hour = intraday_hist.resample("4h").agg(four_rules).dropna()
            else:
                four_hour = None
            signals["4H"] = CaptionComposer.timeframe_signal(four_hour)
            signals["1H"] = CaptionComposer.timeframe_signal(intraday_hist)
        else:
            signals["4H"] = "Unavailable"
            signals["1H"] = "Unavailable"
        known = [value for value in signals.values() if value != "Unavailable"]
        bullish = known.count("Bullish")
        bearish = known.count("Bearish")
        if known and bullish == len(known):
            alignment = "Aligned Bullish"
        elif known and bearish == len(known):
            alignment = "Aligned Bearish"
        elif bullish and bearish:
            alignment = "Mixed"
        else:
            alignment = "Neutral"
        return {"alignment": alignment, "timeframes": signals}

    @staticmethod
    def analyze_market_regime(spy_hist, qqq_hist, vix_hist) -> Dict:
        components = []
        for name, hist in (("SPY", spy_hist), ("QQQ", qqq_hist)):
            if hist is not None and len(hist) >= 50:
                close = hist["Close"]
                sma50 = close.rolling(50).mean().iloc[-1]
                sma200 = close.rolling(200).mean().iloc[-1] if len(hist) >= 200 else sma50
                price = float(close.iloc[-1])
                if price > sma50 and sma50 >= sma200:
                    components.append("Bullish")
                elif price < sma50 and sma50 <= sma200:
                    components.append("Bearish")
                else:
                    components.append("Neutral")
            else:
                components.append("Unavailable")
        vix = float(vix_hist["Close"].iloc[-1]) if vix_hist is not None and not vix_hist.empty else None
        if vix is not None:
            if vix < 18:
                components.append("Bullish")
            elif vix > 25:
                components.append("Bearish")
            else:
                components.append("Neutral")
        else:
            components.append("Unavailable")
        known = [value for value in components if value != "Unavailable"]
        if known.count("Bullish") >= 2 and not known.count("Bearish"):
            regime = "Bullish"
        elif known.count("Bearish") >= 2 and not known.count("Bullish"):
            regime = "Bearish"
        else:
            regime = "Neutral"
        return {"regime": regime, "SPY": components[0],
                "QQQ": components[1], "VIX": components[2], "vix": round(vix, 2) if vix is not None else None}
    
    @staticmethod
    def analyze_market_outlook(stock_data: Dict, rsi: float) -> Dict:
        """
        Generate comprehensive market outlook with sentiment, trend, and strategic advice.
        
        Args:
            stock_data: Dictionary with comprehensive stock data
            rsi: Current RSI value
            
        Returns:
            Dictionary with outlook, sentiment, trend, and advice
        """
        current_price = stock_data.get('price', 0)
        target_price = stock_data.get('target_price')
        consensus = stock_data.get('consensus_rating', 'N/A')
        days_to_earnings = stock_data.get('days_to_earnings')
        upside_potential = stock_data.get('upside_potential', 0)
        
        # Determine trend direction
        if target_price and current_price > 0:
            price_vs_target = ((target_price - current_price) / current_price) * 100
        else:
            price_vs_target = 0
        
        # RSI describes momentum, not a confirmed price trend.
        if rsi < 30:
            trend = "Oversold RSI"
            trend_emoji = "📉"
        elif rsi < 40:
            trend = "Weak RSI"
            trend_emoji = "🔄"
        elif rsi < 50:
            trend = "RSI below midpoint"
            trend_emoji = "↔️"
        elif rsi < 60:
            trend = "RSI above midpoint"
            trend_emoji = "📈"
        elif rsi < 70:
            trend = "Elevated RSI"
            trend_emoji = "🚀"
        else:
            trend = "Overbought Territory"
            trend_emoji = "⚠️"
        
        # Determine sentiment
        if consensus in ['strong_buy', 'buy']:
            analyst_sentiment = "Bullish"
        elif consensus in ['strong_sell', 'sell']:
            analyst_sentiment = "Bearish"
        elif not consensus or consensus == "N/A":
            analyst_sentiment = "Unavailable"
        else:
            analyst_sentiment = "Neutral"
        
        # RSI sentiment
        if rsi < 35:
            rsi_sentiment = "Low RSI; reversal unconfirmed"
        elif rsi < 50:
            rsi_sentiment = "Neutral to Bearish"
        elif rsi < 65:
            rsi_sentiment = "Neutral to Bullish"
        else:
            rsi_sentiment = "High RSI; reversal unconfirmed"
        
        # Combined sentiment
        confirmation = stock_data.get('technical_confirmation', 'none')
        trustworthy = (not stock_data.get('stale_data', True)
                       and stock_data.get('data_source') in ('Yahoo Finance via yfinance', 'yfinance'))
        if trustworthy and analyst_sentiment == "Bullish" and confirmation == "bullish":
            overall_sentiment = "🟢 Bullish Alignment"
        elif trustworthy and analyst_sentiment == "Bearish" and confirmation == "bearish":
            overall_sentiment = "🔴 Bearish Alignment"
        elif (analyst_sentiment == "Bullish" and rsi >= 70) or (analyst_sentiment == "Bearish" and rsi <= 30):
            overall_sentiment = "🟡 Conflicting Signals"
        else:
            overall_sentiment = "⚪ Neutral Watch"
        
        # Strategic outlook
        if not trustworthy:
            outlook = "Market data is stale, simulated, or of unknown freshness; confirmation cannot be relied upon."
            action = "Wait for fresh data"
        elif confirmation == "bullish":
            outlook = "RSI recovered above 30 and the daily close exceeded the previous high; monitor the setup."
            action = "Consider a long setup"
        elif confirmation == "bearish":
            outlook = "RSI fell below 70 and the daily close broke the previous low; monitor the setup."
            action = "Consider reducing long exposure"
        else:
            outlook = "No confirmed RSI recovery and previous-bar price break on a completed daily bar."
            action = "Wait for confirmation"

        unified = CaptionComposer.resolve_unified_decision(stock_data)
        overall_sentiment = unified["status"]
        action = unified["status"]
        if unified["status"] in ("🟢 LONG READY", "🔵 SHORT READY"):
            outlook = "Technical confirmation and mandatory risk safeguards are satisfied."
        elif unified["status"] == "🟠 WAIT":
            outlook = "A directional setup is developing, but completed confirmation is pending."
        elif unified["status"] == "🔴 AVOID":
            outlook = "Credible setup or risk validation is insufficient; no execution-ready plan."
        elif unified["status"] == "⚪ UNAVAILABLE":
            outlook = "Data quality or freshness does not support a decision."
        
        # Earnings catalyst warning
        earnings_warning = ""
        if days_to_earnings is not None and 0 <= days_to_earnings <= 7:
            earnings_warning = "⚠️ Earnings imminent - elevated volatility expected"
        elif days_to_earnings is not None and 8 <= days_to_earnings <= 14:
            earnings_warning = "📅 Earnings approaching - monitor closely"

        # Generate AI Insights
        ai_insights = CaptionComposer.generate_ai_insights(
            rsi, current_price, target_price, consensus,
            upside_potential, days_to_earnings, analyst_sentiment
        )

        unified_decision = CaptionComposer.resolve_unified_decision(stock_data)
        action = unified_decision["status"]
        overall_sentiment = unified_decision["status"]
        
        return {
            "outlook": outlook,
            "trend": trend,
            "trend_emoji": trend_emoji,
            "overall_sentiment": overall_sentiment,
            "analyst_sentiment": analyst_sentiment,
            "rsi_sentiment": rsi_sentiment,
            "action": action,
            "earnings_warning": earnings_warning,
            "price_vs_target": round(price_vs_target, 1) if target_price and current_price > 0 else None,
            "ai_insights": ai_insights
        }

    @staticmethod
    def build_quantitative_engine(stock_data: Dict) -> Dict:
        """Expose only deterministic facts, calculations, safeguards, and readiness."""
        readiness = stock_data.get("trade_readiness") or {}
        return {
            "engine": "Quantitative Engine",
            "indicators": {
                "market_regime": stock_data.get("market_regime"),
                "multi_timeframe": stock_data.get("multi_timeframe"),
                "market_structure": stock_data.get("market_structure"),
                "momentum": stock_data.get("momentum"),
                "volume_intelligence": stock_data.get("volume_intelligence"),
                "sector_strength": stock_data.get("sector_strength"),
            },
            "risk": {
                "entry": stock_data.get("entry_point"),
                "target": stock_data.get("exit_point"),
                "stop_loss": stock_data.get("stop_loss"),
                "risk_per_share": stock_data.get("risk_per_share"),
                "reward_per_share": stock_data.get("reward_per_share"),
                "reward_to_risk": stock_data.get("reward_to_risk"),
                "position_shares": stock_data.get("position_shares"),
                "position_value": stock_data.get("position_value"),
                "downside": stock_data.get("downside_potential"),
                "upside": stock_data.get("upside_potential"),
                "invalidation": stock_data.get("invalidation"),
                "earnings": stock_data.get("earnings_risk"),
            },
            "readiness": readiness,
            "safeguards": {
                "ready": readiness.get("ready", False),
                "passed": readiness.get("safeguards_passed", []),
                "failed": readiness.get("safeguards_failed", []),
            },
        }

    @staticmethod
    def build_ai_interpretation(stock_data: Dict, quantitative: Dict,
                                outlook: Dict) -> Dict:
        """Interpret quantitative facts; cannot change scores or safeguards."""
        regime = (stock_data.get("market_regime") or {}).get("regime", "Unavailable")
        mtf = (stock_data.get("multi_timeframe") or {}).get("alignment", "Unavailable")
        structure = (stock_data.get("market_structure") or {}).get("structure", "Unavailable")
        momentum = stock_data.get("momentum") or {}
        volume = stock_data.get("volume_intelligence") or {}
        sector = (stock_data.get("sector_strength") or {}).get("status", "Unavailable")
        readiness = quantitative["readiness"]
        opportunities = []
        risks = []
        conflicts = []

        if readiness.get("setup_type") == "trend_continuation":
            opportunities.append("The setup is aligned with a trend-continuation thesis.")
        elif readiness.get("setup_type") == "reversal":
            opportunities.append("The setup is classified as a reversal rather than a trend continuation.")
        if momentum.get("rsi_direction") == "Rising" and momentum.get("macd") == "Bullish":
            opportunities.append("RSI is rising and MACD is bullish.")
        if volume.get("pressure") == "Buying pressure":
            opportunities.append("Volume and close-location analysis indicate buying pressure.")
        if sector != "Unavailable":
            opportunities.append(f"Sector context is {sector.lower()}.")

        if readiness.get("safeguards_failed"):
            risks.append("Mandatory safeguards are not satisfied: " + "; ".join(readiness["safeguards_failed"]) + ".")
        rr = stock_data.get("reward_to_risk")
        if rr is not None and rr < 1:
            risks.append("Reward-to-risk is below 1:1.")
        if stock_data.get("stale_data"):
            risks.append("Market data freshness is not dependable.")
        earnings = (stock_data.get("earnings_risk") or {}).get("risk", "Unavailable")
        if earnings in ("High", "Elevated"):
            risks.append(f"Earnings risk is {earnings.lower()} within the holding window.")

        if regime in ("Bullish", "Bearish") and mtf in ("Aligned Bullish", "Aligned Bearish"):
            if (regime == "Bullish") != (mtf == "Aligned Bullish"):
                conflicts.append("Market regime and multi-timeframe alignment conflict.")
        if structure == "Range / mixed structure":
            conflicts.append("Market structure is range-bound or mixed.")
        if not opportunities:
            opportunities.append("No strong opportunity theme is established by the current quantitative evidence.")
        if not risks:
            risks.append("No explicit weighted risk theme is active, but safeguards must remain enforced.")
        if not conflicts:
            conflicts.append("No major quantified regime-versus-timeframe conflict is detected.")

        return {
            "engine": "AI Interpretation & Insights Engine",
            "status": "advisory",
            "opportunities": opportunities,
            "risks": risks,
            "conflicts": conflicts,
            "safeguard_authority": "Quantitative Engine",
            "can_override_safeguards": False,
            "summary": outlook.get("outlook", "Quantitative evidence is inconclusive."),
        }

    @staticmethod
    def build_ceremonial_engine(rsi: float, ticker: str, motif: str,
                                emoji: str, archetype: str, forecast_tone: str,
                                caption_echo: str, quantitative: Dict) -> Dict:
        """Generate philosophical output only after the quantitative result exists."""
        ready = quantitative["safeguards"]["ready"]
        return {
            "engine": "Ceremonial Engine",
            "status": "advisory",
            "motif": motif,
            "emoji": emoji,
            "archetype": archetype,
            "forecast_tone": forecast_tone,
            "caption_echo": caption_echo,
            "wisdom": (
                "Let discipline precede action; wait for the quantified setup."
                if not ready else
                "Let clarity guide the ceremony, while the stop and invalidation remain absolute."
            ),
            "can_override_safeguards": False,
        }

    @staticmethod
    def resolve_unified_decision(stock_data: Dict) -> Dict:
        """Resolve all modules to one of six standardized decision statuses."""
        readiness = stock_data.get("trade_readiness") or {}
        confirmation = stock_data.get("technical_confirmation", "none")
        stale = bool(stock_data.get("stale_data", True))
        data_source = stock_data.get("data_source", "unknown")
        failed = readiness.get("safeguards_failed", [])

        structural_failures = {
            "Fresh, validated market data",
            "Defined stop-loss and invalidation",
            "Positive reward-to-risk of at least 1:1",
        }
        if stale or data_source in ("simulated", "unknown"):
            status = "⚪ UNAVAILABLE"
        elif confirmation not in ("bullish", "bearish"):
            status = "🟠 WAIT"
        elif any(failure in structural_failures for failure in failed):
            status = "🔴 AVOID"
        elif not readiness.get("ready", False):
            status = "🟡 WATCH"
        elif confirmation == "bullish" and float(readiness.get("score", 0)) >= 70:
            status = "🟢 LONG READY"
        elif confirmation == "bearish" and float(readiness.get("score", 0)) >= 70:
            status = "🔵 SHORT READY"
        else:
            status = "🟡 WATCH"

        if status == "🟢 LONG READY":
            posture = "Direction confirmed for an execution-ready long plan."
        elif status == "🔵 SHORT READY":
            posture = "Direction confirmed for an execution-ready short plan."
        elif status == "🟡 WATCH":
            posture = "Observe and prepare; do not preempt confirmation."
        elif status == "🟠 WAIT":
            posture = "Preserve capital and await explicit confirmation."
        elif status == "🔴 AVOID":
            posture = "No trade; risk and data safeguards dominate."
        else:
            posture = "No decision until reliable market data is available."

        return {
            "status": status,
            "color": {
                "🟢 LONG READY": "green",
                "🔵 SHORT READY": "blue",
                "🟡 WATCH": "yellow",
                "🟠 WAIT": "orange",
                "🔴 AVOID": "red",
                "⚪ UNAVAILABLE": "gray",
            }[status],
            "posture": posture,
            "confirmation": confirmation,
            "safeguards_failed": failed,
        }

    @staticmethod
    def build_ceremonial_decision_card(stock_data: Dict, ai: Dict,
                                       ceremonial: Dict,
                                       quantitative: Dict) -> Dict:
        """Consolidate the final advisory assessment from quantitative and interpretation engines."""
        readiness = stock_data.get("trade_readiness") or {}
        market_regime = (stock_data.get("market_regime") or {}).get("regime", "Unavailable")
        market_structure = stock_data.get("market_structure") or {}
        technical_trend = market_structure.get("trend", "Unavailable")
        mtf = (stock_data.get("multi_timeframe") or {}).get("alignment", "Unavailable")
        setup_type = readiness.get("setup_type", "none")
        setup_label = setup_type.replace("_", " ").title() if setup_type != "none" else "No confirmed setup"
        grade = readiness.get("grade", "D")
        score = readiness.get("score", 0)
        failed = readiness.get("safeguards_failed", [])
        rr = stock_data.get("reward_to_risk")
        confirmation = stock_data.get("technical_confirmation", "none")

        unified_decision = CaptionComposer.resolve_unified_decision(stock_data)
        decision = unified_decision["status"]
        posture = unified_decision["posture"]

        if confirmation == "bullish":
            setup = (stock_data.get("confirmation_status") or {}).get("setup") or {}
            required_confirmation = setup.get(
                "confirmation",
                "Fresh completed-bar directional confirmation with a valid stop and 2:1 reward-to-risk"
            )
        elif confirmation == "bearish":
            setup = (stock_data.get("confirmation_status") or {}).get("setup") or {}
            required_confirmation = setup.get(
                "confirmation",
                "Fresh completed-bar directional confirmation with a valid stop and 2:1 reward-to-risk"
            )
        else:
            required_confirmation = ("One completed daily bar with RSI recovery from below 30 "
                                     "and a close above the prior high for bullish setup; "
                                     "or RSI fall from above 70 and a close below the prior low "
                                     "for bearish setup")

        primary_risks = list(ai.get("risks", []))
        if stock_data.get("stale_data"):
            primary_risks.append("The market data is stale or of unknown age.")
        if rr is not None and rr < 1:
            primary_risks.append("Reward-to-risk is below the 1:1 mandatory minimum.")
        if not primary_risks:
            primary_risks = ["No major quantified risk is active, but invalidation must remain enforced."]

        wisdom = ceremonial.get("wisdom")
        if not wisdom:
            wisdom = "Let discipline precede action; wait for the quantified setup."

        return {
            "setup_type": setup_label,
            "trade_grade": grade,
            "readiness_score": round(float(score), 1),
            "market_regime": market_regime,
            "technical_trend": technical_trend,
            "multi_timeframe": mtf,
            "strategic_posture": posture,
            "decision": decision,
            "required_confirmation": required_confirmation,
            "primary_risks": primary_risks,
            "strategic_wisdom": wisdom,
            "poetic_echo": ceremonial.get("caption_echo", "Listen before acting."),
            "discipline_check": (
                "Have I verified fresh data, honored the stop, and confirmed the setup "
                "before risking capital?"
            ),
            "unified_status": unified_decision["status"],
            "status_color": unified_decision["color"],
            "can_override_safeguards": False,
            "authority": "Quantitative Engine",
        }

    @staticmethod
    def generate_ai_insights(rsi: float, current_price: float, target_price: float,
                            consensus: str, upside_potential: float,
                            days_to_earnings: int, analyst_sentiment: str) -> str:
        """
        Generate AI-powered insights and recommendations based on multiple data points.

        Args:
            rsi: Current RSI value
            current_price: Current stock price
            target_price: Analyst target price
            consensus: Analyst consensus rating
            upside_potential: Percentage upside potential
            days_to_earnings: Days until next earnings
            analyst_sentiment: Bullish/Bearish/Neutral

        Returns:
            AI-generated insight string
        """
        insights = ["RSI alone does not confirm a reversal"]
        if target_price and current_price > 0:
            price_gap = (target_price - current_price) / current_price * 100
            insights.append(f"Long-term analyst target is {price_gap:+.1f}% from the latest price, not a swing target")
        if days_to_earnings is not None and 0 <= days_to_earnings <= 7:
            insights.append("Earnings are approaching; volatility may increase")
        return ". ".join(insights) + "."
    
    @staticmethod
    def generate_forecast_tone(rsi: float, ticker: str, stock_data: Dict = None) -> str:
        """
        Generate an enhanced poetic forecast tone based on RSI, market conditions, and outlook.
        
        Args:
            rsi: Current RSI value
            ticker: Stock ticker symbol
            stock_data: Optional comprehensive stock data for deeper analysis
            
        Returns:
            Poetic forecast tone string with strategic nuance
        """
        if rsi < 30:
            tones = ["Reflective stillness with patient observation",
                     "Silence before clarity, patience before action"]
        elif rsi < 50:
            tones = ["Balanced discipline with focused intention",
                     "Patient alignment awaiting confluence"]
        elif rsi < 70:
            tones = ["Strategic clarity with cinematic rhythm",
                     "Measured observation meets disciplined focus"]
        else:
            tones = ["Fire meets focus, patience before action",
                     "Momentum observed with disciplined reflection"]
        return random.choice(tones)
    
    @staticmethod
    def determine_motif(rsi: float) -> Tuple[str, str, str]:
        """
        Determine the archetypal motif based on RSI level.
        
        Args:
            rsi: Relative Strength Index value (0-100)
            
        Returns:
            Tuple of (motif_name, emoji, archetype)
        """
        if rsi < 30:
            motif = "Reflection"
        elif rsi < 50:
            motif = "Patience"
        elif rsi < 70:
            motif = "Clarity"
        else:
            motif = "Momentum"
        
        motif_data = CaptionComposer.MOTIFS[motif]
        return motif, motif_data["emoji"], motif_data["archetype"]
    
    @staticmethod
    def calculate_tone_resonance(forecast_tone: str, motif: str) -> float:
        """
        Calculate how well the forecast tone resonates with the motif.
        
        Args:
            forecast_tone: The tone descriptor from forecast
            motif: The determined motif name
            
        Returns:
            Resonance score (0.0 to 1.0)
        """
        tone_lower = forecast_tone.lower()
        motif_lower = motif.lower()
        
        # Base resonance if motif appears in tone
        resonance = 0.5
        
        # Check for tone keywords that align with motif
        for tone_key, keywords in CaptionComposer.TONE_RESONANCE.items():
            if tone_key in tone_lower or tone_key in motif_lower:
                for keyword in keywords:
                    if keyword in tone_lower:
                        resonance += 0.1
        
        return min(resonance, 1.0)
    
    @staticmethod
    def select_caption(motif: str, forecast_tone: str, ticker: str = None) -> str:
        """
        Select the most resonant caption echo for the given motif and tone.
        
        Args:
            motif: The archetypal motif
            forecast_tone: The forecast tone descriptor
            ticker: Optional ticker symbol for context
            
        Returns:
            Poetic caption echo string
        """
        templates = CaptionComposer.CAPTION_TEMPLATES.get(motif, [])
        
        if not templates:
            return "I moved with intention, guided by the market's song."
        
        # Calculate resonance for enhanced selection
        resonance = CaptionComposer.calculate_tone_resonance(forecast_tone, motif)
        
        # For high resonance, prefer captions that echo the tone
        if resonance > 0.7:
            # Filter for captions that contain tone keywords
            tone_lower = forecast_tone.lower()
            resonant_captions = [
                caption for caption in templates
                if any(keyword in caption.lower() for tone_keywords in CaptionComposer.TONE_RESONANCE.values() for keyword in tone_keywords if keyword in tone_lower)
            ]
            if resonant_captions:
                return random.choice(resonant_captions)
        
        # Default: select from all motif templates
        return random.choice(templates)
    
    @staticmethod
    def compose(ticker: str, rsi: float, forecast_tone: str) -> Dict[str, str]:
        """
        Generate a poetic caption echo based on ticker, RSI, and forecast tone.
        
        This is the main ceremonial function that weaves together market signals
        into a mythic narrative echo.
        
        Args:
            ticker: Stock ticker symbol (e.g., "IBIT", "AMZN")
            rsi: Relative Strength Index value (0-100)
            forecast_tone: Forecast tone descriptor (e.g., "Strategic clarity with cinematic rhythm")
            
        Returns:
            Dictionary containing:
                - motif: The archetypal motif name
                - emoji: The motif's symbolic emoji
                - archetype: The trader archetype
                - caption_echo: The poetic caption
                - ticker: The ticker symbol
                - rsi: The RSI value
                - resonance: Tone-motif resonance score
                
        Example:
            >>> result = CaptionComposer.compose("IBIT", 38.16, "Strategic clarity with cinematic rhythm")
            >>> print(f"{result['emoji']} {result['motif']}: {result['caption_echo']}")
            🧘 Patience: I waited not for price, but for peace.
        """
        # Determine the archetypal motif
        motif, emoji, archetype = CaptionComposer.determine_motif(rsi)
        
        # Select the most resonant caption
        caption_echo = CaptionComposer.select_caption(motif, forecast_tone, ticker)
        
        # Calculate resonance for metadata
        resonance = CaptionComposer.calculate_tone_resonance(forecast_tone, motif)
        
        return {
            "motif": motif,
            "emoji": emoji,
            "archetype": archetype,
            "caption_echo": caption_echo,
            "ticker": ticker.upper(),
            "rsi": round(rsi, 2),
            "resonance": round(resonance, 2)
        }


def generate_caption_echo(ticker: str, rsi: float = None, forecast_tone: str = None, stock_data: Dict = None) -> Dict[str, str]:
    """
    Convenience function for generating caption echoes.
    
    If RSI is not provided, it will be fetched automatically.
    If forecast_tone is not provided, it will be generated based on RSI and market data.
    
    Args:
        ticker: Stock ticker symbol
        rsi: Optional RSI value (will be fetched if not provided)
        forecast_tone: Optional forecast tone descriptor (will be generated if not provided)
        stock_data: Optional stock data dictionary (will be fetched if not provided)
        
    Returns:
        Dictionary with motif, emoji, and caption_echo
    """
    # If stock data not provided and we need it, fetch it
    if stock_data is None and (rsi is None or forecast_tone is None):
        stock_data = CaptionComposer.fetch_stock_data(ticker)
        if stock_data is None:
            raise ValueError(f"Could not fetch data for ticker: {ticker}")
    
    # If RSI not provided, get it from stock_data
    if rsi is None:
        if stock_data:
            rsi = stock_data["rsi"]
            print(f"📊 Fetched RSI: {rsi} for {ticker}")
        else:
            raise ValueError("RSI not provided and could not be fetched")
    
    # If forecast tone not provided, generate it with enhanced outlook
    if forecast_tone is None:
        forecast_tone = CaptionComposer.generate_forecast_tone(rsi, ticker, stock_data)
    
    return CaptionComposer.compose(ticker, rsi, forecast_tone)


def generate_from_ticker(ticker: str, account_size: float = 100000.0,
                         risk_percent: float = 1.0,
                         scoring_weights: Optional[Dict] = None,
                         buying_power: Optional[float] = None,
                         min_reward_risk: float = 2.0,
                         max_entry_atr: float = 1.25) -> Dict[str, str]:
    """
    Generate a complete caption echo from just a ticker symbol.
    Automatically fetches RSI and generates forecast tone.
    Returns comprehensive trading intelligence data.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Dictionary with complete caption echo data and market intelligence
    """
    # Fetch comprehensive stock data
    stock_data = CaptionComposer.fetch_stock_data(
        ticker, account_size=account_size, risk_percent=risk_percent,
        scoring_weights=scoring_weights, buying_power=buying_power,
        min_reward_risk=min_reward_risk, max_entry_atr=max_entry_atr
    )
    
    if stock_data is None:
        raise ValueError(f"Could not fetch data for ticker: {ticker}")
    
    # Extract key data
    rsi = stock_data["rsi"]
    
    # Generate forecast tone with enhanced outlook
    forecast_tone = CaptionComposer.generate_forecast_tone(rsi, ticker, stock_data)
    
    # Generate market outlook analysis
    outlook_data = CaptionComposer.analyze_market_outlook(stock_data, rsi)
    
    # Generate the caption echo
    caption_result = CaptionComposer.compose(ticker, rsi, forecast_tone)

    quantitative_engine = CaptionComposer.build_quantitative_engine(stock_data)
    ai_interpretation = CaptionComposer.build_ai_interpretation(
        stock_data, quantitative_engine, outlook_data
    )
    ceremonial_engine = CaptionComposer.build_ceremonial_engine(
        rsi=rsi,
        ticker=ticker,
        motif=caption_result["motif"],
        emoji=caption_result["emoji"],
        archetype=caption_result["archetype"],
        forecast_tone=forecast_tone,
        caption_echo=caption_result["caption_echo"],
        quantitative=quantitative_engine,
    )
    ceremonial_decision_card = CaptionComposer.build_ceremonial_decision_card(
        stock_data, ai_interpretation, ceremonial_engine, quantitative_engine
    )
    
    # Combine all data into comprehensive result
    result = {
        # Caption data
        **caption_result,
        
        # Market data
        "price": stock_data.get("price"),
        "data_source": stock_data.get("data_source", "unknown"),
        "fetched_at": stock_data.get("fetched_at"),
        "market_data_as_of": stock_data.get("market_data_as_of"),
        "stale_data": stock_data.get("stale_data", True),
        "technical_confirmation": stock_data.get("technical_confirmation", "none"),
        "market_regime": stock_data.get("market_regime"),
        "multi_timeframe": stock_data.get("multi_timeframe"),
        "market_structure": stock_data.get("market_structure"),
        "momentum": stock_data.get("momentum"),
        "volume_intelligence": stock_data.get("volume_intelligence"),
        "sector_strength": stock_data.get("sector_strength"),
        "earnings_risk": stock_data.get("earnings_risk"),
        "trade_readiness": stock_data.get("trade_readiness"),
        "ceremonial_decision_card": ceremonial_decision_card,
        "unified_decision": CaptionComposer.resolve_unified_decision(stock_data),
        "engine_outputs": {
            "quantitative": quantitative_engine,
            "ai_interpretation": ai_interpretation,
            "ceremonial": ceremonial_engine,
            "authority": "quantitative",
        },
        
        # Analyst consensus
        "consensus_rating": stock_data.get("consensus_rating", "N/A"),
        "target_price": stock_data.get("target_price"),
        "num_analysts": stock_data.get("num_analysts", 0),
        
        # Earnings calendar
        "earnings_date": stock_data.get("earnings_date"),
        "days_to_earnings": stock_data.get("days_to_earnings"),
        
        # Strategic levels
        "entry_point": stock_data.get("entry_point"),
        "exit_point": stock_data.get("exit_point"),
        "stop_loss": stock_data.get("stop_loss"),
        "upside_potential": stock_data.get("upside_potential"),
        "downside_potential": stock_data.get("downside_potential"),
        "risk_per_share": stock_data.get("risk_per_share"),
        "reward_per_share": stock_data.get("reward_per_share"),
        "reward_to_risk": stock_data.get("reward_to_risk"),
        "position_size": stock_data.get("position_size"),
        "position_shares": stock_data.get("position_shares"),
        "position_value": stock_data.get("position_value"),
        "expected_holding_period": stock_data.get("expected_holding_period"),
        "invalidation": stock_data.get("invalidation"),
        "atr": stock_data.get("atr"),
        "trade_direction": stock_data.get("trade_direction"),
        "levels_status": stock_data.get("levels_status"),
        "levels_reason": stock_data.get("levels_reason"),
        "confirmation_status": stock_data.get("confirmation_status"),
        "preliminary_plans": stock_data.get("preliminary_plans"),
        "execution_status": stock_data.get("execution_status"),
        "execution_reason": stock_data.get("execution_reason"),
        
        # Market outlook
        "sentiment": outlook_data.get("overall_sentiment"),
        "trend": outlook_data.get("trend"),
        "trend_emoji": outlook_data.get("trend_emoji"),
        "analyst_view": outlook_data.get("analyst_sentiment"),
        "rsi_signal": outlook_data.get("rsi_sentiment"),
        "recommended_action": outlook_data.get("action"),
        "outlook_description": outlook_data.get("outlook"),
        "ai_insights": outlook_data.get("ai_insights"),
        "news_summary": stock_data.get("news_summary"),
        "forecast_tone": forecast_tone,
        "earnings_warning": outlook_data.get("earnings_warning"),
    }
    
    return result


def interactive_mode():
    """
    Interactive ceremonial interface for generating caption echoes.
    Prompts the user for ticker symbol and automatically fetches comprehensive trading intelligence.
    """
    print("=" * 80)
    print("✨ Falcon Oracle 2.1 - Market Intelligence · Strategic Wisdom · Trading Discipline ✨")
    print("=" * 80)
    print()
    print("Welcome, Trader. Let us weave your market moment into myth.")
    print()
    
    try:
        # Get ticker symbol
        ticker = input("🎯 Enter ticker symbol (e.g., IBIT, AMZN, TSLA): ").strip().upper()
        
        if not ticker:
            print("⚠️  Ticker cannot be empty. Exiting ceremony.")
            return
        
        print()
        print("─" * 80)
        print(f"🔮 Fetching comprehensive market intelligence for {ticker}...")
        print("─" * 80)
        print()
        
        # Fetch stock data
        stock_data = CaptionComposer.fetch_stock_data(ticker)
        
        if stock_data is None:
            print(f"⚠️  Could not fetch data for {ticker}. Please check the ticker symbol.")
            return
        
        # Extract data
        rsi = stock_data["rsi"]
        price = stock_data.get("price", 0.0)
        consensus = stock_data.get("consensus_rating", "N/A")
        target_price = stock_data.get("target_price")
        num_analysts = stock_data.get("num_analysts", 0)
        earnings_date = stock_data.get("earnings_date")
        days_to_earnings = stock_data.get("days_to_earnings")
        entry_point = stock_data.get("entry_point")
        exit_point = stock_data.get("exit_point")
        stop_loss = stock_data.get("stop_loss")
        upside = stock_data.get("upside_potential", 0)
        data_source = stock_data.get("data_source", "unknown")
        
        # Generate forecast tone with enhanced outlook
        forecast_tone = CaptionComposer.generate_forecast_tone(rsi, ticker, stock_data)
        
        # Generate market outlook analysis
        outlook_data = CaptionComposer.analyze_market_outlook(stock_data, rsi)
        
        # Generate the caption echo
        result = generate_caption_echo(ticker, rsi, forecast_tone)
        
        # Display comprehensive trading intelligence
        print("╔" + "═" * 78 + "╗")
        print(f"║ {'TRADING INTELLIGENCE - ' + result['ticker']:^76} ║")
        print("╠" + "═" * 78 + "╣")
        
        # Market Data Section
        print(f"║ {'📊 MARKET DATA':^76} ║")
        print("╟" + "─" * 78 + "╢")
        if data_source != "simulated":
            print(f"║ Current Price:        ${price:<55} ║")
        else:
            print(f"║ Current Price:        ${price} (simulated) {'':<39} ║")
        print(f"║ RSI (14-period):      {rsi:<58} ║")
        print(f"║ Motif:                {result['emoji']} {result['motif']} ({result['archetype']}) {'':<42} ║")
        print(f"  Source: {data_source}; market bar: {stock_data.get('market_data_as_of') or 'unknown'}")
        print(f"  Retrieved (UTC): {stock_data.get('fetched_at') or 'unknown'}")
        print("  Analyst and earnings observation timestamps: unavailable.")
        if stock_data.get("stale_data", True):
            print("  ⚠️ Market data is stale, simulated, or of unknown age; do not act on it.")
        
        # Analyst Intelligence Section
        print("╟" + "─" * 78 + "╢")
        print(f"║ {'🎯 ANALYST CONSENSUS':^76} ║")
        print("╟" + "─" * 78 + "╢")
        consensus_display = consensus.upper() if consensus else "N/A"
        print(f"║ Rating:               {consensus_display:<58} ║")
        if target_price:
            upside_to_target = ((target_price - price) / price * 100) if price > 0 else 0
            print(f"║ Long-term target:     ${target_price} ({upside_to_target:+.1f}%) {'':<40} ║")
        else:
            print(f"║ Price Target:         N/A{'':<56} ║")
        print(f"║ Analysts Covering:    {num_analysts:<58} ║")
        
        # Earnings Intelligence Section
        print("╟" + "─" * 78 + "╢")
        print(f"║ {'📅 EARNINGS CALENDAR':^76} ║")
        print("╟" + "─" * 78 + "╢")
        if earnings_date and earnings_date != "N/A":
            print(f"║ Next Earnings:        {earnings_date:<58} ║")
            if days_to_earnings is not None:
                if days_to_earnings < 0:
                    print(f"║ Days Until:           Earnings already reported{'':<31} ║")
                else:
                    print(f"║ Days Until:           {days_to_earnings} days{'':<54} ║")
        else:
            print(f"║ Next Earnings:        Not available{'':<46} ║")
        
        # Technical Levels Section
        print("╟" + "─" * 78 + "╢")
        print(f"║ {'🎲 ILLUSTRATIVE SWING LEVELS (NOT ORDERS)':^76} ║")
        print("╟" + "─" * 78 + "╢")
        if entry_point:
            print(f"║ Entry Point:          ${entry_point:<56} ║")
        else:
            print(f"║ Entry Point:          Unavailable without fresh bullish confirmation{'':<15} ║")
        if exit_point:
            print(f"║ Exit Target:          ${exit_point:<56} ║")
        if stop_loss:
            print(f"║ Stop Loss:            ${stop_loss:<56} ║")
        if upside is not None and upside > 0:
            print(f"║ Upside Potential:     {upside}%{'':<56} ║")
        
        # Market Outlook Section
        print("╟" + "─" * 78 + "╢")
        print(f"║ {'🔮 MARKET OUTLOOK':^76} ║")
        print("╟" + "─" * 78 + "╢")
        print(f"║ Sentiment:            {outlook_data['overall_sentiment']:<58} ║")
        print(f"║ Trend:                {outlook_data['trend_emoji']} {outlook_data['trend']:<54} ║")
        print(f"║ Analyst View:         {outlook_data['analyst_sentiment']:<58} ║")
        print(f"║ RSI Signal:           {outlook_data['rsi_sentiment']:<58} ║")
        
        # Strategic action
        print("╟" + "─" * 78 + "╢")
        action_words = outlook_data['action'].split()
        action_line = ""
        for word in action_words:
            if len(action_line) + len(word) + 1 <= 56:
                action_line += word + " "
            else:
                break
        print(f"║ Recommended Action:   {action_line.strip():<56} ║")
        
        # Outlook narrative (word-wrapped)
        outlook_text = outlook_data['outlook']
        outlook_words = outlook_text.split()
        outlook_lines = []
        current_line = ""
        for word in outlook_words:
            if len(current_line) + len(word) + 1 <= 56:
                current_line += word + " "
            else:
                outlook_lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            outlook_lines.append(current_line.strip())
        
        print(f"║ Outlook:              {outlook_lines[0]:<56} ║")
        for line in outlook_lines[1:]:
            print(f"║                       {line:<56} ║")
        
        # Earnings warning if applicable
        if outlook_data['earnings_warning']:
            print("╟" + "─" * 78 + "╢")
            print(f"║ {outlook_data['earnings_warning']:<76} ║")
        
        # Forecast Tone
        print("╟" + "─" * 78 + "╢")
        print(f"║ Forecast Tone:        {'':<56} ║")
        tone_words = forecast_tone.split()
        tone_lines = []
        current_line = ""
        for word in tone_words:
            if len(current_line) + len(word) + 1 <= 54:
                current_line += word + " "
            else:
                tone_lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            tone_lines.append(current_line.strip())
        
        for line in tone_lines:
            padding = max(0, 72 - len(line))
            print(f"║   \"{line}\"{' ' * padding} ║")
        
        # Caption Echo Section
        print("╠" + "═" * 78 + "╣")
        print(f"║ {'✨ POETIC ECHO':^76} ║")
        print("╠" + "═" * 78 + "╣")
        
        # Word wrap the caption for display
        caption = result['caption_echo']
        max_width = 74
        words = caption.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line) + len(word) + 1 <= max_width:
                current_line += (word + " ")
            else:
                lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            lines.append(current_line.strip())
        
        for line in lines:
            print(f"║  {line:<76}  ║")
        
        print("╚" + "═" * 78 + "╝")
        print()
        
        if data_source == "simulated":
            print("⚠️  Note: Live data could not be retrieved; all prices and RSI are simulated.")
            print()
        
        print("✨ May your trades be guided by wisdom, not whim. ✨")
        print()
        
        # Ask if user wants to generate another
        print()
        another = input("🔄 Analyze another ticker? (y/n): ").strip().lower()
        if another == 'y' or another == 'yes':
            print("\n" * 2)
            interactive_mode()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Ceremony interrupted. May you find clarity in silence.")
    except Exception as e:
        print(f"\n⚠️  An error occurred: {e}")
        import traceback
        traceback.print_exc()
        print("The ceremony cannot complete. Please try again.")


def demo_mode():
    """
    Demonstration mode showing comprehensive trading intelligence with auto-fetched data.
    """
    print("=" * 80)
    print("Caption Composer - Demo Mode (Comprehensive Intelligence)")
    print("=" * 80)
    print()
    
    # Example tickers
    tickers = ["AAPL", "NVDA"]
    
    for ticker in tickers:
        try:
            print(f"🔮 Generating trading intelligence for {ticker}...")
            print()
            
            # Fetch comprehensive data
            stock_data = CaptionComposer.fetch_stock_data(ticker)
            if not stock_data:
                print(f"⚠️  Could not fetch data for {ticker}")
                print()
                continue
            
            # Generate caption
            result = generate_caption_echo(
                ticker, 
                stock_data["rsi"],
                CaptionComposer.generate_forecast_tone(stock_data["rsi"], ticker, stock_data)
            )
            
            # Generate outlook
            outlook_data = CaptionComposer.analyze_market_outlook(stock_data, stock_data["rsi"])
            
            # Display compact intelligence
            print(f"{'─' * 80}")
            print(f"🎯 {result['ticker']} - ${stock_data['price']} | RSI: {stock_data['rsi']}")
            print(f"   Source: {stock_data.get('data_source', 'unknown')} | "
                  f"Bar: {stock_data.get('market_data_as_of') or 'unknown'} | "
                  f"Retrieved: {stock_data.get('fetched_at') or 'unknown'}")
            if stock_data.get('stale_data', True):
                print("   ⚠️ Stale, simulated, or unknown-age market data")
            print(f"{result['emoji']} {result['motif']}: \"{result['caption_echo']}\"")
            print()
            
            # Market outlook
            print(f"   {outlook_data['overall_sentiment']} | {outlook_data['trend_emoji']} {outlook_data['trend']}")
            print(f"   → {outlook_data['action']}")
            print()
            
            if stock_data.get('consensus_rating') and stock_data['consensus_rating'] != 'N/A':
                print(f"   Analyst Rating: {stock_data['consensus_rating'].upper()}", end="")
                if stock_data.get('target_price'):
                    upside = ((stock_data['target_price'] - stock_data['price']) / stock_data['price'] * 100)
                    print(f" | Long-term analyst target: ${stock_data['target_price']} ({upside:+.1f}%)")
                else:
                    print()
            
            if stock_data.get('days_to_earnings') is not None and stock_data.get('days_to_earnings') >= 0:
                print(f"   Next Earnings: {stock_data['earnings_date']} ({stock_data['days_to_earnings']} days)")
                if outlook_data['earnings_warning']:
                    print(f"   {outlook_data['earnings_warning']}")
            
            if stock_data.get('entry_point'):
                print(f"   Illustrative swing entry: ${stock_data['entry_point']} | Exit: ${stock_data['exit_point']} | Stop: ${stock_data['stop_loss']}")
                print(f"   Upside Potential: {stock_data['upside_potential']}%")
            
            print()
            
        except Exception as e:
            print(f"⚠️  Could not generate intelligence for {ticker}: {e}")
            print()
    
    print("=" * 80)
    print("May your trades be guided by wisdom, not whim.")
    print("=" * 80)


# Main entry point
if __name__ == "__main__":
    import sys
    
    # Check if demo mode is requested
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_mode()
    else:
        interactive_mode()
