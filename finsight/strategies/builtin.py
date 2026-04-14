"""
Built-in trading strategies.

These serve as baselines and examples for users building custom strategies.
Each strategy uses the `info` dict from StrategyRunner for clean, readable logic.
"""

from finsight.strategies.base import BaseStrategy


class BuyAndHold(BaseStrategy):
    """
    Buy aggressively until fully invested, then hold forever.

    FinRL's env limits each buy to hmax shares per step, so we need to
    keep buying for several steps to fully deploy capital.
    """

    name = "Buy & Hold"
    description = "Buy until fully invested, then hold forever. Baseline benchmark."

    def __init__(self):
        self._fully_invested = False

    def reset(self):
        self._fully_invested = False

    def decide(self, state, info: dict):
        if self._fully_invested:
            return "hold"

        # Check if we have meaningful cash left to deploy
        cash = info["cash"]
        prices = info["prices"]
        cheapest = min(prices.values()) if prices else 1.0

        # Stop buying if cash is too small to buy even 1 share
        if cash < cheapest * 1.1:
            self._fully_invested = True
            return "hold"

        return "buy"


class MACrossover(BaseStrategy):
    """
    Buy when short SMA crosses above long SMA (golden cross).
    Sell when short SMA crosses below long SMA (death cross).
    """

    name = "MA Crossover"
    description = "Buy on golden cross (SMA short > SMA long), sell on death cross."

    def __init__(self, short_indicator: str = "close_30_sma", long_indicator: str = "close_60_sma"):
        self.short_ind = short_indicator
        self.long_ind = long_indicator

    def decide(self, state, info: dict):
        indicators = info["indicators"]
        shares = info["shares"]

        # Get SMA values (first stock for single-stock, or iterate)
        short_vals = indicators.get(self.short_ind, [0])
        long_vals = indicators.get(self.long_ind, [0])

        signals = {}
        for i, ticker in enumerate(info["tickers"]):
            short_ma = short_vals[i] if i < len(short_vals) else 0
            long_ma = long_vals[i] if i < len(long_vals) else 0

            if short_ma > long_ma and info["cash"] > 0:
                signals[ticker] = "buy"
            elif short_ma < long_ma and shares.get(ticker, 0) > 0:
                signals[ticker] = "sell"
            else:
                signals[ticker] = "hold"

        return signals


class RSIMeanReversion(BaseStrategy):
    """
    Buy when RSI indicates oversold, sell when overbought.
    Classic mean-reversion approach.
    """

    name = "RSI Mean Reversion"
    description = "Buy when RSI < 30 (oversold), sell when RSI > 70 (overbought)."

    def __init__(self, buy_threshold: float = 30.0, sell_threshold: float = 70.0):
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold

    def decide(self, state, info: dict):
        rsi_vals = info["indicators"].get("rsi_30", [50.0])
        shares = info["shares"]

        signals = {}
        for i, ticker in enumerate(info["tickers"]):
            rsi = rsi_vals[i] if i < len(rsi_vals) else 50.0

            if rsi < self.buy_threshold and info["cash"] > 0:
                signals[ticker] = "buy"
            elif rsi > self.sell_threshold and shares.get(ticker, 0) > 0:
                signals[ticker] = "sell"
            else:
                signals[ticker] = "hold"

        return signals


class MomentumStrategy(BaseStrategy):
    """
    Buy when MACD is positive (bullish momentum).
    Sell when MACD turns negative.
    """

    name = "Momentum (MACD)"
    description = "Buy on positive MACD, sell when MACD turns negative."

    def decide(self, state, info: dict):
        macd_vals = info["indicators"].get("macd", [0.0])
        shares = info["shares"]

        signals = {}
        for i, ticker in enumerate(info["tickers"]):
            macd = macd_vals[i] if i < len(macd_vals) else 0.0

            if macd > 0 and info["cash"] > 0:
                signals[ticker] = "buy"
            elif macd < 0 and shares.get(ticker, 0) > 0:
                signals[ticker] = "sell"
            else:
                signals[ticker] = "hold"

        return signals


class BollingerBandStrategy(BaseStrategy):
    """
    Buy near lower Bollinger Band (oversold).
    Sell near upper Bollinger Band (overbought).
    """

    name = "Bollinger Bands"
    description = "Buy when price touches lower BB, sell when price touches upper BB."

    def decide(self, state, info: dict):
        prices = info["prices"]
        shares = info["shares"]
        upper = info["indicators"].get("boll_ub", [])
        lower = info["indicators"].get("boll_lb", [])

        signals = {}
        for i, ticker in enumerate(info["tickers"]):
            price = prices.get(ticker, 0)
            ub = upper[i] if i < len(upper) else price * 1.1
            lb = lower[i] if i < len(lower) else price * 0.9

            if price <= lb and info["cash"] > 0:
                signals[ticker] = "buy"
            elif price >= ub and shares.get(ticker, 0) > 0:
                signals[ticker] = "sell"
            else:
                signals[ticker] = "hold"

        return signals


class CompositeStrategy(BaseStrategy):
    """
    Combines multiple strategies via majority vote.

    Use this to build complex strategies from simple ones:
        strategy = CompositeStrategy([MACrossover(), RSIMeanReversion()])
    """

    name = "Composite"
    description = "Majority vote across multiple sub-strategies."

    def __init__(self, strategies: list[BaseStrategy]):
        self.strategies = strategies
        self.name = f"Composite({', '.join(s.name for s in strategies)})"

    def reset(self):
        for s in self.strategies:
            s.reset()

    def decide(self, state, info: dict):
        all_signals = [s.decide(state, info) for s in self.strategies]

        # If all signals are simple strings
        if all(isinstance(s, str) for s in all_signals):
            return self._majority_vote_simple(all_signals)

        # If signals are dicts, vote per ticker
        tickers = info["tickers"]
        result = {}
        for ticker in tickers:
            votes = []
            for sig in all_signals:
                if isinstance(sig, str):
                    votes.append(sig)
                elif isinstance(sig, dict):
                    votes.append(sig.get(ticker, "hold"))
                else:
                    votes.append("hold")
            result[ticker] = self._majority_vote_simple(votes)

        return result

    @staticmethod
    def _majority_vote_simple(signals: list[str]) -> str:
        counts = {"buy": 0, "sell": 0, "hold": 0}
        for s in signals:
            s_lower = s.lower() if isinstance(s, str) else "hold"
            counts[s_lower] = counts.get(s_lower, 0) + 1

        if counts["buy"] > counts["sell"] and counts["buy"] > counts["hold"]:
            return "buy"
        elif counts["sell"] > counts["buy"] and counts["sell"] > counts["hold"]:
            return "sell"
        return "hold"
