# FinSight Strategy Comparison Report

*Generated: 2026-04-14 17:10:01*

## Summary

| Strategy               |   Total Return % |   Ann. Return % |   Sharpe |    Sortino |   Max DD % |   Volatility % |   VaR 95% % |   Win Days % |   Trades |   Weaknesses |
|:-----------------------|-----------------:|----------------:|---------:|-----------:|-----------:|---------------:|------------:|-------------:|---------:|-------------:|
| Buy & Hold (Benchmark) |            29.67 |           30.07 |   1.5065 |  0.0087    |      14.93 |          17.11 |     -1.4643 |         55.8 |        0 |            2 |
| Aggressive RSI         |             0    |            0    |   0      | -3.689e+14 |       0    |           0    |      0      |          0   |        0 |            2 |
| Triple Confirmation    |             0    |            0    |   0      | -3.689e+14 |       0    |           0    |      0      |          0   |        0 |            2 |
| Dip Buyer              |             0.3  |            0.31 |  -4.7908 | -0.0275    |       0.22 |           0.35 |      0      |          6.8 |       10 |            3 |


## Winners by Metric

- **Best Sharpe (risk-adjusted):** Buy & Hold (Benchmark) (1.5065)
- **Best Total Return:** Buy & Hold (Benchmark) (29.67)
- **Smallest Max Drawdown:** Aggressive RSI (0.0)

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

## Strategy: Aggressive RSI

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

## Strategy: Triple Confirmation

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

## Strategy: Dip Buyer

### Metrics

| Metric | Value |
|---|---|
| total_return_pct | 0.3 |
| annualized_return_pct | 0.31 |
| final_value | 1003048.98 |
| initial_value | 1000000.0 |
| best_day_pct | 0.15 |
| worst_day_pct | -0.19 |
| annualized_volatility_pct | 0.35 |
| downside_volatility_pct | 0.9 |
| var_95_pct | 0.0 |
| var_99_pct | -0.0651 |
| cvar_95_pct | -0.0022 |
| cvar_99_pct | -0.1228 |
| skewness | -0.6127 |
| kurtosis | 34.9107 |
| positive_days_pct | 6.8 |
| negative_days_pct | 3.6 |
| sharpe_ratio | -4.7908 |
| sortino_ratio | -0.0275 |
| calmar_ratio | 1.3827 |
| omega_ratio | 0.2911 |
| tail_ratio | 999 |
| max_drawdown_pct | 0.22 |
| avg_drawdown_pct | 0.02 |
| max_drawdown_duration_days | 4 |
| avg_drawdown_duration_days | 2.5 |
| recovery_days | 4 |
| num_drawdown_periods | 2 |
| num_trades | 10 |
| trades_per_day | 0.0402 |
| beta | 0.007 |
| alpha_annualized_pct | -1.8719 |
| tracking_error_pct | 16.9893 |
| information_ratio | -1.6164 |
| benchmark_correlation | 0.3397 |

### Weaknesses

- **[HIGH] Fat Tails (Extreme Events)** — Excess kurtosis of 34.91 indicates fat tails — extreme price moves happen more often than a normal distribution would predict. Standard risk models will underestimate true risk.
- **[HIGH] More Losing Days Than Winning** — Only 6.8% of days were positive. The strategy depends on a few large wins to compensate — this is fragile and emotionally hard to follow.
- **[MEDIUM] Negative Skew (Tail Loss Risk)** — Return distribution has skewness of -0.61. Negative skew means occasional large losses outweigh many small gains. Classic 'picking up pennies in front of a steamroller' pattern.

### Improvement Suggestions

- **[HIGH] Add Trend Filter**
  - Action: Only trade in the direction of the dominant trend (e.g., price > 200-day SMA for longs).
  - Why: A trend filter typically improves win rate from 40% to 50-60%, since you're trading with the wind at your back.
  - Estimated impact: *Win rate +10-20 percentage points*
- **[HIGH] Add Asymmetric Stop-Losses**
  - Action: Use tighter stops (3-5%) and wider profit targets (10-15%) — favor positive asymmetry.
  - Why: Your strategy has negative skew, meaning it occasionally loses big. Asymmetric exits flip the skew positive: small losses, large gains.
  - Estimated impact: *Convert negative skew to positive*
- **[MEDIUM] Hedge Tail Risk**
  - Action: Allocate 1-3% of portfolio to OTM put options on a market index.
  - Why: Fat tails mean black-swan events are more common than normal models predict. Cheap tail hedges protect against catastrophic losses.
  - Estimated impact: *Eliminate worst-case scenarios*