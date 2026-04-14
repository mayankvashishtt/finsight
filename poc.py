#!/usr/bin/env python3
"""
FinSight — Proof of Concept (POC)
by FinSight AI Labs

This script demonstrates the FULL product pipeline:
  1. Download real market data
  2. Train an RL agent (PPO) using FinRL
  3. Run 5 rule-based strategies through the same environment
  4. Compute 30+ risk metrics for each
  5. Detect weaknesses in each strategy
  6. Generate improvement suggestions
  7. Stress-test each strategy
  8. Produce comparison report + visual dashboard

Run:  python3 poc.py
Time: ~3-5 minutes (includes RL training)
"""

import os
import sys
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────

TICKERS       = ["AAPL"]
START_DATE    = "2020-01-01"
END_DATE      = "2023-12-31"
TRAIN_END     = "2022-12-31"
TEST_START    = "2023-01-01"
INITIAL_CASH  = 1_000_000
RL_AGENT      = "ppo"
RL_TIMESTEPS  = 50_000
OUTPUT_DIR    = "poc_output"

# ─────────────────────────────────────────────────────────


def banner(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def section(text):
    print(f"\n{'─'*70}")
    print(f"  {text}")
    print(f"{'─'*70}\n")


def main():
    banner("FINSIGHT — PROOF OF CONCEPT")
    print("  FinSight AI Labs")
    print("  Test strategies. Find weaknesses. Improve decisions.")
    print()
    print(f"  Stock:           {', '.join(TICKERS)}")
    print(f"  Data range:      {START_DATE} to {END_DATE}")
    print(f"  Training period: {START_DATE} to {TRAIN_END}")
    print(f"  Test period:     {TEST_START} to {END_DATE}")
    print(f"  Initial capital: ${INITIAL_CASH:,.0f}")
    print(f"  RL Agent:        {RL_AGENT.upper()}")
    print(f"  Training steps:  {RL_TIMESTEPS:,}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ─── STEP 1: DATA ───────────────────────────────────
    section("STEP 1/7 — DOWNLOADING AND PROCESSING DATA")

    from finsight.core import FinSightData
    data = FinSightData(tickers=TICKERS, start=START_DATE, end=END_DATE)
    data.preprocess()
    train_df, test_df = data.split(train_end=TRAIN_END, test_start=TEST_START)
    env_kwargs = data.get_env_kwargs(initial_amount=INITIAL_CASH)

    print(f"\n  Data ready:")
    print(f"    Training: {len(train_df)} rows")
    print(f"    Testing:  {len(test_df)} rows")
    print(f"    Indicators: {len(data.indicators)} ({', '.join(data.indicators[:4])}...)")

    # ─── STEP 2: TRAIN RL AGENT ─────────────────────────
    section("STEP 2/7 — TRAINING RL AGENT (PPO)")

    from finsight.core import FinSightEngine
    engine = FinSightEngine(train_df, test_df, env_kwargs)

    print(f"  Training {RL_AGENT.upper()} for {RL_TIMESTEPS:,} timesteps...")
    print(f"  (This takes 2-3 minutes)\n")

    engine.train(RL_AGENT, timesteps=RL_TIMESTEPS)
    print("\n  RL agent trained and saved.")

    # ─── STEP 3: RUN RL AGENT ON TEST DATA ──────────────
    section("STEP 3/7 — RUNNING RL AGENT ON TEST DATA")

    rl_account, rl_actions = engine.test()
    rl_values = rl_account["account_value"].values
    print(f"  RL Agent final portfolio: ${rl_values[-1]:,.2f}")
    print(f"  RL Agent return: {((rl_values[-1] - rl_values[0]) / rl_values[0] * 100):.2f}%")

    # ─── STEP 4: RUN RULE-BASED STRATEGIES ──────────────
    section("STEP 4/7 — RUNNING RULE-BASED STRATEGIES")

    from finsight.core import StrategyRunner
    from finsight.strategies import StrategyRegistry

    strategies_to_test = ["buy_and_hold", "ma_crossover", "rsi", "momentum", "bollinger"]
    strategy_results = {}

    for name in strategies_to_test:
        strategy = StrategyRegistry.get(name)
        runner = StrategyRunner(engine.get_test_env())
        account, trades = runner.run(strategy)
        values = account["account_value"].values
        ret = (values[-1] - values[0]) / values[0] * 100
        strategy_results[name] = {
            "strategy": strategy,
            "values": values,
            "trades": trades,
            "return": ret,
        }
        print(f"  {strategy.name:25s} — Return: {ret:+7.2f}%  |  Trades: {len(trades)}")

    # ─── STEP 5: ANALYSIS ENGINE ────────────────────────
    section("STEP 5/7 — ANALYZING ALL STRATEGIES (30+ metrics, weakness detection, insights)")

    from finsight.evaluation import StrategyComparison, Report

    comparison = StrategyComparison(risk_free_rate=0.02)

    # Add benchmark
    bh = strategy_results["buy_and_hold"]
    comparison.set_benchmark("Buy & Hold (Benchmark)", bh["values"])

    # Add RL agent
    comparison.add(f"RL Agent ({RL_AGENT.upper()})", rl_values, [])

    # Add all rule-based
    for name, res in strategy_results.items():
        if name == "buy_and_hold":
            continue
        comparison.add(res["strategy"].name, res["values"], res["trades"])

    # Print per-strategy analysis summary
    for sname, result in comparison.results.items():
        m = result["metrics"]
        w = result["weaknesses"]
        ins = result["insights"]

        print(f"\n  STRATEGY: {sname}")
        print(f"    Return: {m.get('total_return_pct', 0):+.2f}%  |  "
              f"Sharpe: {m.get('sharpe_ratio', 0):.2f}  |  "
              f"Max DD: {m.get('max_drawdown_pct', 0):.2f}%  |  "
              f"Trades: {m.get('num_trades', 0)}")

        if w:
            print(f"    Weaknesses ({len(w)}):")
            for weakness in w[:3]:
                print(f"      [{weakness.severity.upper():8s}] {weakness.title}")

        if ins:
            print(f"    Top Suggestion:")
            print(f"      -> {ins[0].title}: {ins[0].action[:80]}...")
            if ins[0].impact_estimate:
                print(f"         Impact: {ins[0].impact_estimate}")

    # ─── STEP 6: STRESS TESTING ─────────────────────────
    section("STEP 6/7 — STRESS TESTING")

    for sname, result in comparison.results.items():
        stress = result["stress_test"]
        bs = stress.get("bootstrap_robustness", {})

        if "probability_of_profit" in bs:
            print(f"  {sname}:")
            print(f"    Probability of profit: {bs['probability_of_profit']*100:.1f}%")
            print(f"    Median return:         {bs['median_return_pct']:.2f}%")
            print(f"    95% confidence range:  [{bs['5th_percentile_pct']:.2f}%, {bs['95th_percentile_pct']:.2f}%]")
            print()

    # ─── STEP 7: GENERATE REPORT + CHARTS ───────────────
    section("STEP 7/7 — GENERATING REPORTS AND CHARTS")

    # Full console report
    Report(comparison).print_console()

    # Markdown report
    Report(comparison).save_markdown(os.path.join(OUTPUT_DIR, "report.md"))

    # Charts
    from finsight.visualization import ChartBuilder
    builder = ChartBuilder(comparison)
    builder.full_dashboard(os.path.join(OUTPUT_DIR, "dashboard.png"))
    builder.equity_curves(os.path.join(OUTPUT_DIR, "equity_curves.png"))
    builder.drawdown_chart(os.path.join(OUTPUT_DIR, "drawdowns.png"))
    builder.metrics_bar_chart(os.path.join(OUTPUT_DIR, "metrics_comparison.png"))
    builder.returns_distribution(os.path.join(OUTPUT_DIR, "returns_distribution.png"))

    # ─── FINAL SUMMARY ──────────────────────────────────
    banner("POC COMPLETE")

    best = comparison.best_strategy("sharpe_ratio")
    best_return = comparison.best_strategy("total_return_pct")

    print(f"  Strategies tested:     {len(comparison.results)}")
    print(f"  Best risk-adjusted:    {best}")
    print(f"  Best total return:     {best_return}")
    print()
    print(f"  Output saved to:       {OUTPUT_DIR}/")
    print(f"    report.md            — Full comparison with metrics, weaknesses, insights")
    print(f"    dashboard.png        — Visual dashboard (3 panels)")
    print(f"    equity_curves.png    — Portfolio value over time")
    print(f"    drawdowns.png        — Drawdown analysis")
    print(f"    metrics_comparison.png — Metrics bar chart")
    print(f"    returns_distribution.png — Daily return histograms")
    print()

    total_weaknesses = sum(len(r["weaknesses"]) for r in comparison.results.values())
    total_insights = sum(len(r["insights"]) for r in comparison.results.values())

    print(f"  Total weaknesses found:       {total_weaknesses}")
    print(f"  Total improvement suggestions: {total_insights}")
    print()
    print(f"  This entire analysis ran in one command.")
    print(f"  FinRL provided: environment + RL agent + data pipeline.")
    print(f"  FinSight provided: everything else — comparison, 30+ metrics,")
    print(f"  weakness detection, coaching suggestions, stress testing, reports.")
    print()
    print(f"  That's the product.")
    print()

    banner("FINSIGHT AI LABS — Test strategies. Find weaknesses. Improve decisions.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
