from __future__ import annotations

import numpy as np
import pandas as pd

from src.config.settings import CRITICAL_FIELDS, FilterSettings, ModelingSettings


def compute_weighted_rating(vote_average: pd.Series, vote_count: pd.Series, quantile: float = 0.90) -> pd.Series:
    ratings = pd.to_numeric(vote_average, errors="coerce")
    votes = pd.to_numeric(vote_count, errors="coerce")

    valid_votes = votes[votes.notna() & (votes >= 0)]
    valid_ratings = ratings[ratings.notna() & ratings.between(0, 10, inclusive="both")]

    minimum_votes = float(valid_votes.quantile(quantile)) if not valid_votes.empty else 0.0
    global_rating = float(valid_ratings.mean()) if not valid_ratings.empty else 0.0

    denominator = votes + minimum_votes
    weighted = ((votes / denominator) * ratings) + ((minimum_votes / denominator) * global_rating)
    weighted = weighted.where(votes.notna() & ratings.notna())
    return weighted.clip(lower=0, upper=10)


def _categorize_budget(series: pd.Series) -> pd.Series:
    bins = [-np.inf, 1e6, 1e7, 5e7, 1e8, np.inf]
    labels = ["Micro", "Low", "Mid", "High", "Blockbuster"]
    return pd.cut(series, bins=bins, labels=labels, include_lowest=True).astype("object").fillna("Unknown")


def _categorize_votes(series: pd.Series) -> pd.Series:
    bins = [-np.inf, 100, 1000, 10000, np.inf]
    labels = ["Emerging", "Established", "Popular", "Franchise"]
    return pd.cut(series, bins=bins, labels=labels, include_lowest=True).astype("object").fillna("Unknown")


def add_modeled_features(movies_df: pd.DataFrame, settings: ModelingSettings) -> pd.DataFrame:
    out = movies_df.copy()

    out["profit"] = out["revenue_clean"] - out["budget_clean"]
    out["roi"] = out["profit"] / out["budget_clean"]
    out["roi_pct"] = out["roi"] * 100
    out["profitable_flag"] = out["profit"] > 0

    out["weighted_rating"] = compute_weighted_rating(
        out["vote_average_clean"],
        out["vote_count_clean"],
        quantile=settings.weighted_rating_quantile,
    )

    max_votes = out["vote_count_clean"].max(skipna=True)
    if pd.isna(max_votes) or max_votes <= 0:
        out["vote_confidence"] = np.nan
    else:
        out["vote_confidence"] = np.log1p(out["vote_count_clean"]) / np.log1p(max_votes)
    out["vote_confidence"] = out["vote_confidence"].clip(lower=0, upper=1)

    out["audience_confidence"] = 100 * (
        0.65 * (out["weighted_rating"] / 10).fillna(0)
        + 0.35 * out["vote_confidence"].fillna(0)
    )
    out["audience_confidence_tier"] = pd.cut(
        out["audience_confidence"],
        bins=[-np.inf, 40, 60, 75, np.inf],
        labels=["Low", "Moderate", "High", "Very High"],
    ).astype("object").fillna("Unknown")

    completeness_inputs = [
        "release_date_parsed",
        "budget_clean",
        "revenue_clean",
        "runtime_clean",
        "vote_average_clean",
        "vote_count_clean",
        "popularity_clean",
    ]
    out["critical_non_missing_count"] = out[completeness_inputs].notna().sum(axis=1)
    out["completeness_score"] = out["critical_non_missing_count"] / len(completeness_inputs)
    out["completeness_band"] = pd.cut(
        out["completeness_score"],
        bins=[-np.inf, 0.40, 0.60, 0.80, np.inf],
        labels=["Very Low", "Low", "Moderate", "High"],
    ).astype("object").fillna("Unknown")

    out["budget_band"] = _categorize_budget(out["budget_clean"])
    out["vote_segment"] = _categorize_votes(out["vote_count_clean"])

    for col in ["budget_clean", "revenue_clean", "vote_count_clean", "popularity_clean"]:
        out[f"log_{col}"] = np.log10(out[col].clip(lower=1))

    critical_in_source = [c for c in CRITICAL_FIELDS if c in out.columns]
    out["missing_critical_fields"] = out[critical_in_source].isna().sum(axis=1)
    return out


def apply_analysis_filters(movies_df: pd.DataFrame, settings: FilterSettings) -> pd.DataFrame:
    out = movies_df.copy()

    out["filter_released_pass"] = True if not settings.released_only else out["is_released"].fillna(False)
    out["filter_completeness_pass"] = out["completeness_score"].fillna(0) >= settings.min_completeness_score
    out["filter_votes_pass"] = out["vote_count_clean"].fillna(0) >= settings.min_vote_count
    out["analysis_pass"] = out["filter_released_pass"] & out["filter_completeness_pass"] & out["filter_votes_pass"]

    return out
