#!/usr/bin/env python3
"""
FinSight — Custom Strategy POC
by FinSight AI Labs

Demonstrates the custom strategy workflow:
  1. User defines their own trading rules in 10 lines of Python
  2. FinSight tests it on real data
  3. FinSight tells them what's wrong and how to fix it

This is the core product loop:
  Define strategy → Test → Get feedback → Improve → Test again

Run:  python3 poc_custom_strategy.py
Time: ~30 seconds
"""

import os
import sys
import warnings
warnings.filterwarnings("ignore")

from finsight.core import FinSightData, FinSightEngine, StrategyRunner
from finsight.strategies import BaseStrategy, StrategyRegistry
from finsight.evaluation import StrategyComparison, Report
from finsight.visualization import ChartBuilder

OUTPUT_DIR = "poc_custom_output"


# ─────────────────────────────────────────────────────────
# USER DEFINES THEIR STRATEGIES (this is what customers do)
# ─────────────────────────────────────────────────────────

class AggressiveRSI(BaseStrategy):
    """Buy when RSI is very low, sell when moderately high."""
    name = "Aggressive RSI"
    description = "Buy RSI < 25, sell RSI > 65"

    def decide(self, state, info):
        rsi = info["indicators"]["rsi_30"][0]
        ticker = info["tickers"][0]

        if rsi < 25 and info["cash"] > 0:
            return "buy"
        if rsi > 65 and info["shares"][ticker] > 0:
            return "sell"
        return "hold"


class TripleConfirmation(BaseStrategy):
    """Only buy when RSI, MACD, and SMA all agree."""
    name = "Triple Confirmation"
    description = "Buy when RSI < 40 AND MACD > 0 AND price > SMA30"

    def decide(self, state, info):
        ticker = info["tickers"][0]
        rsi = info["indicators"]["rsi_30"][0]
        macd = info["indicators"]["macd"][0]
        sma30 = info["indicators"]["close_30_sma"][0]
        price = info["prices"][ticker]

        if rsi < 40 and macd > 0 and price > sma30 and info["cash"] > 0:
            return "buy"
        if (rsi > 70 or macd < 0) and info["shares"][ticker] > 0:
            return "sell"
        return "hold"


class DipBuyer(BaseStrategy):
    """Buy when price drops below lower Bollinger Band. Sell at middle band."""
    name = "Dip Buyer"
    description = "Buy below lower BB, sell at middle BB"

    def decide(self, state, info):
        ticker = info["tickers"][0]
        price = info["prices"][ticker]
        lower_bb = info["indicators"]["boll_lb"][0]
        upper_bb = info["indicators"]["boll_ub"][0]
        middle_bb = (upper_bb + lower_bb) / 2

        if price < lower_bb and info["cash"] > 0:
            return "buy"
        if price > middle_bb and info["shares"][ticker] > 0:
            return "sell"
        return "hold"


# ─────────────────────────────────────────────────────────
# RUN THE ANALYSIS
# ─────────────────────────────────────────────────────────

def main():
    print()
    print("=" * 70)
    print("  FINSIGHT — CUSTOM STRATEGY POC")
    print("  Testing 3 user-defined strategies against Buy & Hold")
    print("=" * 70)
    print()
    print("  User-defined strategies:")
    print("    1. Aggressive RSI   — Buy RSI < 25, sell RSI > 65")
    print("    2. Triple Confirm   — Buy when RSI + MACD + SMA all agree")
    print("    3. Dip Buyer        — Buy below lower Bollinger Band")
    print()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Data
    print("  Loading AAPL data (2020-2023)...")
    data = FinSightData(tickers=["AAPL"], start="2020-01-01", end="2023-12-31")
    data.preprocess()
    train_df, test_df = data.split("2022-12-31", "2023-01-01")
    engine = FinSightEngine(train_df, test_df, data.get_env_kwargs())

    # Build comparison
    comparison = StrategyComparison(risk_free_rate=0.02)

    # Benchmark
    bh = StrategyRegistry.get("buy_and_hold")
    runner = StrategyRunner(engine.get_test_env())
    bh_account, _ = runner.run(bh)
    comparison.set_benchmark("Buy & Hold (Benchmark)", bh_account["account_value"].values)

    # User strategies
    user_strategies = [AggressiveRSI(), TripleConfirmation(), DipBuyer()]

    print("\n  Running strategies on 2023 test data...\n")
    for strategy in user_strategies:
        runner = StrategyRunner(engine.get_test_env())
        account, trades = runner.run(strategy)
        values = account["account_value"].values
        comparison.add(strategy.name, values, trades)
        ret = (values[-1] - values[0]) / values[0] * 100
        print(f"    {strategy.name:25s}  Return: {ret:+7.2f}%  |  {len(trades)} trades")

    # Report
    print()
    Report(comparison).print_console()
    Report(comparison).save_markdown(os.path.join(OUTPUT_DIR, "report.md"))

    # Charts
    builder = ChartBuilder(comparison)
    builder.full_dashboard(os.path.join(OUTPUT_DIR, "dashboard.png"))
    builder.equity_curves(os.path.join(OUTPUT_DIR, "equity_curves.png"))

    print()
    print("=" * 70)
    print("  WHAT THIS POC PROVES:")
    print("=" * 70)
    print()
    print("  1. Users define strategies in ~10 lines of Python")
    print("  2. FinSight tests them on real data automatically")
    print("  3. FinSight tells them what's wrong (weaknesses)")
    print("  4. FinSight tells them how to fix it (suggestions)")
    print("  5. All in 30 seconds, one command")
    print()
    print(f"  Output: {OUTPUT_DIR}/dashboard.png and {OUTPUT_DIR}/report.md")
    print()

    if sys.platform == "darwin":
        os.system(f"open {os.path.join(OUTPUT_DIR, 'dashboard.png')}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
