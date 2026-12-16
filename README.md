# 🦅 Falcon Oracle 2.1 — Directional Intelligence Upgrade

**Market Intelligence · Strategic Wisdom · Trading Discipline**

A ceremonial trading intelligence tool that transforms market signals into poetic wisdom, with analyst context, earnings dates, illustrative swing levels, and rule-based guidance.

**Available as both a modern web interface and command-line tool.**

## ✨ Features

### **Comprehensive Trading Intelligence**
- 📊 **Daily Market Data**: Latest available Yahoo Finance daily bar and RSI calculation
- 🎯 **Analyst Consensus**: Ratings (Buy/Hold/Sell) and price targets
- 📅 **Earnings Calendar**: Next earnings date and countdown
- 🎲 **Illustrative Swing Levels**: Hypothetical levels after bullish confirmation
- 📈 **Technical Analysis**: RSI motifs and previous-bar price confirmation
- 🔮 **Market Outlook**: Rule-based guidance and analyst context
- 📰 **News**: Headline keyword sentiment with publication timestamps when available
- 🕒 **Data Provenance**: Source, retrieval time, bar date, and freshness warnings
- 🎭 **Enhanced Forecast Tones**: Context-aware poetic tones based on market conditions

### **Poetic Motifs**
Four archetypal trading motifs based on RSI levels:
- 🪞 **Reflection** (RSI < 30) - The Observer
- 🧘 **Patience** (RSI < 50) - The Seeker  
- 🧭 **Clarity** (RSI < 70) - The Navigator
- 🔥 **Momentum** (RSI ≥ 70) - The Warrior

### **Ceremonial Captions**
- 24 poetic captions (6 per motif) with ceremonial resonance
- Tone resonance scoring for alignment
- Mythic narrative transformation of market data

## 🚀 Installation

### Quick Start - Web Interface (Recommended)

The easiest way to use Caption Composer is through the modern web interface:

**Windows:**
```bash
run_web.bat
```

Then open your browser to: **http://localhost:5000**

The web interface provides:
- 🎨 **Modern, clean design** with on-demand updates
- 📊 **Visual data presentation** with all metrics at a glance
- ✨ **Interactive experience** - just type a ticker and analyze
- 📱 **Responsive design** - works on desktop and mobile

### Alternative - Command-Line Tool

For command-line enthusiasts:

**Windows (Command Prompt):**
```bash
run.bat
```

**Windows (PowerShell):**
```powershell
.\run.ps1
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### Manual Installation

If you prefer to install manually:

1. **Install dependencies:**
```bash
# For web interface
pip install flask flask-cors yfinance pandas

# For command-line only
pip install yfinance pandas
```

2. **Run the tool:**
```bash
# Web interface
python app.py

# Command-line
python caption_composer.py
```

## 🎯 Usage

### Interactive Mode (Default)

Simply run the module and enter a ticker symbol to get comprehensive trading intelligence:

```bash
python caption_composer.py
```

**Illustrative output after confirmed bullish setup (values are examples):**
```
╔══════════════════════════════════════════════════════════════════════════════╗
║                     TRADING INTELLIGENCE - NVDA                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ 📊 MARKET DATA                                                               ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ Current Price:        $183.22                                                ║
║ RSI (14-period):      51.53                                                  ║
║ Motif:                � Clarity (navigator)                                 ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ 🎯 ANALYST CONSENSUS                                                         ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ Rating:               STRONG_BUY                                             ║
║ Long-term target:     $218.51 (+19.3%)                                       ║
║ Analysts Covering:    54                                                     ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ 📅 EARNINGS CALENDAR                                                         ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ Next Earnings:        2025-02-26                                             ║
║ Days Until:           129 days                                               ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ 🎲 ILLUSTRATIVE SWING LEVELS (NOT ORDERS)                                    ║
╟──────────────────────────────────────────────────────────────────────────────╢
║ Entry Point:          $185.05                                                ║
║ Exit Target:          $205.40                                                ║
║ Stop Loss:            $174.26                                                ║
║ Upside Potential:     11.0%                                                  ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ ✨ POETIC ECHO                                                               ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  I trusted the signal that others couldn't see.                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

