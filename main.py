#!/usr/bin/env python3
"""
FinSight — Financial Strategy Testing & Optimization Platform
by FinSight AI Labs

Main entry point. Pipeline:
    1. Download + preprocess data via FinRL
    2. Train RL agent on training data
    3. Run RL agent + rule-based strategies on test data
    4. Analyze each: risk metrics, weakness detection, insights
    5. Generate comparison report and charts

Usage:
    python main.py                              # Run full pipeline with defaults (AAPL)
    python main.py --ticker AAPL --agent ppo
    python main.py --tickers AAPL MSFT GOOGL    # Multi-asset
    python main.py --skip-train                 # Skip training, use saved model
    python main.py --strategies ma_crossover rsi momentum
"""

import argparse
import os
import sys
import warnings

warnings.filterwarnings("ignore")

from finsight.core import FinSightData, FinSightEngine, StrategyRunner
from finsight.strategies import StrategyRegistry
from finsight.evaluation import StrategyComparison, Report
from finsight.visualization import ChartBuilder


def parse_args():
    p = argparse.ArgumentParser(
        description="FinSight — Strategy Testing & Optimization Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--tickers", nargs="+", default=["AAPL"],
                   help="Stock tickers to use (default: AAPL)")
    p.add_argument("--start", default="2020-01-01", help="Data start date")
    p.add_argument("--end", default="2023-12-31", help="Data end date")
    p.add_argument("--train-end", default="2022-12-31",
                   help="Train/test split date (training ends here)")
    p.add_argument("--test-start", default="2023-01-01",
                   help="Test period start date")
    p.add_argument("--agent", default="ppo", choices=["ppo", "a2c", "ddpg", "td3", "sac"],
                   help="RL agent to train")
    p.add_argument("--timesteps", type=int, default=50_000,
                   help="Training timesteps for the RL agent")
    p.add_argument("--initial-cash", type=int, default=1_000_000,
                   help="Starting capital ($)")
    p.add_argument("--strategies", nargs="+",
                   default=["buy_and_hold", "ma_crossover", "rsi", "momentum"],
                   help="Built-in strategies to compare")
    p.add_argument("--skip-train", action="store_true",
                   help="Skip RL training, only run rule-based strategies")
    p.add_argument("--output-dir", default="output",
                   help="Output directory for reports and charts")
    p.add_argument("--list-strategies", action="store_true",
                   help="List available strategies and exit")
    return p.parse_args()


def main():
    args = parse_args()

    if args.list_strategies:
        print("\nAvailable strategies:\n")
        for name, desc in StrategyRegistry.list_all().items():
            print(f"  {name:20s} — {desc}")
        print()
        return 0

    os.makedirs(args.output_dir, exist_ok=True)

    print("\n" + "=" * 78)
    print("  FINSIGHT — Financial Strategy Testing Platform".center(78))
    print("  by FinSight AI Labs".center(78))
    print("=" * 78 + "\n")

    # --- 1. Data pipeline ---
    print("[1/5] Loading data via FinRL...")
    data = FinSightData(
        tickers=args.tickers,
        start=args.start,
        end=args.end,
    )
    data.preprocess()
    train_df, test_df = data.split(train_end=args.train_end, test_start=args.test_start)

    env_kwargs = data.get_env_kwargs(initial_amount=args.initial_cash)

    # --- 2. Initialize engine ---
    print(f"\n[2/5] Initializing FinRL engine...")
    engine = FinSightEngine(train_df, test_df, env_kwargs)

    # --- 3. Train + run RL agent ---
    rl_history = None
    if not args.skip_train:
        print(f"\n[3/5] Training {args.agent.upper()} agent...")
        engine.train(args.agent, timesteps=args.timesteps)
        print(f"\n[4/5] Running RL agent on test data...")
        account_df, _ = engine.test()
        rl_history = account_df["account_value"].values
    else:
        print("\n[3/5] Skipping RL training (--skip-train).")
        print("[4/5] Running rule-based strategies only.")

    # --- 4. Run rule-based strategies ---
    print(f"\n[5/5] Running rule-based strategies + analysis...\n")
    comparison = StrategyComparison(risk_free_rate=0.02)

    # Always include buy-and-hold as the benchmark
    bh_strategy = StrategyRegistry.get("buy_and_hold")
    bh_runner = StrategyRunner(engine.get_test_env())
    bh_account, bh_trades = bh_runner.run(bh_strategy)
    bh_history = bh_account["account_value"].values
    comparison.set_benchmark("Buy & Hold (Benchmark)", bh_history)

    # Add RL agent if trained
    if rl_history is not None:
        comparison.add(f"RL Agent ({args.agent.upper()})", rl_history, [])

    # Add user-selected strategies
    for strat_name in args.strategies:
        if strat_name == "buy_and_hold":
            continue  # already added as benchmark
        try:
            strategy = StrategyRegistry.get(strat_name)
            runner = StrategyRunner(engine.get_test_env())
            account, trades = runner.run(strategy)
            history = account["account_value"].values
            display_name = strategy.name
            comparison.add(display_name, history, trades)
            print(f"  ✓ {display_name} — completed ({len(trades)} trades)")
        except Exception as e:
            print(f"  ✗ {strat_name}: {e}")

    # --- 5. Report + visualize ---
    print()
    report = Report(comparison)
    report.print_console()

    md_path = os.path.join(args.output_dir, "report.md")
    report.save_markdown(md_path)

    builder = ChartBuilder(comparison)
    builder.equity_curves(os.path.join(args.output_dir, "equity_curves.png"))
    builder.drawdown_chart(os.path.join(args.output_dir, "drawdowns.png"))
    builder.metrics_bar_chart(os.path.join(args.output_dir, "metrics_comparison.png"))
    builder.returns_distribution(os.path.join(args.output_dir, "returns_distribution.png"))
    builder.full_dashboard(os.path.join(args.output_dir, "dashboard.png"))

    print(f"\n✓ Done. All output saved to {args.output_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
