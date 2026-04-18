# Reporting and Presentation Guide

## Purpose
Define how pipeline outputs should be consumed and assembled for executive communication.

## Report Artifacts (`outputs/reports/`)
Primary reporting deliverables:
- `executive_summary.md`
- `executive_key_findings.csv`
- `chart_selection_plan.csv`
- `chart_selection_plan.md`
- `bias_limitations_report.md`
- `run_summary.json`

## Slide Content Artifact (`outputs/slides/`)
Primary slide-content deliverable:
- `executive_presentation_15_slides.md`

This markdown output is designed as the narrative source for a 15-slide executive presentation.

## Recommended Assembly Workflow
1. Review `run_summary.json` to confirm run context and artifact counts.
2. Read `executive_summary.md` and `executive_key_findings.csv` to align on headline conclusions.
3. Use `chart_selection_plan.md` to map charts to slide objectives.
4. Build or refresh slides using the generated content and referenced chart assets.
5. Validate that each slide has one explicit decision takeaway.
6. Preserve limitations and confidence caveats in spoken narrative.

## Storytelling Standards
- Lead with business decision context before technical detail.
- Keep each slide centered on one actionable message.
- Make uncertainty explicit where confidence is moderate or low.
- Link recommendations directly to the evidence artifacts.

## Presenter Notes Guidance
When delivering to executives:
- State the decision question first.
- Summarize evidence in one or two lines.
- Clarify expected impact and confidence level.
- Close with ownership, timeline, and measurable checkpoint.
