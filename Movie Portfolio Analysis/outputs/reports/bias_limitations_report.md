# Biases and Limitations Report

## Executive Interpretation
Collection bias appears in coverage gaps versus the expected movie population, especially around financial and audience completeness. Processing bias is material because governance filters increase data reliability but reduce representativeness. Representation imbalance shows that some segments become over-weighted in the final analytical sample. Insight bias risk remains if descriptive associations are over-interpreted as causal evidence. Recommendations in this project are therefore confidence-weighted and should be validated with prospective tests.

## Collection Bias
- Released Status Coverage: expected 95.00%, actual 99.01% (gap 4.01pp). Risk=Low. Why it matters: Released-state skew can overstate realized revenue potential.
- Financial Completeness (Budget and Revenue): expected 85.00%, actual 11.83% (gap -73.17pp). Risk=High. Why it matters: Incomplete financial fields can bias ROI conclusions toward better-documented titles.
- Audience Coverage (Vote Average and Vote Count): expected 90.00%, actual 99.99% (gap 9.99pp). Risk=Low. Why it matters: Sparse audience fields reduce confidence in sentiment-based prioritization.
- Runtime Coverage: expected 95.00%, actual 96.00% (gap 1.00pp). Risk=Low. Why it matters: Missing runtime weakens comparability across production types.

## Processing Bias
- Average Vote Count: before 109.936, after 727.6008 (shift 561.84%). Risk=High. Why it matters: Shift in this metric changes baseline comparability between raw and modeled data.
- Financial Completeness Share: before 11.8306, after 62.9163 (shift 431.81%). Risk=High. Why it matters: Shift in this metric changes baseline comparability between raw and modeled data.
- Median ROI: before 1.0572, after 1.458 (shift 37.91%). Risk=High. Why it matters: Shift in this metric changes baseline comparability between raw and modeled data.
- Average Weighted Rating: before 5.7249, after 6.1814 (shift 7.97%). Risk=Low. Why it matters: Shift in this metric changes baseline comparability between raw and modeled data.
- Released Share: before 99.0139, after 100.0 (shift 1.00%). Risk=Low. Why it matters: Shift in this metric changes baseline comparability between raw and modeled data.
- Portfolio Size: before 45433.0, after 6035.0 (shift -86.72%). Risk=High. Why it matters: Filter rules materially alter representativeness of the analytic subset.

## Representation Bias
- Audience Confidence Tier - High: raw 6.47%, filtered 48.63% (gap 42.16pp). Exposure=High.
- Audience Confidence Tier - Moderate: raw 79.30%, filtered 46.35% (gap -32.95pp). Exposure=High.
- Audience Confidence Tier - Low: raw 13.56%, filtered 0.00% (gap -13.56pp). Exposure=Medium.
- Audience Confidence Tier - Very High: raw 0.67%, filtered 5.02% (gap 4.35pp). Exposure=Low.
- Budget Band - Unknown: raw 80.45%, filtered 27.82% (gap -52.63pp). Exposure=High.
- Budget Band - Mid: raw 6.46%, filtered 34.53% (gap 28.07pp). Exposure=High.
- Budget Band - Low: raw 7.08%, filtered 17.33% (gap 10.25pp). Exposure=Medium.
- Budget Band - High: raw 1.58%, filtered 11.13% (gap 9.55pp). Exposure=Medium.
- Budget Band - Blockbuster: raw 0.73%, filtered 5.43% (gap 4.71pp). Exposure=Low.
- Budget Band - Micro: raw 3.70%, filtered 3.75% (gap 0.05pp). Exposure=Low.
- Original Language - en: raw 70.99%, filtered 86.63% (gap 15.64pp). Exposure=High.
- Original Language - Other: raw 7.95%, filtered 2.02% (gap -5.92pp). Exposure=Low.
- Original Language - it: raw 3.37%, filtered 1.67% (gap -1.69pp). Exposure=Low.
- Original Language - de: raw 2.38%, filtered 0.80% (gap -1.58pp). Exposure=Low.
- Original Language - ru: raw 1.82%, filtered 0.25% (gap -1.57pp). Exposure=Low.
- Original Language - ja: raw 2.96%, filtered 1.81% (gap -1.16pp). Exposure=Low.
- Original Language - es: raw 2.19%, filtered 1.06% (gap -1.13pp). Exposure=Low.
- Original Language - hi: raw 1.12%, filtered 0.18% (gap -0.94pp). Exposure=Low.
- Original Language - zh: raw 0.90%, filtered 0.33% (gap -0.57pp). Exposure=Low.
- Original Language - fr: raw 5.36%, filtered 4.80% (gap -0.56pp). Exposure=Low.

## Credibility Risk Register
- Priority 1: Filter-Induced Representativeness Shift (high) | Evidence=Portfolio size change after governance filters (-86.72) | Impact=Recommendations may under-represent long-tail titles excluded by quality filters. | Action=Maintain dual reporting: decision-grade core plus exploratory long-tail appendix.
- Priority 2: Financial Coverage Gap (high) | Evidence=Financial completeness versus expectation (-73.17) | Impact=ROI and profitability estimates can be biased toward better-documented titles. | Action=Flag financial-incomplete records and publish confidence caveats in all return metrics.
- Priority 3: Sample Imbalance Risk (high) | Evidence=Largest category share divergence between raw and filtered (52.63) | Impact=Overrepresented segments may dominate policy decisions disproportionately. | Action=Introduce stratified readouts and monitor imbalance score by dimension.
- Priority 4: Outlier Dominance in Core Metrics (high) | Evidence=Highest outlier burden metric: weighted_rating (17.02) | Impact=A small extreme tail can dominate means and inflate projected upside. | Action=Use median and percentile guardrails in executive KPIs and forecasts.
- Priority 5: High-Severity Validation Burden (low) | Evidence=Aggregate issue rate for critical/high checks (0.01) | Impact=Inconsistent values may distort trend and segment comparisons. | Action=Prioritize remediation backlog by severity and rerun diagnostics on each batch update.
- Priority 6: Dimension Join Orphan Risk (low) | Evidence=Maximum orphan rate across child tables (0.0) | Impact=Segment-level attribution may exclude records with missing links. | Action=Backfill unmatched keys and monitor orphan rate as an operating KPI.

## Insight / Interpretation Bias
- Correlation interpreted as causation: Budget, ratings, and revenue are associated but observational data cannot isolate treatment effects. Risk=High. Mitigation: Frame relationships as hypotheses and validate with controlled experiments or quasi-experimental designs.
- Survivorship in high-revenue titles: Heavy-tailed revenue distribution amplifies blockbuster influence on means. Risk=Medium. Mitigation: Use median and percentile KPIs in decision rules, not only averages.
- Metadata quality heterogeneity: Low-completeness records are less likely to pass filters, narrowing sample breadth. Risk=Medium. Mitigation: Publish confidence bands and maintain a parallel exploratory view of excluded records.
