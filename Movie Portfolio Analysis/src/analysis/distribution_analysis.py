from __future__ import annotations

import numpy as np
import pandas as pd

from src.config.settings import NUMERIC_ANALYSIS_FIELDS


def _distribution_shape(skewness: float) -> str:
    if skewness >= 1.0:
        return "Strong right skew"
    if skewness >= 0.3:
        return "Moderate right skew"
    if skewness <= -1.0:
        return "Strong left skew"
    if skewness <= -0.3:
        return "Moderate left skew"
    return "Approximately symmetric"


def _tail_share(values: pd.Series, top_quantile: float = 0.95) -> float:
    if values.empty:
        return 0.0
    threshold = float(values.quantile(top_quantile))
    denom = float(values.abs().sum())
    if denom == 0:
        return 0.0
    return float(values[values >= threshold].abs().sum() / denom * 100)


def _long_tail_concentration(movies_filtered: pd.DataFrame, fields: list[str]) -> pd.DataFrame:
    rows = []
    for field in fields:
        if field not in movies_filtered.columns:
            continue
        values = pd.to_numeric(movies_filtered[field], errors="coerce").dropna()
        if values.empty:
            continue
        ordered = values.sort_values(ascending=False)
        n = len(ordered)
        total = float(ordered.sum())
        if total == 0:
            top_1_share = top_5_share = top_10_share = 0.0
        else:
            top_1_share = float(ordered.head(max(int(np.ceil(n * 0.01)), 1)).sum() / total * 100)
            top_5_share = float(ordered.head(max(int(np.ceil(n * 0.05)), 1)).sum() / total * 100)
            top_10_share = float(ordered.head(max(int(np.ceil(n * 0.10)), 1)).sum() / total * 100)
        rows.append(
            {
                "metric": field,
                "top_1pct_share_pct": round(top_1_share, 3),
                "top_5pct_share_pct": round(top_5_share, 3),
                "top_10pct_share_pct": round(top_10_share, 3),
            }
        )
    return pd.DataFrame(rows).sort_values("top_1pct_share_pct", ascending=False).reset_index(drop=True)


def run_distribution_analysis(movies_filtered: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rows = []
    for field in NUMERIC_ANALYSIS_FIELDS:
        if field not in movies_filtered.columns:
            continue
        values = pd.to_numeric(movies_filtered[field], errors="coerce").dropna()
        if values.empty:
            continue

        mean_val = float(values.mean())
        median_val = float(values.median())
        std_val = float(values.std(ddof=1)) if len(values) > 1 else 0.0
        skewness = float(values.skew()) if len(values) > 2 else 0.0
        p05 = float(values.quantile(0.05))
        p95 = float(values.quantile(0.95))

        rows.append(
            {
                "metric": field,
                "count": int(values.size),
                "mean": mean_val,
                "median": median_val,
                "std": std_val,
                "cv": 0.0 if mean_val == 0 else abs(std_val / mean_val),
                "p05": p05,
                "p25": float(values.quantile(0.25)),
                "p75": float(values.quantile(0.75)),
                "p95": p95,
                "spread_p95_p05": p95 - p05,
                "p95_to_median_ratio": np.nan if median_val == 0 else p95 / median_val,
                "mean_median_gap_pct": 0.0 if mean_val == 0 else (mean_val - median_val) / abs(mean_val) * 100,
                "top_5pct_abs_value_share_pct": _tail_share(values, top_quantile=0.95),
                "skewness": skewness,
                "distribution_shape": _distribution_shape(skewness),
            }
        )

    distribution_profile = pd.DataFrame(rows).sort_values("spread_p95_p05", ascending=False).reset_index(drop=True)

    budget_band_distribution = (
        movies_filtered.groupby("budget_band", as_index=False, observed=True)
        .agg(
            movie_count=("movie_id", "nunique"),
            median_roi=("roi", "median"),
            p25_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
            p75_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
        )
        .sort_values("movie_count", ascending=False)
        .reset_index(drop=True)
    )
    if not budget_band_distribution.empty:
        budget_band_distribution["share_pct"] = (
            budget_band_distribution["movie_count"] / budget_band_distribution["movie_count"].sum() * 100
        ).round(3)

    confidence_tier_distribution = (
        movies_filtered.groupby("audience_confidence_tier", as_index=False, observed=True)
        .agg(movie_count=("movie_id", "nunique"))
        .sort_values("movie_count", ascending=False)
        .reset_index(drop=True)
    )
    if not confidence_tier_distribution.empty:
        confidence_tier_distribution["share_pct"] = (
            confidence_tier_distribution["movie_count"] / confidence_tier_distribution["movie_count"].sum() * 100
        ).round(3)

    release_decade_distribution = (
        movies_filtered.dropna(subset=["release_decade"])
        .groupby("release_decade", as_index=False)
        .agg(
            movie_count=("movie_id", "nunique"),
            median_revenue=("revenue_clean", "median"),
            median_weighted_rating=("weighted_rating", "median"),
        )
        .sort_values("release_decade")
        .reset_index(drop=True)
    )
    if not release_decade_distribution.empty:
        release_decade_distribution["share_pct"] = (
            release_decade_distribution["movie_count"] / release_decade_distribution["movie_count"].sum() * 100
        ).round(3)

    long_tail_concentration = _long_tail_concentration(
        movies_filtered,
        fields=["revenue_clean", "profit", "roi", "vote_count_clean", "popularity_clean"],
    )

    return {
        "distribution_profile": distribution_profile,
        "budget_band_distribution": budget_band_distribution,
        "confidence_tier_distribution": confidence_tier_distribution,
        "release_decade_distribution": release_decade_distribution,
        "long_tail_concentration": long_tail_concentration,
    }
