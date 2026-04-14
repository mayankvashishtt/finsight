# FinSight Strategy Comparison Report

*Generated: 2026-04-14 17:08:47*

## Summary

| Strategy               |   Total Return % |   Ann. Return % |   Sharpe |    Sortino |   Max DD % |   Volatility % |   VaR 95% % |   Win Days % |   Trades |   Weaknesses |
|:-----------------------|-----------------:|----------------:|---------:|-----------:|-----------:|---------------:|------------:|-------------:|---------:|-------------:|
| Buy & Hold (Benchmark) |            29.67 |           30.07 |   1.5065 |  0.0087    |      14.93 |          17.11 |     -1.4643 |         55.8 |        0 |            2 |
| MA Crossover           |            11.62 |           11.77 |   0.7553 |  0.0038    |      11.58 |          13.25 |     -1.0552 |         48.2 |      221 |            4 |
| RSI Mean Reversion     |             0    |            0    |   0      | -3.689e+14 |       0    |           0    |      0      |          0   |        0 |            2 |
| Momentum (MACD)        |            15.87 |           16.07 |   1.0107 |  0.0055    |      11.98 |          13.7  |     -1.059  |         51.8 |      236 |            3 |
| Bollinger Bands        |             0.71 |            0.72 |  -2.328  | -0.0135    |       0.45 |           0.55 |     -0.0394 |         21.7 |       10 |            2 |


## Winners by Metric

- **Best Sharpe (risk-adjusted):** Buy & Hold (Benchmark) (1.5065)
- **Best Total Return:** Buy & Hold (Benchmark) (29.67)
- **Smallest Max Drawdown:** RSI Mean Reversion (0.0)

## Strategy: Buy & Hold (Benchmark)

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 29.67 |
| annualized_return_pct | 30.07 |
| final_value | 1296821.02 |
| initial_value | 1000114.65 |
| best_day_pct | 4.69 |
| worst_day_pct | -4.8 |
| annualized_volatility_pct | 17.11 |
| downside_volatility_pct | 11.69 |
| var_95_pct | -1.4643 |
| var_99_pct | -2.7769 |
| cvar_95_pct | -2.326 |
| cvar_99_pct | -3.7684 |
| skewness | -0.1404 |
| kurtosis | 2.9852 |
| positive_days_pct | 55.8 |
| negative_days_pct | 43.4 |
| sharpe_ratio | 1.5065 |
| sortino_ratio | 0.0087 |
| calmar_ratio | 2.0142 |
| omega_ratio | 1.294 |
| tail_ratio | 1.175 |
| max_drawdown_pct | 14.93 |
| avg_drawdown_pct | 4.33 |
| max_drawdown_duration_days | 94 |
| avg_drawdown_duration_days | 7.8 |
| recovery_days | 33 |
| num_drawdown_periods | 24 |
| num_trades | 0 |
| trades_per_day | 0.0 |
| beta | 1.0 |
| alpha_annualized_pct | 0.0 |
| tracking_error_pct | 0.0 |
| information_ratio | 0 |
| benchmark_correlation | 1.0 |

### Weaknesses

- **[CRITICAL] No Trades Executed** — Strategy never traded. Check the entry/exit conditions — they may be too restrictive.
- **[MEDIUM] Moderate Drawdown** — Maximum drawdown of 14.9% is acceptable but could be improved with better risk controls.

### Improvement Suggestions

- **[CRITICAL] Loosen Entry Conditions**
  - Action: Review entry conditions — they may never trigger in test data.
  - Why: Strategy executed zero trades. Either conditions are too strict, or the indicators required don't exist in the data.
- **[LOW] Consider Live Paper Trading**
  - Action: Sharpe of 1.51 is strong. Run paper-trading for 1-3 months to validate.
  - Why: Strong backtest results merit forward validation before real capital.

## Strategy: MA Crossover

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 11.62 |
| annualized_return_pct | 11.77 |
| final_value | 1116215.51 |
| initial_value | 1000000.0 |
| best_day_pct | 4.13 |
| worst_day_pct | -4.8 |
| annualized_volatility_pct | 13.25 |
| downside_volatility_pct | 11.18 |
| var_95_pct | -1.0552 |
| var_99_pct | -2.5864 |
| cvar_95_pct | -2.0029 |
| cvar_99_pct | -3.5374 |
| skewness | -0.4327 |
| kurtosis | 7.6897 |
| positive_days_pct | 48.2 |
| negative_days_pct | 40.2 |
| sharpe_ratio | 0.7553 |
| sortino_ratio | 0.0038 |
| calmar_ratio | 1.0168 |
| omega_ratio | 1.1656 |
| tail_ratio | 1.3909 |
| max_drawdown_pct | 11.58 |
| avg_drawdown_pct | 5.54 |
| max_drawdown_duration_days | 107 |
| avg_drawdown_duration_days | 8.8 |
| recovery_days | 67 |
| num_drawdown_periods | 20 |
| num_trades | 221 |
| trades_per_day | 0.8876 |
| beta | 0.7135 |
| alpha_annualized_pct | -8.3781 |
| tracking_error_pct | 7.1167 |
| information_ratio | -2.2147 |
| benchmark_correlation | 0.9211 |

