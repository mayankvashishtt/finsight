"""
Strategy Runner — executes rule-based strategies through FinRL's environment.

FinRL's env uses continuous actions in [-1, 1] scaled by hmax.
Rule-based strategies output simple signals (buy/sell/hold).
This module bridges the gap.
"""

import numpy as np
import pandas as pd

from finrl.meta.env_stock_trading.env_stocktrading import StockTradingEnv


class StrategyRunner:
    """
    Runs a user-defined strategy through a FinRL StockTradingEnv.

    Converts discrete strategy signals into FinRL's continuous action space:
        "buy"  → +1.0 (buy hmax shares)
        "sell" → -1.0 (sell all shares)
        "hold" →  0.0 (do nothing)

    For multi-stock, strategies return a dict {ticker: signal} or list of signals.
    """

    def __init__(self, env: StockTradingEnv):
        self.env = env
        self.stock_dim = env.stock_dim

    def run(self, strategy) -> tuple[pd.DataFrame, list[dict]]:
        """
        Execute a strategy through the environment.

        Args:
            strategy: object with .decide(state, info) -> signal(s)
                signal: "buy", "sell", "hold" (or 1, -1, 0)
                For multi-stock: list of signals, one per stock

        Returns:
            account_df: DataFrame with [date, account_value]
            trade_log: list of trade dicts
        """
        state = self.env.reset()
        # FinRL reset returns (state, {}) in newer versions
        if isinstance(state, tuple):
            state = state[0]

        done = False
        account_values = []
        trade_log = []
        day = 0

        # Extract initial state info
        dates = sorted(self.env.df["date"].unique())

        while not done:
            # Build info dict for strategy
            info = self._extract_info(state, day, dates)

            # Get strategy decision
            signal = strategy.decide(state, info)

            # Convert to FinRL action format
            action = self._signal_to_action(signal)

            # Step environment
            state, reward, done, truncated, step_info = self.env.step(action)

            # If state is a tuple, unpack
            if isinstance(state, tuple):
                state = state[0]
                if isinstance(done, tuple):
                    done = done[0]

            # Track portfolio value
            portfolio_val = self._get_portfolio_value(state)
            current_date = dates[min(day, len(dates) - 1)]
            account_values.append({
                "date": current_date,
                "account_value": portfolio_val,
            })

            # Log trade if action was non-zero
            if not np.allclose(action, 0):
                trade_log.append({
                    "day": day,
                    "date": current_date,
                    "action": action.tolist() if hasattr(action, "tolist") else action,
                    "signal": signal if isinstance(signal, str) else str(signal),
                    "portfolio_value": portfolio_val,
                })

            day += 1

        account_df = pd.DataFrame(account_values)
        return account_df, trade_log

    def _extract_info(self, state, day: int, dates: list) -> dict:
        """
        Extract readable info from FinRL's flat state vector.

        FinRL state: [cash, price_1..n, shares_1..n, indicators...]
        """
        n = self.stock_dim
        state_arr = np.array(state).flatten()

        cash = state_arr[0]
        prices = state_arr[1: 1 + n]
        shares = state_arr[1 + n: 1 + 2 * n]

        # Remaining are technical indicators
        indicators_flat = state_arr[1 + 2 * n:]
        n_indicators = len(self.env.tech_indicator_list)
        indicators = {}
        for i, name in enumerate(self.env.tech_indicator_list):
            start = i * n
            end = start + n
            if end <= len(indicators_flat):
                indicators[name] = indicators_flat[start:end].tolist()

        tickers = sorted(self.env.df["tic"].unique())

        return {
            "day": day,
            "date": dates[min(day, len(dates) - 1)],
            "cash": float(cash),
            "prices": {t: float(p) for t, p in zip(tickers, prices)},
            "shares": {t: int(s) for t, s in zip(tickers, shares)},
            "indicators": indicators,
            "tickers": tickers,
            "portfolio_value": float(cash + np.dot(prices, shares)),
        }

    def _signal_to_action(self, signal) -> np.ndarray:
        """Convert strategy signal(s) to FinRL continuous action array."""
        if isinstance(signal, (str, int, float)):
            # Single signal for single or all stocks
            val = self._signal_value(signal)
            return np.array([val] * self.stock_dim)

        if isinstance(signal, dict):
            # {ticker: signal} mapping
            tickers = sorted(self.env.df["tic"].unique())
            return np.array([self._signal_value(signal.get(t, "hold")) for t in tickers])

        if isinstance(signal, (list, np.ndarray)):
            return np.array([self._signal_value(s) for s in signal])

        return np.zeros(self.stock_dim)

    @staticmethod
    def _signal_value(signal) -> float:
        """Convert a single signal to [-1, 1] value."""
        if isinstance(signal, str):
            return {"buy": 1.0, "sell": -1.0, "hold": 0.0}.get(signal.lower(), 0.0)
        if isinstance(signal, (int, float)):
            return float(np.clip(signal, -1, 1))
        return 0.0

    def _get_portfolio_value(self, state) -> float:
        """Calculate portfolio value from FinRL state."""
        state_arr = np.array(state).flatten()
        n = self.stock_dim
        cash = state_arr[0]
        prices = state_arr[1: 1 + n]
        shares = state_arr[1 + n: 1 + 2 * n]
        return float(cash + np.dot(prices, shares))
