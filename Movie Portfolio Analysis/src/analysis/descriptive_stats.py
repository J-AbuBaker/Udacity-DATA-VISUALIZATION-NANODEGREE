from __future__ import annotations

import numpy as np
import pandas as pd

from src.config.settings import NUMERIC_ANALYSIS_FIELDS


def _outlier_rate_iqr(series: pd.Series) -> float:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return 0.0
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return 0.0
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    rate = ((values < low) | (values > high)).mean() * 100
    return float(rate)


def run_descriptive_statistics(movies_filtered: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rows = []
    for field in NUMERIC_ANALYSIS_FIELDS:
        if field not in movies_filtered.columns:
            continue
        values = pd.to_numeric(movies_filtered[field], errors="coerce").dropna()
        if values.empty:
            continue

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))
        median = float(values.median())
        mean = float(values.mean())
        std = float(values.std(ddof=1)) if len(values) > 1 else 0.0
        skew = float(values.skew()) if len(values) > 2 else 0.0

        rows.append(
            {
                "metric": field,
                "count": int(values.size),
                "mean": mean,
                "median": median,
                "std": std,
                "min": float(values.min()),
                "p25": q1,
                "p75": q3,
                "max": float(values.max()),
                "iqr": q3 - q1,
                "skewness": skew,
                "outlier_pct": round(_outlier_rate_iqr(values), 3),
            }
        )

    stats = pd.DataFrame(rows)
    stats["abs_mean_median_gap"] = (stats["mean"] - stats["median"]).abs()
    stats = stats.sort_values("abs_mean_median_gap", ascending=False).reset_index(drop=True)

    outliers = stats[["metric", "outlier_pct", "skewness", "iqr", "std"]].sort_values(
        "outlier_pct", ascending=False
    )

    return {
        "descriptive_statistics": stats,
        "outlier_summary": outliers,
    }
