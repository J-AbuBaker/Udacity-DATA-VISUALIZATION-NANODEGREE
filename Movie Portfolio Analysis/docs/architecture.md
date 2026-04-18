# Architecture

## Overview
This project is organized as a modular analytics system that converts raw movie metadata into decision-ready reporting artifacts. The design goal is reproducibility, maintainability, and clear separation of responsibilities.

## System Layers
1. `src/config`
- Runtime configuration models.
- Field requirements and analysis constants.

2. `src/utils`
- Path and directory management.
- File IO helpers for CSV, JSON, and markdown outputs.
- Validation and low-level utility functions.

3. `src/data`
- Raw table ingestion with schema checks.
- Data cleaning and normalization.
- Feature preprocessing and governance filter preparation.

4. `src/analysis`
- Data quality diagnostics.
- Descriptive, distributional, comparative, trend, and relationship analysis.
- Advanced concentration and opportunity analysis.
- Bias and limitations analysis.

5. `src/visualization`
- Shared plotting style and chart conventions.
- Chart generation and export packaging.

6. `src/reporting`
- Executive summary generation.
- Chart selection plan generation.
- 15-slide presentation content authoring.

7. `src/pipeline`
- End-to-end orchestration via `run_pipeline`.
- Artifact assembly and run summary output.

## Execution Sequence
1. Resolve project and output paths.
2. Load source tables from `data/raw/`.
3. Normalize and clean movie-grain and child tables.
4. Compute modeled fields and apply governance filters.
5. Persist prepared datasets to `data/interim/` and `data/processed/`.
6. Execute all analysis modules.
7. Generate and export charts and chart manifest.
8. Build chart selection artifacts for presentation mapping.
9. Produce executive summary and key findings outputs.
10. Produce the slide-content markdown file.
11. Write run metadata to `outputs/reports/run_summary.json`.

## Quality Controls
- Required-column validation at ingestion time.
- Deterministic path contracts for all output locations.
- Deduplication and integrity checks at movie grain.
- Analysis gating based on explicit governance criteria.
- Structured output artifacts for downstream review and auditability.

## Operational Boundaries
- Source data: `data/raw/`
- Working outputs: `data/interim/`, `data/processed/`, `outputs/`
- Active implementation: `src/` and `main.py`
