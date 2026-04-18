from __future__ import annotations

import argparse
from pathlib import Path

from src.config.settings import FilterSettings, ModelingSettings, PipelineSettings
from src.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Unified movie portfolio analytics pipeline")
    project_root = Path(__file__).resolve().parent

    parser.add_argument(
        "--project-root",
        type=Path,
        default=project_root,
        help="Project root directory containing data/raw and output folders.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=project_root / "data" / "raw",
        help="Raw data directory (CSV files).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=project_root / "outputs",
        help="Output root directory for charts, tables, reports, and slides.",
    )
    parser.add_argument("--min-completeness-score", type=float, default=0.70)
    parser.add_argument("--min-vote-count", type=int, default=100)
    parser.add_argument("--weighted-rating-quantile", type=float, default=0.90)
    parser.add_argument("--min-genre-movies", type=int, default=75)
    parser.add_argument("--min-company-movies", type=int, default=5)
    parser.add_argument("--min-country-movies", type=int, default=10)
    parser.add_argument("--top-n-rankings", type=int, default=12)
    parser.add_argument(
        "--include-non-released",
        action="store_true",
        help="If provided, released-only filter is disabled.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    settings = PipelineSettings(
        project_root=args.project_root.resolve(),
        data_dir=args.data_dir.resolve(),
        output_dir=args.output_dir.resolve(),
        filter=FilterSettings(
            released_only=not args.include_non_released,
            min_completeness_score=args.min_completeness_score,
            min_vote_count=args.min_vote_count,
        ),
        modeling=ModelingSettings(
            weighted_rating_quantile=args.weighted_rating_quantile,
            min_genre_movies=args.min_genre_movies,
            min_company_movies=args.min_company_movies,
            min_country_movies=args.min_country_movies,
            top_n_rankings=args.top_n_rankings,
        ),
    )
    run_pipeline(settings)


if __name__ == "__main__":
    main()
