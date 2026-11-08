# Movie Portfolio Analytics Platform

**▶ [Executive decision deck (PDF)](./outputs/slides/Portfolio%20Allocation%20Strategy%20Executive%20Decision%20Brief.pdf)** · [PowerPoint source](./outputs/slides/Portfolio%20Allocation%20Strategy%20Executive%20Decision%20Brief.pptx)


## Business Context
This project supports portfolio planning decisions for a movie studio or investment team.

Primary decision questions:
1. Which genres and budget tiers deliver the strongest risk-adjusted outcomes?
2. Where are concentration risks across production companies and countries?
3. Which insights are decision-safe after data governance and bias checks?

## Dataset Source
- Local source package in `data/raw/`:
  - `movies_metadata.csv`
  - `genres.csv`
  - `production_companies.csv`
  - `production_countries.csv`
  - `spoken_languages.csv`
- Analytical grain: movie-level facts enriched with genre, company, country, and language relationships
- Current processed snapshot (`outputs/reports/run_summary.json`, generated `2026-04-07T22:30:03.783919+00:00`):
  - Raw movie rows: `45,463`
  - Modeled movie rows: `45,433`
  - Analysis-ready rows: `6,035`
  - Filter pass rate: `13.28%`

## Tools Used
- Python `3.13+`
- `pandas`, `numpy`
- `matplotlib`, `seaborn`
- Modular analytics pipeline in `src/` with CLI entrypoint `main.py`

## Key Findings
1. Only `13.28%` of modeled records passed governance thresholds, so recommendations rely on a high-confidence subset.
2. Overall data credibility scored `87.38/100`, indicating strong readiness with targeted remediation needs.
3. Largest representation gap is `52.63pp`, requiring explicit bias caveats in executive reporting.
4. `Adventure` is the top revenue genre in the current run.
5. Top-5 production companies account for `15.26%` share, signaling measurable concentration risk.
6. Strongest observed relationship is `Budget vs Revenue`, making it a priority hypothesis for experimentation.

## What This Project Delivers
- End-to-end pipeline from raw source files to decision-ready artifacts.
- Data quality and governance checks before recommendations.
- Multi-angle analysis across distributions, trends, relationships, and comparative performance.
- Bias and limitations reporting to contextualize confidence in findings.
- Executive reporting outputs including chart plans, summaries, and 15-slide presentation content.

## Repository Layout
```text
project_root/
|-- data/
|   |-- raw/              # required input CSVs
|   |-- interim/          # modeled full dataset snapshots
|   `-- processed/        # analysis-ready filtered dataset snapshots
|-- src/
|   |-- config/           # settings and schema constants
|   |-- data/             # loading, cleaning, preprocessing
|   |-- analysis/         # analytical modules
|   |-- visualization/    # chart generation
|   |-- reporting/        # summaries, slide content, selection plans, PPTX utility
|   `-- pipeline/         # orchestration
|-- outputs/
|   |-- charts/
|   |-- tables/
|   |-- reports/
|   `-- slides/
|-- docs/
|-- notebooks/
|-- requirements.txt
`-- main.py
```

## Required Input Data
Place the following files in `data/raw/`:
- `movies_metadata.csv`
- `genres.csv`
- `production_companies.csv`
- `production_countries.csv`
- `spoken_languages.csv`

Reference schema details:
- `docs/data_dictionary.md`

## Quick Start
### 1) Install dependencies
```powershell
py -3 -m pip install -r requirements.txt
```

### 2) Run the pipeline (default settings)
```powershell
py -3 main.py
```

### 3) View CLI help
```powershell
py -3 main.py --help
```

## CLI Configuration
`main.py` exposes the following runtime parameters:

| Argument | Default | Purpose |
|---|---:|---|
| `--project-root` | repo root | Base project directory |
| `--data-dir` | `data/raw` | Input CSV directory |
| `--output-dir` | `outputs` | Root output directory |
| `--min-completeness-score` | `0.70` | Minimum completeness threshold |
| `--min-vote-count` | `100` | Minimum vote count filter |
| `--weighted-rating-quantile` | `0.90` | Quantile for weighted rating baseline |
| `--min-genre-movies` | `75` | Minimum observations for genre-level analysis |
| `--min-company-movies` | `5` | Minimum observations for company-level analysis |
| `--min-country-movies` | `10` | Minimum observations for country-level analysis |
| `--top-n-rankings` | `12` | Ranking cut size in outputs |
| `--include-non-released` | `False` | Include titles not marked as released |

Example custom run:
```powershell
py -3 main.py --min-completeness-score 0.75 --min-vote-count 200 --weighted-rating-quantile 0.95
```

## Output Artifacts
After execution, the pipeline generates:

- `outputs/charts/`
  - chart image suite and `chart_manifest.csv`
- `outputs/tables/`
  - sectioned analysis tables (CSV/JSON/MD)
- `outputs/reports/`
  - `executive_summary.md`
  - `executive_key_findings.csv`
  - `chart_selection_plan.csv`
  - `chart_selection_plan.md`
  - `bias_limitations_report.md`
  - `run_summary.json`
- `outputs/slides/`
  - `executive_presentation_15_slides.md`

## Methodology and Governance References
- `docs/analysis_methodology.md`
- `docs/architecture.md`
- `docs/visualization_standards.md`
- `docs/bias_limitations.md`
- `docs/reporting_and_presentation_guide.md`

## Notes
- The pipeline is deterministic given fixed inputs and parameters.
- Existing outputs are overwritten/refreshed as part of each run where applicable.
- The optional `src/reporting/generate_executive_pptx.py` utility can render a styled PPTX from slide markdown content when presentation dependencies are available.