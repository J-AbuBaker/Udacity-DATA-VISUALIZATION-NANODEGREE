from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

import numpy as np
import pandas as pd

from src.config.settings import CRITICAL_FIELDS, NUMERIC_ANALYSIS_FIELDS
from src.data.joins import build_join_integrity_table
from src.utils.validation import pct

_SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def _safe_col(df: pd.DataFrame, column: str, default: float | str | None = np.nan) -> pd.Series:
    if column in df.columns:
        return df[column]
    return pd.Series(default, index=df.index)


def _missingness_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    total = len(df)
    for column in df.columns:
        missing_count = int(df[column].isna().sum())
        missing_pct = round(pct(missing_count, total), 3)
        rows.append(
            {
                "field": column,
                "dtype": str(df[column].dtype),
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "non_missing_count": int(total - missing_count),
                "completeness_pct": round(100 - missing_pct, 3),
            }
        )
    return pd.DataFrame(rows).sort_values("missing_pct", ascending=False).reset_index(drop=True)


def _missingness_bucket_distribution(missingness_df: pd.DataFrame) -> pd.DataFrame:
    bucketed = missingness_df.copy()
    bucketed["missingness_band"] = pd.cut(
        bucketed["missing_pct"],
        bins=[-0.001, 0.001, 1, 5, 15, 30, 50, 101],
        labels=[
            "No Missingness",
            "Trace (0-1%)",
            "Low (1-5%)",
            "Moderate (5-15%)",
            "Elevated (15-30%)",
            "High (30-50%)",
            "Critical (>50%)",
        ],
        include_lowest=True,
    )
    dist = (
        bucketed.groupby("missingness_band", observed=True, as_index=False)
        .agg(field_count=("field", "count"))
        .sort_values("field_count", ascending=False)
        .reset_index(drop=True)
    )
    dist["field_share_pct"] = (dist["field_count"] / dist["field_count"].sum() * 100).round(3)
    return dist


