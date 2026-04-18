from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.analysis import (
    run_advanced_insights,
    run_bias_and_limitations,
    run_comparative_analysis,
    run_data_quality_analysis,
    run_descriptive_statistics,
    run_distribution_analysis,
    run_relationship_analysis,
    run_trend_analysis,
)
from src.config.settings import PipelineSettings
from src.data.cleaning import clean_and_standardize
from src.data.loaders import load_raw_tables
from src.data.preprocessing import add_modeled_features, apply_analysis_filters
from src.reporting import build_chart_selection_plan, write_15_slide_presentation, write_executive_summary
from src.utils.io_utils import write_csv, write_json, write_text
from src.utils.paths import ProjectPaths, ensure_project_dirs
from src.visualization import generate_chart_suite


def _to_summary_path(path: Path, project_root: Path) -> str:
    root = project_root.resolve()
    candidate = path.resolve()
    try:
        return candidate.relative_to(root).as_posix()
    except ValueError:
        try:
            return Path(os.path.relpath(candidate, root)).as_posix()
        except ValueError:
            return candidate.as_posix()


def _clear_stale_chart_outputs(charts_dir: Path) -> int:
    removed = 0
    for path in charts_dir.glob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".png", ".svg", ".pdf"} or path.name == "chart_manifest.csv":
            deleted = False
            for _ in range(3):
                try:
                    path.unlink(missing_ok=True)
                    deleted = True
                    break
                except PermissionError:
                    time.sleep(0.35)
            if deleted:
                removed += 1
    return removed


def _save_analysis_tables(analysis_results: dict[str, dict[str, Any]], output_tables_dir: Path) -> dict[str, Path]:
    saved_paths: dict[str, Path] = {}
    for section, artifacts in analysis_results.items():
        for name, payload in artifacts.items():
            if isinstance(payload, pd.DataFrame):
                path = output_tables_dir / f"{section}__{name}.csv"
                if payload.index.equals(payload.columns):
                    payload_to_save = payload.copy()
                    payload_to_save.insert(0, "metric", payload_to_save.index)
                elif payload.index.name is not None:
                    payload_to_save = payload.reset_index()
                else:
                    payload_to_save = payload
                write_csv(payload_to_save, path)
                saved_paths[f"{section}.{name}"] = path
            elif isinstance(payload, dict):
                path = output_tables_dir / f"{section}__{name}.json"
                write_json(payload, path)
                saved_paths[f"{section}.{name}"] = path
            elif isinstance(payload, str):
                path = output_tables_dir / f"{section}__{name}.md"
                write_text(payload, path)
                saved_paths[f"{section}.{name}"] = path
    return saved_paths


def _write_bias_report(bias_results: dict[str, Any], output_reports_dir: Path) -> Path:
    collection = bias_results["collection_bias"]
    processing = bias_results["processing_bias"]
    representation = bias_results.get("representation_bias", pd.DataFrame())
    credibility_flags = bias_results.get("credibility_flags", pd.DataFrame())
    insight = bias_results["insight_bias"]

    lines = [
        "# Biases and Limitations Report",
        "",
        "## Executive Interpretation",
        bias_results["narrative"],
        "",
        "## Collection Bias",
    ]

    for _, row in collection.iterrows():
        lines.append(
            f"- {row['metric']}: expected {row['expected_pct']:.2f}%, actual {row['actual_pct']:.2f}% (gap {row['gap_pct_points']:.2f}pp). "
            f"Risk={row['risk_if_unaddressed']}. Why it matters: {row['why_it_matters']}"
        )

    lines.extend(["", "## Processing Bias"])
    for _, row in processing.iterrows():
        lines.append(
            f"- {row['metric']}: before {row['before_filter']}, after {row['after_filter']} (shift {row['shift_pct']:.2f}%). "
            f"Risk={row['risk_if_unaddressed']}. Why it matters: {row['why_it_matters']}"
        )

    if not representation.empty:
        lines.extend(["", "## Representation Bias"])
        for _, row in representation.head(20).iterrows():
            lines.append(
                f"- {row['dimension']} - {row['category']}: raw {row['raw_pct']:.2f}%, filtered {row['filtered_pct']:.2f}% "
                f"(gap {row['gap_pct_points']:.2f}pp). Exposure={row['risk_if_unaddressed']}."
            )

    if not credibility_flags.empty:
        lines.extend(["", "## Credibility Risk Register"])
        for _, row in credibility_flags.iterrows():
            lines.append(
                f"- Priority {int(row['priority_rank'])}: {row['risk_name']} ({row['severity']}) "
                f"| Evidence={row['evidence_metric']} ({row['current_value']}) "
                f"| Impact={row['business_impact']} | Action={row['recommended_action']}"
            )

    lines.extend(["", "## Insight / Interpretation Bias"])
    for _, row in insight.iterrows():
        lines.append(
            f"- {row['bias_name']}: {row['evidence']} Risk={row['risk_if_unaddressed']}. Mitigation: {row['mitigation']}"
        )

    path = output_reports_dir / "bias_limitations_report.md"
    write_text("\n".join(lines) + "\n", path)
    return path


