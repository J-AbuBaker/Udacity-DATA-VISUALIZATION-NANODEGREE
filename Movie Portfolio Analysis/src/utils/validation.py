from __future__ import annotations

from typing import Iterable

import pandas as pd


def missing_columns(df: pd.DataFrame, required: Iterable[str]) -> list[str]:
    return [column for column in required if column not in df.columns]


def assert_required_columns(table_name: str, df: pd.DataFrame, required: Iterable[str]) -> None:
    missing = missing_columns(df, required)
    if missing:
        raise ValueError(f"{table_name} is missing required columns: {missing}")


def safe_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def pct(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return float((numerator / denominator) * 100)