### Demo Mode

See example outputs with comprehensive trading intelligence:

```bash
python caption_composer.py --demo
```

**Illustrative output after confirmed bullish setup (values are examples):**
```
🔮 Generating trading intelligence for NVDA...

────────────────────────────────────────────────────────────────────────────────
🎯 NVDA - $183.22 | RSI: 51.53
🧭 Clarity: "I trusted the signal that others couldn't see."

   Analyst Rating: STRONG_BUY | Long-term analyst target: $218.51 (+19.3%)
   Next Earnings: 2025-02-26 (129 days)
   Entry: $185.05 | Exit: $205.40 | Stop: $174.26
   Upside Potential: 11.0%
```

### As a Python Module

Import and use in your own code:

```python
from caption_composer import generate_from_ticker, generate_caption_echo, CaptionComposer

# Auto-fetch everything from ticker
result = generate_from_ticker("NVDA")
print(f"{result['emoji']} {result['caption_echo']}")

# Access comprehensive stock data
stock_data = CaptionComposer.fetch_stock_data("AAPL")
print(f"Consensus: {stock_data['consensus_rating']}")
print(f"Target: ${stock_data['target_price']}")
print(f"Entry: ${stock_data['entry_point']}")
print(f"Days to earnings: {stock_data['days_to_earnings']}")

# Or provide custom RSI and forecast tone
result = generate_caption_echo(
    ticker="AMZN",
    rsi=38.16,
    forecast_tone="Strategic clarity with cinematic rhythm"
)
```

## 📊 Output Format

Each analysis returns trading intelligence. Swing fields are `None` unless
fresh bullish technical confirmation is present; simulated data has no analyst
target or swing levels.

```python
{
    # Market Data
    "ticker": "NVDA",
    "price": 183.22,
    "rsi": 51.53,
    "data_source": "Yahoo Finance via yfinance",
    "market_data_as_of": "2025-02-25",
    "fetched_at": "2025-02-26T14:00:00+00:00",
    "stale_data": False,
    "technical_confirmation": "bullish",
    
    # Analyst Intelligence
    "consensus_rating": "strong_buy",
    "target_price": 218.51,
    "num_analysts": 54,
    
    # Earnings Calendar
    "earnings_date": "2025-02-26",
    "days_to_earnings": 129,
    
    # Strategic Levels
    "entry_point": 185.05,
    "exit_point": 205.40,
    "stop_loss": 174.26,
    "upside_potential": 11.0,
    
    # Poetic Echo
    "motif": "Clarity",
    "emoji": "�",
    "archetype": "navigator",
    "caption_echo": "I trusted the signal that others couldn't see.",
    "resonance": 0.6
}
```

## 🎲 Strategic Trade Planning

### Swing-Level Root-Cause Corrections

The swing-level engine now validates OHLC history and ATR before generating a plan.
Entries use the latest validated close and nearby EMA/support/resistance structure,
not a fixed percentage from RSI. Stops use structural support/resistance adjusted
by ATR. Targets use the nearest credible technical level; if no target achieves the
configured minimum reward-to-risk (2:1 by default), the plan is rejected as WAIT or
AVOID instead of forcing an attractive ratio.

Position sizing is limited by account value, buying power, risk percentage, and
whole-share rounding. Holding periods require sufficient historical daily movement;
unsupported estimates remain unavailable.

Preliminary planning is available before technical confirmation. It calculates
illustrative Long and Short entry, target, stop, reward-to-risk, position sizing,
and holding-period estimates from structure and ATR. Preliminary plans are not
orders and are never execution-ready; they remain planning aids until the
confirmation gate passes.

