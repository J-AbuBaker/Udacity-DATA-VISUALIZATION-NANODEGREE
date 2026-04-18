from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.data.loaders import RawTables
from src.utils.validation import safe_numeric


@dataclass
class CleanedTables:
    movies: pd.DataFrame
    genres: pd.DataFrame
    production_companies: pd.DataFrame
    production_countries: pd.DataFrame
    spoken_languages: pd.DataFrame
    cleaning_audit: pd.DataFrame


def _normalize_child(child_df: pd.DataFrame, table_name: str) -> tuple[pd.DataFrame, dict[str, float]]:
    child = child_df.copy()
    original_rows = len(child)

    child["movie_id"] = pd.to_numeric(child["movie_id"], errors="coerce")
    child = child.dropna(subset=["movie_id"]).copy()
    child["movie_id"] = child["movie_id"].astype("int64")

    dedupe_cols = [c for c in child.columns if c != "index"]
    child = child.drop_duplicates(subset=dedupe_cols).copy()

    metrics = {
        "table": table_name,
        "input_rows": float(original_rows),
        "output_rows": float(len(child)),
        "rows_removed": float(original_rows - len(child)),
    }
    return child, metrics


def clean_and_standardize(raw: RawTables) -> CleanedTables:
    movies = raw.movies_metadata.copy()
    input_rows = len(movies)

    movies["movie_id"] = pd.to_numeric(movies["id"], errors="coerce")
    invalid_id_rows = int(movies["movie_id"].isna().sum())
    movies = movies.dropna(subset=["movie_id"]).copy()
    movies["movie_id"] = movies["movie_id"].astype("int64")

    movies = movies.sort_values("movie_id", kind="stable")
    duplicate_rows = int(movies.duplicated(subset=["movie_id"], keep="first").sum())
    movies = movies.drop_duplicates(subset=["movie_id"], keep="first").copy()

    movies["title"] = movies["title"].fillna("Unknown Title").astype(str).str.strip()
    movies["original_language"] = movies["original_language"].fillna("unknown").astype(str).str.lower().str.strip()
    movies["status_clean"] = movies["status"].fillna("Unknown").astype(str).str.strip()
    movies["is_released"] = movies["status_clean"].str.lower().eq("released")

    movies["release_date_parsed"] = pd.to_datetime(movies["release_date"], errors="coerce")
    movies["release_year"] = movies["release_date_parsed"].dt.year
    movies["release_month"] = movies["release_date_parsed"].dt.month
    movies["release_decade"] = (movies["release_year"] // 10 * 10).astype("Int64")

    numeric_cols = ["budget", "revenue", "runtime", "vote_average", "vote_count", "popularity"]
    for col in numeric_cols:
        movies[f"{col}_raw_numeric"] = safe_numeric(movies[col])

    movies["budget_clean"] = movies["budget_raw_numeric"].where(movies["budget_raw_numeric"] > 0)
    movies["revenue_clean"] = movies["revenue_raw_numeric"].where(movies["revenue_raw_numeric"] > 0)
    movies["runtime_clean"] = movies["runtime_raw_numeric"].where(movies["runtime_raw_numeric"] > 0)
    movies["vote_average_clean"] = movies["vote_average_raw_numeric"].where(
        movies["vote_average_raw_numeric"].between(0, 10, inclusive="both")
    )
    movies["vote_count_clean"] = movies["vote_count_raw_numeric"].where(movies["vote_count_raw_numeric"] >= 0)
    movies["popularity_clean"] = movies["popularity_raw_numeric"].where(movies["popularity_raw_numeric"] > 0)

    genres, genres_metrics = _normalize_child(raw.genres, "genres")
    companies, companies_metrics = _normalize_child(raw.production_companies, "production_companies")
    countries, countries_metrics = _normalize_child(raw.production_countries, "production_countries")
    languages, languages_metrics = _normalize_child(raw.spoken_languages, "spoken_languages")

    audit_rows = [
        {
            "table": "movies_metadata",
            "input_rows": float(input_rows),
            "output_rows": float(len(movies)),
            "rows_removed": float(input_rows - len(movies)),
            "invalid_movie_ids_removed": float(invalid_id_rows),
            "duplicate_movie_ids_removed": float(duplicate_rows),
        },
        genres_metrics,
        companies_metrics,
        countries_metrics,
        languages_metrics,
    ]

    audit = pd.DataFrame(audit_rows).fillna(0)

    return CleanedTables(
        movies=movies,
        genres=genres,
        production_companies=companies,
        production_countries=countries,
        spoken_languages=languages,
        cleaning_audit=audit,
    )
