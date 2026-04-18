# Bias and Limitations

## Purpose
This document defines how bias and uncertainty are framed in the portfolio analysis so that recommendations remain decision-useful without overstating confidence.

## Core Bias Categories
### 1. Collection Bias
Collection bias occurs when observed source coverage differs from expected population coverage.

Typical effects:
- Uneven completeness across financial or audience fields.
- Lower representativeness for under-documented segments.

Practical implication:
- Segment-level conclusions are stronger where field coverage is high.

### 2. Processing Bias
Processing bias is introduced when governance filters improve reliability but alter sample composition.

Typical effects:
- Reduced sample size.
- Higher concentration of better-documented, higher-engagement titles.

Practical implication:
- Filtered metrics are more reliable but not fully population-representative.

### 3. Interpretation Bias
Interpretation bias appears when statistical associations are treated as causal or when tail-heavy distributions dominate conclusions.

Typical effects:
- Overgeneralized policy recommendations.
- Underestimation of uncertainty around extreme performers.

Practical implication:
- Findings should be interpreted as directional evidence unless experimentally validated.

## Mitigation Approach
The project applies the following mitigations:
- Explicit population-gap reporting.
- Pre-filter vs post-filter shift analysis.
- Confidence-aware narration in reporting outputs.
- Preference for robust statistics (for example medians and percentiles) where distributions are heavy-tailed.

## Confidence Guidance
- High confidence: broad directional patterns and structural concentration signals.
- Moderate confidence: comparative magnitudes in unevenly covered segments.
- Lower confidence: causal claims without prospective validation.

## Operational Outputs
Detailed bias artifacts are generated in:
- `outputs/reports/bias_limitations_report.md`
- `outputs/tables/bias_limitations__collection_bias.csv`
- `outputs/tables/bias_limitations__processing_bias.csv`
- `outputs/tables/bias_limitations__insight_bias.csv`
- `outputs/tables/data_quality__population_expectation_gap.csv`
