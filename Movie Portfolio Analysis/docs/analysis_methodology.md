# Analysis Methodology

## Objective
Establish a consistent, decision-grade analytical process for evaluating movie portfolio performance while preserving transparency around data quality and uncertainty.

## Method Overview
The pipeline applies a staged methodology:

1. Ingest and validate required schemas.
2. Clean and normalize movie and child-entity tables.
3. Engineer financial, audience, temporal, and segmentation features.
4. Apply governance filters to define an analysis-ready subset.
5. Run analytical modules across distribution, trend, comparative, relationship, and concentration dimensions.
6. Convert analytical outputs into executive reporting artifacts.

## Data Quality and Governance
Initial controls include:
- Required-column validation.
- Missingness and completeness measurement.
- Invalid-range checks for critical numeric fields.
- Duplicate and join-integrity diagnostics.

Governance filters are applied through `analysis_pass` and include:
- Released-status constraint (configurable).
- Minimum completeness score.
- Minimum vote-count threshold.

## Feature Engineering
Core modeled features include:
- Financial: `profit`, `roi`, `roi_pct`.
- Audience: `weighted_rating`, `vote_confidence`, `audience_confidence`, confidence tiers.
- Temporal: release year, month, and decade.
- Segmentation: budget bands, vote segments, completeness bands.

## Analytical Modules
### Descriptive and Distributional
- Central tendency, dispersion, quantiles, and skewness.
- Outlier diagnostics and spread statistics.

### Comparative
- Genre, company, and country comparisons using minimum sample thresholds.
- Rank-based performance views for revenue, ROI, and audience metrics.

### Trend
- Time-series views of portfolio volume and performance.
- Year-over-year and rolling-pattern diagnostics.

### Relationship
- Correlation diagnostics across modeled variables.
- Pairwise association summaries and segment behavior profiles.

### Advanced and Concentration
- Concentration risk analysis (for example top-share and HHI style summaries).
- Opportunity scans across budget and confidence segments.

### Bias and Limitations
- Collection-bias diagnostics.
- Processing-shift diagnostics after governance filters.
- Interpretation-risk statements and mitigations.

## Interpretation Policy
Outputs are intended for strategic decision support, not causal inference. Relationship findings should be treated as directional evidence unless validated through prospective experimentation.

## Reproducibility
Run the full workflow from repository root:

```powershell
py -3 main.py
```

Artifacts are generated into standardized folders under `outputs/` and `data/`.
