"""
Strategy registry — central catalog of all available strategies.
"""

from finsight.strategies.base import BaseStrategy
from finsight.strategies.builtin import (
    BuyAndHold,
    MACrossover,
    RSIMeanReversion,
    MomentumStrategy,
    BollingerBandStrategy,
)


class StrategyRegistry:
    """
    Discover, register, and instantiate strategies.

    Built-in strategies are always available.
    Users can register custom strategies at runtime.
    """

    _builtin: dict[str, type[BaseStrategy]] = {
        "buy_and_hold": BuyAndHold,
        "ma_crossover": MACrossover,
        "rsi": RSIMeanReversion,
        "momentum": MomentumStrategy,
        "bollinger": BollingerBandStrategy,
    }
    _custom: dict[str, type[BaseStrategy]] = {}

    @classmethod
    def register(cls, name: str, strategy_class: type[BaseStrategy]):
        """Register a custom strategy."""
        cls._custom[name] = strategy_class

    @classmethod
    def get(cls, name: str, **kwargs) -> BaseStrategy:
        """Get a strategy instance by name."""
        if name in cls._custom:
            return cls._custom[name](**kwargs)
        if name in cls._builtin:
            return cls._builtin[name](**kwargs)
        raise KeyError(
            f"Unknown strategy: {name!r}. Available: {cls.list_names()}"
        )

    @classmethod
    def list_names(cls) -> list[str]:
        return sorted(set(cls._builtin) | set(cls._custom))

    @classmethod
    def list_all(cls) -> dict[str, str]:
        """Return {name: description} for all strategies."""
        result = {}
        for name in cls.list_names():
            strat_cls = cls._custom.get(name) or cls._builtin[name]
            result[name] = strat_cls.description
        return result
