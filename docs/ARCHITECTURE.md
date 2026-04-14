# FinSight — Technical Architecture

> Internal reference for engineers and technical evaluators.
> Last updated: April 2026

---

## 1. System Overview

FinSight is a layered system. The bottom layer (FinRL) handles the heavy lifting of trading simulation and reinforcement learning. The top layer (FinSight) is everything that makes it a usable, valuable product.

```
┌──────────────────────────────────────────────────────────────────┐
│                       CLI / API / Reports                       │
│                          (main.py)                              │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│                    FINSIGHT PRODUCT LAYER                          │
│                                                                  │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│   │Strategy  │  │Analysis  │  │Evaluation│  │ Visuali- │         │
│   │Framework │  │  Engine  │  │Comparison│  │  zation  │         │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘         │
│        │             │             │              │              │
│        └─────────────┴─────────────┴──────────────┘              │
│                            │                                     │
│                ┌───────────▼──────────────┐                      │
│                │     Core Integration     │                      │
│                │  (data, engine, runner)  │                      │
│                └───────────┬──────────────┘                      │
└────────────────────────────┼─────────────────────────────────────┘
                             │
              ┌──────────────▼──────────────┐
              │           FinRL              │
              │  ┌────────────┐ ┌─────────┐ │
              │  │StockTrading│ │DRLAgent │ │
              │  │   Env      │ │(PPO etc)│ │
              │  └────────────┘ └─────────┘ │
              │  ┌────────────┐              │
              │  │Yahoo + Feat│              │
              │  │ Engineer   │              │
              │  └────────────┘              │
              └──────────────────────────────┘
```

**Key principle:** FinSight never reimplements anything FinRL already does well. We integrate, don't duplicate.

---

## 2. Module Map

```
finsight/
├── core/                  # FinRL integration layer
│   ├── data.py            # FinSightData — wraps YahooDownloader + FeatureEngineer
│   ├── engine.py          # FinSightEngine — wraps StockTradingEnv + DRLAgent
│   └── runner.py          # StrategyRunner — bridges discrete signals → continuous actions
├── strategies/            # Strategy framework
│   ├── base.py            # BaseStrategy interface
│   ├── builtin.py         # 6 built-in strategies (BuyHold, MA, RSI, MACD, BB, Composite)
│   └── registry.py        # StrategyRegistry — discover & instantiate
├── analysis/              # Core product value (NOT in FinRL)
│   ├── risk.py            # RiskAnalyzer — 30+ metrics
│   ├── weakness.py        # WeaknessDetector — 7 categories of issues
│   ├── insights.py        # InsightEngine — actionable suggestions
│   └── stress_test.py     # StressTester — bootstrap, shocks, volatility
├── evaluation/            # Comparison & reporting
│   ├── compare.py         # StrategyComparison — side-by-side analysis
│   └── report.py          # Report — console + markdown output
└── visualization/
    └── charts.py          # ChartBuilder — equity, drawdowns, dashboards
```

---

## 3. Data Flow

```
                ┌──────────────────────┐
                │  Yahoo Finance API   │
                └──────────┬───────────┘
                           │
                ┌──────────▼───────────┐  scaler.core.data
                │  FinSightData          │
                │  ─ download()        │
                │  ─ preprocess()      │
                │  ─ split()           │
                └──────────┬───────────┘
                           │
       ┌───────────────────┴──────────────────┐
       │                                      │
       ▼                                      ▼
  train_df                                test_df
       │                                      │
       ▼                                      ▼
┌─────────────┐                       ┌─────────────────┐
│FinSightEngine │                       │ StrategyRunner  │
│ .train(ppo) │                       │  for each       │
└──────┬──────┘                       │  rule strategy  │
       │                              └────────┬────────┘
       ▼                                       │
   PPO model                                   │
       │                                       │
       ▼                                       │
┌─────────────┐                                │
│FinSightEngine │                                │
│  .test()    │                                │
└──────┬──────┘                                │
       │                                       │
       └──────────┬────────────────────────────┘
                  │
                  ▼ portfolio histories
       ┌──────────────────────┐
       │ StrategyComparison   │
       │  .add(name, history) │
       └──────────┬───────────┘
                  │
       ┌──────────┼──────────────┐
       │          │              │
       ▼          ▼              ▼
  RiskAnalyzer  WeaknessDetector  StressTester
       │          │              │
       │          ▼              │
       │     InsightEngine       │
       │          │              │
       └──────────┼──────────────┘
                  ▼
          ┌──────────────┐
          │   Report     │   ─►  console
          │   ChartBuilder│  ─►  PNG dashboards
          └──────────────┘
```

