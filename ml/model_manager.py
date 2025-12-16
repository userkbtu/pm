from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import kagglehub
import pandas as pd
from sklearn.linear_model import LogisticRegression

DATASET_ID = "suruchiarora/yahoo-finance-dataset-2018-2023"
MODEL_DIR = Path("data/models")


def download_dataset() -> Path:
    path = kagglehub.dataset_download(DATASET_ID)
    return Path(path)


def load_price_series(symbol: str) -> pd.DataFrame:
    dataset_root = download_dataset()
    target_csv = None
    for csv_path in dataset_root.rglob("*.csv"):
        if csv_path.name.upper() == f"{symbol.upper()}.CSV":
            target_csv = csv_path
            break
    if target_csv:
        df = pd.read_csv(target_csv)
    else:
        xlsx_files = list(dataset_root.glob("*.xlsx"))
        if not xlsx_files:
            raise FileNotFoundError("Dataset files not found after download")
        df = pd.read_excel(xlsx_files[0])
    if "Close" not in df.columns and "Close*" in df.columns:
        df = df.rename(columns={"Close*": "Close"})
    if "Close" not in df.columns:
        raise ValueError("Dataset missing Close column")
    df = df.dropna(subset=["Close"]).reset_index(drop=True)
    return df


def build_features(df: pd.DataFrame, lookback: int = 5) -> Tuple[pd.DataFrame, pd.Series]:
    df = df.copy()
    df["return"] = df["Close"].pct_change()
    for i in range(1, lookback + 1):
        df[f"lag_return_{i}"] = df["return"].shift(i)
    df["target"] = (df["return"].shift(-1) > 0).astype(int)
    feature_cols = [f"lag_return_{i}" for i in range(1, lookback + 1)]
    feature_frame = df.dropna()[feature_cols]
    target = df.dropna()["target"]
    return feature_frame, target


@dataclass
class PriceDirectionModel:
    symbol: str
    model: Optional[LogisticRegression] = None
    feature_cols: Tuple[str, ...] = ()

    @property
    def model_path(self) -> Path:
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        return MODEL_DIR / f"{self.symbol.lower()}_logreg.pkl"

    def load_or_train(self) -> None:
        if self.model_path.exists():
            self._load()
            return
        df = load_price_series(self.symbol)
        X, y = build_features(df)
        if X.empty:
            raise ValueError(f"No training data available for {self.symbol}")
        clf = LogisticRegression(max_iter=500)
        clf.fit(X, y)
        self.model = clf
        self.feature_cols = tuple(X.columns)
        self._save()

    def _save(self) -> None:
        payload = {"model": self.model, "feature_cols": self.feature_cols}
        with open(self.model_path, "wb") as f:
            pickle.dump(payload, f)

    def _load(self) -> None:
        with open(self.model_path, "rb") as f:
            payload = pickle.load(f)
        self.model = payload["model"]
        self.feature_cols = tuple(payload["feature_cols"])

    def predict_proba(self, returns_window) -> Optional[float]:
        if self.model is None:
            self.load_or_train()
        if self.model is None:
            return None
        if len(returns_window) < len(self.feature_cols):
            return None
        latest_features = list(returns_window)[-len(self.feature_cols) :]
        proba = self.model.predict_proba([latest_features])[0][1]
        return float(proba)