Strategic levels are generated only for a fresh bullish or bearish RSI/price
confirmation. Entry is anchored to current price and the 20-bar breakout/breakdown
level, stop-loss is placed below/above the recent swing structure plus 1.25 ATR,
and target is derived from the next meaningful swing level and at least 2 ATR.

When a setup is pending, the interface displays the current RSI and the exact
missing condition. Today's incomplete bar does not qualify as a completed-bar
confirmation. RSI between 30 and 70 requires an RSI extreme transition plus a
prior-high or prior-low close break before an entry/target/stop plan is published.

The plan reports:

- Risk and reward per share
- Downside and upside percentages
- Reward-to-risk ratio
- ATR
- Position shares and value based on account size and risk percentage
- A 5-15 trading-day expected holding period, shortened when earnings are within 30 days
- Explicit close/structure invalidation conditions

Position sizing defaults to $100,000 account value and 1% risk. The web API accepts
`account_size` and `risk_percent` query parameters; the values are illustrative and
are not personalized financial advice.

## 🦅 Ceremonial Decision Card

The final assessment consolidates the setup, grade, readiness score, market regime,
technical trend, posture, required confirmation, risks, strategic wisdom, poetic
echo, and discipline question. Decisions are deterministic:

- **BUY:** fresh, confirmed, and all mandatory safeguards pass
- **WATCH:** safeguards pass but score or context warrants preparation rather than action
- **WAIT:** fresh data exists but confirmation or another non-destructive safeguard remains pending
- **AVOID:** stale/simulated data or a critical risk safeguard fails

The card is advisory and cannot override the Quantitative Engine.

## 🧠 Three Intelligence Engines

- **Quantitative Engine:** Deterministic indicators, support/resistance, ATR, position sizing,
  trade-readiness scores, and mandatory risk safeguards. It has sole authority.
- **AI Interpretation & Insights Engine:** Explains opportunities, risks, and conflicting
  signals in advisory language. It cannot change a score or remove a safeguard.
- **Ceremonial Engine:** Generates archetypes, forecast tones, and poetic wisdom. It cannot
  alter trade levels, readiness, or risk controls.

The API exposes each engine separately under `engine_outputs`. The quantitative engine
is always marked as authoritative, and the AI and ceremonial outputs remain advisory.

## Unified Decision Engine

All modules resolve to one standardized status:

- 🟢 **LONG READY** — bullish confirmation and mandatory safeguards pass
- 🔵 **SHORT READY** — bearish confirmation and mandatory safeguards pass
- 🟡 **WATCH** — setup is informative but has not reached execution-ready strength
- 🟠 **WAIT** — data is available, but the required confirmation is pending
- 🔴 **AVOID** — a critical risk or structural safeguard fails
- ⚪ **UNAVAILABLE** — data is missing, stale, simulated, or unknown

Status precedence is UNAVAILABLE, AVOID, WAIT, WATCH, then directional READY.
Preliminary levels never change the unified status.

## 🏁 Trade Readiness Scoring

Falcon Oracle scores each setup from 0 to 100 using transparent weights:

- Market regime: 15
- Multi-timeframe alignment: 20
- Market structure: 15
- Momentum: 10
- Volume: 10
- Reward-to-risk quality: 15
- Sector strength: 10
- Earnings and news risk: 5

Grades are A+ (85-100), A (70-84), B (55-69), C (40-54), and D (below 40).
The API and UI show every weighted component, while mandatory safeguards remain
separate: fresh validated data, technical or reversal confirmation, a defined
stop and invalidation condition, and at least 1:1 reward-to-risk. Safeguards block
the recommendation status but do not erase the descriptive score.

Both trend-continuation and reversal setups are scored. Reversals require crossover
or RSI/MACD reversal evidence, while continuations favor aligned trend, momentum,
and volume. Weights are configurable; custom weights are normalized to 100 points.
The API accepts a JSON `weights` query parameter.

## 🧭 Advanced Trading Intelligence

