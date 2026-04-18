from __future__ import annotations

import numpy as np
import pandas as pd


def _safe_correlation(df: pd.DataFrame, x_col: str, y_col: str, method: str = "spearman") -> float:
    subset = df[[x_col, y_col]].dropna()
    if len(subset) < 3:
        return float("nan")
    if method == "spearman":
        ranked_x = subset[x_col].rank(method="average")
        ranked_y = subset[y_col].rank(method="average")
        return float(ranked_x.corr(ranked_y, method="pearson"))
    return float(subset[x_col].corr(subset[y_col], method=method))


def _segment_relationships(movies_filtered: pd.DataFrame) -> pd.DataFrame:
    if "budget_band" not in movies_filtered.columns:
        return pd.DataFrame(
            columns=[
                "segment",
                "movie_count",
                "budget_vs_revenue_spearman",
                "rating_vs_revenue_spearman",
                "confidence_vs_revenue_spearman",
            ]
        )

    rows = []
    for segment, group in movies_filtered.groupby("budget_band", observed=True):
        rows.append(
            {
                "segment": str(segment),
                "movie_count": int(group["movie_id"].nunique()),
                "budget_vs_revenue_spearman": _safe_correlation(group, "budget_clean", "revenue_clean"),
                "rating_vs_revenue_spearman": _safe_correlation(group, "weighted_rating", "revenue_clean"),
                "confidence_vs_revenue_spearman": _safe_correlation(group, "audience_confidence", "revenue_clean"),
            }
        )
    return pd.DataFrame(rows).sort_values("movie_count", ascending=False).reset_index(drop=True)


def run_relationship_analysis(movies_filtered: pd.DataFrame) -> dict[str, pd.DataFrame]:
    corr_cols = [
        "budget_clean",
        "revenue_clean",
        "runtime_clean",
        "vote_average_clean",
        "vote_count_clean",
        "popularity_clean",
        "weighted_rating",
        "audience_confidence",
        "roi",
    ]
    available_corr_cols = [col for col in corr_cols if col in movies_filtered.columns]
    corr_input = movies_filtered[available_corr_cols].apply(pd.to_numeric, errors="coerce")
    ranked_corr_input = corr_input.rank(method="average")
    correlation_matrix = ranked_corr_input.corr(method="pearson", min_periods=150)

    relationship_defs = [
        ("Budget vs Revenue", "budget_clean", "revenue_clean"),
        ("Weighted Rating vs Revenue", "weighted_rating", "revenue_clean"),
        ("Audience Confidence vs Revenue", "audience_confidence", "revenue_clean"),
        ("Vote Count vs Revenue", "vote_count_clean", "revenue_clean"),
        ("Popularity vs Revenue", "popularity_clean", "revenue_clean"),
        ("Runtime vs Weighted Rating", "runtime_clean", "weighted_rating"),
    ]
    relationship_rows = []
    for label, x_col, y_col in relationship_defs:
        if x_col not in movies_filtered.columns or y_col not in movies_filtered.columns:
            continue
        subset = movies_filtered[[x_col, y_col]].dropna()
        relationship_rows.append(
            {
                "relationship": label,
                "metric": "spearman_r",
                "value": _safe_correlation(movies_filtered, x_col, y_col),
                "sample_size": int(len(subset)),
            }
        )
    relationship_strength = pd.DataFrame(relationship_rows)

    decile_input = movies_filtered[["weighted_rating", "revenue_clean", "movie_id"]].dropna().copy()
    if decile_input.empty:
        rating_decile_profile = pd.DataFrame(
            columns=["rating_decile", "movie_count", "median_revenue", "avg_revenue", "p25_revenue", "p75_revenue", "decile_rank"]
        )
    else:
        decile_input["rating_decile"] = pd.qcut(
            decile_input["weighted_rating"],
            q=10,
            labels=[f"D{i}" for i in range(1, 11)],
            duplicates="drop",
        )
        rating_decile_profile = (
            decile_input.groupby("rating_decile", observed=True, as_index=False)
            .agg(
                movie_count=("movie_id", "nunique"),
                median_revenue=("revenue_clean", "median"),
                avg_revenue=("revenue_clean", "mean"),
                p25_revenue=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                p75_revenue=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
            )
            .reset_index(drop=True)
        )
        rating_decile_profile["decile_rank"] = range(1, len(rating_decile_profile) + 1)

    budget_revenue = movies_filtered[["budget_clean", "revenue_clean"]].dropna().copy()
    if len(budget_revenue) >= 3:
        x = np.log10(budget_revenue["budget_clean"].clip(lower=1))
        y = np.log10(budget_revenue["revenue_clean"].clip(lower=1))
        slope, intercept = np.polyfit(x, y, 1)
        y_hat = slope * x + intercept
        sse = float(np.square(y - y_hat).sum())
        sst = float(np.square(y - y.mean()).sum())
        r_squared = float(1 - (sse / sst)) if sst != 0 else float("nan")
        fit_summary = pd.DataFrame(
            [
                {
                    "model": "log10(revenue) ~ log10(budget)",
                    "slope": float(slope),
                    "intercept": float(intercept),
                    "r_squared": r_squared,
                    "sample_size": int(len(budget_revenue)),
                }
            ]
        )
    else:
        fit_summary = pd.DataFrame(
            [
                {
                    "model": "log10(revenue) ~ log10(budget)",
                    "slope": np.nan,
                    "intercept": np.nan,
                    "r_squared": np.nan,
                    "sample_size": int(len(budget_revenue)),
                }
            ]
        )

    segment_relationships = _segment_relationships(movies_filtered)

    elasticity_profile = pd.DataFrame(columns=["budget_decile", "movie_count", "median_budget", "median_revenue", "median_roi", "decile_rank"])
    elasticity_input = movies_filtered[["movie_id", "budget_clean", "revenue_clean", "roi"]].dropna().copy()
    if not elasticity_input.empty:
        elasticity_input["budget_decile"] = pd.qcut(
            elasticity_input["budget_clean"],
            q=10,
            labels=[f"D{i}" for i in range(1, 11)],
            duplicates="drop",
        )
        elasticity_profile = (
            elasticity_input.groupby("budget_decile", observed=True, as_index=False)
            .agg(
                movie_count=("movie_id", "nunique"),
                median_budget=("budget_clean", "median"),
                median_revenue=("revenue_clean", "median"),
                median_roi=("roi", "median"),
            )
            .reset_index(drop=True)
        )
        elasticity_profile["decile_rank"] = range(1, len(elasticity_profile) + 1)

    return {
        "correlation_matrix": correlation_matrix,
        "relationship_strength": relationship_strength,
        "rating_decile_profile": rating_decile_profile,
        "budget_revenue_fit": fit_summary,
        "segment_relationships": segment_relationships,
        "budget_elasticity_profile": elasticity_profile,
    }
