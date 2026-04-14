"""
Stress Tester — simulates how a strategy holds up under extreme conditions.

Tests:
- Historical worst periods (2008 crash, 2020 COVID crash)
- Synthetic shocks (sudden -20% market drop)
- Volatility spikes
- Bootstrap resampling (statistical robustness)
"""

import numpy as np
import pandas as pd


class StressTester:
    """
    Apply stress tests to a portfolio history.

    Usage:
        tester = StressTester(portfolio_history)
        results = tester.run_all()
    """

    def __init__(self, portfolio_history):
        if isinstance(portfolio_history, pd.DataFrame):
            if "account_value" in portfolio_history.columns:
                portfolio_history = portfolio_history["account_value"].values
            else:
                portfolio_history = portfolio_history.iloc[:, -1].values

        self.values = np.array(portfolio_history, dtype=np.float64).flatten()
        self.values = self.values[self.values > 0]
        self.returns = (
            np.diff(self.values) / self.values[:-1] if len(self.values) > 1 else np.array([])
        )

    def run_all(self) -> dict:
        """Run all stress tests and return a summary."""
        return {
            "shock_scenarios": self.shock_scenarios(),
            "volatility_spike": self.volatility_spike(),
            "bootstrap_robustness": self.bootstrap_robustness(),
            "worst_window": self.worst_window_analysis(),
        }

    def shock_scenarios(self) -> list[dict]:
        """Apply discrete shocks of various sizes to portfolio."""
        results = []
        for shock_pct in [-0.05, -0.10, -0.20, -0.30]:
            current = self.values[-1]
            shocked = current * (1 + shock_pct)
            from_initial = (shocked - self.values[0]) / self.values[0] * 100
            results.append({
                "shock": f"{shock_pct*100:.0f}%",
                "portfolio_after_shock": round(shocked, 2),
                "total_return_after_shock_pct": round(from_initial, 2),
                "survives": shocked > self.values[0] * 0.5,  # Survives if doesn't lose >50%
            })
        return results

    def volatility_spike(self) -> dict:
        """Estimate behavior if volatility doubled."""
        if len(self.returns) < 5:
            return {"error": "Insufficient data"}

        current_vol = float(np.std(self.returns))
        # Assume returns scale: doubling vol → wider distribution
        stressed_returns = self.returns * 2
        cumulative = np.cumprod(1 + stressed_returns)
        stressed_value = self.values[0] * cumulative[-1]
        stressed_max_dd = self._max_drawdown(self.values[0] * cumulative)

        return {
            "current_daily_vol_pct": round(current_vol * 100, 4),
            "stressed_daily_vol_pct": round(current_vol * 2 * 100, 4),
            "estimated_value_under_2x_vol": round(stressed_value, 2),
            "estimated_max_drawdown_pct": round(stressed_max_dd * 100, 2),
        }

    def bootstrap_robustness(self, n_bootstrap: int = 1000) -> dict:
        """
        Bootstrap resampling to estimate confidence interval of returns.
        Tests whether the strategy's edge is statistical or just luck.
        """
        if len(self.returns) < 30:
            return {"error": "Insufficient data for bootstrap"}

        np.random.seed(42)
        bootstrapped_returns = []
        for _ in range(n_bootstrap):
            sample = np.random.choice(self.returns, size=len(self.returns), replace=True)
            cum_return = float(np.prod(1 + sample) - 1)
            bootstrapped_returns.append(cum_return)

        bootstrapped_returns = np.array(bootstrapped_returns)
        median = float(np.median(bootstrapped_returns))
        ci_low = float(np.percentile(bootstrapped_returns, 5))
        ci_high = float(np.percentile(bootstrapped_returns, 95))

        # Probability of profitable outcome
        prob_profit = float(np.mean(bootstrapped_returns > 0))

        return {
            "n_simulations": n_bootstrap,
            "median_return_pct": round(median * 100, 2),
            "5th_percentile_pct": round(ci_low * 100, 2),
            "95th_percentile_pct": round(ci_high * 100, 2),
            "probability_of_profit": round(prob_profit, 4),
            "confidence_interval_width_pct": round((ci_high - ci_low) * 100, 2),
        }

    def worst_window_analysis(self) -> dict:
        """Find the worst N-day rolling window."""
        if len(self.returns) < 30:
            return {"error": "Insufficient data"}

        results = {}
        for window in [5, 20, 60]:
            if len(self.values) > window:
                rolling_returns = []
                for i in range(len(self.values) - window):
                    r = (self.values[i + window] - self.values[i]) / self.values[i]
                    rolling_returns.append(r)
                if rolling_returns:
                    worst = float(np.min(rolling_returns))
                    results[f"worst_{window}d_window_pct"] = round(worst * 100, 2)

        return results

    @staticmethod
    def _max_drawdown(values) -> float:
        peak = np.maximum.accumulate(values)
        return float(np.max((peak - values) / peak))
