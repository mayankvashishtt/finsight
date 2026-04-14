"""
Insight Engine — converts raw weaknesses into actionable improvements.

The Weakness Detector says "what's wrong."
The Insight Engine says "what to do about it."

This is the COACH layer of FinSight — what makes us valuable.
"""

from finsight.analysis.weakness import Weakness


class Insight:
    """A single actionable improvement suggestion."""

    def __init__(
        self,
        title: str,
        action: str,
        rationale: str,
        priority: str,  # "low", "medium", "high", "critical"
        impact_estimate: str | None = None,
    ):
        self.title = title
        self.action = action
        self.rationale = rationale
        self.priority = priority
        self.impact_estimate = impact_estimate

    def to_dict(self):
        return {
            "title": self.title,
            "action": self.action,
            "rationale": self.rationale,
            "priority": self.priority,
            "impact_estimate": self.impact_estimate,
        }

    def __repr__(self):
        return f"[{self.priority.upper()}] {self.title}"


class InsightEngine:
    """
    Generates actionable improvement suggestions from detected weaknesses.

    Each weakness type maps to one or more concrete recommendations
    that the user can implement in their strategy.
    """

    PRIORITY_MAP = {
        "critical": "critical",
        "high": "high",
        "medium": "medium",
        "low": "low",
    }

    def __init__(self, weaknesses: list[Weakness], metrics: dict | None = None):
        self.weaknesses = weaknesses
        self.metrics = metrics or {}

    def generate_all(self) -> list[Insight]:
        """Generate insights for all detected weaknesses."""
        insights = []
        for weakness in self.weaknesses:
            insights.extend(self._insight_for(weakness))

        # Add general insights based on overall metrics
        insights.extend(self._general_insights())

        # Sort by priority and dedupe by title
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        seen = set()
        unique = []
        for ins in sorted(insights, key=lambda i: priority_order.get(i.priority, 99)):
            if ins.title not in seen:
                seen.add(ins.title)
                unique.append(ins)
        return unique

    def _insight_for(self, w: Weakness) -> list[Insight]:
        """Map a weakness to specific improvement suggestions."""
        category = w.category

        if category == "drawdown":
            return self._drawdown_insights(w)
        if category == "volatility":
            return self._volatility_insights(w)
        if category == "tail_risk":
            return self._tail_risk_insights(w)
        if category == "regime":
            return self._regime_insights(w)
        if category == "overtrading":
            return self._overtrading_insights(w)
        if category == "trading":
            return self._trading_insights(w)
        if category == "consistency":
            return self._consistency_insights(w)
        return []

    def _drawdown_insights(self, w: Weakness) -> list[Insight]:
        max_dd = w.evidence.get("max_drawdown_pct", 0)
        recovery = w.evidence.get("recovery_days", 0)
        out = []

        if max_dd > 20:
            out.append(Insight(
                title="Add Stop-Loss Rules",
                action="Implement a stop-loss at 5-10% below entry price for each position.",
                rationale=(
                    f"Your strategy experienced a {max_dd}% drawdown. A 5-10% stop-loss "
                    f"would have capped individual position losses and likely reduced "
                    f"the maximum drawdown by 30-50%."
                ),
                priority="critical" if max_dd > 30 else "high",
                impact_estimate="Reduce max drawdown by 30-50%",
            ))
            out.append(Insight(
                title="Reduce Position Size",
                action="Cut position sizes by 30-50% until risk is in tolerance.",
                rationale=(
                    "Smaller positions mean smaller drawdowns. A simple rule: never "
                    "risk more than 1-2% of portfolio on any single trade."
                ),
                priority="high",
                impact_estimate="Proportional reduction in drawdown",
            ))

        if recovery > 90:
            out.append(Insight(
                title="Add Drawdown-Triggered De-Risking",
                action="When drawdown exceeds 10%, reduce position sizes by 50% until recovery.",
                rationale=(
                    f"Your strategy took {recovery} days to recover from its worst drawdown. "
                    f"De-risking during drawdowns helps preserve capital and shortens recovery."
                ),
                priority="medium",
                impact_estimate="Faster recovery, smaller subsequent drawdowns",
            ))

        return out

    def _volatility_insights(self, w: Weakness) -> list[Insight]:
        out = []
        if w.title == "Excessive Volatility":
            out.append(Insight(
                title="Add Volatility Filter",
                action="Skip trades when 20-day realized volatility exceeds 2x the 6-month average.",
                rationale=(
                    "High-volatility periods often produce false signals. "
                    "Filtering them out reduces noise and improves signal-to-noise ratio."
                ),
                priority="high",
                impact_estimate="Reduce volatility by 20-40%",
            ))
            out.append(Insight(
                title="Use Volatility-Adjusted Position Sizing",
                action="Size positions inversely to ATR (Average True Range): position_size = target_risk / ATR.",
                rationale=(
                    "Volatility-adjusted sizing keeps risk constant across market conditions, "
                    "preventing oversized losses in volatile environments."
                ),
                priority="high",
                impact_estimate="More consistent risk profile",
            ))

        if w.title == "Poor Return-to-Risk":
            out.append(Insight(
                title="Tighten Entry Criteria",
                action="Add an additional confirmation signal (e.g., volume confirmation or trend filter).",
                rationale=(
                    "Adding a second confirmation reduces low-quality trades. "
                    "Fewer but better trades typically improves risk-adjusted returns."
                ),
                priority="medium",
                impact_estimate="Better Sharpe ratio, lower trade frequency",
            ))

        return out

    def _tail_risk_insights(self, w: Weakness) -> list[Insight]:
        out = []
        if "Negative Skew" in w.title:
            out.append(Insight(
                title="Add Asymmetric Stop-Losses",
                action="Use tighter stops (3-5%) and wider profit targets (10-15%) — favor positive asymmetry.",
                rationale=(
                    "Your strategy has negative skew, meaning it occasionally loses big. "
                    "Asymmetric exits flip the skew positive: small losses, large gains."
                ),
                priority="high",
                impact_estimate="Convert negative skew to positive",
            ))

        if "Fat Tails" in w.title:
            out.append(Insight(
                title="Hedge Tail Risk",
                action="Allocate 1-3% of portfolio to OTM put options on a market index.",
                rationale=(
                    "Fat tails mean black-swan events are more common than normal models predict. "
                    "Cheap tail hedges protect against catastrophic losses."
                ),
                priority="medium",
                impact_estimate="Eliminate worst-case scenarios",
            ))

        if "Catastrophic" in w.title:
            out.append(Insight(
                title="Implement Circuit Breaker",
                action="Halt all trading if portfolio loses >5% in a single day.",
                rationale=(
                    "Single-day catastrophic losses indicate execution gaps. "
                    "A circuit breaker prevents compounding bad days."
                ),
                priority="critical",
                impact_estimate="Prevent worst-case single-day losses",
            ))

        return out

    def _regime_insights(self, w: Weakness) -> list[Insight]:
        out = []
        if "Inconsistent" in w.title:
            out.append(Insight(
                title="Add Regime Detection",
                action="Use a trend filter (e.g., 200-day SMA direction) to enable/disable the strategy.",
                rationale=(
                    "Your strategy works in some regimes and fails in others. "
                    "A regime filter (only trade in your strategy's preferred regime) "
                    "would have avoided most of the losses."
                ),
                priority="high",
                impact_estimate="Higher win rate, lower drawdowns",
            ))

        if "Decay" in w.title:
            out.append(Insight(
                title="Re-validate Strategy Assumptions",
                action="Check if the relationships your strategy depends on still hold in recent data.",
                rationale=(
                    "Recent underperformance suggests the strategy's edge may be decaying. "
                    "Markets adapt — strategies that worked years ago often stop working."
                ),
                priority="high",
                impact_estimate="Avoid trading a broken strategy",
            ))

        return out

    def _overtrading_insights(self, w: Weakness) -> list[Insight]:
        out = []
        out.append(Insight(
            title="Add Minimum Holding Period",
            action="Require at least 3-5 days between entry and exit.",
            rationale=(
                f"At {w.evidence.get('trades_per_day', 0):.2f} trades/day, "
                f"transaction costs are likely eating 1-3% of returns annually. "
                f"A minimum holding period reduces churn."
            ),
            priority="high",
            impact_estimate="Save 1-3% in annual transaction costs",
        ))
        out.append(Insight(
            title="Add Signal Strength Filter",
            action="Only trade when signal exceeds a stronger threshold (e.g., RSI < 25 instead of < 30).",
            rationale=(
                "Tighter thresholds produce fewer but higher-conviction trades."
            ),
            priority="medium",
            impact_estimate="Fewer trades, better quality",
        ))
        return out

    def _trading_insights(self, w: Weakness) -> list[Insight]:
        out = []
        if "No Trades" in w.title:
            out.append(Insight(
                title="Loosen Entry Conditions",
                action="Review entry conditions — they may never trigger in test data.",
                rationale=(
                    "Strategy executed zero trades. Either conditions are too strict, "
                    "or the indicators required don't exist in the data."
                ),
                priority="critical",
            ))
        if "Few Trades" in w.title:
            out.append(Insight(
                title="Test on Larger Dataset",
                action="Backtest on 5+ years of data to gather statistically significant results.",
                rationale="Few trades = unreliable conclusions. Need more samples.",
                priority="medium",
            ))
        return out

    def _consistency_insights(self, w: Weakness) -> list[Insight]:
        out = []
        if "Losing" in w.title and "More" in w.title:
            out.append(Insight(
                title="Add Trend Filter",
                action="Only trade in the direction of the dominant trend (e.g., price > 200-day SMA for longs).",
                rationale=(
                    "A trend filter typically improves win rate from 40% to 50-60%, "
                    "since you're trading with the wind at your back."
                ),
                priority="high",
                impact_estimate="Win rate +10-20 percentage points",
            ))

        if "Streaks" in w.title:
            out.append(Insight(
                title="Add Trade Pause After Losses",
                action="Pause trading for 3-5 days after 5 consecutive losses.",
                rationale=(
                    "Losing streaks often coincide with hostile market regimes. "
                    "A short pause lets conditions normalize."
                ),
                priority="medium",
                impact_estimate="Avoid late-cycle losses",
            ))

        return out

    def _general_insights(self) -> list[Insight]:
        out = []
        m = self.metrics

        sharpe = m.get("sharpe_ratio", 0)
        if sharpe > 1.5:
            out.append(Insight(
                title="Consider Live Paper Trading",
                action=f"Sharpe of {sharpe:.2f} is strong. Run paper-trading for 1-3 months to validate.",
                rationale="Strong backtest results merit forward validation before real capital.",
                priority="low",
            ))
        elif 0 < sharpe < 0.5:
            out.append(Insight(
                title="Strategy Underperforms Benchmark",
                action="Consider abandoning or fundamentally restructuring this strategy.",
                rationale=(
                    f"Sharpe of {sharpe:.2f} is below typical buy-and-hold performance. "
                    f"The strategy adds risk without adding return."
                ),
                priority="high",
            ))

        return out
