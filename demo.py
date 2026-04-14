#!/usr/bin/env python3
"""
FinSight — Quick Demo (30 seconds, no RL training)
by FinSight AI Labs

Shows the core product value without waiting for RL training.
Perfect for live demos and quick presentations.

Run:  python3 demo.py
Time: ~30 seconds
"""

import os
import sys
import warnings
warnings.filterwarnings("ignore")

OUTPUT_DIR = "demo_output"


def banner(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def main():
    banner("FINSIGHT — LIVE DEMO")
    print("  What you're about to see:")
    print("  1. Real AAPL data downloaded from Yahoo Finance")
    print("  2. Five trading strategies executed on 2023 data")
    print("  3. 30+ risk metrics computed for each")
    print("  4. Weaknesses automatically detected")
    print("  5. Specific improvement suggestions generated")
    print("  6. Stress test results (1000 bootstrap simulations)")
    print("  7. Professional dashboard and report")
    print()
    print("  Time: ~30 seconds. No RL training needed for this demo.")
    print()
    input("  Press Enter to start...")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ─── DATA ───────────────────────────────────────────
    print("\n  [1/4] Downloading AAPL data (2020-2023)...")

    from finsight.core import FinSightData, FinSightEngine, StrategyRunner
    from finsight.strategies import StrategyRegistry
    from finsight.evaluation import StrategyComparison, Report
    from finsight.visualization import ChartBuilder

    data = FinSightData(tickers=["AAPL"], start="2020-01-01", end="2023-12-31")
    data.preprocess()
    train_df, test_df = data.split("2022-12-31", "2023-01-01")
    engine = FinSightEngine(train_df, test_df, data.get_env_kwargs())

    print(f"  Data ready: {len(test_df)} test days, 8 technical indicators\n")

    # ─── RUN STRATEGIES ─────────────────────────────────
    print("  [2/4] Running 5 strategies on 2023 test data...\n")

    comparison = StrategyComparison(risk_free_rate=0.02)

    strategies = [
        ("buy_and_hold", True),   # (name, is_benchmark)
        ("ma_crossover", False),
        ("rsi", False),
        ("momentum", False),
        ("bollinger", False),
    ]

    for name, is_benchmark in strategies:
        strategy = StrategyRegistry.get(name)
        runner = StrategyRunner(engine.get_test_env())
        account, trades = runner.run(strategy)
        values = account["account_value"].values

        if is_benchmark:
            comparison.set_benchmark(strategy.name + " (Benchmark)", values)
        else:
            comparison.add(strategy.name, values, trades)

        ret = (values[-1] - values[0]) / values[0] * 100
        print(f"    {strategy.name:25s}  Return: {ret:+7.2f}%  |  {len(trades)} trades")

    # ─── ANALYSIS ────────────────────────────────────────
    print("\n  [3/4] Analyzing strategies (metrics + weaknesses + insights + stress tests)...\n")

    total_w = 0
    total_i = 0
    for sname, result in comparison.results.items():
        m = result["metrics"]
        w = result["weaknesses"]
        ins = result["insights"]
        stress = result["stress_test"]
        bs = stress.get("bootstrap_robustness", {})
        total_w += len(w)
        total_i += len(ins)

        print(f"    {sname}")
        print(f"    {'─' * 50}")
        print(f"    Return: {m.get('total_return_pct', 0):+.2f}%  |  "
              f"Sharpe: {m.get('sharpe_ratio', 0):.2f}  |  "
              f"Max DD: {m.get('max_drawdown_pct', 0):.2f}%")
        print(f"    VaR(95%): {m.get('var_95_pct', 0):.4f}%  |  "
              f"Volatility: {m.get('annualized_volatility_pct', 0):.2f}%  |  "
              f"Win Rate: {m.get('positive_days_pct', 0):.1f}%")

        if w:
            for weakness in w[:2]:
                print(f"    >> [{weakness.severity.upper()}] {weakness.title}")

        if ins:
            print(f"    -> Suggestion: {ins[0].action[:70]}...")

        if "probability_of_profit" in bs:
            print(f"    Bootstrap P(profit): {bs['probability_of_profit']*100:.1f}%  "
                  f"| Range: [{bs['5th_percentile_pct']:.1f}%, {bs['95th_percentile_pct']:.1f}%]")
        print()

    # ─── REPORT + CHARTS ────────────────────────────────
    print(f"  [4/4] Generating report and charts...\n")

    Report(comparison).print_console()
    Report(comparison).save_markdown(os.path.join(OUTPUT_DIR, "report.md"))

    builder = ChartBuilder(comparison)
    builder.full_dashboard(os.path.join(OUTPUT_DIR, "dashboard.png"))
    builder.equity_curves(os.path.join(OUTPUT_DIR, "equity_curves.png"))
    builder.drawdown_chart(os.path.join(OUTPUT_DIR, "drawdowns.png"))

    # ─── SUMMARY ─────────────────────────────────────────
    banner("DEMO COMPLETE")

    best = comparison.best_strategy("sharpe_ratio")
    print(f"  Strategies tested:              5")
    print(f"  Best strategy (risk-adjusted):  {best}")
    print(f"  Total weaknesses detected:      {total_w}")
    print(f"  Total improvement suggestions:  {total_i}")
    print()
    print(f"  Output:")
    print(f"    {OUTPUT_DIR}/dashboard.png    — Visual dashboard")
    print(f"    {OUTPUT_DIR}/report.md        — Full report with insights")
    print()
    print(f"  What FinRL gave us:   environment, data pipeline")
    print(f"  What FinSight added:  comparison, 30+ metrics, weakness detection,")
    print(f"                        coaching suggestions, stress testing, reports")
    print()
    print(f"  Time elapsed: ~30 seconds. One command. Full analysis.")
    print()

    # Open dashboard automatically on macOS
    dashboard_path = os.path.join(OUTPUT_DIR, "dashboard.png")
    if sys.platform == "darwin":
        os.system(f"open {dashboard_path}")

    banner("FINSIGHT AI LABS — Test strategies. Find weaknesses. Improve decisions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