### Weaknesses

- **[HIGH] Strategy Decay** — Strategy performed worst in the most recent period (-5.6%). This may indicate the strategy's edge is decaying, or recent market conditions don't match its assumptions.
- **[MEDIUM] Moderate Drawdown** — Maximum drawdown of 11.6% is acceptable but could be improved with better risk controls.
- **[MEDIUM] Fat Tails (Extreme Events)** — Excess kurtosis of 7.69 indicates fat tails — extreme price moves happen more often than a normal distribution would predict. Standard risk models will underestimate true risk.
- **[MEDIUM] Overtrading** — Strategy trades 0.89 times per day on average. High trade frequency means transaction costs eat into returns. Consider adding signal filters or minimum holding periods.

### Improvement Suggestions

- **[HIGH] Re-validate Strategy Assumptions**
  - Action: Check if the relationships your strategy depends on still hold in recent data.
  - Why: Recent underperformance suggests the strategy's edge may be decaying. Markets adapt — strategies that worked years ago often stop working.
  - Estimated impact: *Avoid trading a broken strategy*
- **[HIGH] Add Minimum Holding Period**
  - Action: Require at least 3-5 days between entry and exit.
  - Why: At 0.89 trades/day, transaction costs are likely eating 1-3% of returns annually. A minimum holding period reduces churn.
  - Estimated impact: *Save 1-3% in annual transaction costs*
- **[MEDIUM] Hedge Tail Risk**
  - Action: Allocate 1-3% of portfolio to OTM put options on a market index.
  - Why: Fat tails mean black-swan events are more common than normal models predict. Cheap tail hedges protect against catastrophic losses.
  - Estimated impact: *Eliminate worst-case scenarios*
- **[MEDIUM] Add Signal Strength Filter**
  - Action: Only trade when signal exceeds a stronger threshold (e.g., RSI < 25 instead of < 30).
  - Why: Tighter thresholds produce fewer but higher-conviction trades.
  - Estimated impact: *Fewer trades, better quality*

## Strategy: RSI Mean Reversion

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 0.0 |
| annualized_return_pct | 0.0 |
| final_value | 1000000.0 |
| initial_value | 1000000.0 |
| best_day_pct | 0.0 |
| worst_day_pct | 0.0 |
| annualized_volatility_pct | 0.0 |
| downside_volatility_pct | 0 |
| var_95_pct | 0.0 |
| var_99_pct | 0.0 |
| cvar_95_pct | 0.0 |
| cvar_99_pct | 0.0 |
| skewness | 0.0 |
| kurtosis | 0.0 |
| positive_days_pct | 0.0 |
| negative_days_pct | 0.0 |
| sharpe_ratio | 0 |
| sortino_ratio | -368900206484429.4 |
| calmar_ratio | 0 |
| omega_ratio | 0.0 |
| tail_ratio | 999 |
| max_drawdown_pct | 0.0 |
| avg_drawdown_pct | 0 |
| max_drawdown_duration_days | 0 |
| avg_drawdown_duration_days | 0.0 |
| recovery_days | 0 |
| num_drawdown_periods | 0 |
| num_trades | 0 |
| trades_per_day | 0.0 |
| beta | 0.0 |
| alpha_annualized_pct | -2.0 |
| tracking_error_pct | 17.106 |
| information_ratio | -1.6234 |
| benchmark_correlation | nan |

### Weaknesses

- **[CRITICAL] No Trades Executed** — Strategy never traded. Check the entry/exit conditions — they may be too restrictive.
- **[HIGH] More Losing Days Than Winning** — Only 0.0% of days were positive. The strategy depends on a few large wins to compensate — this is fragile and emotionally hard to follow.

### Improvement Suggestions

- **[CRITICAL] Loosen Entry Conditions**
  - Action: Review entry conditions — they may never trigger in test data.
  - Why: Strategy executed zero trades. Either conditions are too strict, or the indicators required don't exist in the data.
- **[HIGH] Add Trend Filter**
  - Action: Only trade in the direction of the dominant trend (e.g., price > 200-day SMA for longs).
  - Why: A trend filter typically improves win rate from 40% to 50-60%, since you're trading with the wind at your back.
  - Estimated impact: *Win rate +10-20 percentage points*