---

## 4. Component Detail

### 4.1 Core Integration (`finsight/core/`)

#### `FinSightData`
Wraps FinRL's data pipeline:
- `YahooDownloader.fetch_data()` for raw OHLCV
- `FeatureEngineer.preprocess_data()` for indicators + turbulence
- `data_split()` for train/test partitioning

Exposes a clean interface: `tickers`, `start`, `end` → `train_df`, `test_df`, `env_kwargs`.

#### `FinSightEngine`
Wraps `StockTradingEnv` + `DRLAgent`:
- `train(agent_name, timesteps)` — train PPO/A2C/DDPG/TD3/SAC
- `test()` — run trained model on test data
- `get_test_env()` — exposes the env for rule-based strategies

Default hyperparameters come from `finrl.config` (PPO_PARAMS, etc.) but are overridable.

#### `StrategyRunner`
**Critical bridge**: FinRL's env uses continuous actions in `[-1, 1]` scaled by `hmax`. User strategies typically want simple `"buy"/"sell"/"hold"` signals.

`StrategyRunner` does the translation:
- Decodes the flat FinRL state vector into a readable `info` dict (cash, prices, shares, indicators)
- Calls `strategy.decide(state, info)` → gets signal(s)
- Encodes signal(s) back into FinRL's continuous action space
- Steps the env, collects portfolio history and trade log

### 4.2 Strategy Framework (`finsight/strategies/`)

`BaseStrategy` is the only interface a user needs to implement:
```python
class MyStrategy(BaseStrategy):
    def decide(self, state, info: dict) -> str | dict | list:
        ...
```

Six built-in strategies serve as baselines and examples:
| Strategy             | Logic                                             |
|----------------------|---------------------------------------------------|
| `BuyAndHold`         | Buy until fully invested, hold forever            |
| `MACrossover`        | Buy on golden cross (SMA30 > SMA60)               |
| `RSIMeanReversion`   | Buy RSI < 30, sell RSI > 70                       |
| `MomentumStrategy`   | Buy when MACD > 0, sell when MACD < 0             |
| `BollingerBandStrategy` | Buy lower BB, sell upper BB                    |
| `CompositeStrategy`  | Majority vote across multiple sub-strategies      |

`StrategyRegistry` provides discovery + custom registration.

### 4.3 Analysis Engine (`finsight/analysis/`)

This is the **core product value** — what FinRL doesn't have.

#### `RiskAnalyzer` — 30+ metrics
- **Return**: total, annualized, best/worst day
- **Risk**: volatility, downside vol, VaR(95/99), CVaR(95/99), skewness, kurtosis
- **Risk-adjusted**: Sharpe, Sortino, Calmar, Omega, Tail ratio
- **Drawdown**: max DD, avg DD, duration, recovery, num periods
- **Trade**: count, frequency
- **Benchmark**: beta, alpha, tracking error, information ratio (when benchmark provided)

#### `WeaknessDetector` — 7 categories
Identifies what's wrong with the strategy:
1. **Drawdown** — severe drawdowns, slow recovery
2. **Volatility** — excessive vol, poor return-per-risk
3. **Tail Risk** — negative skew, fat tails, catastrophic single-day losses
4. **Regime** — inconsistent performance across periods, strategy decay
5. **Overtrading** — too many trades, no trades
6. **Consistency** — losing-day-dominant, long losing streaks

