FINSIGHT — Financial Strategy Testing and Optimization Platform

by FinSight AI Labs

Test strategies. Find weaknesses. Improve decisions.



WHAT IS FINSIGHT

FinSight is a financial strategy testing platform built on top of FinRL (the open-source reinforcement learning framework backed by Columbia University).

You give FinSight a trading strategy. FinSight runs it through real historical market data, computes 30+ risk metrics, finds what's wrong with it, and tells you how to fix it.

It is NOT a trading bot. It is NOT an "AI that beats the market." It IS a tool that helps traders make better decisions by testing their ideas properly before risking real money.



HOW FINSIGHT IS DIFFERENT FROM FinRL

FinRL is a research framework — built for ML researchers and academics who want to train reinforcement learning agents on financial data. It gives you environments, agents, and data pipelines. But it does not tell you anything about whether your strategy is good or bad.

FinSight is a product — built for traders and quant developers who want answers. It uses FinRL underneath as the engine, then adds everything FinRL is missing.

Here is the difference:

What FinRL gives you:
- Trading environment (StockTradingEnv with transaction costs)
- RL agents (PPO, A2C, DDPG, TD3, SAC)
- Data pipeline (Yahoo Finance, Alpaca, feature engineering)
- Training loops
- That's it. You get raw numbers and figure out the rest yourself.

What FinSight adds on top (what FinRL does NOT have):
- Strategy comparison framework: run RL agents and rule-based strategies side-by-side with one command
- 30+ professional risk metrics: Sharpe, Sortino, Calmar, Omega, VaR, CVaR, max drawdown, volatility, skewness, kurtosis, beta, alpha, tracking error, information ratio, and more
- Automated weakness detection: scans for overtrading, fat tails, strategy decay, regime failure, drawdown issues, tail risk, consistency problems
- Actionable improvement suggestions: tells you exactly what to change ("add stop-loss at 5-10%", "reduce trade frequency", "add regime filter") with rationale and estimated impact
- Stress testing: 1000 bootstrap simulations, shock scenarios (-5% to -30%), volatility spike analysis, worst rolling windows
- Custom strategy framework: write your own strategy in 10 lines of Python
- Professional reports: console output, Markdown export, visual dashboards
- Beautiful charts: equity curves, drawdowns, metrics comparison, return distributions, combined dashboard

In short: FinRL is the engine. FinSight is the car.

FinRL is PyTorch. FinSight is HuggingFace.



HOW IT WORKS — STEP BY STEP

When you run FinSight, here is exactly what happens:

STEP 1 — DATA
FinSight downloads real stock data from Yahoo Finance via FinRL's data pipeline. It fetches OHLCV (open, high, low, close, volume) data for whatever stocks you pick (e.g., AAPL). Then FinRL's FeatureEngineer adds 8 technical indicators: MACD, RSI, Bollinger Bands (upper and lower), CCI, DX, 30-day SMA, 60-day SMA. It also computes a turbulence index. The data is split into a training period and a test period.

STEP 2 — TRAINING (Optional)
If you want to test an RL agent, FinSight trains one using FinRL's DRLAgent. It supports PPO, A2C, DDPG, TD3, and SAC. The agent plays through the training data thousands of times, learning when to buy, sell, or hold to maximize portfolio growth.

STEP 3 — STRATEGY EXECUTION
FinSight runs each strategy through the test data. For the RL agent, it uses FinRL's prediction pipeline. For rule-based strategies (like "buy when MACD is positive"), FinSight's StrategyRunner translates simple "buy"/"sell"/"hold" signals into FinRL's continuous action format. Users never need to understand FinRL's internals.

STEP 4 — ANALYSIS (This is the product)
For each strategy, FinSight feeds the portfolio history into four analysis engines:

RiskAnalyzer computes 30+ metrics including: total return, annualized return, Sharpe ratio, Sortino ratio, Calmar ratio, Omega ratio, Value at Risk (95% and 99%), Conditional VaR, maximum drawdown, average drawdown, drawdown duration, recovery time, annualized volatility, downside volatility, skewness, kurtosis, beta, alpha, tracking error, information ratio, and more.

WeaknessDetector scans for problems across 7 categories: severe drawdowns, excessive volatility, tail risk (negative skew, fat tails, catastrophic single-day losses), regime failure and strategy decay, overtrading, no-trade conditions, and inconsistency (long losing streaks).

InsightEngine maps each weakness to specific improvement suggestions with action steps, rationale, and estimated impact.

StressTester runs 1000 bootstrap simulations to estimate probability of profit and confidence intervals, tests shock scenarios (-5%, -10%, -20%, -30%), simulates what happens if volatility doubles, and finds the worst 5-day, 20-day, and 60-day rolling windows.

STEP 5 — OUTPUT
FinSight produces: a formatted console report, a Markdown file (output/report.md), and 5 PNG charts (equity curves, drawdowns, metrics comparison, returns distribution, and a combined dashboard).



DEMO: WHAT THE OUTPUT ACTUALLY LOOKS LIKE

We ran FinSight on AAPL stock data from 2020 to 2023, with the test period being 2023.

We tested 4 strategies:

STRATEGY 1 — Buy and Hold (Benchmark)
Logic: Buy AAPL shares on day 1, hold forever.
Result: 29.67% total return, Sharpe 1.51, max drawdown 14.93%
Weaknesses found: Moderate drawdown (14.9%)
FinSight's suggestion: "Sharpe of 1.51 is strong. Consider live paper-trading for 1-3 months to validate."

