# Data Dictionary

## Overview
This dictionary summarizes required input fields and core modeled outputs used by the analytics pipeline.

## Input Tables (`data/raw/`)

### `movies_metadata.csv`
Required columns:
- `id`: raw movie identifier.
- `title`: movie title.
- `original_language`: language code.
- `release_date`: raw release date string.
- `budget`: raw budget value.
- `revenue`: raw revenue value.
- `runtime`: raw runtime value.
- `vote_average`: raw average rating.
- `vote_count`: raw vote count.
- `popularity`: raw popularity score.
- `status`: release lifecycle status.

### `genres.csv`
Required columns:
- `movie_id`: foreign key to movie.
- `genre`: genre label.

### `production_companies.csv`
Required columns:
- `movie_id`: foreign key to movie.
- `name`: company name.

### `production_countries.csv`
Required columns:
- `movie_id`: foreign key to movie.
- `iso_3166_1`: country code.
- `name`: country name.

### `spoken_languages.csv`
Required columns:
- `movie_id`: foreign key to movie.
- `iso_639_1`: language code.
- `name`: language name.

## Core Modeled Fields (`data/interim/movies_modeled_all.csv`)
- `movie_id`: normalized integer movie identifier.
- `release_date_parsed`: parsed release datetime.
- `release_year`, `release_month`, `release_decade`.
- `status_clean`, `is_released`.
- `budget_clean`, `revenue_clean`, `runtime_clean`, `vote_average_clean`, `vote_count_clean`, `popularity_clean`.
- `profit`: `revenue_clean - budget_clean`.
- `roi`: `profit / budget_clean` where budget is valid.
- `roi_pct`: `roi * 100`.
- `weighted_rating`: confidence-adjusted rating metric.
- `vote_confidence`: vote-depth signal.
- `audience_confidence`: blended confidence indicator.
- `audience_confidence_tier`: categorical confidence band.
- `completeness_score`: completeness ratio across critical fields.
- `completeness_band`: categorical completeness tier.
- `budget_band`: budget segment label.
- `vote_segment`: engagement segment label.
- `analysis_pass`: governance inclusion flag.

## Example Analytical Outputs (`outputs/tables/`)
- `data_quality__missingness.csv`
- `data_quality__validation_checks.csv`
- `descriptive_stats__descriptive_statistics.csv`
- `descriptive_stats__outlier_summary.csv`
- `trend__yearly_trend.csv`
- `relationship__correlation_matrix.csv`
- `advanced__concentration_summary.csv`
- `bias_limitations__collection_bias.csv`
- `bias_limitations__processing_bias.csv`
- `bias_limitations__insight_bias.csv`
