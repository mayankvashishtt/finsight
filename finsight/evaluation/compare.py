"""
Strategy Comparison — head-to-head evaluation across multiple strategies.

This is what FinRL doesn't give you: a clean, side-by-side comparison
with insights on each strategy.
"""

import numpy as np
import pandas as pd

from finsight.analysis import RiskAnalyzer, WeaknessDetector, InsightEngine, StressTester


class StrategyComparison:
    """
    Compare multiple strategies on the same test data.

    Each entry in `results`:
        {
            "name": str,
            "history": np.array of portfolio values,
            "trades": list of trade dicts,
            "metrics": dict of risk metrics,
            "weaknesses": list of Weakness objects,
            "insights": list of Insight objects,
            "stress_test": dict of stress results,
        }
    """

    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate
        self.results: dict[str, dict] = {}
        self.benchmark_history = None

    def set_benchmark(self, name: str, history):
        """Set a benchmark series (typically Buy & Hold)."""
        self.benchmark_history = self._to_array(history)
        self.add(name, history, [])

    def add(self, name: str, history, trades: list[dict] | None = None) -> dict:
        """
        Add a strategy result to the comparison.

        Returns the analysis dict for this strategy.
        """
        history_arr = self._to_array(history)
        trades = trades or []

        analyzer = RiskAnalyzer(
            history_arr,
            trades=trades,
            risk_free_rate=self.risk_free_rate,
            benchmark_history=self.benchmark_history,
        )
        metrics = analyzer.compute_all()

        detector = WeaknessDetector(history_arr, trades=trades, metrics=metrics)
        weaknesses = detector.detect_all()

        engine = InsightEngine(weaknesses, metrics=metrics)
        insights = engine.generate_all()

        tester = StressTester(history_arr)
        stress_results = tester.run_all()

        result = {
            "name": name,
            "history": history_arr,
            "trades": trades,
            "metrics": metrics,
            "weaknesses": weaknesses,
            "insights": insights,
            "stress_test": stress_results,
        }
        self.results[name] = result
        return result

    def to_summary_table(self) -> pd.DataFrame:
        """Build a clean summary DataFrame across all strategies."""
        rows = []
        for name, r in self.results.items():
            m = r["metrics"]
            rows.append({
                "Strategy": name,
                "Total Return %": m.get("total_return_pct", 0),
                "Ann. Return %": m.get("annualized_return_pct", 0),
                "Sharpe": m.get("sharpe_ratio", 0),
                "Sortino": m.get("sortino_ratio", 0),
                "Max DD %": m.get("max_drawdown_pct", 0),
                "Volatility %": m.get("annualized_volatility_pct", 0),
                "VaR 95% %": m.get("var_95_pct", 0),
                "Win Days %": m.get("positive_days_pct", 0),
                "Trades": m.get("num_trades", 0),
                "Weaknesses": len(r["weaknesses"]),
            })
        return pd.DataFrame(rows)

    def best_strategy(self, metric: str = "sharpe_ratio") -> str | None:
        """Return name of strategy with highest value for given metric."""
        if not self.results:
            return None
        return max(
            self.results,
            key=lambda n: self.results[n]["metrics"].get(metric, -1e9),
        )

    @staticmethod
    def _to_array(history):
        if isinstance(history, pd.DataFrame):
            if "account_value" in history.columns:
                return history["account_value"].values
            return history.iloc[:, -1].values
        return np.array(history, dtype=np.float64).flatten()
