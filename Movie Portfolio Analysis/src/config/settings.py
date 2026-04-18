from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


@dataclass(frozen=True)
class FilterSettings:
    released_only: bool = True
    min_completeness_score: float = 0.70
    min_vote_count: int = 100


@dataclass(frozen=True)
class ModelingSettings:
    weighted_rating_quantile: float = 0.90
    min_genre_movies: int = 75
    min_company_movies: int = 5
    min_country_movies: int = 10
    top_n_rankings: int = 12


@dataclass(frozen=True)
class PipelineSettings:
    project_root: Path
    data_dir: Path
    output_dir: Path
    filter: FilterSettings = field(default_factory=FilterSettings)
    modeling: ModelingSettings = field(default_factory=ModelingSettings)


REQUIRED_COLUMNS: Dict[str, List[str]] = {
    "movies_metadata": [
        "id",
        "title",
        "original_language",
        "release_date",
        "budget",
        "revenue",
        "runtime",
        "vote_average",
        "vote_count",
        "popularity",
        "status",
    ],
    "genres": ["movie_id", "genre"],
    "production_companies": ["movie_id", "name"],
    "production_countries": ["movie_id", "iso_3166_1", "name"],
    "spoken_languages": ["movie_id", "iso_639_1", "name"],
}


CRITICAL_FIELDS: List[str] = [
    "release_date",
    "budget",
    "revenue",
    "runtime",
    "vote_average",
    "vote_count",
    "popularity",
]


NUMERIC_ANALYSIS_FIELDS: List[str] = [
    "budget_clean",
    "revenue_clean",
    "runtime_clean",
    "vote_average_clean",
    "vote_count_clean",
    "popularity_clean",
    "profit",
    "roi",
    "weighted_rating",
    "audience_confidence",
]


RUBRIC_REQUIREMENTS: Dict[str, List[str]] = {
    "limitations_bias": [
        "collection_bias",
        "processing_bias",
        "insight_bias",
        "population_expectation_gap",
        "sample_divergence",
    ],
    "analysis": [
        "data_quality_review",
        "distribution_metrics",
        "mean_median_std",
        "outlier_interpretation",
        "insight_to_recommendation_trace",
    ],
    "storytelling": [
        "executive_summary",
        "coherent_story",
        "speaker_notes",
        "so_what",
        "professional_polish",
    ],
}