def _write_chart_selection_markdown(selection_df: pd.DataFrame, output_reports_dir: Path) -> Path:
    lines = [
        "# Final Chart Selection Plan",
        "",
        "Each selected chart is mapped to slide usage, business question, rationale, and rubric support.",
        "",
    ]

    for _, row in selection_df.iterrows():
        placement_line = (
            f"- Recommended placement: {row['recommended_placement']}"
            if "recommended_placement" in selection_df.columns
            else None
        )
        lines.extend(
            [
                f"## Slide {int(row['slide_number'])} - Chart {row['chart_id']}",
                f"- Chart title: {row['title']}",
                f"- Chart file: `outputs/charts/{row['filename']}`",
                f"- Business question: {row['business_question']}",
                f"- Selected chart type: {row['selected_chart_type']}",
                f"- Why this type: {row['selection_rationale']}",
                f"- Rubric support: {row['rubric_support']}",
                placement_line if placement_line else "",
                "",
            ]
        )

    path = output_reports_dir / "chart_selection_plan.md"
    write_text("\n".join(lines).rstrip() + "\n", path)
    return path


def run_pipeline(settings: PipelineSettings) -> dict[str, Any]:
    paths = ProjectPaths.from_root(settings.project_root, settings.output_dir)
    ensure_project_dirs(paths)
    data_raw_dir = settings.data_dir.resolve()
    if not data_raw_dir.exists():
        raise FileNotFoundError(f"Configured data directory does not exist: {data_raw_dir}")

    raw_tables = load_raw_tables(data_raw_dir)
    cleaned = clean_and_standardize(raw_tables)

    movies_modeled = add_modeled_features(cleaned.movies, settings.modeling)
    movies_modeled = apply_analysis_filters(movies_modeled, settings.filter)
    movies_filtered = movies_modeled[movies_modeled["analysis_pass"]].copy()

    # Persist prepared data snapshots
    write_csv(cleaned.cleaning_audit, paths.output_tables / "prep__cleaning_audit.csv")
    write_csv(movies_modeled, paths.data_interim / "movies_modeled_all.csv")
    write_csv(movies_filtered, paths.data_processed / "movies_filtered_analysis_ready.csv")

    analysis_results: dict[str, dict[str, Any]] = {}
    analysis_results["data_quality"] = run_data_quality_analysis(
        movies_modeled,
        movies_filtered,
        cleaned.genres,
        cleaned.production_companies,
        cleaned.production_countries,
        cleaned.spoken_languages,
    )
    analysis_results["descriptive_stats"] = run_descriptive_statistics(movies_filtered)
    analysis_results["distribution"] = run_distribution_analysis(movies_filtered)
    analysis_results["comparative"] = run_comparative_analysis(
        movies_filtered,
        cleaned.genres,
        cleaned.production_companies,
        cleaned.production_countries,
        settings.modeling,
    )
    analysis_results["trend"] = run_trend_analysis(movies_filtered)
    analysis_results["relationship"] = run_relationship_analysis(movies_filtered)
    analysis_results["advanced"] = run_advanced_insights(
        analysis_results["comparative"]["genre_expanded"],
        analysis_results["comparative"]["company_expanded"],
        analysis_results["comparative"]["country_expanded"],
        movies_filtered,
    )
    analysis_results["bias_limitations"] = run_bias_and_limitations(
        movies_modeled,
        movies_filtered,
        analysis_results["data_quality"]["population_expectation_gap"],
        analysis_results["data_quality"]["processing_subset_shift"],
        analysis_results["data_quality"].get("representation_imbalance"),
        analysis_results["data_quality"].get("credibility_risk_register"),
    )

    saved_analysis_paths = _save_analysis_tables(analysis_results, paths.output_tables)

    _clear_stale_chart_outputs(paths.output_charts)
    chart_manifest_df = generate_chart_suite(paths.output_charts, movies_modeled, movies_filtered, analysis_results)
    chart_manifest_path = paths.output_charts / "chart_manifest.csv"
    chart_selection_df = build_chart_selection_plan(chart_manifest_df)
    chart_selection_csv_path = write_csv(chart_selection_df, paths.output_reports / "chart_selection_plan.csv")
    chart_selection_md_path = _write_chart_selection_markdown(chart_selection_df, paths.output_reports)

    findings_df = write_executive_summary(
        analysis_results,
        chart_selection_df,
        paths.output_reports / "executive_summary.md",
    )
    findings_csv_path = write_csv(findings_df, paths.output_reports / "executive_key_findings.csv")

    slide_content_path = write_15_slide_presentation(
        analysis_results,
        chart_selection_df,
        findings_df,
        paths.output_slides / "executive_presentation_15_slides.md",
    )

    bias_report_path = _write_bias_report(analysis_results["bias_limitations"], paths.output_reports)

    run_summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows_raw_movies": int(len(raw_tables.movies_metadata)),
        "rows_modeled_movies": int(len(movies_modeled)),
        "rows_filtered_movies": int(len(movies_filtered)),
        "filter_pass_rate_pct": round((len(movies_filtered) / len(movies_modeled) * 100) if len(movies_modeled) else 0.0, 2),
        "data_directory": _to_summary_path(data_raw_dir, settings.project_root),
        "chart_count": int(len(chart_manifest_df)),
        "chart_manifest": _to_summary_path(chart_manifest_path, settings.project_root),
        "chart_selection_csv": _to_summary_path(chart_selection_csv_path, settings.project_root),
        "chart_selection_md": _to_summary_path(chart_selection_md_path, settings.project_root),
        "bias_report": _to_summary_path(bias_report_path, settings.project_root),
        "executive_summary": _to_summary_path(paths.output_reports / "executive_summary.md", settings.project_root),
        "executive_key_findings": _to_summary_path(findings_csv_path, settings.project_root),
        "slide_content": _to_summary_path(slide_content_path, settings.project_root),
        "analysis_table_count": int(len(saved_analysis_paths)),
    }

    run_summary_path = paths.output_reports / "run_summary.json"
    run_summary_path.write_text(json.dumps(run_summary, indent=2), encoding="utf-8")

    return run_summary
