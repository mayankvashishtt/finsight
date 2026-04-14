"""
Engine — wraps FinRL's environment and DRL agents.

This is the bridge between FinRL (backend) and Scaler (product layer).
"""

import os
import numpy as np
import pandas as pd

from finrl.meta.env_stock_trading.env_stocktrading import StockTradingEnv
from finrl.agents.stablebaselines3.models import DRLAgent
from finrl.config import (
    TRAINED_MODEL_DIR,
    RESULTS_DIR,
    TENSORBOARD_LOG_DIR,
    PPO_PARAMS,
    A2C_PARAMS,
    DDPG_PARAMS,
    TD3_PARAMS,
    SAC_PARAMS,
)


# Map agent names to their default hyperparameters
AGENT_PARAMS = {
    "ppo": PPO_PARAMS,
    "a2c": A2C_PARAMS,
    "ddpg": DDPG_PARAMS,
    "td3": TD3_PARAMS,
    "sac": SAC_PARAMS,
}

AVAILABLE_AGENTS = list(AGENT_PARAMS.keys())


class FinSightEngine:
    """
    Wraps FinRL's training and prediction pipeline.

    Usage:
        engine = FinSightEngine(train_df, test_df, env_kwargs)
        engine.train("ppo", timesteps=100000)
        portfolio_values, actions = engine.test()
    """

    def __init__(
        self,
        train_df: pd.DataFrame,
        test_df: pd.DataFrame,
        env_kwargs: dict,
    ):
        self.train_df = train_df
        self.test_df = test_df
        self.env_kwargs = env_kwargs
        self.trained_model = None
        self.agent_name = None

        # Create directories
        for d in [TRAINED_MODEL_DIR, RESULTS_DIR, TENSORBOARD_LOG_DIR]:
            os.makedirs(d, exist_ok=True)

    def _make_env(self, df: pd.DataFrame) -> StockTradingEnv:
        """Create a FinRL StockTradingEnv from a dataframe."""
        return StockTradingEnv(df=df, **self.env_kwargs)

    def train(
        self,
        agent_name: str = "ppo",
        timesteps: int = 100_000,
        model_kwargs: dict | None = None,
    ) -> str:
        """
        Train a DRL agent using FinRL's pipeline.

        Returns path to saved model.
        """
        if agent_name not in AVAILABLE_AGENTS:
            raise ValueError(f"Unknown agent: {agent_name!r}. Choose from {AVAILABLE_AGENTS}")

        self.agent_name = agent_name
        env = self._make_env(self.train_df)
        env_train, _ = env.get_sb_env()

        print(f"[FinSight] Training {agent_name.upper()} agent for {timesteps:,} timesteps...")

        agent = DRLAgent(env=env_train)

        # Merge default params with user overrides
        params = {**AGENT_PARAMS[agent_name]}
        if model_kwargs:
            params.update(model_kwargs)

        model = agent.get_model(agent_name, model_kwargs=params)
        trained = agent.train_model(
            model,
            tb_log_name=agent_name,
            total_timesteps=timesteps,
        )

        # Save
        model_path = os.path.join(TRAINED_MODEL_DIR, f"scaler_{agent_name}")
        trained.save(model_path)
        self.trained_model = trained
        print(f"[FinSight] Model saved to {model_path}")
        return model_path

    def train_multiple(
        self,
        agents: list[str] | None = None,
        timesteps: int = 100_000,
    ) -> dict[str, str]:
        """Train multiple agents. Returns {agent_name: model_path}."""
        agents = agents or ["ppo", "a2c"]
        paths = {}
        for name in agents:
            paths[name] = self.train(name, timesteps)
        return paths

    def test(
        self,
        model=None,
        agent_name: str | None = None,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """
        Run trained model on test data.

        Returns: (account_value_df, actions_df)
            account_value_df has columns: [date, account_value]
            actions_df has columns: [date, action_for_each_stock...]
        """
        model = model or self.trained_model
        if model is None:
            raise RuntimeError("No trained model. Call train() first.")

        env_test = self._make_env(self.test_df)
        account_df, actions_df = DRLAgent.DRL_prediction(
            model=model,
            environment=env_test,
            deterministic=True,
        )
        return account_df, actions_df

    def load_and_test(self, model_path: str, agent_name: str = "ppo"):
        """Load a saved model and run it on test data."""
        from stable_baselines3 import PPO, A2C, DDPG, TD3, SAC

        model_map = {"ppo": PPO, "a2c": A2C, "ddpg": DDPG, "td3": TD3, "sac": SAC}
        model_cls = model_map.get(agent_name)
        if model_cls is None:
            raise ValueError(f"Unknown agent: {agent_name}")

        model = model_cls.load(model_path)
        self.trained_model = model
        self.agent_name = agent_name
        return self.test(model)

    def get_test_env(self) -> StockTradingEnv:
        """Get the test environment for strategy runners."""
        return self._make_env(self.test_df)

    def get_test_dates(self) -> list[str]:
        """Get unique sorted dates from test data."""
        return sorted(self.test_df["date"].unique().tolist())
