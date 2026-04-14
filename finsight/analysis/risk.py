"""
Risk Analysis Engine — 30+ professional metrics.

Computes return, risk, risk-adjusted, drawdown, and trade-level metrics
from a portfolio value series. This is the foundation of all insights.
"""

import numpy as np
import pandas as pd


class RiskAnalyzer:
    """
    Compute a complete risk profile from portfolio history.

    Usage:
        analyzer = RiskAnalyzer(portfolio_values, trades=[], risk_free_rate=0.02)
        metrics = analyzer.compute_all()
        # metrics is a dict with 30+ entries
    """

    TRADING_DAYS = 252

    def __init__(
        self,
        portfolio_history,
        trades: list[dict] | None = None,
        risk_free_rate: float = 0.02,
        benchmark_history=None,
    ):
        # Accept list, numpy array, pandas series, or DataFrame with 'account_value'
        if isinstance(portfolio_history, pd.DataFrame):
            if "account_value" in portfolio_history.columns:
                portfolio_history = portfolio_history["account_value"].values
            else:
                portfolio_history = portfolio_history.iloc[:, -1].values

        self.values = np.array(portfolio_history, dtype=np.float64).flatten()
        self.values = self.values[self.values > 0]  # Filter invalid values

        self.trades = trades or []
        self.risk_free_rate = risk_free_rate

        if benchmark_history is not None:
            if isinstance(benchmark_history, pd.DataFrame):
                benchmark_history = benchmark_history.iloc[:, -1].values
            self.benchmark = np.array(benchmark_history, dtype=np.float64).flatten()
        else:
            self.benchmark = None

        self.returns = np.diff(self.values) / self.values[:-1] if len(self.values) > 1 else np.array([])

    def compute_all(self) -> dict:
        """Compute all available metrics. Returns a flat dict."""
        if len(self.returns) == 0:
            return {"error": "Insufficient data"}

        metrics = {}
        metrics.update(self._return_metrics())
        metrics.update(self._risk_metrics())
        metrics.update(self._risk_adjusted_metrics())
        metrics.update(self._drawdown_metrics())
        metrics.update(self._trade_metrics())
        if self.benchmark is not None and len(self.benchmark) > 1:
            metrics.update(self._benchmark_metrics())
        return metrics

    # --- Return Metrics ---

    def _return_metrics(self) -> dict:
        total = (self.values[-1] - self.values[0]) / self.values[0]
        n_days = len(self.returns)
        ann_return = (1 + total) ** (self.TRADING_DAYS / max(n_days, 1)) - 1

        return {
            "total_return_pct": round(total * 100, 2),
            "annualized_return_pct": round(ann_return * 100, 2),
            "final_value": round(self.values[-1], 2),
            "initial_value": round(self.values[0], 2),
            "best_day_pct": round(np.max(self.returns) * 100, 2),
            "worst_day_pct": round(np.min(self.returns) * 100, 2),
        }

    # --- Risk Metrics ---

    def _risk_metrics(self) -> dict:
        vol = np.std(self.returns) * np.sqrt(self.TRADING_DAYS)
        downside = self.returns[self.returns < 0]
        downside_vol = np.std(downside) * np.sqrt(self.TRADING_DAYS) if len(downside) > 0 else 0

        var_95 = np.percentile(self.returns, 5)
        var_99 = np.percentile(self.returns, 1)
        cvar_95 = np.mean(self.returns[self.returns <= var_95]) if np.any(self.returns <= var_95) else var_95
        cvar_99 = np.mean(self.returns[self.returns <= var_99]) if np.any(self.returns <= var_99) else var_99

        return {
            "annualized_volatility_pct": round(vol * 100, 2),
            "downside_volatility_pct": round(downside_vol * 100, 2),
            "var_95_pct": round(var_95 * 100, 4),
            "var_99_pct": round(var_99 * 100, 4),
            "cvar_95_pct": round(cvar_95 * 100, 4),
            "cvar_99_pct": round(cvar_99 * 100, 4),
            "skewness": round(self._skewness(self.returns), 4),
            "kurtosis": round(self._kurtosis(self.returns), 4),
            "positive_days_pct": round(np.mean(self.returns > 0) * 100, 1),
            "negative_days_pct": round(np.mean(self.returns < 0) * 100, 1),
        }

    # --- Risk-Adjusted Metrics ---

    def _risk_adjusted_metrics(self) -> dict:
        rf_daily = self.risk_free_rate / self.TRADING_DAYS
        excess = self.returns - rf_daily
        vol = np.std(self.returns)
        downside_returns = self.returns[self.returns < rf_daily] - rf_daily

        sharpe = (np.mean(excess) / vol * np.sqrt(self.TRADING_DAYS)) if vol > 0 else 0
        sortino = (
            np.mean(excess) / (np.std(downside_returns) * np.sqrt(self.TRADING_DAYS))
            if len(downside_returns) > 0 and np.std(downside_returns) > 0
            else 0
        )

        max_dd = self._max_drawdown_value()
        total_ret = (self.values[-1] - self.values[0]) / self.values[0]
        ann_ret = (1 + total_ret) ** (self.TRADING_DAYS / max(len(self.returns), 1)) - 1
        calmar = ann_ret / max_dd if max_dd > 0 else 0

        gains = excess[excess > 0].sum()
        losses = -excess[excess < 0].sum()
        omega = gains / losses if losses > 0 else float("inf")

        right_tail = np.percentile(self.returns, 95)
        left_tail = abs(np.percentile(self.returns, 5))
        tail_ratio = right_tail / left_tail if left_tail > 0 else float("inf")

        return {
            "sharpe_ratio": round(sharpe, 4),
            "sortino_ratio": round(sortino, 4),
            "calmar_ratio": round(calmar, 4),
            "omega_ratio": round(omega if omega != float("inf") else 999, 4),
            "tail_ratio": round(tail_ratio if tail_ratio != float("inf") else 999, 4),
        }

    # --- Drawdown Metrics ---

    def _drawdown_metrics(self) -> dict:
        peak = np.maximum.accumulate(self.values)
        drawdowns = (peak - self.values) / peak

        max_dd = np.max(drawdowns)
        max_dd_idx = int(np.argmax(drawdowns))

        in_dd = drawdowns > 0.001
        durations = []
        current = 0
        for d in in_dd:
            if d:
                current += 1
            else:
                if current > 0:
                    durations.append(current)
                current = 0
        if current > 0:
            durations.append(current)

        avg_dd = np.mean(drawdowns[drawdowns > 0]) if np.any(drawdowns > 0) else 0
        max_duration = max(durations) if durations else 0
        avg_duration = np.mean(durations) if durations else 0

        # Recovery from max drawdown
        recovery = 0
        if max_dd_idx < len(self.values) - 1:
            peak_val = peak[max_dd_idx]
            for i in range(max_dd_idx, len(self.values)):
                if self.values[i] >= peak_val:
                    recovery = i - max_dd_idx
                    break
            else:
                recovery = len(self.values) - max_dd_idx

        return {
            "max_drawdown_pct": round(max_dd * 100, 2),
            "avg_drawdown_pct": round(avg_dd * 100, 2),
            "max_drawdown_duration_days": int(max_duration),
            "avg_drawdown_duration_days": round(float(avg_duration), 1),
            "recovery_days": int(recovery),
            "num_drawdown_periods": len(durations),
        }

    # --- Trade Metrics ---

    def _trade_metrics(self) -> dict:
        n_trades = len(self.trades)
        if n_trades == 0:
            return {"num_trades": 0, "trades_per_day": 0.0}

        return {
            "num_trades": n_trades,
            "trades_per_day": round(n_trades / max(len(self.returns), 1), 4),
        }

    # --- Benchmark Metrics ---

    def _benchmark_metrics(self) -> dict:
        bench_returns = np.diff(self.benchmark) / self.benchmark[:-1]
        min_len = min(len(self.returns), len(bench_returns))
        port_r = self.returns[:min_len]
        bench_r = bench_returns[:min_len]

        if len(port_r) < 2:
            return {}

        cov = np.cov(port_r, bench_r)
        beta = cov[0, 1] / cov[1, 1] if cov[1, 1] > 0 else 0

        rf_daily = self.risk_free_rate / self.TRADING_DAYS
        alpha = np.mean(port_r - rf_daily) - beta * np.mean(bench_r - rf_daily)
        alpha_ann = alpha * self.TRADING_DAYS

        tracking = np.std(port_r - bench_r) * np.sqrt(self.TRADING_DAYS)
        info_ratio = (np.mean(port_r - bench_r) * self.TRADING_DAYS) / tracking if tracking > 0 else 0
        correlation = np.corrcoef(port_r, bench_r)[0, 1] if len(port_r) > 1 else 0

        return {
            "beta": round(beta, 4),
            "alpha_annualized_pct": round(alpha_ann * 100, 4),
            "tracking_error_pct": round(tracking * 100, 4),
            "information_ratio": round(info_ratio, 4),
            "benchmark_correlation": round(correlation, 4),
        }

    # --- Helpers ---

    def _max_drawdown_value(self) -> float:
        peak = np.maximum.accumulate(self.values)
        return float(np.max((peak - self.values) / peak))

    @staticmethod
    def _skewness(arr):
        n = len(arr)
        if n < 3:
            return 0.0
        mean = np.mean(arr)
        std = np.std(arr, ddof=1)
        if std == 0:
            return 0.0
        return float((n / ((n - 1) * (n - 2))) * np.sum(((arr - mean) / std) ** 3))

    @staticmethod
    def _kurtosis(arr):
        n = len(arr)
        if n < 4:
            return 0.0
        mean = np.mean(arr)
        std = np.std(arr, ddof=1)
        if std == 0:
            return 0.0
        k = (n * (n + 1)) / ((n - 1) * (n - 2) * (n - 3)) * np.sum(((arr - mean) / std) ** 4)
        return float(k - (3 * (n - 1) ** 2) / ((n - 2) * (n - 3)))
