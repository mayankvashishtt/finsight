"""
Weakness Detector — finds what's wrong with a strategy.

This is the differentiator. It looks at portfolio history and trade log
and identifies specific weaknesses: regime failures, overtrading, fat tails,
recovery issues, and concentration risks.
"""

import numpy as np
import pandas as pd


class Weakness:
    """A single identified weakness."""

    def __init__(
        self,
        category: str,
        severity: str,  # "low", "medium", "high", "critical"
        title: str,
        description: str,
        evidence: dict,
    ):
        self.category = category
        self.severity = severity
        self.title = title
        self.description = description
        self.evidence = evidence

    def to_dict(self):
        return {
            "category": self.category,
            "severity": self.severity,
            "title": self.title,
            "description": self.description,
            "evidence": self.evidence,
        }

    def __repr__(self):
        return f"[{self.severity.upper()}] {self.title}"


class WeaknessDetector:
    """
    Detects strategy weaknesses from portfolio history and trades.

    Categories:
        - drawdown: max drawdown, recovery time, frequency
        - volatility: excessive volatility relative to returns
        - tail_risk: large negative tail events
        - regime: performance varies significantly across periods
        - overtrading: too many trades, transaction cost drag
        - concentration: long periods without trading or in single positions
        - consistency: inconsistent return patterns
    """

    def __init__(
        self,
        portfolio_history,
        trades: list[dict] | None = None,
        metrics: dict | None = None,
    ):
        if isinstance(portfolio_history, pd.DataFrame):
            if "account_value" in portfolio_history.columns:
                portfolio_history = portfolio_history["account_value"].values
            else:
                portfolio_history = portfolio_history.iloc[:, -1].values

        self.values = np.array(portfolio_history, dtype=np.float64).flatten()
        self.values = self.values[self.values > 0]
        self.trades = trades or []
        self.metrics = metrics or {}
        self.returns = (
            np.diff(self.values) / self.values[:-1] if len(self.values) > 1 else np.array([])
        )

    def detect_all(self) -> list[Weakness]:
        """Run all weakness detectors. Returns sorted by severity."""
        weaknesses = []
        weaknesses.extend(self._detect_drawdown_issues())
        weaknesses.extend(self._detect_volatility_issues())
        weaknesses.extend(self._detect_tail_risk())
        weaknesses.extend(self._detect_regime_issues())
        weaknesses.extend(self._detect_trading_issues())
        weaknesses.extend(self._detect_consistency_issues())

        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        weaknesses.sort(key=lambda w: severity_order.get(w.severity, 99))
        return weaknesses

    def _detect_drawdown_issues(self) -> list[Weakness]:
        out = []
        peak = np.maximum.accumulate(self.values)
        drawdowns = (peak - self.values) / peak
        max_dd = float(np.max(drawdowns))

        if max_dd > 0.30:
            out.append(Weakness(
                category="drawdown",
                severity="critical",
                title="Severe Drawdown Detected",
                description=(
                    f"Maximum drawdown of {max_dd*100:.1f}% indicates the strategy "
                    f"experienced major losses. Drawdowns above 30% are very difficult "
                    f"to recover from and signal high tail risk."
                ),
                evidence={"max_drawdown_pct": round(max_dd * 100, 2)},
            ))
        elif max_dd > 0.20:
            out.append(Weakness(
                category="drawdown",
                severity="high",
                title="High Drawdown",
                description=(
                    f"Maximum drawdown of {max_dd*100:.1f}% is significant. "
                    f"Consider adding stop-loss rules or reducing position sizes."
                ),
                evidence={"max_drawdown_pct": round(max_dd * 100, 2)},
            ))
        elif max_dd > 0.10:
            out.append(Weakness(
                category="drawdown",
                severity="medium",
                title="Moderate Drawdown",
                description=(
                    f"Maximum drawdown of {max_dd*100:.1f}% is acceptable but could "
                    f"be improved with better risk controls."
                ),
                evidence={"max_drawdown_pct": round(max_dd * 100, 2)},
            ))

        # Recovery time
        max_dd_idx = int(np.argmax(drawdowns))
        recovery = 0
        if max_dd_idx < len(self.values) - 1:
            peak_val = peak[max_dd_idx]
            for i in range(max_dd_idx, len(self.values)):
                if self.values[i] >= peak_val:
                    recovery = i - max_dd_idx
                    break
            else:
                recovery = len(self.values) - max_dd_idx

        if recovery > 90:
            out.append(Weakness(
                category="drawdown",
                severity="high" if recovery > 180 else "medium",
                title="Slow Recovery",
                description=(
                    f"Strategy took {recovery} days to recover from its worst drawdown. "
                    f"Long recoveries indicate the strategy may not be resilient."
                ),
                evidence={"recovery_days": recovery},
            ))

        return out

    def _detect_volatility_issues(self) -> list[Weakness]:
        out = []
        if len(self.returns) < 10:
            return out

        ann_vol = float(np.std(self.returns) * np.sqrt(252))
        total_return = (self.values[-1] - self.values[0]) / self.values[0]
        ann_return = (1 + total_return) ** (252 / max(len(self.returns), 1)) - 1

        # Vol > 40% is high
        if ann_vol > 0.40:
            out.append(Weakness(
                category="volatility",
                severity="high",
                title="Excessive Volatility",
                description=(
                    f"Annualized volatility of {ann_vol*100:.1f}% is very high. "
                    f"Strategy returns are erratic, which makes it psychologically "
                    f"hard to follow and prone to forced exits."
                ),
                evidence={"annualized_volatility_pct": round(ann_vol * 100, 2)},
            ))

        # Return-to-vol ratio (if positive returns)
        if ann_return > 0 and ann_vol > 0:
            ratio = ann_return / ann_vol
            if ratio < 0.3:
                out.append(Weakness(
                    category="volatility",
                    severity="medium",
                    title="Poor Return-to-Risk",
                    description=(
                        f"You're getting {ann_return*100:.1f}% return for "
                        f"{ann_vol*100:.1f}% volatility — a low return-per-unit-risk. "
                        f"The strategy takes too much risk for the reward."
                    ),
                    evidence={
                        "ann_return_pct": round(ann_return * 100, 2),
                        "ann_volatility_pct": round(ann_vol * 100, 2),
                        "ratio": round(ratio, 4),
                    },
                ))

        return out

    def _detect_tail_risk(self) -> list[Weakness]:
        out = []
        if len(self.returns) < 30:
            return out

        skew = self._skewness(self.returns)
        kurt = self._kurtosis(self.returns)

        # Strongly negative skew = frequent small wins, occasional big losses (bad)
        if skew < -0.5:
            out.append(Weakness(
                category="tail_risk",
                severity="high" if skew < -1.0 else "medium",
                title="Negative Skew (Tail Loss Risk)",
                description=(
                    f"Return distribution has skewness of {skew:.2f}. "
                    f"Negative skew means occasional large losses outweigh many small gains. "
                    f"Classic 'picking up pennies in front of a steamroller' pattern."
                ),
                evidence={"skewness": round(skew, 4)},
            ))

        if kurt > 5.0:
            out.append(Weakness(
                category="tail_risk",
                severity="high" if kurt > 10 else "medium",
                title="Fat Tails (Extreme Events)",
                description=(
                    f"Excess kurtosis of {kurt:.2f} indicates fat tails — "
                    f"extreme price moves happen more often than a normal distribution "
                    f"would predict. Standard risk models will underestimate true risk."
                ),
                evidence={"excess_kurtosis": round(kurt, 4)},
            ))

        worst_day = float(np.min(self.returns))
        if worst_day < -0.10:
            out.append(Weakness(
                category="tail_risk",
                severity="critical" if worst_day < -0.20 else "high",
                title="Catastrophic Single-Day Loss",
                description=(
                    f"Worst single-day return was {worst_day*100:.1f}%. "
                    f"This level of single-day loss suggests no stop-loss protection "
                    f"or excessive leverage during volatile events."
                ),
                evidence={"worst_day_pct": round(worst_day * 100, 2)},
            ))

        return out

    def _detect_regime_issues(self) -> list[Weakness]:
        """Compare performance across early/middle/late periods."""
        out = []
        if len(self.values) < 60:
            return out

        n = len(self.values)
        thirds = [
            self.values[: n // 3],
            self.values[n // 3: 2 * n // 3],
            self.values[2 * n // 3:],
        ]
        period_returns = [
            (period[-1] - period[0]) / period[0] for period in thirds if len(period) > 1
        ]
        period_names = ["early", "middle", "late"]

        if len(period_returns) == 3:
            best_idx = int(np.argmax(period_returns))
            worst_idx = int(np.argmin(period_returns))
            spread = period_returns[best_idx] - period_returns[worst_idx]

            if spread > 0.30:
                out.append(Weakness(
                    category="regime",
                    severity="high" if spread > 0.50 else "medium",
                    title="Inconsistent Performance Across Regimes",
                    description=(
                        f"Strategy returned {period_returns[best_idx]*100:.1f}% in the "
                        f"{period_names[best_idx]} period but only "
                        f"{period_returns[worst_idx]*100:.1f}% in the {period_names[worst_idx]} period. "
                        f"This {spread*100:.1f}-point spread suggests the strategy doesn't "
                        f"generalize well — it works in some market regimes and fails in others."
                    ),
                    evidence={
                        "early_pct": round(period_returns[0] * 100, 2),
                        "middle_pct": round(period_returns[1] * 100, 2),
                        "late_pct": round(period_returns[2] * 100, 2),
                    },
                ))

            # Late period worst = strategy decaying
            if worst_idx == 2 and period_returns[2] < -0.05:
                out.append(Weakness(
                    category="regime",
                    severity="high",
                    title="Strategy Decay",
                    description=(
                        f"Strategy performed worst in the most recent period "
                        f"({period_returns[2]*100:.1f}%). This may indicate the "
                        f"strategy's edge is decaying, or recent market conditions "
                        f"don't match its assumptions."
                    ),
                    evidence={"recent_period_pct": round(period_returns[2] * 100, 2)},
                ))

        return out

    def _detect_trading_issues(self) -> list[Weakness]:
        out = []
        n_trades = len(self.trades)
        n_days = len(self.returns)

        if n_days == 0:
            return out

        trades_per_day = n_trades / n_days

        if trades_per_day > 0.5:
            out.append(Weakness(
                category="overtrading",
                severity="high" if trades_per_day > 1.0 else "medium",
                title="Overtrading",
                description=(
                    f"Strategy trades {trades_per_day:.2f} times per day on average. "
                    f"High trade frequency means transaction costs eat into returns. "
                    f"Consider adding signal filters or minimum holding periods."
                ),
                evidence={"trades_per_day": round(trades_per_day, 4), "total_trades": n_trades},
            ))

        if n_trades == 0:
            out.append(Weakness(
                category="trading",
                severity="critical",
                title="No Trades Executed",
                description=(
                    "Strategy never traded. Check the entry/exit conditions — "
                    "they may be too restrictive."
                ),
                evidence={"num_trades": 0},
            ))
        elif n_trades < 5 and n_days > 50:
            out.append(Weakness(
                category="trading",
                severity="low",
                title="Very Few Trades",
                description=(
                    f"Only {n_trades} trades over {n_days} days. "
                    f"Statistical significance of results is low — more data needed."
                ),
                evidence={"num_trades": n_trades, "n_days": n_days},
            ))

        return out

    def _detect_consistency_issues(self) -> list[Weakness]:
        out = []
        if len(self.returns) < 30:
            return out

        positive_ratio = float(np.mean(self.returns > 0))

        if positive_ratio < 0.40:
            out.append(Weakness(
                category="consistency",
                severity="high",
                title="More Losing Days Than Winning",
                description=(
                    f"Only {positive_ratio*100:.1f}% of days were positive. "
                    f"The strategy depends on a few large wins to compensate — "
                    f"this is fragile and emotionally hard to follow."
                ),
                evidence={"positive_days_pct": round(positive_ratio * 100, 1)},
            ))

        # Check for long losing streaks
        max_streak = self._max_negative_streak()
        if max_streak > 10:
            out.append(Weakness(
                category="consistency",
                severity="medium",
                title="Long Losing Streaks",
                description=(
                    f"Strategy had a streak of {max_streak} consecutive losing days. "
                    f"Long losing streaks make it psychologically difficult to "
                    f"continue trading the strategy."
                ),
                evidence={"max_losing_streak": max_streak},
            ))

        return out

    # --- Helpers ---

    def _max_negative_streak(self) -> int:
        max_streak = 0
        current = 0
        for r in self.returns:
            if r < 0:
                current += 1
                max_streak = max(max_streak, current)
            else:
                current = 0
        return max_streak

    @staticmethod
    def _skewness(arr):
        n = len(arr)
        if n < 3:
            return 0.0
        mean, std = np.mean(arr), np.std(arr, ddof=1)
        if std == 0:
            return 0.0
        return float((n / ((n - 1) * (n - 2))) * np.sum(((arr - mean) / std) ** 3))

    @staticmethod
    def _kurtosis(arr):
        n = len(arr)
        if n < 4:
            return 0.0
        mean, std = np.mean(arr), np.std(arr, ddof=1)
        if std == 0:
            return 0.0
        k = (n * (n + 1)) / ((n - 1) * (n - 2) * (n - 3)) * np.sum(((arr - mean) / std) ** 4)
        return float(k - (3 * (n - 1) ** 2) / ((n - 2) * (n - 3)))