def _co_missingness_matrix(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    selected = [col for col in columns if col in df.columns]
    if len(selected) < 2:
        return pd.DataFrame()

    missing_flags = df[selected].isna().astype(float)
    matrix = pd.DataFrame(index=selected, columns=selected, dtype=float)
    for left in selected:
        for right in selected:
            matrix.loc[left, right] = round(float((missing_flags[left] * missing_flags[right]).mean() * 100), 3)
    matrix.index.name = "field"
    return matrix


def _co_missingness_pairs(co_missing_matrix: pd.DataFrame) -> pd.DataFrame:
    if co_missing_matrix.empty:
        return pd.DataFrame(columns=["field_a", "field_b", "co_missing_pct"])

    pairs: list[dict[str, float | str]] = []
    labels = list(co_missing_matrix.index)
    for idx, field_a in enumerate(labels):
        for field_b in labels[idx + 1 :]:
            pairs.append(
                {
                    "field_a": field_a,
                    "field_b": field_b,
                    "co_missing_pct": float(co_missing_matrix.loc[field_a, field_b]),
                }
            )
    return pd.DataFrame(pairs).sort_values("co_missing_pct", ascending=False).reset_index(drop=True)


def _missingness_by_release_decade(df: pd.DataFrame) -> pd.DataFrame:
    if "release_decade" not in df.columns:
        return pd.DataFrame()

    fields = [f for f in CRITICAL_FIELDS if f in df.columns]
    if not fields:
        return pd.DataFrame()

    frame = df.dropna(subset=["release_decade"]).copy()
    if frame.empty:
        return pd.DataFrame()

    rows = []
    for decade, group in frame.groupby("release_decade"):
        row: dict[str, float | int] = {"release_decade": int(decade), "movie_count": int(len(group))}
        for field in fields:
            row[f"{field}_missing_pct"] = round(float(group[field].isna().mean() * 100), 3)
        row["avg_critical_missing_pct"] = round(
            float(np.mean([row[f"{field}_missing_pct"] for field in fields])),
            3,
        )
        rows.append(row)
    return pd.DataFrame(rows).sort_values("release_decade").reset_index(drop=True)


def _validation_checks(movies_df: pd.DataFrame) -> pd.DataFrame:
    total = len(movies_df)
    release_raw = _safe_col(movies_df, "release_date")
    release_parsed = _safe_col(movies_df, "release_date_parsed")
    vote_average = pd.to_numeric(_safe_col(movies_df, "vote_average_raw_numeric"), errors="coerce")
    vote_count = pd.to_numeric(_safe_col(movies_df, "vote_count_raw_numeric"), errors="coerce")
    runtime = pd.to_numeric(_safe_col(movies_df, "runtime_raw_numeric"), errors="coerce")
    budget = pd.to_numeric(_safe_col(movies_df, "budget_raw_numeric"), errors="coerce")
    revenue = pd.to_numeric(_safe_col(movies_df, "revenue_raw_numeric"), errors="coerce")

    duplicate_ids = int(movies_df.duplicated(subset=["movie_id"], keep=False).sum()) if "movie_id" in movies_df.columns else 0
    invalid_release_dates = int((release_raw.notna() & release_parsed.isna()).sum())
    now_utc_naive = pd.Timestamp(datetime.now(timezone.utc).replace(tzinfo=None))
    release_parsed = pd.to_datetime(release_parsed, errors="coerce")
    future_release_dates = int((release_parsed > now_utc_naive).fillna(False).sum())
    invalid_vote_average = int((~vote_average.between(0, 10, inclusive="both")).fillna(False).sum())
    negative_vote_count = int((vote_count < 0).fillna(False).sum())
    non_positive_budget = int((budget.fillna(0) <= 0).sum())
    non_positive_revenue = int((revenue.fillna(0) <= 0).sum())
    implausible_short_runtime = int(((runtime > 0) & (runtime < 40)).fillna(False).sum())
    implausible_long_runtime = int((runtime > 240).fillna(False).sum())
    high_votes_no_revenue = int(((vote_count >= 2000) & (revenue.fillna(0) <= 0)).fillna(False).sum())

    rows = [
        {
            "check_name": "duplicate_movie_ids",
            "check_group": "Uniqueness",
            "severity": "critical",
            "issue_count": duplicate_ids,
            "issue_pct": round(pct(duplicate_ids, total), 3),
            "details": "Duplicate movie IDs create counting and join ambiguity.",
        },
        {
            "check_name": "invalid_release_dates",
            "check_group": "Timeliness",
            "severity": "high",
            "issue_count": invalid_release_dates,
            "issue_pct": round(pct(invalid_release_dates, total), 3),
            "details": "Rows with non-empty release date text that failed parsing.",
        },
        {
            "check_name": "future_release_dates",
            "check_group": "Timeliness",
            "severity": "medium",
            "issue_count": future_release_dates,
            "issue_pct": round(pct(future_release_dates, total), 3),
            "details": "Future-dated releases may reflect pre-release metadata in mixed-state records.",
        },
        {
            "check_name": "invalid_vote_average_range",
            "check_group": "Validity",
            "severity": "high",
            "issue_count": invalid_vote_average,
            "issue_pct": round(pct(invalid_vote_average, total), 3),
            "details": "Vote average falls outside valid [0, 10] boundaries.",
        },
        {
            "check_name": "negative_vote_count",
            "check_group": "Validity",
            "severity": "high",
            "issue_count": negative_vote_count,
            "issue_pct": round(pct(negative_vote_count, total), 3),
            "details": "Vote count should never be negative.",
        },
        {
            "check_name": "non_positive_budget",
            "check_group": "Completeness",
            "severity": "medium",
            "issue_count": non_positive_budget,
            "issue_pct": round(pct(non_positive_budget, total), 3),
            "details": "Budget is missing or non-positive.",
        },
        {
            "check_name": "non_positive_revenue",
            "check_group": "Completeness",
            "severity": "medium",
            "issue_count": non_positive_revenue,
            "issue_pct": round(pct(non_positive_revenue, total), 3),
            "details": "Revenue is missing or non-positive.",
        },
        {
            "check_name": "implausible_short_runtime",
            "check_group": "Plausibility",
            "severity": "low",
            "issue_count": implausible_short_runtime,
            "issue_pct": round(pct(implausible_short_runtime, total), 3),
            "details": "Runtime under 40 minutes may indicate short-form content in feature dataset.",
        },
        {
            "check_name": "implausible_long_runtime",
            "check_group": "Plausibility",
            "severity": "low",
            "issue_count": implausible_long_runtime,
            "issue_pct": round(pct(implausible_long_runtime, total), 3),
            "details": "Runtime above 240 minutes should be quality-checked for data entry drift.",
        },
        {
            "check_name": "high_votes_with_non_positive_revenue",
            "check_group": "Cross-Field Logic",
            "severity": "medium",
            "issue_count": high_votes_no_revenue,
            "issue_pct": round(pct(high_votes_no_revenue, total), 3),
            "details": "High audience activity with non-positive revenue can signal reporting incompleteness.",
        },
    ]

    checks = pd.DataFrame(rows)
    checks["status"] = checks["issue_count"].map(lambda x: "PASS" if x == 0 else "FAIL")
    checks["severity_rank"] = checks["severity"].map(_SEVERITY_ORDER)
    checks = checks.sort_values(["severity_rank", "issue_pct"], ascending=[True, False]).reset_index(drop=True)
    return checks.drop(columns=["severity_rank"])


def _data_validity_issues(validation_checks: pd.DataFrame) -> pd.DataFrame:
    issues = validation_checks[validation_checks["issue_count"] > 0].copy()
    if issues.empty:
        return pd.DataFrame(columns=["priority_rank", "check_name", "check_group", "severity", "issue_count", "issue_pct", "details"])
    issues["priority_rank"] = (
        issues["severity"].map(_SEVERITY_ORDER).astype(float) * 1000 - issues["issue_pct"]
    )
    issues = issues.sort_values("priority_rank").reset_index(drop=True)
    issues["priority_rank"] = range(1, len(issues) + 1)
    return issues[
        ["priority_rank", "check_name", "check_group", "severity", "issue_count", "issue_pct", "details"]
    ]


def _duplicate_summary(movies_df: pd.DataFrame) -> pd.DataFrame:
    total = len(movies_df)
    if total == 0:
        return pd.DataFrame(
            [
                {
                    "duplicate_check": "Duplicate Movie IDs",
                    "duplicate_count": 0,
                    "duplicate_pct": 0.0,
                    "detail": "No rows available for duplicate checks.",
                }
            ]
        )

    title = _safe_col(movies_df, "title", default="").fillna("").astype(str).str.strip().str.lower()
    release_year = _safe_col(movies_df, "release_year")
    movie_id_dup = int(movies_df.duplicated(subset=["movie_id"], keep=False).sum()) if "movie_id" in movies_df.columns else 0
    title_year_dup = int(pd.DataFrame({"title": title, "release_year": release_year}).duplicated(keep=False).sum())
    title_only_dup = int(title.duplicated(keep=False).sum())

    return pd.DataFrame(
        [
            {
                "duplicate_check": "Duplicate Movie IDs",
                "duplicate_count": movie_id_dup,
                "duplicate_pct": round(pct(movie_id_dup, total), 3),
                "detail": "Exact duplicates on the primary movie identifier.",
            },
            {
                "duplicate_check": "Potential Duplicate Titles in Same Year",
                "duplicate_count": title_year_dup,
                "duplicate_pct": round(pct(title_year_dup, total), 3),
                "detail": "Possible duplicate entities based on normalized title and release year.",
            },
            {
                "duplicate_check": "Repeated Titles Across Years",
                "duplicate_count": title_only_dup,
                "duplicate_pct": round(pct(title_only_dup, total), 3),
                "detail": "Title reuse (sequels/remakes) that can blur entity-level analysis without keys.",
            },
        ]
    )


def _outlier_diagnostics(movies_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for field in NUMERIC_ANALYSIS_FIELDS:
        if field not in movies_df.columns:
            continue
        values = pd.to_numeric(movies_df[field], errors="coerce").dropna()
        if values.empty:
            continue

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1
        low = q1 - 1.5 * iqr
        high = q3 + 1.5 * iqr
        outlier_mask = (values < low) | (values > high) if iqr > 0 else pd.Series(False, index=values.index)
        outlier_count = int(outlier_mask.sum())
        outlier_pct = float(outlier_mask.mean() * 100) if len(values) else 0.0

        total_abs = float(values.abs().sum())
        p99 = float(values.quantile(0.99))
        top_tail_share = 0.0
        if total_abs > 0:
            top_tail_share = float(values[values >= p99].abs().sum() / total_abs * 100)

        trimmed = values[~outlier_mask]
        trimmed_mean = float(trimmed.mean()) if not trimmed.empty else float(values.mean())
        mean_val = float(values.mean())
        mean_impact_pct = 0.0 if mean_val == 0 else abs((mean_val - trimmed_mean) / mean_val) * 100

        rows.append(
            {
                "metric": field,
                "sample_size": int(values.size),
                "iqr": float(iqr),
                "iqr_low_bound": float(low),
                "iqr_high_bound": float(high),
                "outlier_count": outlier_count,
                "outlier_pct": round(outlier_pct, 3),
                "mean_shift_if_trimmed_pct": round(float(mean_impact_pct), 3),
                "top_1pct_value_share_pct": round(top_tail_share, 3),
            }
        )

    if not rows:
        return pd.DataFrame(columns=["metric", "outlier_count", "outlier_pct"])
    return pd.DataFrame(rows).sort_values(["outlier_pct", "top_1pct_value_share_pct"], ascending=False).reset_index(drop=True)


def _join_cardinality_table(
    movies_df: pd.DataFrame,
    genres_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    countries_df: pd.DataFrame,
    languages_df: pd.DataFrame,
) -> pd.DataFrame:
    movie_ids = movies_df["movie_id"].dropna().astype("int64") if "movie_id" in movies_df.columns else pd.Series(dtype="int64")
    distinct_movies = int(movie_ids.nunique())

    rows = []
    for table_name, child in {
        "genres": genres_df,
        "production_companies": companies_df,
        "production_countries": countries_df,
        "spoken_languages": languages_df,
    }.items():
        child_ids = pd.to_numeric(_safe_col(child, "movie_id"), errors="coerce").dropna().astype("int64")
        if child_ids.empty or distinct_movies == 0:
            rows.append(
                {
                    "dimension_table": table_name,
                    "linked_movies": 0,
                    "unlinked_movies": distinct_movies,
                    "multi_link_movies": 0,
                    "avg_links_per_linked_movie": 0.0,
                    "p95_links_per_movie": 0.0,
                    "max_links_per_movie": 0.0,
                    "multi_link_movie_pct": 0.0,
                }
            )
            continue

        per_movie = child_ids.value_counts()
        linked_movies = int(per_movie.index.nunique())
        unlinked_movies = int(max(distinct_movies - linked_movies, 0))
        multi_link_movies = int((per_movie > 1).sum())
        rows.append(
            {
                "dimension_table": table_name,
                "linked_movies": linked_movies,
                "unlinked_movies": unlinked_movies,
                "multi_link_movies": multi_link_movies,
                "avg_links_per_linked_movie": round(float(per_movie.mean()), 3),
                "p95_links_per_movie": round(float(per_movie.quantile(0.95)), 3),
                "max_links_per_movie": round(float(per_movie.max()), 3),
                "multi_link_movie_pct": round(pct(multi_link_movies, linked_movies), 3),
            }
        )

    return pd.DataFrame(rows).sort_values("multi_link_movie_pct", ascending=False).reset_index(drop=True)


def _population_expectation_gap(movies_df: pd.DataFrame) -> pd.DataFrame:
    rows = [
        {
            "metric": "Released Status Coverage",
            "expected_pct": 95.0,
            "actual_pct": round(float(_safe_col(movies_df, "is_released").mean() * 100), 2),
            "definition": "Share of records with status equal to Released.",
        },
        {
            "metric": "Financial Completeness (Budget and Revenue)",
            "expected_pct": 85.0,
            "actual_pct": round(
                float(
                    (
                        _safe_col(movies_df, "budget_clean").notna()
                        & _safe_col(movies_df, "revenue_clean").notna()
                    ).mean()
                    * 100
                ),
                2,
            ),
            "definition": "Share of movies with both budget and revenue present.",
        },
        {
            "metric": "Audience Coverage (Vote Average and Vote Count)",
            "expected_pct": 90.0,
            "actual_pct": round(
                float(
                    (
                        _safe_col(movies_df, "vote_average_clean").notna()
                        & _safe_col(movies_df, "vote_count_clean").notna()
                    ).mean()
                    * 100
                ),
                2,
            ),
            "definition": "Share of movies with valid audience signal fields.",
        },
        {
            "metric": "Runtime Coverage",
            "expected_pct": 95.0,
            "actual_pct": round(float(_safe_col(movies_df, "runtime_clean").notna().mean() * 100), 2),
            "definition": "Share of movies with positive runtime value.",
        },
    ]

    gap = pd.DataFrame(rows)
    gap["gap_pct_points"] = (gap["actual_pct"] - gap["expected_pct"]).round(2)
    gap["gap_direction"] = gap["gap_pct_points"].map(lambda x: "Above expectation" if x >= 0 else "Below expectation")
    return gap


def _processing_subset_shift(all_movies: pd.DataFrame, filtered_movies: pd.DataFrame) -> pd.DataFrame:
    def _safe_mean(frame: pd.DataFrame, col: str) -> float:
        if frame.empty or col not in frame.columns:
            return 0.0
        return float(pd.to_numeric(frame[col], errors="coerce").mean())

    before_count = len(all_movies)
    after_count = len(filtered_movies)

    metrics = [
        ("Portfolio Size", before_count, after_count),
        ("Released Share", _safe_mean(all_movies, "is_released") * 100, _safe_mean(filtered_movies, "is_released") * 100),
        (
            "Financial Completeness Share",
            float((_safe_col(all_movies, "budget_clean").notna() & _safe_col(all_movies, "revenue_clean").notna()).mean() * 100),
            float((_safe_col(filtered_movies, "budget_clean").notna() & _safe_col(filtered_movies, "revenue_clean").notna()).mean() * 100),
        ),
        ("Average Weighted Rating", _safe_mean(all_movies, "weighted_rating"), _safe_mean(filtered_movies, "weighted_rating")),
        (
            "Median ROI",
            float(pd.to_numeric(_safe_col(all_movies, "roi"), errors="coerce").median(skipna=True)),
            float(pd.to_numeric(_safe_col(filtered_movies, "roi"), errors="coerce").median(skipna=True)),
        ),
        ("Average Vote Count", _safe_mean(all_movies, "vote_count_clean"), _safe_mean(filtered_movies, "vote_count_clean")),
    ]

    rows = []
    for metric, before, after in metrics:
        shift_pct = 0.0 if before == 0 else ((after - before) / abs(before)) * 100
        rows.append(
            {
                "metric": metric,
                "before_filter": round(float(before), 4),
                "after_filter": round(float(after), 4),
                "shift_pct": round(float(shift_pct), 3),
            }
        )

    return pd.DataFrame(rows).sort_values("shift_pct", ascending=False).reset_index(drop=True)


def _representation_imbalance(movies_all: pd.DataFrame, movies_filtered: pd.DataFrame) -> pd.DataFrame:
    dimensions = [
        ("Original Language", "original_language", 10),
        ("Release Decade", "release_decade", 8),
        ("Budget Band", "budget_band", 6),
        ("Audience Confidence Tier", "audience_confidence_tier", 5),
    ]
    rows: list[dict[str, str | float]] = []

    for dim_name, column, top_n in dimensions:
        if column not in movies_all.columns or column not in movies_filtered.columns:
            continue

        all_series = movies_all[column].astype("string").fillna("Unknown").astype(str)
        filtered_series = movies_filtered[column].astype("string").fillna("Unknown").astype(str)

        top_categories = all_series.value_counts().head(top_n).index.tolist()
        all_bucketed = all_series.where(all_series.isin(top_categories), other="Other")
        filtered_bucketed = filtered_series.where(filtered_series.isin(top_categories), other="Other")

        dist_all = all_bucketed.value_counts(normalize=True).mul(100).rename("raw_pct")
        dist_filtered = filtered_bucketed.value_counts(normalize=True).mul(100).rename("filtered_pct")
        merged = pd.concat([dist_all, dist_filtered], axis=1).fillna(0).reset_index()
        merged = merged.rename(columns={merged.columns[0]: "category"})
        merged["gap_pct_points"] = merged["filtered_pct"] - merged["raw_pct"]
        merged["abs_gap_pct_points"] = merged["gap_pct_points"].abs()
        merged["representation_flag"] = merged["gap_pct_points"].map(
            lambda x: "Overrepresented" if x >= 5 else "Underrepresented" if x <= -5 else "Balanced"
        )
        merged["dimension"] = dim_name
        rows.extend(merged.to_dict("records"))

    if not rows:
        return pd.DataFrame(
            columns=[
                "dimension",
                "category",
                "raw_pct",
                "filtered_pct",
                "gap_pct_points",
                "abs_gap_pct_points",
                "representation_flag",
            ]
        )

    cols = ["dimension", "category", "raw_pct", "filtered_pct", "gap_pct_points", "abs_gap_pct_points", "representation_flag"]
    output = pd.DataFrame(rows)[cols]
    output["raw_pct"] = output["raw_pct"].astype(float).round(3)
    output["filtered_pct"] = output["filtered_pct"].astype(float).round(3)
    output["gap_pct_points"] = output["gap_pct_points"].astype(float).round(3)
    output["abs_gap_pct_points"] = output["abs_gap_pct_points"].astype(float).round(3)
    return output.sort_values(["dimension", "abs_gap_pct_points"], ascending=[True, False]).reset_index(drop=True)


def _representation_summary(representation: pd.DataFrame) -> pd.DataFrame:
    if representation.empty:
        return pd.DataFrame(columns=["dimension", "mean_abs_gap_pct_points", "max_abs_gap_pct_points", "imbalanced_categories"])
    summary = (
        representation.groupby("dimension", as_index=False)
        .agg(
            mean_abs_gap_pct_points=("abs_gap_pct_points", "mean"),
            max_abs_gap_pct_points=("abs_gap_pct_points", "max"),
            imbalanced_categories=("representation_flag", lambda s: int((s != "Balanced").sum())),
        )
        .sort_values("max_abs_gap_pct_points", ascending=False)
        .reset_index(drop=True)
    )
    for col in ["mean_abs_gap_pct_points", "max_abs_gap_pct_points"]:
        summary[col] = summary[col].astype(float).round(3)
    return summary


def _quality_scorecard(
    movies_all: pd.DataFrame,
    validation: pd.DataFrame,
    join_integrity: pd.DataFrame,
    representation_summary: pd.DataFrame,
    outlier_diagnostics: pd.DataFrame,
    duplicate_summary: pd.DataFrame,
) -> pd.DataFrame:
    mean_completeness = float(pd.to_numeric(_safe_col(movies_all, "completeness_score"), errors="coerce").mean() * 100)
    severity_weight = validation["severity"].map({"critical": 2.0, "high": 1.5, "medium": 1.0, "low": 0.7})
    weighted_issue_pct = float((validation["issue_pct"] * severity_weight).sum() / severity_weight.sum()) if not validation.empty else 0.0
    validity_score = max(0.0, 100.0 - weighted_issue_pct)
    integrity_score = float(join_integrity["linkage_pct"].mean()) if not join_integrity.empty else 0.0
    uniqueness_penalty = float(duplicate_summary["duplicate_pct"].head(1).sum()) if not duplicate_summary.empty else 0.0
    uniqueness_score = max(0.0, 100.0 - uniqueness_penalty)
    representativeness_penalty = float(representation_summary["mean_abs_gap_pct_points"].mean()) if not representation_summary.empty else 0.0
    representativeness_score = max(0.0, 100.0 - representativeness_penalty * 2.0)
    outlier_penalty = float(outlier_diagnostics["outlier_pct"].mean()) if not outlier_diagnostics.empty else 0.0
    outlier_score = max(0.0, 100.0 - outlier_penalty * 1.3)

    score_rows = [
        {"quality_dimension": "Completeness", "score_pct": mean_completeness, "status_note": "Coverage of critical analytical fields."},
        {"quality_dimension": "Validity", "score_pct": validity_score, "status_note": "Rule-based value plausibility and schema conformance."},
        {"quality_dimension": "Integrity", "score_pct": integrity_score, "status_note": "Join linkage quality across normalized dimensions."},
        {"quality_dimension": "Uniqueness", "score_pct": uniqueness_score, "status_note": "Primary-key and entity duplication exposure."},
        {"quality_dimension": "Representativeness", "score_pct": representativeness_score, "status_note": "Sample balance versus raw population structure."},
        {"quality_dimension": "Outlier Stability", "score_pct": outlier_score, "status_note": "Sensitivity to heavy tails and extreme values."},
    ]
    scorecard = pd.DataFrame(score_rows)
    scorecard["score_pct"] = scorecard["score_pct"].round(2)
    scorecard["health_band"] = scorecard["score_pct"].map(
        lambda x: "Strong" if x >= 90 else "Acceptable" if x >= 75 else "Watchlist"
    )

    overall = round(float(scorecard["score_pct"].mean()), 2)
    overall_row = pd.DataFrame(
        [
            {
                "quality_dimension": "Overall Data Credibility",
                "score_pct": overall,
                "status_note": "Composite average across quality dimensions.",
                "health_band": "Strong" if overall >= 90 else "Acceptable" if overall >= 75 else "Watchlist",
            }
        ]
    )
    return pd.concat([scorecard, overall_row], ignore_index=True)


def _credibility_risk_register(
    validation: pd.DataFrame,
    population_gap: pd.DataFrame,
    subset_shift: pd.DataFrame,
    join_integrity: pd.DataFrame,
    representation_summary: pd.DataFrame,
    outlier_diagnostics: pd.DataFrame,
) -> pd.DataFrame:
    rows: list[dict[str, str | float]] = []

    financial_gap = population_gap[population_gap["metric"].str.contains("Financial", na=False)]
    if not financial_gap.empty:
        gap_value = float(financial_gap.iloc[0]["gap_pct_points"])
        rows.append(
            {
                "risk_name": "Financial Coverage Gap",
                "evidence_metric": "Financial completeness versus expectation",
                "current_value": round(gap_value, 2),
                "severity": "high" if gap_value <= -20 else "medium" if gap_value <= -10 else "low",
                "business_impact": "ROI and profitability estimates can be biased toward better-documented titles.",
                "recommended_action": "Flag financial-incomplete records and publish confidence caveats in all return metrics.",
            }
        )

    high_severity_issues = validation[validation["severity"].isin(["critical", "high"])]
    if not high_severity_issues.empty:
        issue_rate = float(high_severity_issues["issue_pct"].sum())
        rows.append(
            {
                "risk_name": "High-Severity Validation Burden",
                "evidence_metric": "Aggregate issue rate for critical/high checks",
                "current_value": round(issue_rate, 2),
                "severity": "high" if issue_rate >= 10 else "medium" if issue_rate >= 3 else "low",
                "business_impact": "Inconsistent values may distort trend and segment comparisons.",
                "recommended_action": "Prioritize remediation backlog by severity and rerun diagnostics on each batch update.",
            }
        )

    if not subset_shift.empty:
        portfolio_shift = subset_shift[subset_shift["metric"] == "Portfolio Size"]
        if not portfolio_shift.empty:
            shift_value = float(portfolio_shift.iloc[0]["shift_pct"])
            rows.append(
                {
                    "risk_name": "Filter-Induced Representativeness Shift",
                    "evidence_metric": "Portfolio size change after governance filters",
                    "current_value": round(shift_value, 2),
                    "severity": "high" if abs(shift_value) >= 60 else "medium" if abs(shift_value) >= 30 else "low",
                    "business_impact": "Recommendations may under-represent long-tail titles excluded by quality filters.",
                    "recommended_action": "Maintain dual reporting: decision-grade core plus exploratory long-tail appendix.",
                }
            )

    if not join_integrity.empty:
        orphan_max = float(join_integrity["orphan_pct"].max())
        rows.append(
            {
                "risk_name": "Dimension Join Orphan Risk",
                "evidence_metric": "Maximum orphan rate across child tables",
                "current_value": round(orphan_max, 2),
                "severity": "high" if orphan_max >= 10 else "medium" if orphan_max >= 2 else "low",
                "business_impact": "Segment-level attribution may exclude records with missing links.",
                "recommended_action": "Backfill unmatched keys and monitor orphan rate as an operating KPI.",
            }
        )

    if not representation_summary.empty:
        max_gap = float(representation_summary["max_abs_gap_pct_points"].max())
        rows.append(
            {
                "risk_name": "Sample Imbalance Risk",
                "evidence_metric": "Largest category share divergence between raw and filtered",
                "current_value": round(max_gap, 2),
                "severity": "high" if max_gap >= 15 else "medium" if max_gap >= 8 else "low",
                "business_impact": "Overrepresented segments may dominate policy decisions disproportionately.",
                "recommended_action": "Introduce stratified readouts and monitor imbalance score by dimension.",
            }
        )

    if not outlier_diagnostics.empty:
        top_outlier = outlier_diagnostics.iloc[0]
        outlier_pct = float(top_outlier["outlier_pct"])
        rows.append(
            {
                "risk_name": "Outlier Dominance in Core Metrics",
                "evidence_metric": f"Highest outlier burden metric: {top_outlier['metric']}",
                "current_value": round(outlier_pct, 2),
                "severity": "high" if outlier_pct >= 12 else "medium" if outlier_pct >= 6 else "low",
                "business_impact": "A small extreme tail can dominate means and inflate projected upside.",
                "recommended_action": "Use median and percentile guardrails in executive KPIs and forecasts.",
            }
        )

    if not rows:
        return pd.DataFrame(
            columns=[
                "priority_rank",
                "risk_name",
                "evidence_metric",
                "current_value",
                "severity",
                "business_impact",
                "recommended_action",
            ]
        )

    risk_register = pd.DataFrame(rows)
    risk_register["severity_rank"] = risk_register["severity"].map(_SEVERITY_ORDER)
    risk_register["priority_score"] = risk_register["severity_rank"] * 1000 - risk_register["current_value"].abs()
    risk_register = risk_register.sort_values("priority_score").reset_index(drop=True)
    risk_register["priority_rank"] = range(1, len(risk_register) + 1)
    return risk_register[
        ["priority_rank", "risk_name", "evidence_metric", "current_value", "severity", "business_impact", "recommended_action"]
    ]


def run_data_quality_analysis(
    movies_all: pd.DataFrame,
    movies_filtered: pd.DataFrame,
    genres_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    countries_df: pd.DataFrame,
    languages_df: pd.DataFrame,
) -> dict[str, pd.DataFrame | dict[str, float]]:
    missingness = _missingness_table(movies_all)
    missingness_bucket = _missingness_bucket_distribution(missingness)
    co_missingness_matrix = _co_missingness_matrix(movies_all, CRITICAL_FIELDS)
    co_missingness_pairs = _co_missingness_pairs(co_missingness_matrix)
    missingness_by_decade = _missingness_by_release_decade(movies_all)

    validation = _validation_checks(movies_all)
    validity_issues = _data_validity_issues(validation)
    duplicates = _duplicate_summary(movies_all)
    outlier_diagnostics = _outlier_diagnostics(movies_all)

    join_integrity = build_join_integrity_table(movies_all, genres_df, companies_df, countries_df, languages_df)
    join_cardinality = _join_cardinality_table(movies_all, genres_df, companies_df, countries_df, languages_df)

    population_gap = _population_expectation_gap(movies_all)
    subset_shift = _processing_subset_shift(movies_all, movies_filtered)
    representation = _representation_imbalance(movies_all, movies_filtered)
    representation_summary = _representation_summary(representation)

    completeness_band = (
        movies_all.groupby("completeness_band", as_index=False, observed=True)
        .agg(movie_count=("movie_id", "nunique"))
        .sort_values("movie_count", ascending=False)
        .reset_index(drop=True)
    )
    completeness_band["share_pct"] = (completeness_band["movie_count"] / completeness_band["movie_count"].sum() * 100).round(3)

    quality_scorecard = _quality_scorecard(
        movies_all=movies_all,
        validation=validation,
        join_integrity=join_integrity,
        representation_summary=representation_summary,
        outlier_diagnostics=outlier_diagnostics,
        duplicate_summary=duplicates,
    )
    credibility_risk_register = _credibility_risk_register(
        validation=validation,
        population_gap=population_gap,
        subset_shift=subset_shift,
        join_integrity=join_integrity,
        representation_summary=representation_summary,
        outlier_diagnostics=outlier_diagnostics,
    )

    high_risk_issues = int(validation[(validation["severity"].isin(["critical", "high"])) & (validation["issue_count"] > 0)].shape[0])
    max_rep_gap = float(representation_summary["max_abs_gap_pct_points"].max()) if not representation_summary.empty else 0.0
    overall_quality_row = quality_scorecard[quality_scorecard["quality_dimension"] == "Overall Data Credibility"]
    overall_quality_score = float(overall_quality_row["score_pct"].iloc[0]) if not overall_quality_row.empty else 0.0

    summary_metrics = {
        "rows_total": float(len(movies_all)),
        "rows_filtered": float(len(movies_filtered)),
        "filter_pass_rate_pct": round(float((len(movies_filtered) / len(movies_all) * 100) if len(movies_all) else 0.0), 2),
        "mean_completeness_score": round(float(pd.to_numeric(_safe_col(movies_all, "completeness_score"), errors="coerce").mean()), 4),
        "invalid_release_dates": float(validation.loc[validation["check_name"] == "invalid_release_dates", "issue_count"].iloc[0]),
        "high_risk_validation_checks": float(high_risk_issues),
        "max_representation_gap_pct_points": round(max_rep_gap, 3),
        "overall_quality_score_pct": round(overall_quality_score, 2),
    }

    return {
        "missingness": missingness,
        "missingness_band_distribution": missingness_bucket,
        "critical_co_missingness_matrix": co_missingness_matrix,
        "critical_co_missingness_pairs": co_missingness_pairs,
        "missingness_by_release_decade": missingness_by_decade,
        "validation_checks": validation,
        "data_validity_issues": validity_issues,
        "duplicate_summary": duplicates,
        "outlier_diagnostics": outlier_diagnostics,
        "join_integrity": join_integrity,
        "join_cardinality": join_cardinality,
        "population_expectation_gap": population_gap,
        "processing_subset_shift": subset_shift,
        "representation_imbalance": representation,
        "representation_imbalance_summary": representation_summary,
        "quality_scorecard": quality_scorecard,
        "credibility_risk_register": credibility_risk_register,
        "completeness_band_distribution": completeness_band,
        "summary_metrics": summary_metrics,
    }
