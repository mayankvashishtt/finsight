"""
Data layer — wraps FinRL's data pipeline into a clean interface.

Handles: download, preprocessing, feature engineering, train/test split.
"""

import pandas as pd
from finrl.meta.preprocessor.yahoodownloader import YahooDownloader
from finrl.meta.preprocessor.preprocessors import FeatureEngineer, data_split
from finrl.config import INDICATORS
from finrl.config_tickers import DOW_30_TICKER


class FinSightData:
    """
    Unified data pipeline wrapping FinRL's data processing.

    Usage:
        data = FinSightData(tickers=["AAPL"], start="2020-01-01", end="2023-12-31")
        data.download()
        data.preprocess()
        train_df, test_df = data.split(train_end="2022-12-31", test_start="2023-01-01")
    """

    DEFAULT_INDICATORS = INDICATORS

    def __init__(
        self,
        tickers: list[str] | None = None,
        start: str = "2020-01-01",
        end: str = "2023-12-31",
        indicators: list[str] | None = None,
        use_turbulence: bool = True,
        use_vix: bool = False,
    ):
        self.tickers = tickers or ["AAPL"]
        self.start = start
        self.end = end
        self.indicators = indicators or self.DEFAULT_INDICATORS
        self.use_turbulence = use_turbulence
        self.use_vix = use_vix

        self.raw_df: pd.DataFrame | None = None
        self.processed_df: pd.DataFrame | None = None

    def download(self) -> pd.DataFrame:
        """Download market data via FinRL's YahooDownloader."""
        print(f"[FinSight] Downloading {', '.join(self.tickers)} from {self.start} to {self.end}...")
        downloader = YahooDownloader(
            start_date=self.start,
            end_date=self.end,
            ticker_list=self.tickers,
        )
        self.raw_df = downloader.fetch_data()
        print(f"[FinSight] Downloaded {len(self.raw_df)} rows for {len(self.tickers)} ticker(s).")
        return self.raw_df

    def preprocess(self) -> pd.DataFrame:
        """Run FinRL's FeatureEngineer: technical indicators, turbulence, VIX."""
        if self.raw_df is None:
            self.download()

        fe = FeatureEngineer(
            use_technical_indicator=True,
            tech_indicator_list=self.indicators,
            use_vix=self.use_vix,
            use_turbulence=self.use_turbulence,
            user_defined_feature=False,
        )
        self.processed_df = fe.preprocess_data(self.raw_df)

        # Ensure clean data
        self.processed_df = self.processed_df.fillna(0)
        self.processed_df = self.processed_df.sort_values(["date", "tic"]).reset_index(drop=True)

        print(f"[FinSight] Preprocessed: {len(self.processed_df)} rows, "
              f"{len(self.indicators)} indicators.")
        return self.processed_df

    def split(
        self,
        train_end: str | None = None,
        test_start: str | None = None,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into train and test sets.

        Default: 80% train, 20% test based on dates.
        """
        if self.processed_df is None:
            self.preprocess()

        dates = sorted(self.processed_df["date"].unique())

        if train_end is None or test_start is None:
            split_idx = int(len(dates) * 0.8)
            train_end = train_end or dates[split_idx]
            test_start = test_start or dates[split_idx + 1] if split_idx + 1 < len(dates) else dates[split_idx]

        train_df = data_split(self.processed_df, self.start, train_end)
        test_df = data_split(self.processed_df, test_start, self.end)

        print(f"[FinSight] Train: {len(train_df)} rows ({self.start} → {train_end})")
        print(f"[FinSight] Test:  {len(test_df)} rows ({test_start} → {self.end})")
        return train_df, test_df

    @property
    def stock_dim(self) -> int:
        """Number of unique stocks."""
        if self.processed_df is not None:
            return len(self.processed_df.tic.unique())
        return len(self.tickers)

    @property
    def state_space(self) -> int:
        """Observation space dimension for FinRL env."""
        return 1 + 2 * self.stock_dim + len(self.indicators) * self.stock_dim

    def get_env_kwargs(self, initial_amount: int = 1_000_000, hmax: int = 100) -> dict:
        """Get keyword arguments for FinRL's StockTradingEnv."""
        return {
            "stock_dim": self.stock_dim,
            "hmax": hmax,
            "initial_amount": initial_amount,
            "num_stock_shares": [0] * self.stock_dim,
            "buy_cost_pct": [0.001] * self.stock_dim,
            "sell_cost_pct": [0.001] * self.stock_dim,
            "state_space": self.state_space,
            "action_space": self.stock_dim,
            "tech_indicator_list": self.indicators,
            "reward_scaling": 1e-4,
        }