- **Market regime:** SPY, QQQ, and VIX determine a Bullish, Bearish, or Neutral environment.
- **Multi-timeframe:** Weekly, daily, 4H, and 1H signals are shown separately and as an alignment.
- **Market structure:** Swing highs/lows and higher-high, higher-low, lower-high, and lower-low patterns.
- **Trend:** 20 EMA, 50 SMA, and 200 SMA levels.
- **Momentum:** RSI direction, MACD state/crossover, and reversal confirmation.
- **Volume:** Relative volume and close-location buying/selling pressure.
- **Sector strength:** The ticker's 20-day return versus SPY.
- **Support/resistance:** 20-bar swing low/high and corresponding support/resistance levels.
- **Earnings risk:** Flags earnings inside a 30-day expected holding window.

When upstream history is unavailable, modules explicitly report `Unavailable`; simulated
data has no actionable advanced signal. These indicators are descriptive and do not
override the confirmation gate or stale-data warning.

## 🔮 Market Outlook Analysis

RSI extremes alone do not predict a reversal or justify a trade. Bullish confirmation
requires the prior 14-period RSI below 30, the latest RSI at least 30, and the
latest daily close above the previous day's high. Bearish confirmation requires
the prior RSI above 70, the latest RSI at most 70, and the close below the
previous day's low. The latest bar must be from an earlier date in the exchange's
timezone; today's potentially incomplete bar is never used for confirmation.
Without confirmation, the outlook is watch-only. Stale, simulated, and
unknown-age data never produce actionable guidance.

Analyst targets are longer-term estimates, not short-term swing exits or
technical confirmation. News sentiment is a simple headline-keyword heuristic:
positive and negative terms together are Mixed; neither is Neutral. It cannot
interpret negation or context, and unavailable news is not treated as neutral.

## 🎲 Strategic Level Calculation

Illustrative long-side entry, exit, and stop levels use recent high/low pivots
and fixed price offsets. They are shown only with fresh bullish confirmation,
are not orders or guaranteed outcomes, and are separate from analyst targets.
The historical strategy does not currently use its calculated ATR for stops.

## 🎨 Caption Examples

### 🔥 Momentum (RSI ≥ 70)
- "I entered with fire, not fear."
- "I seized the moment when clarity met courage."
- "I became the momentum I was seeking."

### 🧭 Clarity (RSI 50-70)
- "I didn't chase the breakout. I became the rhythm."
- "I saw the pattern before it became obvious."
- "I found my edge in strategic stillness."

### 🧘 Patience (RSI 30-50)
- "I waited not for price, but for peace."
- "I held my ground while others chased shadows."
- "I let time become my ally, not my adversary."

### 🪞 Reflection (RSI < 30)
- "I stepped back to hear the market's whisper."
- "I found strength in stillness, not in the storm."
- "I paused to let the market reveal its truth."

## 🔮 The Philosophy

Caption Composer is part of the **TradeGPT-Aladdin** mythic trading assistant. It transforms cold market data into ceremonial narratives, helping traders:

- **Find meaning in market moments** - Every trade becomes a story
- **Anchor decisions in archetypal wisdom** - Four timeless motifs guide your path
- **Transform trading into a mindful practice** - Data meets destiny
- **Access comprehensive intelligence** - All the data you need in one place
- **Make strategic decisions** - Entry/exit points calculated automatically
- **Track earnings catalysts** - Know when volatility approaches
- **Follow analyst consensus** - See what the experts think

## 📝 Technical Details

### RSI Calculation
- **Period**: 14-day RSI
- **Data Source**: 3 months of historical price data
- **Method**: Standard RSI formula using average gains/losses

### Entry/Exit Point Calculation
- **Support/Resistance**: Based on 20-day high/low
- **Stop Loss**: Pivot and fixed-offset based, not ATR-based
- **Risk Management**: Illustrative only; confirm suitability independently
- **Upside Calculation**: Percentage gain from entry to exit target

