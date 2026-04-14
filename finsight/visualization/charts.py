"""
Visualization — professional charts for strategy comparison.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from finsight.evaluation.compare import StrategyComparison


class ChartBuilder:
    """
    Build comparison charts from a StrategyComparison.

    Usage:
        builder = ChartBuilder(comparison)
        builder.equity_curves("output/equity.png")
        builder.drawdown_chart("output/drawdown.png")
        builder.metrics_radar("output/radar.png")
        builder.full_dashboard("output/dashboard.png")
    """

    COLORS = ["#2E86DE", "#10AC84", "#EE5A24", "#8E44AD", "#F39C12", "#1ABC9C", "#E74C3C"]

    def __init__(self, comparison: StrategyComparison):
        self.comparison = comparison

    def equity_curves(self, save_path: str = "output/equity_curves.png"):
        """Plot portfolio value over time for all strategies."""
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
        fig, ax = plt.subplots(figsize=(14, 7))

        for i, (name, r) in enumerate(self.comparison.results.items()):
            history = r["history"]
            color = self.COLORS[i % len(self.COLORS)]
            ret = r["metrics"].get("total_return_pct", 0)
            ax.plot(history, label=f"{name}  ({ret:+.1f}%)", color=color, linewidth=2)

        ax.set_title("Equity Curves — Strategy Comparison", fontsize=14, fontweight="bold")
        ax.set_xlabel("Trading Day")
        ax.set_ylabel("Portfolio Value ($)")
        ax.legend(loc="best", framealpha=0.9)
        ax.grid(True, alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[FinSight] Equity curves saved to {save_path}")

    def drawdown_chart(self, save_path: str = "output/drawdowns.png"):
        """Plot drawdown over time for all strategies."""
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
        fig, ax = plt.subplots(figsize=(14, 6))

        for i, (name, r) in enumerate(self.comparison.results.items()):
            history = r["history"]
            peak = np.maximum.accumulate(history)
            dd = (peak - history) / peak * 100
            color = self.COLORS[i % len(self.COLORS)]
            max_dd = r["metrics"].get("max_drawdown_pct", 0)
            ax.fill_between(range(len(dd)), -dd, 0, alpha=0.25, color=color,
                           label=f"{name} (max {max_dd:.1f}%)")
            ax.plot(-dd, color=color, linewidth=1)

        ax.set_title("Drawdown Comparison", fontsize=14, fontweight="bold")
        ax.set_xlabel("Trading Day")
        ax.set_ylabel("Drawdown (%)")
        ax.axhline(0, color="gray", linewidth=0.5)
        ax.legend(loc="lower left", framealpha=0.9)
        ax.grid(True, alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[FinSight] Drawdown chart saved to {save_path}")

    def metrics_bar_chart(self, save_path: str = "output/metrics_comparison.png"):
        """Bar chart comparing key metrics across strategies."""
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)

        names = list(self.comparison.results.keys())
        if not names:
            return

        metrics_to_plot = [
            ("total_return_pct", "Total Return (%)"),
            ("sharpe_ratio", "Sharpe Ratio"),
            ("max_drawdown_pct", "Max Drawdown (%)"),
            ("annualized_volatility_pct", "Volatility (%)"),
        ]

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.flatten()

        for i, (key, label) in enumerate(metrics_to_plot):
            values = [self.comparison.results[n]["metrics"].get(key, 0) for n in names]
            colors = [self.COLORS[j % len(self.COLORS)] for j in range(len(names))]
            axes[i].bar(names, values, color=colors)
            axes[i].set_title(label, fontweight="bold")
            axes[i].grid(True, alpha=0.3, axis="y")
            axes[i].spines["top"].set_visible(False)
            axes[i].spines["right"].set_visible(False)

            # Rotate labels if many strategies
            if len(names) > 3:
                axes[i].tick_params(axis="x", rotation=20)

        fig.suptitle("Key Metrics Comparison", fontsize=14, fontweight="bold")
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[FinSight] Metrics chart saved to {save_path}")

    def returns_distribution(self, save_path: str = "output/returns_distribution.png"):
        """Histogram of daily returns for each strategy."""
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)

        n = len(self.comparison.results)
        if n == 0:
            return

        fig, ax = plt.subplots(figsize=(14, 6))
        for i, (name, r) in enumerate(self.comparison.results.items()):
            history = r["history"]
            if len(history) > 1:
                returns = np.diff(history) / history[:-1] * 100
                color = self.COLORS[i % len(self.COLORS)]
                ax.hist(returns, bins=50, alpha=0.5, label=name, color=color)

        ax.set_title("Daily Returns Distribution", fontsize=14, fontweight="bold")
        ax.set_xlabel("Daily Return (%)")
        ax.set_ylabel("Frequency")
        ax.axvline(0, color="black", linewidth=0.5, linestyle="--")
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[FinSight] Returns distribution saved to {save_path}")

    def full_dashboard(self, save_path: str = "output/dashboard.png"):
        """4-panel dashboard combining all key views."""
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)

        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.25)

        # Panel 1: Equity curves
        ax1 = fig.add_subplot(gs[0, :])
        for i, (name, r) in enumerate(self.comparison.results.items()):
            color = self.COLORS[i % len(self.COLORS)]
            ret = r["metrics"].get("total_return_pct", 0)
            ax1.plot(r["history"], label=f"{name}  ({ret:+.1f}%)", color=color, linewidth=2)
        ax1.set_title("Equity Curves", fontweight="bold")
        ax1.set_xlabel("Day")
        ax1.set_ylabel("Portfolio Value ($)")
        ax1.legend(loc="best", framealpha=0.9)
        ax1.grid(True, alpha=0.3)

        # Panel 2: Drawdowns
        ax2 = fig.add_subplot(gs[1, 0])
        for i, (name, r) in enumerate(self.comparison.results.items()):
            history = r["history"]
            peak = np.maximum.accumulate(history)
            dd = (peak - history) / peak * 100
            color = self.COLORS[i % len(self.COLORS)]
            ax2.fill_between(range(len(dd)), -dd, 0, alpha=0.3, color=color, label=name)
        ax2.set_title("Drawdowns", fontweight="bold")
        ax2.set_xlabel("Day")
        ax2.set_ylabel("Drawdown (%)")
        ax2.legend(loc="lower left")
        ax2.grid(True, alpha=0.3)

        # Panel 3: Metrics bars
        ax3 = fig.add_subplot(gs[1, 1])
        names = list(self.comparison.results.keys())
        sharpe = [self.comparison.results[n]["metrics"].get("sharpe_ratio", 0) for n in names]
        colors = [self.COLORS[i % len(self.COLORS)] for i in range(len(names))]
        ax3.bar(names, sharpe, color=colors)
        ax3.set_title("Sharpe Ratio", fontweight="bold")
        ax3.set_ylabel("Sharpe")
        ax3.grid(True, alpha=0.3, axis="y")
        if len(names) > 3:
            ax3.tick_params(axis="x", rotation=20)

        fig.suptitle("FinSight — Strategy Performance Dashboard",
                    fontsize=16, fontweight="bold", y=0.995)
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[FinSight] Dashboard saved to {save_path}")
