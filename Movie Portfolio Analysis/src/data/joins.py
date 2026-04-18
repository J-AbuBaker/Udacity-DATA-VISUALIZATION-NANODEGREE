from __future__ import annotations

from typing import Iterable

import pandas as pd


def expand_movies_with_dimension(
    movies_df: pd.DataFrame,
    child_df: pd.DataFrame,
    child_columns: Iterable[str],
    how: str = "inner",
) -> pd.DataFrame:
    use_cols = ["movie_id", *list(child_columns)]
    child = child_df[use_cols].drop_duplicates()
    expanded = movies_df.merge(
        child,
        left_on="movie_id",
        right_on="movie_id",
        how=how,
        validate="one_to_many" if how in {"inner", "left"} else None,
    )
    return expanded


def build_join_integrity_table(
    movies_df: pd.DataFrame,
    genres_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    countries_df: pd.DataFrame,
    languages_df: pd.DataFrame,
) -> pd.DataFrame:
    movie_ids = set(movies_df["movie_id"].dropna().astype("int64"))

    rows = []
    for name, child in {
        "genres": genres_df,
        "production_companies": companies_df,
        "production_countries": countries_df,
        "spoken_languages": languages_df,
    }.items():
        child_ids = child["movie_id"].dropna().astype("int64")
        orphan_count = int((~child_ids.isin(movie_ids)).sum())
        orphan_pct = (orphan_count / len(child)) * 100 if len(child) else 0.0
        linkage_rate = child_ids.isin(movie_ids).mean() * 100 if len(child) else 0.0

        rows.append(
            {
                "dimension_table": name,
                "child_rows": int(len(child)),
                "distinct_child_movie_ids": int(child_ids.nunique()),
                "linked_rows": int(len(child) - orphan_count),
                "orphan_rows": orphan_count,
                "orphan_pct": round(orphan_pct, 3),
                "linkage_pct": round(linkage_rate, 3),
            }
        )

    return pd.DataFrame(rows).sort_values("orphan_pct", ascending=False).reset_index(drop=True)