### Data Sources
- **Market Data, Analyst Ratings, Earnings and News**: Yahoo Finance via yfinance.
  The daily bar date and UTC retrieval timestamp are shown. Data may be delayed;
  a bar older than three calendar days (or dated in the future) is flagged stale.
  Bars without an exchange timezone are also treated as unknown-age. This simple
  threshold does not account for market holidays. Analyst and earnings
  observation timestamps are not supplied, so their freshness is unknown. News
  headlines older than seven calendar days are marked possibly stale; missing or
  future publication timestamps are marked unknown.

## 📚 Example Applications

### 1. Portfolio Scanner
Scan your entire portfolio for trading opportunities:
```bash
python example_usage.py
```

### 2. Daily Watchlist
Create a morning routine to analyze your watchlist:
```python
from caption_composer import CaptionComposer

watchlist = ["AAPL", "GOOGL", "MSFT", "AMZN", "NVDA"]

for ticker in watchlist:
    data = CaptionComposer.fetch_stock_data(ticker)
    print(f"{ticker}: RSI {data['rsi']} | Target ${data['target_price']}")
```

### 3. Trade Journal
Add poetic entries to your trading journal:
```python
from caption_composer import generate_from_ticker

result = generate_from_ticker("TSLA")
print(f"Entry: {result['caption_echo']}")
```

## 🎯 Analyst Rating Mappings

These are third-party consensus labels, not instructions: **STRONG_BUY**,
**BUY**, **HOLD**, **SELL**, and **STRONG_SELL**.

## 📊 Example Output Comparison

**Before (Simple Caption):**
```
TSLA | RSI: 48.87
🧘 Patience: "I held my ground while others chased shadows."
```

**After (illustrative confirmed setup):**
```
🎯 TSLA - $439.31 | RSI: 48.87
🧘 Patience: "I held my ground while others chased shadows."

   Analyst Rating: HOLD | Target: $366.77 (-16.5%)
   Next Earnings: 2025-01-29 (101 days)
   Entry: $426.13 | Exit: $447.21 | Stop: $407.69
   Upside Potential: 5.0%
   Reward-to-Risk Ratio: 1.14:1
```

## 📝 Notes

- **RSI Calculation**: Uses 14-period RSI from 3 months of historical data
- **Data Source**: Daily bars via yfinance (Yahoo Finance); not guaranteed real-time
- **Fallback**: If data fetch fails, clearly marked simulated data is shown for demonstration; no action or swing levels are issued
- **Extensible**: Easy to add new motifs, captions, or tone resonance patterns
- **Rate Limits**: Yahoo Finance has no official rate limits, but be respectful
- **Update Frequency**: Data is requested on each analysis; upstream data may be delayed

## �️ Troubleshooting

**Issue**: `ModuleNotFoundError: No module named 'yfinance'`  
**Solution**: Install dependencies: `pip install yfinance pandas`

**Issue**: No earnings date showing  
**Solution**: Not all stocks have earnings dates available in the API

**Issue**: Simulated data being used  
**Solution**: Check your internet connection and verify the ticker symbol is correct

**Issue**: Analyst ratings show as "N/A"  
**Solution**: Some smaller stocks don't have analyst coverage

## 🤝 Contributing

This module is part of TradeGPT-Aladdin. To extend it:

1. **Add new motifs**: Update `MOTIFS` dictionary in `CaptionComposer` class
2. **Add captions**: Extend `CAPTION_TEMPLATES` with new poetic echoes
3. **Enhance calculations**: Modify `calculate_entry_exit_points()` method
4. **Add data sources**: Extend `fetch_stock_data()` with additional APIs

## 📜 License

Part of the TradeGPT-Aladdin ecosystem.

## ⚠️ Disclaimer

This tool is for educational and inspirational purposes only. Not financial advice. Always do your own research and consult with a financial advisor before making investment decisions. Past performance does not guarantee future results.

## 🙏 May your trades be guided by wisdom, not whim.

---

*"In the dance between fear and greed, let clarity be your compass."*  
— TradeGPT-Aladdin