Each weakness is tagged with severity (`critical`/`high`/`medium`/`low`).

#### `InsightEngine` — actionable suggestions
Maps each weakness to one or more concrete improvements:
- "Add stop-loss at 5-10% below entry"
- "Add minimum 3-5 day holding period"
- "Use ATR-based position sizing"
- "Add regime filter (200-day SMA direction)"

Each insight has: title, action, rationale, priority, estimated impact.

#### `StressTester`
- **Shock scenarios**: -5%, -10%, -20%, -30% portfolio shocks
- **Volatility spike**: estimate behavior under 2x current volatility
- **Bootstrap robustness**: 1000-sample resampling, P(profit), confidence intervals
- **Worst rolling window**: worst 5/20/60-day periods

### 4.4 Evaluation (`finsight/evaluation/`)

`StrategyComparison` aggregates all results into a single object:
```python
{
    "name": str,
    "history": ndarray,
    "trades": [...],
    "metrics": {...},
    "weaknesses": [Weakness, ...],
    "insights": [Insight, ...],
    "stress_test": {...},
}
```

`Report` formats the comparison:
- Console output (rich text table + per-strategy details)
- Markdown export (clean for sharing)
- (HTML export — future)

### 4.5 Visualization (`finsight/visualization/`)

`ChartBuilder` produces 5 chart types:
- **Equity curves** — portfolio value over time
- **Drawdowns** — drawdown depth over time
- **Metrics bar chart** — head-to-head comparison
- **Returns distribution** — daily return histogram
- **Full dashboard** — 3-panel composite (equity + DD + Sharpe)

All use a consistent professional color palette.

---

## 5. Key Design Decisions

| Decision                                           | Rationale                                                 |
|----------------------------------------------------|-----------------------------------------------------------|
| Build on FinRL, not from scratch                   | Don't reinvent simulation/RL — they already work well     |
| Keep the runner's `info` dict human-readable       | Users define strategies in plain Python, no FinRL knowledge needed |
| Discrete signals (`"buy"/"sell"/"hold"`)           | Lower barrier for users than continuous `[-1, 1]` actions |
| Map weaknesses → insights deterministically        | Predictable, explainable, no hallucination                |
| All metrics in one `RiskAnalyzer.compute_all()`    | Single source of truth for downstream consumers           |
| Console + markdown output (no HTML/PDF yet)        | Iterate to right format with users before over-investing  |
| No database, no UI yet                             | MVP = library + CLI. UI comes after product-market fit    |

---

## 6. What's Next (Roadmap)

**Phase 2 (in flight):**
- Multi-asset portfolio support (FinRL handles it; we need to thread it through analysis)
- Optimization engine: parameter tuning + RL refinement of user strategies
- Live paper-trading mode (FinRL has the env)

**Phase 3:**
- Web UI for non-coders (upload strategy file, see report in browser)
- HTML report generation
- Strategy marketplace

**Phase 4:**
- Custom data sources (Alpaca, Polygon, IEX)
- Crypto support (FinRL has CCXT processor)
- Multi-strategy ensembling with capital allocation

---

## 7. How to Extend

**Add a new built-in strategy:**
1. Create class in `finsight/strategies/builtin.py` extending `BaseStrategy`
2. Implement `decide(state, info)` returning `"buy"`/`"sell"`/`"hold"` or dict per ticker
3. Register in `StrategyRegistry._builtin`

**Add a new risk metric:**
1. Add a method in `RiskAnalyzer` returning a dict
2. Call it from `compute_all()`

**Add a new weakness detector:**
1. Add `_detect_xxx()` method in `WeaknessDetector` returning `list[Weakness]`
2. Call it from `detect_all()`
3. Add corresponding `_xxx_insights()` method in `InsightEngine`