## Strategy: Momentum (MACD)

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 15.87 |
| annualized_return_pct | 16.07 |
| final_value | 1158679.5 |
| initial_value | 1000000.0 |
| best_day_pct | 4.69 |
| worst_day_pct | -4.8 |
| annualized_volatility_pct | 13.7 |
| downside_volatility_pct | 10.06 |
| var_95_pct | -1.059 |
| var_99_pct | -2.1685 |
| cvar_95_pct | -1.8468 |
| cvar_99_pct | -3.2404 |
| skewness | 0.0446 |
| kurtosis | 7.3914 |
| positive_days_pct | 51.8 |
| negative_days_pct | 42.2 |
| sharpe_ratio | 1.0107 |
| sortino_ratio | 0.0055 |
| calmar_ratio | 1.3413 |
| omega_ratio | 1.2098 |
| tail_ratio | 1.3423 |
| max_drawdown_pct | 11.98 |
| avg_drawdown_pct | 5.4 |
| max_drawdown_duration_days | 107 |
| avg_drawdown_duration_days | 8.5 |
| recovery_days | 46 |
| num_drawdown_periods | 22 |
| num_trades | 236 |
| trades_per_day | 0.9478 |
| beta | 0.7632 |
| alpha_annualized_pct | -5.8199 |
| tracking_error_pct | 5.8055 |
| information_ratio | -2.0536 |
| benchmark_correlation | 0.9528 |

### Weaknesses

- **[MEDIUM] Moderate Drawdown** — Maximum drawdown of 12.0% is acceptable but could be improved with better risk controls.
- **[MEDIUM] Fat Tails (Extreme Events)** — Excess kurtosis of 7.39 indicates fat tails — extreme price moves happen more often than a normal distribution would predict. Standard risk models will underestimate true risk.
- **[MEDIUM] Overtrading** — Strategy trades 0.95 times per day on average. High trade frequency means transaction costs eat into returns. Consider adding signal filters or minimum holding periods.

### Improvement Suggestions

- **[HIGH] Add Minimum Holding Period**
  - Action: Require at least 3-5 days between entry and exit.
  - Why: At 0.95 trades/day, transaction costs are likely eating 1-3% of returns annually. A minimum holding period reduces churn.
  - Estimated impact: *Save 1-3% in annual transaction costs*
- **[MEDIUM] Hedge Tail Risk**
  - Action: Allocate 1-3% of portfolio to OTM put options on a market index.
  - Why: Fat tails mean black-swan events are more common than normal models predict. Cheap tail hedges protect against catastrophic losses.
  - Estimated impact: *Eliminate worst-case scenarios*
- **[MEDIUM] Add Signal Strength Filter**
  - Action: Only trade when signal exceeds a stronger threshold (e.g., RSI < 25 instead of < 30).
  - Why: Tighter thresholds produce fewer but higher-conviction trades.
  - Estimated impact: *Fewer trades, better quality*

## Strategy: Bollinger Bands

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 0.71 |
| annualized_return_pct | 0.72 |
| final_value | 1007074.17 |
| initial_value | 1000000.0 |
| best_day_pct | 0.16 |
| worst_day_pct | -0.19 |
| annualized_volatility_pct | 0.55 |
| downside_volatility_pct | 0.62 |
| var_95_pct | -0.0394 |
| var_99_pct | -0.1037 |
| cvar_95_pct | -0.0839 |
| cvar_99_pct | -0.1422 |
| skewness | 0.159 |
| kurtosis | 8.7666 |
| positive_days_pct | 21.7 |
| negative_days_pct | 15.3 |
| sharpe_ratio | -2.328 |
| sortino_ratio | -0.0135 |
| calmar_ratio | 1.5937 |
| omega_ratio | 0.6008 |
| tail_ratio | 1.5271 |
| max_drawdown_pct | 0.45 |
| avg_drawdown_pct | 0.16 |
| max_drawdown_duration_days | 43 |
| avg_drawdown_duration_days | 16.0 |
| recovery_days | 9 |
| num_drawdown_periods | 3 |
| num_trades | 10 |
| trades_per_day | 0.0402 |
| beta | 0.0206 |
| alpha_annualized_pct | -1.8163 |
| tracking_error_pct | 16.7587 |
| information_ratio | -1.6144 |
| benchmark_correlation | 0.6388 |

### Weaknesses

- **[HIGH] More Losing Days Than Winning** — Only 21.7% of days were positive. The strategy depends on a few large wins to compensate — this is fragile and emotionally hard to follow.
- **[MEDIUM] Fat Tails (Extreme Events)** — Excess kurtosis of 8.77 indicates fat tails — extreme price moves happen more often than a normal distribution would predict. Standard risk models will underestimate true risk.

### Improvement Suggestions

- **[HIGH] Add Trend Filter**
  - Action: Only trade in the direction of the dominant trend (e.g., price > 200-day SMA for longs).
  - Why: A trend filter typically improves win rate from 40% to 50-60%, since you're trading with the wind at your back.
  - Estimated impact: *Win rate +10-20 percentage points*
- **[MEDIUM] Hedge Tail Risk**
  - Action: Allocate 1-3% of portfolio to OTM put options on a market index.
  - Why: Fat tails mean black-swan events are more common than normal models predict. Cheap tail hedges protect against catastrophic losses.
  - Estimated impact: *Eliminate worst-case scenarios*