STRATEGY 2 — Moving Average Crossover
Logic: Buy when the 30-day SMA crosses above the 60-day SMA (golden cross). Sell when it crosses below (death cross).
Result: 11.62% total return, Sharpe 0.76, max drawdown 11.58%, 221 trades
Weaknesses found:
- HIGH: Strategy Decay — worst performance in the most recent period (-5.6%). Edge may be eroding.
- MEDIUM: Fat Tails — kurtosis of 7.69, meaning extreme events happen more often than expected.
- MEDIUM: Overtrading — 0.89 trades per day. Transaction costs eating into returns.
FinSight's suggestions:
- "Re-validate strategy assumptions. Markets adapt — strategies that worked before may stop working."
- "Add minimum 3-5 day holding period. Save 1-3% in annual transaction costs."
- "Hedge tail risk with 1-3% allocation to out-of-the-money puts."

STRATEGY 3 — RSI Mean Reversion
Logic: Buy when RSI drops below 30 (oversold). Sell when RSI rises above 70 (overbought).
Result: 0% return, 0 trades. Strategy never triggered in 2023.
Weaknesses found:
- CRITICAL: No trades executed. Entry conditions never triggered.
FinSight's suggestion: "Loosen entry conditions. RSI never dropped below 30 in the test period. Consider widening the threshold."

STRATEGY 4 — Momentum (MACD)
Logic: Buy when MACD is positive (bullish momentum). Sell when MACD turns negative.
Result: 15.87% total return, Sharpe 1.01, max drawdown 11.98%, 236 trades
Weaknesses found:
- MEDIUM: Moderate drawdown (12%)
- MEDIUM: Fat tails (kurtosis 7.39)
- MEDIUM: Overtrading (0.95 trades/day)
FinSight's suggestions:
- "Add minimum 3-5 day holding period to save 1-3% annually."
- "Add signal strength filter — only trade on strong MACD signals."

Stress Test Results (for Momentum strategy):
- Bootstrap probability of profit: 87.6%
- Median return: 16.27%
- 5th-95th percentile confidence interval: -5.85% to +47.15%

Winner: Buy and Hold was the clear winner in 2023 — best return AND best risk-adjusted return.



WHAT STRATEGIES ARE BUILT IN

Buy and Hold — buy on day 1, hold forever. The simplest baseline.
MA Crossover — buy on golden cross (30-day SMA crosses above 60-day SMA), sell on death cross.
RSI Mean Reversion — buy when RSI below 30 (oversold), sell when RSI above 70 (overbought).
Momentum (MACD) — buy when MACD is positive, sell when MACD turns negative.
Bollinger Bands — buy near lower Bollinger Band (oversold), sell near upper band (overbought).
Composite — majority vote across multiple strategies combined.

You can also write your own strategy in 10 lines of Python:

Create a class that extends BaseStrategy. Implement one method called decide() that receives the current market state (prices, cash, shares held, all indicator values) and returns "buy", "sell", or "hold". Register it in the strategy registry. Run it with one command.



HOW TO INSTALL AND RUN

Install:
1. Clone this repository
2. Clone FinRL: git clone https://github.com/AI4Finance-Foundation/FinRL.git
3. Install FinRL: cd FinRL and pip install -e . and cd ..
4. Install dependencies: pip install -r requirements.txt

Run (fast mode — rule-based strategies only, 30 seconds):
python3 main.py --skip-train

Run (full mode — train RL agent + compare, 3-5 minutes):
python3 main.py

Run with different stock:
python3 main.py --skip-train --tickers TSLA
python3 main.py --skip-train --tickers MSFT

Run with multiple stocks:
python3 main.py --skip-train --tickers AAPL MSFT GOOGL

Run with specific strategies:
python3 main.py --skip-train --strategies buy_and_hold ma_crossover momentum

Run with RL training and specific agent:
python3 main.py --agent ppo --timesteps 100000
python3 main.py --agent a2c --timesteps 50000

See all available strategies:
python3 main.py --list-strategies

View the output:
Open output/dashboard.png for the visual dashboard.
Open output/report.md for the full text report.
Open output/equity_curves.png for portfolio comparison chart.
Open output/drawdowns.png for drawdown analysis.



PROJECT STRUCTURE

FinRL/ — The FinRL repository (cloned, used as the backend engine)

finsight/ — The FinSight product layer (what we built)
  finsight/core/data.py — Wraps FinRL's data download and preprocessing
  finsight/core/engine.py — Wraps FinRL's environment and RL agent training
  finsight/core/runner.py — Bridges user strategies into FinRL's action format
  finsight/strategies/base.py — The strategy interface users implement
  finsight/strategies/builtin.py — 6 built-in trading strategies
  finsight/strategies/registry.py — Strategy discovery and registration
  finsight/analysis/risk.py — 30+ risk metric computation
  finsight/analysis/weakness.py — Automated weakness detection (7 categories)
  finsight/analysis/insights.py — Improvement suggestion generation
  finsight/analysis/stress_test.py — Bootstrap, shocks, volatility testing
  finsight/evaluation/compare.py — Side-by-side strategy comparison
  finsight/evaluation/report.py — Console and Markdown report generation
  finsight/visualization/charts.py — 5 chart types with professional styling

engine/ — C++ high-performance engine (built, for future integration)
  Market simulator with slippage and market impact
  Portfolio tracker with position management
  Risk engine for high-speed metric computation
  pybind11 Python bindings

docs/ — Documentation
  README.md — This file
  ARCHITECTURE.md — Technical architecture in detail
  PRODUCT_OVERVIEW.md — Product overview for customers
  PITCH.md — Sales pitch for investors and partners

main.py — CLI entry point
requirements.txt — Python dependencies
output/ — Generated reports and charts (not committed to git)



LICENSE

MIT



FinSight AI Labs — Test strategies. Find weaknesses. Improve decisions.
