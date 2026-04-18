# Visualization Standards

## Objective
Ensure charts are analytically correct, visually consistent, and executive-readable.

## Design Principles
- Use insight-led titles that communicate implication, not just metric names.
- Keep one decision question per chart.
- Prefer clarity and comparability over visual novelty.
- Avoid decorative or redundant visual elements.

## Readability Requirements
- Axes and units must be explicit.
- Legends are included only when required for interpretation.
- Labels and annotations must not overlap.
- Figure dimensions should be slide-friendly and consistent.

## Color and Typography
- Use the centralized style configuration in `src/visualization/style.py`.
- Apply semantic color meaning consistently across charts.
- Maintain a stable typography hierarchy for titles, axes, and annotations.

## Chart-Type Alignment
Use chart types according to analytical intent:
- Bars and ranked visuals for segment comparisons.
- Lines for temporal movement.
- Histograms and density views for distribution shape.
- Box plots for spread and outlier-aware category comparisons.
- Scatter plots (including log scaling when appropriate) for relationship analysis.
- Heatmaps only when label density remains legible.

## Export Standards
- Export charts to `outputs/charts/`.
- Maintain publication-quality resolution.
- Keep manifest metadata synchronized through `chart_manifest.csv`.

## Quality Checklist
Before publishing charts:
- Titles are insight-led.
- Units and labels are complete.
- No clipping or overlap is present.
- Color semantics are consistent.
- The chart supports a concrete decision takeaway.
