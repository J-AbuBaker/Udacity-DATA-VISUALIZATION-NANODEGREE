from __future__ import annotations

import pandas as pd

from src.config.settings import ModelingSettings
from src.data.joins import expand_movies_with_dimension


def _rank_dimension(
    expanded_df: pd.DataFrame,
    group_col: str,
    min_movies: int,
    top_n: int,
) -> pd.DataFrame:
    ranked = (
        expanded_df.groupby(group_col, as_index=False)
        .agg(
            movie_count=("movie_id", "nunique"),
            total_revenue=("revenue_clean", "sum"),
            avg_revenue=("revenue_clean", "mean"),
            median_revenue=("revenue_clean", "median"),
            avg_roi=("roi", "mean"),
            median_roi=("roi", "median"),
            avg_weighted_rating=("weighted_rating", "mean"),
            median_weighted_rating=("weighted_rating", "median"),
            avg_audience_confidence=("audience_confidence", "mean"),
        )
        .query("movie_count >= @min_movies")
        .sort_values("avg_revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
    if not ranked.empty:
        total = float(ranked["total_revenue"].sum())
        ranked["revenue_share_within_ranked_pct"] = 0.0 if total == 0 else ranked["total_revenue"] / total * 100
    return ranked


def _contribution_table(expanded_df: pd.DataFrame, group_col: str, top_n: int) -> pd.DataFrame:
    contribution = (
        expanded_df.groupby(group_col, as_index=False)
        .agg(
            movie_count=("movie_id", "nunique"),
            total_revenue=("revenue_clean", "sum"),
        )
        .sort_values("total_revenue", ascending=False)
        .reset_index(drop=True)
    )
    if contribution.empty:
        return contribution
    contribution["revenue_share_pct"] = contribution["total_revenue"] / contribution["total_revenue"].sum() * 100
    contribution["cumulative_share_pct"] = contribution["revenue_share_pct"].cumsum()
    return contribution.head(top_n).reset_index(drop=True)


def run_comparative_analysis(
    movies_filtered: pd.DataFrame,
    genres_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    countries_df: pd.DataFrame,
    settings: ModelingSettings,
) -> dict[str, pd.DataFrame]:
    genre_expanded = expand_movies_with_dimension(movies_filtered, genres_df, ["genre"], how="inner")
    company_expanded = expand_movies_with_dimension(movies_filtered, companies_df, ["name"], how="inner")
    country_expanded = expand_movies_with_dimension(movies_filtered, countries_df, ["name", "iso_3166_1"], how="inner")

    genre_rank = _rank_dimension(
        genre_expanded,
        group_col="genre",
        min_movies=settings.min_genre_movies,
        top_n=settings.top_n_rankings,
    )
    company_rank = _rank_dimension(
        company_expanded,
        group_col="name",
        min_movies=settings.min_company_movies,
        top_n=settings.top_n_rankings,
    )
    country_rank = _rank_dimension(
        country_expanded,
        group_col="name",
        min_movies=settings.min_country_movies,
        top_n=settings.top_n_rankings,
    )

    genre_roi_leaders = genre_rank.sort_values("avg_roi", ascending=False).head(settings.top_n_rankings).reset_index(drop=True)
    genre_rating_leaders = genre_rank.sort_values("avg_weighted_rating", ascending=False).head(settings.top_n_rankings).reset_index(drop=True)

    genre_contribution = _contribution_table(genre_expanded, "genre", top_n=settings.top_n_rankings)
    company_contribution = _contribution_table(company_expanded, "name", top_n=settings.top_n_rankings)
    country_contribution = _contribution_table(country_expanded, "name", top_n=settings.top_n_rankings)

    genre_top_bottom = pd.DataFrame()
    if not genre_rank.empty:
        top = genre_rank.sort_values("avg_roi", ascending=False).head(5).copy()
        top["performance_bucket"] = "Top ROI Cohort"
        bottom = genre_rank.sort_values("avg_roi", ascending=True).head(5).copy()
        bottom["performance_bucket"] = "Bottom ROI Cohort"
        genre_top_bottom = pd.concat([top, bottom], ignore_index=True)

    return {
        "genre_rankings": genre_rank,
        "company_rankings": company_rank,
        "country_rankings": country_rank,
        "genre_roi_leaders": genre_roi_leaders,
        "genre_rating_leaders": genre_rating_leaders,
        "genre_contribution": genre_contribution,
        "company_contribution": company_contribution,
        "country_contribution": country_contribution,
        "genre_top_bottom": genre_top_bottom,
        "genre_expanded": genre_expanded,
        "company_expanded": company_expanded,
        "country_expanded": country_expanded,
    }
