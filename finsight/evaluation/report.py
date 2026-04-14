"""
Report generation — convert StrategyComparison into beautiful output.

Formats:
- Console (rich text)
- Markdown
- HTML (future)
"""

import os
from datetime import datetime

import pandas as pd

from finsight.evaluation.compare import StrategyComparison


class Report:
    """
    Generate formatted reports from a StrategyComparison.

    Usage:
        report = Report(comparison)
        report.print_console()
        report.save_markdown("output/report.md")
    """

    def __init__(self, comparison: StrategyComparison):
        self.comparison = comparison

    # --- Console output ---

    def print_console(self):
        """Pretty-print full report to console."""
        self._header("SCALER STRATEGY COMPARISON REPORT")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        self._print_summary_table()
        self._print_winners()
        self._print_per_strategy_details()
        self._print_recommendations()

    def _header(self, text: str, char: str = "="):
        print()
        print(char * 78)
        print(text.center(78))
        print(char * 78)
        print()

    def _subheader(self, text: str):
        print(f"\n{'─' * 78}")
        print(f"  {text}")
        print(f"{'─' * 78}")

    def _print_summary_table(self):
        self._subheader("SUMMARY")
        df = self.comparison.to_summary_table()
        if df.empty:
            print("  No strategies to compare.")
            return

        # Format for terminal display
        with pd.option_context("display.max_columns", None,
                              "display.width", 200,
                              "display.float_format", lambda x: f"{x:8.2f}"):
            print(df.to_string(index=False))

    def _print_winners(self):
        self._subheader("WINNERS BY METRIC")

        metrics = [
            ("sharpe_ratio", "Best Sharpe Ratio (risk-adjusted)", "higher"),
            ("total_return_pct", "Best Total Return", "higher"),
            ("max_drawdown_pct", "Smallest Max Drawdown", "lower"),
            ("sortino_ratio", "Best Sortino Ratio", "higher"),
        ]

        for key, label, direction in metrics:
            results = self.comparison.results
            if not results:
                continue
            if direction == "higher":
                winner = max(results, key=lambda n: results[n]["metrics"].get(key, -1e9))
            else:
                winner = min(results, key=lambda n: results[n]["metrics"].get(key, 1e9))
            value = results[winner]["metrics"].get(key, 0)
            print(f"  {label}: {winner} ({value})")

    def _print_per_strategy_details(self):
        for name, r in self.comparison.results.items():
            self._subheader(f"STRATEGY: {name.upper()}")

            # Key metrics
            m = r["metrics"]
            print(f"  Total Return:       {m.get('total_return_pct', 0):>8.2f}%")
            print(f"  Annualized Return:  {m.get('annualized_return_pct', 0):>8.2f}%")
            print(f"  Sharpe Ratio:       {m.get('sharpe_ratio', 0):>8.2f}")
            print(f"  Sortino Ratio:      {m.get('sortino_ratio', 0):>8.2f}")
            print(f"  Calmar Ratio:       {m.get('calmar_ratio', 0):>8.2f}")
            print(f"  Max Drawdown:       {m.get('max_drawdown_pct', 0):>8.2f}%")
            print(f"  Volatility (ann):   {m.get('annualized_volatility_pct', 0):>8.2f}%")
            print(f"  VaR (95%):          {m.get('var_95_pct', 0):>8.4f}%")
            print(f"  CVaR (95%):         {m.get('cvar_95_pct', 0):>8.4f}%")
            print(f"  Number of Trades:   {m.get('num_trades', 0):>8d}")

            # Weaknesses
            weaknesses = r["weaknesses"]
            if weaknesses:
                print(f"\n  Weaknesses Detected ({len(weaknesses)}):")
                for w in weaknesses[:5]:  # Top 5
                    print(f"    • [{w.severity.upper():8s}] {w.title}")
                    # Wrap description
                    for line in self._wrap(w.description, width=70, indent="      "):
                        print(line)

            # Top insights
            insights = r["insights"]
            if insights:
                print(f"\n  Top Improvement Suggestions ({len(insights)} total):")
                for ins in insights[:3]:
                    print(f"    → [{ins.priority.upper():8s}] {ins.title}")
                    for line in self._wrap(f"Action: {ins.action}", width=70, indent="      "):
                        print(line)
                    if ins.impact_estimate:
                        print(f"      Estimated impact: {ins.impact_estimate}")

            # Stress test summary
            stress = r["stress_test"]
            if "bootstrap_robustness" in stress and "probability_of_profit" in stress["bootstrap_robustness"]:
                bs = stress["bootstrap_robustness"]
                print(f"\n  Bootstrap Analysis (1000 simulations):")
                print(f"    Probability of profit:  {bs['probability_of_profit']*100:>5.1f}%")
                print(f"    Median return:          {bs['median_return_pct']:>5.2f}%")
                print(f"    5%-95% range:           [{bs['5th_percentile_pct']:.2f}%, {bs['95th_percentile_pct']:.2f}%]")

    def _print_recommendations(self):
        self._subheader("OVERALL RECOMMENDATIONS")
        best_sharpe = self.comparison.best_strategy("sharpe_ratio")
        best_return = self.comparison.best_strategy("total_return_pct")

        if best_sharpe == best_return:
            print(f"  ★ {best_sharpe} is the clear winner — best risk-adjusted AND best return.")
        else:
            print(f"  • Best risk-adjusted: {best_sharpe}")
            print(f"  • Best raw return:    {best_return}")
            print(f"  • Trade-off: depends on your risk tolerance.")

        print()

    @staticmethod
    def _wrap(text: str, width: int = 70, indent: str = "  ") -> list[str]:
        """Wrap text to a max width with indent."""
        words = text.split()
        lines = []
        current = indent
        for word in words:
            if len(current) + len(word) + 1 > width + len(indent):
                lines.append(current)
                current = indent + word
            else:
                current += " " + word if current.strip() else word
        if current.strip():
            lines.append(current)
        return lines

    # --- Markdown output ---

    def save_markdown(self, path: str):
        """Save report as a markdown file."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        lines = []
        lines.append("# FinSight Strategy Comparison Report")
        lines.append(f"\n*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

        # Summary table
        lines.append("## Summary\n")
        df = self.comparison.to_summary_table()
        lines.append(df.to_markdown(index=False))
        lines.append("")

        # Winners
        lines.append("\n## Winners by Metric\n")
        winners_metrics = [
            ("sharpe_ratio", "Best Sharpe (risk-adjusted)", "higher"),
            ("total_return_pct", "Best Total Return", "higher"),
            ("max_drawdown_pct", "Smallest Max Drawdown", "lower"),
        ]
        for key, label, direction in winners_metrics:
            if not self.comparison.results:
                continue
            if direction == "higher":
                w = max(self.comparison.results,
                        key=lambda n: self.comparison.results[n]["metrics"].get(key, -1e9))
            else:
                w = min(self.comparison.results,
                        key=lambda n: self.comparison.results[n]["metrics"].get(key, 1e9))
            val = self.comparison.results[w]["metrics"].get(key, 0)
            lines.append(f"- **{label}:** {w} ({val})")

        # Per-strategy detail
        for name, r in self.comparison.results.items():
            lines.append(f"\n## Strategy: {name}\n")
            lines.append("### Metrics\n")
            m = r["metrics"]
            lines.append(f"| Metric | Value |")
            lines.append(f"|---|---|")
            for k, v in m.items():
                lines.append(f"| {k} | {v} |")

            lines.append("\n### Weaknesses\n")
            for w in r["weaknesses"]:
                lines.append(f"- **[{w.severity.upper()}] {w.title}** — {w.description}")
            if not r["weaknesses"]:
                lines.append("*No significant weaknesses detected.*")

            lines.append("\n### Improvement Suggestions\n")
            for ins in r["insights"]:
                lines.append(f"- **[{ins.priority.upper()}] {ins.title}**")
                lines.append(f"  - Action: {ins.action}")
                lines.append(f"  - Why: {ins.rationale}")
                if ins.impact_estimate:
                    lines.append(f"  - Estimated impact: *{ins.impact_estimate}*")
            if not r["insights"]:
                lines.append("*No improvements suggested.*")

        with open(path, "w") as f:
            f.write("\n".join(lines))
        print(f"[FinSight] Markdown report saved to {path}")
