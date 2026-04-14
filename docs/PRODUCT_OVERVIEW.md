# FinSight — Product Overview

**Test, analyze, and improve financial strategies with rigorous simulation and AI-powered insights.**

---

## What FinSight Is

FinSight is a **financial strategy testing and optimization platform**.

It is **not** a trading bot.
It is **not** an "AI that beats the market."
It **is** a tool that helps you understand whether your strategy actually works — and tells you how to make it better.

You give FinSight a strategy. FinSight simulates it through real historical data, computes a comprehensive risk profile, finds the strategy's weaknesses, and tells you what to change.

---

## How It Works

```
1. You define a strategy (or pick a built-in one)
        │
        ▼
2. FinSight runs it through real market data
        │
        ▼
3. FinSight computes 30+ risk metrics
        │
        ▼
4. FinSight detects weaknesses (overtrading, fat tails, regime failure...)
        │
        ▼
5. FinSight suggests specific improvements
        │
        ▼
6. You iterate. Strategy improves. Capital is preserved.
```

---

## Key Features

### Strategy Testing
- Built on **FinRL**, the gold-standard open-source trading environment
- Single-asset and multi-asset portfolio simulation
- Realistic transaction costs and execution
- Train RL agents (PPO, A2C, DDPG, TD3, SAC) on your data
- Define custom rule-based strategies in 10 lines of Python

### Comprehensive Risk Analysis (30+ metrics)
- **Returns**: total, annualized, best/worst day
- **Risk-adjusted**: Sharpe, Sortino, Calmar, Omega, Tail Ratio
- **Tail risk**: VaR (95/99), CVaR (95/99), skewness, kurtosis
- **Drawdowns**: max, average, duration, recovery time
- **Benchmark**: beta, alpha, tracking error, information ratio

### AI-Powered Weakness Detection
FinSight automatically flags issues across 7 categories:
- Severe drawdowns and slow recovery
- Excessive volatility
- Tail risk (negative skew, fat tails, catastrophic days)
- Regime failure (works in some periods, fails in others)
- Overtrading or no trades
- Inconsistent performance (long losing streaks)
- Strategy decay over time

### Actionable Insights
Each detected weakness comes with concrete improvement suggestions:
- "Add stop-loss at 5-10%"
- "Use ATR-based position sizing"
- "Add minimum 3-5 day holding period"
- "Filter trades by 200-day SMA regime"
- "Hedge tail risk with OTM puts"

Each insight has: title, action, rationale, priority, estimated impact.

### Stress Testing
- Bootstrap resampling (1000 simulations) → P(profit), confidence intervals
- Shock scenarios: simulate -5%, -10%, -20%, -30% market drops
- Volatility spike analysis (2x current vol)
- Worst rolling-window analysis (5/20/60 days)

### Beautiful Reports
- Console output with rich formatting
- Markdown export (perfect for sharing or publishing)
- Visual dashboards (PNG): equity curves, drawdowns, metrics, distributions
- *(Coming: HTML/PDF reports)*

---

## Who It's For

| User Type            | Use Case                                                  |
|----------------------|-----------------------------------------------------------|
| **Indie traders**    | "I have a strategy idea. Does it work? What's wrong with it?" |
| **Quant developers** | "I'm consulting for a fund. Need to validate 5 strategies fast." |
| **Fintech startups** | "We're launching a robo-advisor. Are our signals robust?" |
| **Small funds**      | "Stress-test our existing strategies, find decay risks." |
| **Researchers**      | "I'm publishing on RL for trading. Need standardized comparisons." |

---

## What FinSight Doesn't Do (And Why)

- **Doesn't execute live trades** — that's your broker's job
- **Doesn't pick strategies for you** — you bring the ideas, we test them
- **Doesn't give "buy this stock" tips** — we evaluate strategies, not stocks
- **Doesn't predict the market** — no one can. We measure what already happened.

---

## Three Ways to Use It

### 1. CLI (one command)
```bash
python main.py --tickers AAPL MSFT --strategies ma_crossover momentum
```

### 2. Python API (programmatic)
```python
from finsight.core import FinSightData, FinSightEngine, StrategyRunner
from finsight.strategies import StrategyRegistry
from finsight.evaluation import StrategyComparison, Report

data = FinSightData(tickers=["AAPL"], start="2020-01-01", end="2023-12-31")
data.preprocess()
train_df, test_df = data.split("2022-12-31", "2023-01-01")

engine = FinSightEngine(train_df, test_df, data.get_env_kwargs())
engine.train("ppo", timesteps=50_000)
rl_history, _ = engine.test()

comparison = StrategyComparison()
comparison.add("PPO Agent", rl_history["account_value"].values, [])

for name in ["buy_and_hold", "ma_crossover", "momentum"]:
    runner = StrategyRunner(engine.get_test_env())
    history, trades = runner.run(StrategyRegistry.get(name))
    comparison.add(name, history["account_value"].values, trades)

Report(comparison).print_console()
```

### 3. Custom strategy (10 lines)
```python
from finsight.strategies import BaseStrategy, StrategyRegistry

class TripleConfirmation(BaseStrategy):
    name = "Triple Confirmation"

    def decide(self, state, info):
        for ticker in info["tickers"]:
            i = info["tickers"].index(ticker)
            rsi = info["indicators"]["rsi_30"][i]
            macd = info["indicators"]["macd"][i]
            sma30 = info["indicators"]["close_30_sma"][i]
            price = info["prices"][ticker]

            if rsi < 35 and macd > 0 and price > sma30:
                return "buy"
        return "hold"

StrategyRegistry.register("triple_conf", TripleConfirmation)
```

---

## Sample Output

After running, you get a complete report:

```
| Strategy               | Return % | Sharpe | Max DD % | Trades |
|------------------------|---------:|-------:|---------:|-------:|
| Buy & Hold (Benchmark) |    29.67 |   1.51 |    14.93 |      0 |
| RL Agent (PPO)         |     7.51 |   0.83 |     6.84 |      0 |
| MA Crossover           |    11.62 |   0.76 |    11.58 |    221 |
| Momentum (MACD)        |    15.87 |   1.01 |    11.98 |    236 |

For MA Crossover, FinSight detected:
  • [HIGH]   Strategy Decay — recent period -5.6%
  • [MED]    Overtrading — 0.89 trades/day
  • [MED]    Fat tails (kurtosis 7.69)

Suggestions:
  → Add minimum 3-5 day holding period (save 1-3%/year in costs)
  → Re-validate strategy assumptions
  → Add tail hedge (1-3% in OTM puts)
```

---

## Roadmap

- **Now:** CLI + Python API, single + multi-asset, 6 built-in strategies, 30+ metrics
- **Next:** Web UI for non-coders, parameter optimization, walk-forward validation
- **Soon:** Strategy marketplace, paper-trading mode, crypto support
- **Later:** Live trading integration, custom data sources, white-label

---

## Why FinSight

> "Don't try to beat the market. Try to understand your strategy."

Most tools tell you *what* happened. FinSight tells you *why* — and *what to do about it*.

That's the difference between a backtesting library and a strategy *coach*.

---

**FinSight AI Labs** — Test strategies. Find weaknesses. Improve decisions.
