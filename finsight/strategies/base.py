"""
Base strategy interface.

Every strategy — whether user-defined or built-in — implements this.
The StrategyRunner feeds it state and info, it returns signals.
"""

from abc import ABC, abstractmethod


class BaseStrategy(ABC):
    """
    Base class for all trading strategies.

    Subclass and implement `decide()`. That's it.

    The `decide` method receives:
        state: raw FinRL state vector (numpy array)
        info: dict with parsed readable data:
            {
                "day": int,
                "date": str,
                "cash": float,
                "prices": {ticker: price},
                "shares": {ticker: shares_held},
                "indicators": {indicator_name: [values_per_stock]},
                "tickers": [ticker_list],
                "portfolio_value": float,
            }

    Return one of:
        "buy", "sell", "hold"          — applied to all stocks
        {"AAPL": "buy", "MSFT": "hold"} — per-stock signals
        [1.0, -0.5, 0.0]               — continuous actions per stock
    """

    name: str = "unnamed"
    description: str = ""

    @abstractmethod
    def decide(self, state, info: dict):
        """
        Make a trading decision.

        Args:
            state: raw FinRL observation vector
            info: parsed dict with cash, prices, shares, indicators, etc.

        Returns:
            signal: "buy"/"sell"/"hold", dict of per-ticker signals, or list of floats
        """

    def reset(self):
        """Reset internal state between runs. Override if needed."""

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name!r})"
