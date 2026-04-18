from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from src.visualization.common_plots import (
    currency_formatter,
    set_insight_title,
    set_professional_legend,
    to_business_label,
    wrapped_label,
)
from src.visualization.export import save_chart_manifest, save_figure
from src.visualization.style import PALETTE, apply_style


def _register(
    manifest: list[dict[str, Any]],
    chart_id: str,
    filename: str,
    title: str,
    business_question: str,
    insight: str,
) -> None:
    manifest.append(
        {
            "chart_id": chart_id,
            "filename": filename,
            "title": title,
            "business_question": business_question,
            "insight": insight,
        }
    )


def _clean_axis_labels(ax) -> None:
    ax.set_xlabel(to_business_label(ax.get_xlabel()) if ax.get_xlabel() else "")
    ax.set_ylabel(to_business_label(ax.get_ylabel()) if ax.get_ylabel() else "")


def _set_categorical_ticks(ax, axis: str = "y", width: int = 24) -> None:
    if axis == "y":
        ticks = ax.get_yticks()
        labels = [wrapped_label(t.get_text(), width=width) for t in ax.get_yticklabels()]
        ax.set_yticks(ticks)
        ax.set_yticklabels(labels)
    else:
        ticks = ax.get_xticks()
        labels = [wrapped_label(t.get_text(), width=width) for t in ax.get_xticklabels()]
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels)


def _compact_value(value: float) -> str:
    abs_value = abs(float(value))
    sign = "-" if value < 0 else ""
    if abs_value >= 1_000_000_000:
        return f"{sign}{abs_value/1_000_000_000:.1f}B"
    if abs_value >= 1_000_000:
        return f"{sign}{abs_value/1_000_000:.1f}M"
    if abs_value >= 1_000:
        return f"{sign}{abs_value/1_000:.1f}K"
    if abs_value >= 100:
        return f"{sign}{abs_value:,.0f}"
    return f"{sign}{abs_value:,.1f}"


def _label_bar_container(
    ax,
    container,
    orientation: str,
    label_fn,
    fontsize: int = 8,
) -> None:
    for patch in container:
        if orientation == "vertical":
            value = float(patch.get_height())
            x = patch.get_x() + patch.get_width() / 2
            y = value
            y_offset = 3 if value >= 0 else -5
            va = "bottom" if value >= 0 else "top"
            ax.annotate(
                label_fn(value),
                (x, y),
                xytext=(0, y_offset),
                textcoords="offset points",
                ha="center",
                va=va,
                fontsize=fontsize,
                color=PALETTE["gray"],
            )
        else:
            value = float(patch.get_width())
            x = value
            y = patch.get_y() + patch.get_height() / 2
            x_offset = 4 if value >= 0 else -4
            ha = "left" if value >= 0 else "right"
            ax.annotate(
                label_fn(value),
                (x, y),
                xytext=(x_offset, 0),
                textcoords="offset points",
                ha=ha,
                va="center",
                fontsize=fontsize,
                color=PALETTE["gray"],
            )


def _fmt_pct(value: float) -> str:
    return f"{value:.1f}%"


def _fmt_ratio(value: float) -> str:
    return f"{value:.2f}x"


def _fmt_score(value: float) -> str:
    return f"{value:.1f}/100"


def _fmt_pp(value: float) -> str:
    return f"{value:.1f}pp"


def _fmt_delta(delta_value: float, unit: str) -> str:
    sign = "+" if delta_value >= 0 else "-"
    return f"{sign}{abs(delta_value):.1f}{unit} vs benchmark"


def _kpi_delta_vs_target(value: float, target: float, higher_is_better: bool) -> tuple[float, bool]:
    if higher_is_better:
        delta = value - target
        return delta, delta >= 0
    delta = target - value
    return delta, delta >= 0


def _draw_kpi_card(ax, x: float, y: float, w: float, h: float, card: dict[str, Any]) -> None:
    trend_color = PALETTE["green"] if card["is_good"] else PALETTE["red"]
    triangle_marker = "^" if card["is_good"] else "v"
    card_bg = "#FFFFFF"

    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.012,rounding_size=0.02",
            linewidth=1.2,
            edgecolor="#D6DDE3",
            facecolor=card_bg,
            alpha=0.98,
            transform=ax.transAxes,
            clip_on=False,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (x, y + h - 0.03),
            w,
            0.03,
            boxstyle="round,pad=0.0,rounding_size=0.02",
            linewidth=0,
            facecolor=trend_color,
            alpha=0.22,
            transform=ax.transAxes,
            clip_on=False,
        )
    )

    ax.text(
        x + 0.02,
        y + h - 0.065,
        card["label"],
        fontsize=10.2,
        fontweight="semibold",
        color="#2D3742",
        transform=ax.transAxes,
        va="top",
    )
    ax.text(
        x + 0.02,
        y + h - 0.17,
        card["value_text"],
        fontsize=20,
        fontweight="bold",
        color="#1F2933",
        transform=ax.transAxes,
        va="top",
    )
    ax.scatter(
        [x + w - 0.055],
        [y + h - 0.19],
        marker=triangle_marker,
        s=120,
        color=trend_color,
        transform=ax.transAxes,
        zorder=5,
    )
    ax.text(
        x + 0.02,
        y + 0.08,
        f"Benchmark: {card['benchmark_text']}",
        fontsize=8.7,
        color=PALETTE["gray"],
        transform=ax.transAxes,
        va="bottom",
    )
    ax.text(
        x + 0.02,
        y + 0.03,
        card["delta_text"],
        fontsize=8.8,
        color=trend_color,
        transform=ax.transAxes,
        va="bottom",
        fontweight="semibold",
    )


def generate_chart_suite(
    charts_dir: Path,
    movies_all: pd.DataFrame,
    movies_filtered: pd.DataFrame,
    analysis_results: dict[str, dict[str, Any]],
) -> pd.DataFrame:
    apply_style()
    charts_dir.mkdir(parents=True, exist_ok=True)
    manifest_rows: list[dict[str, Any]] = []

    dq = analysis_results["data_quality"]
    desc = analysis_results["descriptive_stats"]
    dist = analysis_results["distribution"]
    comp = analysis_results["comparative"]
    trend = analysis_results["trend"]
    rel = analysis_results["relationship"]
    adv = analysis_results["advanced"]
    summary_metrics = dq.get("summary_metrics", {})
    roi_series = pd.to_numeric(movies_filtered["roi"], errors="coerce") if "roi" in movies_filtered.columns else pd.Series(dtype="float64")

    quality_score = float(summary_metrics.get("overall_quality_score_pct", np.nan))
    pass_rate = float(summary_metrics.get("filter_pass_rate_pct", np.nan))
    rep_gap = float(summary_metrics.get("max_representation_gap_pct_points", np.nan))
    median_roi = float(roi_series.median()) if not roi_series.empty else np.nan
    profitable_share = float((roi_series > 0).mean() * 100) if not roi_series.empty else np.nan

    company_top5_share = np.nan
    concentration_summary = adv.get("concentration_summary", pd.DataFrame())
    if not concentration_summary.empty:
        company_row = concentration_summary[concentration_summary["dimension"] == "company"]
        if not company_row.empty:
            company_top5_share = float(company_row.iloc[0]["top_5_share_pct"])

    rows_total = float(summary_metrics.get("rows_total", len(movies_all)))
    rows_filtered = float(summary_metrics.get("rows_filtered", len(movies_filtered)))
    excluded_rows = max(rows_total - rows_filtered, 0.0)
    excluded_pct = max(100.0 - pass_rate, 0.0) if pd.notna(pass_rate) else np.nan
    profit_series = pd.to_numeric(movies_filtered["profit"], errors="coerce") if "profit" in movies_filtered.columns else pd.Series(dtype="float64")
    budget_series = pd.to_numeric(movies_filtered["budget_clean"], errors="coerce") if "budget_clean" in movies_filtered.columns else pd.Series(dtype="float64")
    unprofitable_count = int((roi_series <= 0).sum()) if not roi_series.empty else 0
    capital_at_risk = float(budget_series[(profit_series < 0) & budget_series.notna()].clip(lower=0).sum()) if (not budget_series.empty and not profit_series.empty) else np.nan

    rep_summary = dq.get("representation_imbalance_summary", pd.DataFrame()).copy()
    rep_dims_affected = int((rep_summary.get("imbalanced_categories", pd.Series(dtype="float64")) > 0).sum()) if not rep_summary.empty else 0
    rep_categories_affected = int(rep_summary.get("imbalanced_categories", pd.Series(dtype="float64")).sum()) if not rep_summary.empty else 0

    yearly_trend = trend.get("yearly_trend", pd.DataFrame()).copy()
    if not yearly_trend.empty and "release_year" in yearly_trend.columns:
        yearly_trend = yearly_trend.sort_values("release_year").reset_index(drop=True)

    def _series_by_year(df: pd.DataFrame, value_col: str, agg: str, scale: float = 1.0) -> pd.Series:
        if df.empty or "release_year" not in df.columns or value_col not in df.columns:
            return pd.Series(dtype="float64")
        tmp = df[["release_year", value_col]].copy()
        tmp["release_year"] = pd.to_numeric(tmp["release_year"], errors="coerce")
        tmp[value_col] = pd.to_numeric(tmp[value_col], errors="coerce")
        tmp = tmp.dropna(subset=["release_year", value_col])
        if tmp.empty:
            return pd.Series(dtype="float64")
        if agg == "mean":
            s = tmp.groupby("release_year")[value_col].mean()
        elif agg == "median":
            s = tmp.groupby("release_year")[value_col].median()
        else:
            s = tmp.groupby("release_year")[value_col].sum()
        return (s.sort_index() * scale).dropna()

    quality_series = _series_by_year(movies_all, "completeness_score", "mean", scale=100.0)
    pass_series = _series_by_year(movies_all, "analysis_pass", "mean", scale=100.0)
    profit_share_series = pd.Series(dtype="float64")
    if "release_year" in movies_filtered.columns and "roi" in movies_filtered.columns:
        pf = movies_filtered[["release_year", "roi"]].copy()
        pf["release_year"] = pd.to_numeric(pf["release_year"], errors="coerce")
        pf["roi"] = pd.to_numeric(pf["roi"], errors="coerce")
        pf = pf.dropna(subset=["release_year", "roi"])
        if not pf.empty:
            profit_share_series = (pf.groupby("release_year")["roi"].apply(lambda s: float((s > 0).mean() * 100))).sort_index()
    roi_series_year = _series_by_year(yearly_trend, "median_roi", "median")

    company_top5_series = pd.Series(dtype="float64")
    company_expanded = comp.get("company_expanded", pd.DataFrame()).copy()
    if not company_expanded.empty and {"release_year", "name", "revenue_clean"}.issubset(company_expanded.columns):
        cdf = company_expanded[["release_year", "name", "revenue_clean"]].copy()
        cdf["release_year"] = pd.to_numeric(cdf["release_year"], errors="coerce")
        cdf["revenue_clean"] = pd.to_numeric(cdf["revenue_clean"], errors="coerce")
        cdf = cdf.dropna(subset=["release_year", "name", "revenue_clean"])
        if not cdf.empty:
            rows = []
            for yr, grp in cdf.groupby("release_year"):
                by_company = grp.groupby("name", as_index=False)["revenue_clean"].sum().sort_values("revenue_clean", ascending=False)
                total = float(by_company["revenue_clean"].sum())
                share = float(by_company["revenue_clean"].head(5).sum() / total * 100.0) if total > 0 else np.nan
                rows.append({"release_year": yr, "top5_share": share})
            if rows:
                company_top5_series = pd.DataFrame(rows).sort_values("release_year")["top5_share"]

    def _trend_signal(series: pd.Series, higher_is_better: bool, tol: float = 0.04) -> tuple[str, str, str]:
        s = pd.to_numeric(series, errors="coerce").dropna()
        if s.shape[0] < 6:
            return "FLAT", "No reliable trend", PALETTE["gray"]
        prev = float(s.iloc[-6:-3].median())
        curr = float(s.iloc[-3:].median())
        if not np.isfinite(prev) or abs(prev) < 1e-9:
            return "FLAT", "Stable", PALETTE["gray"]
        delta_pct = (curr - prev) / abs(prev)
        if higher_is_better:
            improving = delta_pct > tol
            deteriorating = delta_pct < -tol
        else:
            improving = delta_pct < -tol
            deteriorating = delta_pct > tol
        if improving:
            return "UP", f"Improving ({delta_pct:+.1%})", PALETTE["green"]
        if deteriorating:
            return "DOWN", f"Deteriorating ({delta_pct:+.1%})", PALETTE["red"]
        return "FLAT", f"Stable ({delta_pct:+.1%})", PALETTE["gray"]

    def _priority_status(value: float, acceptable: float, higher_is_better: bool) -> str:
        if higher_is_better:
            if value >= acceptable:
                return "Healthy"
            if value >= acceptable * 0.85:
                return "Watch"
            return "Critical"
        if value <= acceptable:
            return "Healthy"
        if value <= acceptable * 1.5:
            return "Watch"
        return "Critical"

    def _health_score(value: float, acceptable: float, optimal: float, higher_is_better: bool) -> float:
        if higher_is_better:
            if value >= optimal:
                return 100.0
            if value >= acceptable:
                denom = max(optimal - acceptable, 1e-9)
                return 70.0 + 30.0 * (value - acceptable) / denom
            denom = max(acceptable, 1e-9)
            return max(0.0, min(70.0, 70.0 * (value / denom)))
        if value <= optimal:
            return 100.0
        if value <= acceptable:
            denom = max(acceptable - optimal, 1e-9)
            return 70.0 + 30.0 * (acceptable - value) / denom
        cap = max(acceptable * 2.0, acceptable + 1e-9)
        return max(0.0, min(70.0, 70.0 * (1.0 - (value - acceptable) / (cap - acceptable))))

    status_colors = {"Critical": "#C0392B", "Watch": "#B9770E", "Healthy": "#2E8B57"}
    section_order = ["Data Health", "Performance", "Risk & Structure"]
    kpi_insight_map = {
        "Data Credibility Score": "Decision signal remains acceptable but is trending weaker.",
        "Filter Pass Rate": "Usable coverage is narrow and constrains portfolio confidence.",
        "Median Portfolio ROI": "Returns remain above break-even with moderate resilience.",
        "Profitable Movie Share": "Loss exposure dominates and requires immediate slate correction.",
        "Top-5 Company Concentration": "Concentration is low; diversification posture is healthy.",
        "Maximum Representation Gap": "Bias risk is materially above tolerance in key segments.",
    }

    kpi_cards: list[dict[str, Any]] = []
    for cfg in [
        {
            "section": "Data Health",
            "label": "Data Credibility Score",
            "value": quality_score,
            "value_fmt": _fmt_score,
            "acceptable": 85.0,
            "optimal": 92.0,
            "higher_is_better": True,
            "range_text": "Acceptable >=85 | Optimal >=92",
            "impact_text": f"Affects {int(rows_filtered):,} decision-grade rows.",
            "action_text": "Close high-severity quality backlog to protect credibility.",
            "confidence": "High",
            "trend_series": quality_series,
        },
        {
            "section": "Data Health",
            "label": "Filter Pass Rate",
            "value": pass_rate,
            "value_fmt": _fmt_pct,
            "acceptable": 15.0,
            "optimal": 20.0,
            "higher_is_better": True,
            "range_text": "Acceptable >=15% | Optimal >=20%",
            "impact_text": f"Excludes {excluded_rows:,.0f} rows ({excluded_pct:.1f}% of portfolio).",
            "action_text": "Prioritize high-value field completion to widen usable coverage.",
            "confidence": "High",
            "trend_series": pass_series,
        },
        {
            "section": "Performance",
            "label": "Median Portfolio ROI",
            "value": median_roi,
            "value_fmt": _fmt_ratio,
            "acceptable": 1.0,
            "optimal": 1.8,
            "higher_is_better": True,
            "range_text": "Acceptable >=1.0x | Optimal >=1.8x",
            "impact_text": (
                f"Break-even buffer: {median_roi - 1.0:+.2f}x."
                if pd.notna(median_roi)
                else "Break-even buffer: unavailable."
            ),
            "action_text": "Allocate toward segments with stable risk-adjusted return.",
            "confidence": "Medium",
            "trend_series": roi_series_year,
        },
        {
            "section": "Performance",
            "label": "Profitable Movie Share",
            "value": profitable_share,
            "value_fmt": _fmt_pct,
            "acceptable": 75.0,
            "optimal": 82.0,
            "higher_is_better": True,
            "range_text": "Acceptable >=75% | Optimal >=82%",
            "impact_text": (
                f"Unprofitable: {100.0 - profitable_share:.1f}% ({unprofitable_count:,} films), "
                f"capital at risk ${_compact_value(capital_at_risk)}."
                if pd.notna(profitable_share)
                else "Unprofitable exposure unavailable."
            ),
            "action_text": "Tighten slate mix where downside concentration persists.",
            "confidence": "High" if roi_series.notna().sum() >= 1000 else "Medium",
            "trend_series": profit_share_series,
        },
        {
            "section": "Risk & Structure",
            "label": "Top-5 Company Concentration",
            "value": company_top5_share,
            "value_fmt": _fmt_pct,
            "acceptable": 60.0,
            "optimal": 40.0,
            "higher_is_better": False,
            "range_text": "Acceptable <=60% | Optimal <=40%",
            "impact_text": (
                f"{company_top5_share:.1f}% of revenue is tied to top-5 companies."
                if pd.notna(company_top5_share)
                else "Company concentration exposure unavailable."
            ),
            "action_text": "Maintain diversification guardrails; monitor monthly drift.",
            "confidence": "Medium",
            "trend_series": company_top5_series,
        },
        {
            "section": "Risk & Structure",
            "label": "Maximum Representation Gap",
            "value": rep_gap,
            "value_fmt": _fmt_pp,
            "acceptable": 10.0,
            "optimal": 5.0,
            "higher_is_better": False,
            "range_text": "Acceptable <=10pp | Optimal <=5pp",
            "impact_text": f"Up to {rep_gap:.1f}pp skew across {rep_dims_affected} dimensions ({rep_categories_affected} categories).",
            "action_text": "Use stratified reporting before strategic deployment.",
            "confidence": "Medium",
            "trend_series": pd.Series(dtype="float64"),
        },
    ]:
        if pd.isna(cfg["value"]):
            continue
        value = float(cfg["value"])
        status = _priority_status(value, float(cfg["acceptable"]), bool(cfg["higher_is_better"]))
        health = _health_score(value, float(cfg["acceptable"]), float(cfg["optimal"]), bool(cfg["higher_is_better"]))
        delta_vs_target, _ = _kpi_delta_vs_target(value, float(cfg["acceptable"]), bool(cfg["higher_is_better"]))
        value_text = cfg["value_fmt"](value)
        if cfg["value_fmt"] == _fmt_score:
            gap_text = f"{delta_vs_target:+.1f} pts"
        elif cfg["value_fmt"] in (_fmt_pct, _fmt_pp):
            gap_text = f"{delta_vs_target:+.1f} pp"
        else:
            gap_text = f"{delta_vs_target:+.2f}x"
        t_symbol, t_text, t_color = _trend_signal(pd.Series(cfg["trend_series"]), bool(cfg["higher_is_better"]))
        if pd.Series(cfg["trend_series"]).dropna().shape[0] < 6:
            t_text = "Snapshot only"
            t_color = PALETTE["gray"]
        kpi_cards.append(
            {
                "section": cfg["section"],
                "label": cfg["label"],
                "value_text": value_text,
                "status": status,
                "status_color": status_colors[status],
                "health_score": float(np.clip(health, 0.0, 100.0)),
                "range_text": cfg["range_text"],
                "range_compact": cfg["range_text"].replace("Acceptable ", "").replace("Optimal ", "Opt "),
                "gap_text": gap_text,
                "delta_text": _fmt_delta(float(delta_vs_target), " pp" if "%" in cfg["value_fmt"](value) or "pp" in cfg["value_fmt"](value) else " x"),
                "impact_text": cfg["impact_text"],
                "insight_text": kpi_insight_map.get(cfg["label"], "Signal requires targeted monitoring."),
                "action_text": cfg["action_text"],
                "trend_symbol": t_symbol,
                "trend_text": t_text,
                "trend_color": t_color,
                "confidence": cfg["confidence"],
                "is_critical": status == "Critical",
            }
        )

    if kpi_cards:
        priority_order = {"Critical": 0, "Watch": 1, "Healthy": 2}
        section_order_map = {name: idx for idx, name in enumerate(section_order)}
        kpi_cards = sorted(
            kpi_cards,
            key=lambda c: (
                priority_order.get(c["status"], 99),
                section_order_map.get(c["section"], 99),
                c["label"],
            ),
        )

        fig, ax = plt.subplots(figsize=(14.4, 7.6))
        ax.set_axis_off()
        fig.subplots_adjust(top=0.95, left=0.03, right=0.99, bottom=0.03)

        fig.text(
            0.045,
            0.967,
            "Portfolio health is mixed: two critical gaps require immediate action",
            ha="left",
            va="top",
            fontsize=16.2,
            fontweight="bold",
            color="#1F2933",
        )
        fig.text(
            0.045,
            0.924,
            "Square KPI cards highlight priority, target distance, trend direction, and business impact for rapid executive decisions.",
            ha="left",
            va="top",
            fontsize=9.8,
            color=PALETTE["gray"],
        )

        status_counts = {k: int(sum(1 for c in kpi_cards if c["status"] == k)) for k in ["Critical", "Watch", "Healthy"]}
        panel_x, panel_w = 0.05, 0.90
        banner_y = 0.892
        banner_x, banner_w, banner_h = panel_x, panel_w, 0.10
        ax.add_patch(
            FancyBboxPatch(
                (banner_x, banner_y),
                banner_w,
                banner_h,
                boxstyle="round,pad=0.010,rounding_size=0.02",
                linewidth=1.1,
                edgecolor="#D3DBE3",
                facecolor="#F8FAFC",
                transform=ax.transAxes,
                clip_on=False,
            )
        )
        chip_specs = [("Critical", "#C0392B"), ("Watch", "#B9770E"), ("Healthy", "#2E8B57")]
        pad_x = 0.012
        gap_x = 0.012
        slot_w = (banner_w - 2 * pad_x - 3 * gap_x) / 4.0
        chip_h = 0.050
        chip_y = banner_y + (banner_h - chip_h) / 2.0
        for i, (status_key, color) in enumerate(chip_specs):
            x0 = banner_x + pad_x + i * (slot_w + gap_x)
            ax.add_patch(
                FancyBboxPatch(
                    (x0, chip_y),
                    slot_w,
                    chip_h,
                    boxstyle="round,pad=0.006,rounding_size=0.015",
                    linewidth=0,
                    facecolor=color,
                    alpha=0.95,
                    transform=ax.transAxes,
                )
            )
            ax.text(
                x0 + slot_w / 2.0,
                chip_y + chip_h / 2.0,
                f"{status_counts[status_key]} {status_key}",
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=10.2,
                color="white",
                fontweight="semibold",
            )
        msg_x0 = banner_x + pad_x + 3 * (slot_w + gap_x)
        ax.add_patch(
            FancyBboxPatch(
                (msg_x0, chip_y),
                slot_w,
                chip_h,
                boxstyle="round,pad=0.006,rounding_size=0.015",
                linewidth=0.9,
                edgecolor="#D5DEE7",
                facecolor="#EDF2F7",
                transform=ax.transAxes,
                clip_on=False,
            )
        )
        ax.text(
            msg_x0 + slot_w / 2.0,
            chip_y + chip_h / 2.0,
            "Fix critical KPIs first,\nthen close watch-list drift.",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=9.0,
            color="#445261",
            fontweight="semibold",
        )

        def _wrap_clip(text: str, width: int, max_lines: int) -> str:
            lines = textwrap.wrap(str(text).strip(), width=width)
            if not lines:
                return ""
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                if len(lines[-1]) > 3:
                    lines[-1] = lines[-1][:-3] + "..."
            return "\n".join(lines)

        trend_map = {"UP": "Improving", "DOWN": "Deteriorating", "FLAT": "Stable"}
        card_bg = {"Critical": "#FFF4F2", "Watch": "#FFF8EE", "Healthy": "#F3FBF6"}
        card_edge = {"Critical": "#E5B7B2", "Watch": "#E3CFA9", "Healthy": "#B9DEC9"}

        n_cards = len(kpi_cards)
        cols = 3
        rows = int(np.ceil(n_cards / cols))
        grid_x, grid_y, grid_w, grid_h = panel_x, 0.035, panel_w, 0.775
        gap_x, gap_y = 0.030, 0.040
        card_w = (grid_w - gap_x * (cols - 1)) / cols
        card_h = (grid_h - gap_y * (rows - 1)) / max(rows, 1)

        # Match the banner frame geometry with the card-zone frame for a unified dashboard structure.
        ax.add_patch(
            FancyBboxPatch(
                (grid_x, grid_y),
                grid_w,
                grid_h,
                boxstyle="round,pad=0.010,rounding_size=0.02",
                linewidth=1.1,
                edgecolor="#D3DBE3",
                facecolor="#FFFFFF",
                transform=ax.transAxes,
                clip_on=False,
                zorder=0,
            )
        )

        for idx, card in enumerate(kpi_cards):
            row = idx // cols
            col_idx = idx % cols
            x0 = grid_x + col_idx * (card_w + gap_x)
            y0 = grid_y + (rows - 1 - row) * (card_h + gap_y)

            ax.add_patch(
                FancyBboxPatch(
                    (x0, y0),
                    card_w,
                    card_h,
                    boxstyle="round,pad=0.008,rounding_size=0.016",
                    linewidth=1.15,
                    edgecolor=card_edge[card["status"]],
                    facecolor=card_bg[card["status"]],
                    transform=ax.transAxes,
                    clip_on=False,
                )
            )
            ax.add_patch(
                Rectangle(
                    (x0, y0 + card_h - 0.020),
                    card_w,
                    0.020,
                    transform=ax.transAxes,
                    facecolor=card["status_color"],
                    edgecolor="none",
                    alpha=0.96,
                )
            )

            ax.text(
                x0 + 0.015,
                y0 + card_h - 0.035,
                card["section"],
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=8.3,
                color="#5B6875",
            )

            pill_w, pill_h = 0.086, 0.030
            px, py = x0 + card_w - pill_w - 0.012, y0 + card_h - pill_h - 0.030
            ax.add_patch(
                FancyBboxPatch(
                    (px, py),
                    pill_w,
                    pill_h,
                    boxstyle="round,pad=0.004,rounding_size=0.010",
                    linewidth=0,
                    facecolor=card["status_color"],
                    transform=ax.transAxes,
                    clip_on=False,
                )
            )
            ax.text(
                px + pill_w / 2.0,
                py + pill_h / 2.0,
                card["status"],
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontsize=8.0,
                color="white",
                fontweight="semibold",
            )

            ax.text(
                x0 + 0.015,
                y0 + card_h - 0.080,
                _wrap_clip(card["label"], 22, 2),
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=9.8,
                color="#1F2933",
                fontweight="semibold",
            )
            ax.text(
                x0 + 0.015,
                y0 + card_h - 0.160,
                card["value_text"],
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=18,
                color="#182230",
                fontweight="bold",
            )
            ax.text(
                x0 + 0.015,
                y0 + 0.108,
                _wrap_clip(f"Insight: {card['insight_text']}", 40, 2),
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=7.9,
                color="#43505D",
            )
            ax.text(
                x0 + 0.015,
                y0 + 0.069,
                _wrap_clip(f"Target: {card['range_compact']} | Gap: {card['gap_text']}", 44, 1),
                transform=ax.transAxes,
                ha="left",
                va="top",
                fontsize=7.9,
                color="#5A6672",
            )
            trend_marker = {"UP": "^", "DOWN": "v", "FLAT": ">"}.get(card["trend_symbol"], ">")
            trend_color = card["trend_color"] if card["trend_symbol"] != "FLAT" else "#7A8794"
            ax.scatter(
                [x0 + 0.020],
                [y0 + 0.030],
                marker=trend_marker,
                s=52,
                color=trend_color,
                transform=ax.transAxes,
                zorder=5,
            )
            ax.text(
                x0 + 0.033,
                y0 + 0.031,
                f"Trend: {trend_map.get(card['trend_symbol'], 'Stable')}",
                transform=ax.transAxes,
                ha="left",
                va="center",
                fontsize=8.1,
                color=trend_color,
                fontweight="semibold",
            )

        fig._tight_layout_rect = (0.0, 0.0, 1.0, 0.94)
        fig._tight_layout_pad = 0.8
        file_name = "00_executive_kpi_cards.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "00",
            file_name,
            "Executive KPI square-card dashboard",
            "Where is the portfolio healthy, where is risk concentrated, and what action is required immediately?",
            "Square KPI cards make status, target gap, trend signal, impact, and action priority visible at a glance.",
        )

    missing_df = dq["missingness"].copy()
    if not missing_df.empty:
        missing_df["field_key"] = (
            missing_df["field"]
            .astype(str)
            .str.lower()
            .str.replace(r"[^a-z0-9]+", "_", regex=True)
            .str.strip("_")
        )
        completeness_lookup = missing_df.set_index("field_key")["completeness_pct"].to_dict()

        field_catalog = [
            {
                "field_name": "Revenue",
                "aliases": ["revenue_clean", "revenue"],
                "category": "Financial Signals",
                "impact_level": "High",
                "decision_use": "Financial forecasting",
                "usage_outputs": 8,
                "action_note": "Prioritize external sourcing and backfill.",
            },
            {
                "field_name": "Budget",
                "aliases": ["budget_clean", "budget"],
                "category": "Financial Signals",
                "impact_level": "High",
                "decision_use": "Investment allocation",
                "usage_outputs": 7,
                "action_note": "Expand budget coverage through enrichment.",
            },
            {
                "field_name": "ROI",
                "aliases": ["roi"],
                "category": "Financial Signals",
                "impact_level": "High",
                "decision_use": "Performance evaluation",
                "usage_outputs": 6,
                "action_note": "Backfill with validated financial inputs.",
            },
            {
                "field_name": "Profit",
                "aliases": ["profit"],
                "category": "Financial Signals",
                "impact_level": "High",
                "decision_use": "Risk-adjusted return",
                "usage_outputs": 6,
                "action_note": "Strengthen reconciliation checks.",
            },
            {
                "field_name": "Vote Count",
                "aliases": ["vote_count_clean", "vote_count"],
                "category": "Audience / Engagement",
                "impact_level": "Medium",
                "decision_use": "Confidence calibration",
                "usage_outputs": 5,
                "action_note": "Monitor; stabilize source feeds.",
            },
            {
                "field_name": "Vote Average",
                "aliases": ["vote_average_clean", "vote_average"],
                "category": "Audience / Engagement",
                "impact_level": "Medium",
                "decision_use": "Quality signal benchmarking",
                "usage_outputs": 5,
                "action_note": "Maintain validation controls.",
            },
            {
                "field_name": "Runtime",
                "aliases": ["runtime_clean", "runtime"],
                "category": "Structural Attributes",
                "impact_level": "Medium",
                "decision_use": "Operational profiling",
                "usage_outputs": 4,
                "action_note": "Target anomaly cleanup only.",
            },
            {
                "field_name": "Collection",
                "aliases": ["belongs_to_collection_name", "belongs_to_collection"],
                "category": "Structural Attributes",
                "impact_level": "Medium",
                "decision_use": "Franchise concentration",
                "usage_outputs": 3,
                "action_note": "Use with caution for segment cuts.",
            },
            {
                "field_name": "Homepage",
                "aliases": ["homepage"],
                "category": "Metadata / Descriptive",
                "impact_level": "Low",
                "decision_use": "Marketing context",
                "usage_outputs": 1,
                "action_note": "Low urgency; defer remediation.",
            },
            {
                "field_name": "Tagline",
                "aliases": ["tagline"],
                "category": "Metadata / Descriptive",
                "impact_level": "Low",
                "decision_use": "Creative metadata",
                "usage_outputs": 1,
                "action_note": "Deprioritize in core governance.",
            },
        ]

        rows = []
        for item in field_catalog:
            completeness_val = np.nan
            for alias in item["aliases"]:
                key = (
                    str(alias)
                    .lower()
                    .replace("-", "_")
                    .replace(" ", "_")
                )
                key = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in key).strip("_")
                if key in completeness_lookup:
                    completeness_val = float(completeness_lookup[key])
                    break
            if np.isfinite(completeness_val):
                rows.append(
                    {
                        "field_name": item["field_name"],
                        "category": item["category"],
                        "impact_level": item["impact_level"],
                        "decision_use": item["decision_use"],
                        "usage_outputs": int(item["usage_outputs"]),
                        "action_note": item["action_note"],
                        "completeness_pct": float(completeness_val),
                    }
                )

        if rows:
            plot_df = pd.DataFrame(rows)
            impact_weight = {"High": 1.60, "Medium": 1.10, "Low": 0.65}
            # Colorblind-safe (Okabe-Ito-inspired) plus hatch encoding for non-color discrimination.
            impact_color = {"High": "#D55E00", "Medium": "#0072B2", "Low": "#7A7A7A"}
            impact_hatch = {"High": "", "Medium": "//", "Low": ".."}
            category_order = {
                "Financial Signals": 0,
                "Audience / Engagement": 1,
                "Structural Attributes": 2,
                "Metadata / Descriptive": 3,
            }

            min_usable_threshold = 70.0
            high_conf_threshold = 90.0
            plot_df["gap_to_usable"] = (min_usable_threshold - plot_df["completeness_pct"]).clip(lower=0.0)
            plot_df["priority_score"] = (
                plot_df["gap_to_usable"]
                * plot_df["impact_level"].map(impact_weight)
                * (1.0 + plot_df["usage_outputs"] / 10.0)
            )
            plot_df["priority_rank"] = 0
            priority_order_idx = plot_df[plot_df["priority_score"] > 0].sort_values("priority_score", ascending=False).index
            for rank, idx in enumerate(priority_order_idx, start=1):
                plot_df.loc[idx, "priority_rank"] = rank

            plot_df["category_order"] = plot_df["category"].map(category_order).fillna(99).astype(int)
            plot_df = plot_df.sort_values(
                ["category_order", "priority_score", "completeness_pct"],
                ascending=[True, False, True],
            ).reset_index(drop=True)

            fig, ax = plt.subplots(figsize=(13.8, 8.0))
            fig.subplots_adjust(top=0.80, bottom=0.11, left=0.26, right=0.98)

            ax.axvspan(0, min_usable_threshold, color="#F6F8FA", alpha=1.0, zorder=0)
            ax.axvspan(min_usable_threshold, high_conf_threshold, color="#EEF3F7", alpha=1.0, zorder=0)
            ax.axvspan(high_conf_threshold, 100, color="#EAF4F0", alpha=1.0, zorder=0)
            ax.axvspan(100.0, 123.0, color="#F3F6F9", alpha=1.0, zorder=0)

            y_pos = np.arange(len(plot_df))
            bar_colors = plot_df["impact_level"].map(impact_color)
            bars = ax.barh(
                y_pos,
                plot_df["completeness_pct"],
                color=bar_colors,
                alpha=0.72,
                edgecolor=bar_colors,
                linewidth=1.0,
                height=0.68,
                zorder=2,
            )
            for bar, impact_level in zip(bars, plot_df["impact_level"]):
                bar.set_hatch(impact_hatch.get(str(impact_level), ""))
                bar.set_edgecolor("#5F6B78")
                bar.set_linewidth(0.8)
                bar.set_alpha(0.84)

            ax.scatter(
                plot_df["completeness_pct"],
                y_pos,
                s=plot_df["usage_outputs"] * 22 + 32,
                c="white",
                edgecolors=bar_colors,
                linewidths=1.4,
                zorder=3,
            )

            value_freq = plot_df["completeness_pct"].round(1).value_counts().to_dict()
            value_seen: dict[float, int] = {}
            for i, row in plot_df.iterrows():
                val = float(row["completeness_pct"])
                label_x = val + 1.0
                label_ha = "left"
                label_y = float(i)
                if val >= 99.0:
                    label_x = 99.0
                    label_ha = "right"
                    val_key = round(val, 1)
                    seen_idx = int(value_seen.get(val_key, 0))
                    if int(value_freq.get(val_key, 0)) > 1:
                        label_y = float(i) + (-0.14 if seen_idx % 2 == 0 else 0.14)
                    value_seen[val_key] = seen_idx + 1
                ax.text(
                    label_x,
                    label_y,
                    f"{val:.1f}%",
                    ha=label_ha,
                    va="center",
                    fontsize=8.5,
                    color="#2D3742",
                    fontweight="semibold",
                    zorder=4,
                )
                decision_label_map = {
                    "Financial forecasting": "Forecasting",
                    "Investment allocation": "Allocation",
                    "Performance evaluation": "Performance",
                    "Risk-adjusted return": "Risk-return",
                    "Confidence calibration": "Confidence",
                    "Quality signal benchmarking": "Quality signal",
                    "Franchise concentration": "Franchise",
                    "Operational profiling": "Operations",
                    "Marketing context": "Marketing",
                    "Creative metadata": "Metadata",
                }
                decision_txt = f"{decision_label_map.get(str(row['decision_use']), str(row['decision_use']))} ({int(row['usage_outputs'])})"
                ax.text(
                    103.5,
                    i,
                    decision_label_map.get(str(row["decision_use"]), str(row["decision_use"])),
                    ha="left",
                    va="center",
                    fontsize=8.0,
                    color="#42505E",
                    zorder=4,
                )
                ax.text(
                    121.4,
                    i,
                    f"{int(row['usage_outputs'])}",
                    ha="right",
                    va="center",
                    fontsize=8.0,
                    color="#42505E",
                    fontweight="semibold",
                    zorder=4,
                )

            ax.axvline(min_usable_threshold, color="#6A3D9A", linestyle="--", linewidth=1.6, alpha=0.95, zorder=1)
            ax.axvline(high_conf_threshold, color="#009E73", linestyle="--", linewidth=1.6, alpha=0.95, zorder=1)
            ax.axvline(100.0, color="#C1CBD5", linestyle="-", linewidth=1.1, alpha=0.95, zorder=1)
            ax.text(
                min_usable_threshold + 0.6,
                -0.72,
                "70%",
                color="#6A3D9A",
                fontsize=8.1,
                ha="left",
                clip_on=False,
            )
            ax.text(
                high_conf_threshold + 0.6,
                -0.72,
                "90%",
                color="#009E73",
                fontsize=8.1,
                ha="left",
                clip_on=False,
            )
            for zone_text, xpos, color, bg in [
                ("<70 Not decision-grade", 0.13, "#5A4A78", "#ECE6F6"),
                ("70-90 Usable with caution", 0.41, "#315C84", "#E5EFF8"),
                (">=90 Reliable", 0.66, "#1D6A54", "#E2F2EC"),
            ]:
                ax.text(
                    xpos,
                    1.012,
                    zone_text,
                    transform=ax.transAxes,
                    ha="left",
                    va="bottom",
                    fontsize=7.9,
                    color=color,
                    fontweight="semibold",
                    bbox={"boxstyle": "round,pad=0.20,rounding_size=0.10", "facecolor": bg, "edgecolor": "none"},
                )

            for cat in ["Financial Signals", "Audience / Engagement", "Structural Attributes", "Metadata / Descriptive"]:
                idxs = np.where(plot_df["category"].to_numpy() == cat)[0]
                if idxs.size == 0:
                    continue
                top_idx = int(idxs.min())
                if top_idx > 0:
                    ax.axhline(top_idx - 0.5, color="#DCE3EA", linewidth=1.0, alpha=0.9, zorder=1)
                ax.text(
                    -0.22,
                    float(idxs.mean()),
                    cat,
                    transform=ax.get_yaxis_transform(),
                    ha="left",
                    va="center",
                    fontsize=8.2,
                    color="#5A6672",
                    fontweight="semibold",
                    clip_on=False,
                )

            critical_df = plot_df[(plot_df["impact_level"] == "High") & (plot_df["completeness_pct"] < min_usable_threshold)]
            critical_fields = ", ".join(critical_df["field_name"].tolist()) if not critical_df.empty else "No high-impact fields below threshold"
            top_actions = (
                plot_df[plot_df["priority_rank"] > 0]
                .sort_values("priority_rank")
                .head(3)[["priority_rank", "field_name", "action_note"]]
            )
            action_lines = [
                f"P{int(r.priority_rank)} {r.field_name}: {r.action_note}"
                for r in top_actions.itertuples(index=False)
            ]
            fig.suptitle(
                "Financial decision readiness is constrained by low coverage in core value fields",
                x=0.26,
                y=0.975,
                ha="left",
                fontsize=14.2,
                fontweight="semibold",
            )
            fig.text(
                0.26,
                0.93,
                "Revenue, ROI, Profit, and Budget remain below the 70% usable threshold.",
                ha="left",
                va="center",
                fontsize=9.1,
                color=PALETTE["gray"],
            )
            if action_lines:
                action_text = " | ".join(action_lines[:2])
                if len(action_lines) > 2:
                    action_text += f" | Next {action_lines[2]}"
                pass

            ax.text(
                103.5,
                -0.92,
                "Decision Mapping",
                fontsize=8.2,
                color="#4B5866",
                ha="left",
                fontweight="semibold",
                clip_on=False,
            )
            ax.text(121.4, -0.92, "N", fontsize=8.2, color="#4B5866", ha="right", fontweight="semibold", clip_on=False)
            ax.set_xlim(0, 123)
            ax.set_xticks(np.arange(0, 101, 10))
            ax.set_yticks(y_pos)
            ax.set_yticklabels(plot_df["field_name"].tolist(), fontsize=9.4, color="#2D3742")
            ax.invert_yaxis()
            ax.set_xlabel("Decision Readiness (Field Completeness %)", fontsize=10.5)
            ax.set_ylabel("")
            ax.grid(axis="x", color="#C4CDD6", alpha=0.22, linewidth=0.9, zorder=1)
            ax.grid(axis="y", visible=False)
            ax.spines["right"].set_visible(False)
            ax.spines["top"].set_visible(False)

            fig._tight_layout_rect = (0.0, 0.0, 1.0, 0.90)
            fig._tight_layout_pad = 0.8
            file_name = "01_data_quality_completeness.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "01",
                file_name,
                "Decision readiness profile by critical field",
                "Which fields are decision-ready versus risky, and what should be fixed first?",
                "High-impact financial fields remain below usability thresholds; priority ranks and decision dependencies define immediate remediation order.",
            )

    validation = dq["validation_checks"].copy()
    if not validation.empty:
        action_palette = {"Fix Now": PALETTE["red"], "Investigate": PALETTE["orange"], "Defer / Batch": PALETTE["gray"]}
        impact_weight_by_group = {
            "completeness": 1.25,
            "cross-field logic": 1.05,
            "uniqueness": 0.95,
            "validity": 0.85,
            "timeliness": 0.75,
            "plausibility": 0.60,
        }
        effort_base_by_group = {
            "completeness": 5.6,
            "cross-field logic": 4.8,
            "uniqueness": 4.2,
            "validity": 3.6,
            "timeliness": 3.1,
            "plausibility": 2.6,
        }

        plot_df = validation.copy()
        plot_df["issue_pct"] = pd.to_numeric(plot_df["issue_pct"], errors="coerce").fillna(0.0)
        plot_df["issue_count"] = pd.to_numeric(plot_df["issue_count"], errors="coerce").fillna(0.0)
        plot_df["check_group_key"] = plot_df["check_group"].astype(str).str.strip().str.lower()
        plot_df["check_label"] = plot_df["check_name"].map(lambda x: to_business_label(str(x)))
        plot_df = plot_df[plot_df["issue_pct"] > 0].copy()
        if not plot_df.empty:
            runtime_mask = plot_df["check_name"].isin(["implausible_short_runtime", "implausible_long_runtime"])
            if runtime_mask.any():
                runtime_group = plot_df[runtime_mask]
                runtime_row = pd.DataFrame(
                    [
                        {
                            "check_name": "runtime_anomalies",
                            "check_group": "Plausibility",
                            "severity": "low",
                            "issue_count": float(runtime_group["issue_count"].sum()),
                            "issue_pct": float(runtime_group["issue_pct"].sum()),
                            "details": "Combined runtime plausibility anomalies.",
                            "status": "FAIL",
                            "check_group_key": "plausibility",
                            "check_label": "Runtime Anomalies",
                        }
                    ]
                )
                plot_df = pd.concat([plot_df[~runtime_mask], runtime_row], ignore_index=True)

            volume_effort = np.select(
                [
                    plot_df["issue_pct"] >= 50,
                    plot_df["issue_pct"] >= 20,
                    plot_df["issue_pct"] >= 5,
                    plot_df["issue_pct"] >= 1,
                ],
                [2.8, 2.0, 1.2, 0.6],
                default=0.25,
            )
            plot_df["estimated_effort_score"] = (
                plot_df["check_group_key"].map(effort_base_by_group).fillna(3.5)
                + volume_effort
            ).clip(1.0, 10.0)
            plot_df["business_impact_score"] = (
                plot_df["issue_pct"]
                * plot_df["check_group_key"].map(impact_weight_by_group).fillna(0.8)
            ).clip(0.0, 100.0)
            plot_df["action_bucket"] = "Ignore for Now"
            plot_df.loc[plot_df["issue_pct"] >= 20.0, "action_bucket"] = "Fix Now"
            plot_df.loc[plot_df["check_name"] == "runtime_anomalies", "action_bucket"] = "Defer / Batch"
            plot_df.loc[plot_df["check_name"] == "invalid_vote_average_range", "action_bucket"] = "Investigate"

            fix_now_df = plot_df[plot_df["action_bucket"] == "Fix Now"].sort_values("issue_pct", ascending=False).head(2)
            investigate_df = plot_df[plot_df["action_bucket"] == "Investigate"].sort_values("issue_pct", ascending=False).head(1)
            defer_df = plot_df[plot_df["action_bucket"] == "Defer / Batch"].sort_values("issue_pct", ascending=False).head(1)
            action_df = pd.concat([fix_now_df, investigate_df, defer_df], ignore_index=True).drop_duplicates(subset=["check_name"])
            if action_df.empty:
                action_df = plot_df.sort_values("issue_pct", ascending=False).head(4).copy()
                action_df["action_bucket"] = np.where(action_df["issue_pct"] >= 20.0, "Fix Now", "Investigate")

            action_priority = {"Fix Now": 0, "Investigate": 1, "Defer / Batch": 2}
            action_df["action_rank"] = action_df["action_bucket"].map(action_priority).fillna(9).astype(int)
            action_df = action_df.sort_values(["action_rank", "issue_pct"], ascending=[True, False]).reset_index(drop=True)
            action_df["rank"] = np.arange(1, len(action_df) + 1)
            action_df["effort_band"] = np.select(
                [action_df["estimated_effort_score"] >= 6.0, action_df["estimated_effort_score"] >= 4.0],
                ["High", "Medium"],
                default="Low",
            )
            action_df["display_label"] = action_df.apply(lambda r: f"#{int(r['rank'])} {r['check_label']}", axis=1)

            headline = "2 systemic failures drive >80% of data quality risk" if len(fix_now_df) >= 2 else "Data quality risk is concentrated in a small issue set"
            fix_text = ", ".join(fix_now_df["check_label"].tolist()) if not fix_now_df.empty else "No immediate systemic blockers"
            investigate_text = ", ".join(investigate_df["check_label"].tolist()) if not investigate_df.empty else "No targeted investigations"
            defer_text = ", ".join(defer_df["check_label"].tolist()) if not defer_df.empty else "No deferable checks"

            fig, ax = plt.subplots(figsize=(12.6, 7.0))
            fig.subplots_adjust(top=0.74, bottom=0.13, left=0.24, right=0.98)
            fig.suptitle(headline, x=0.24, y=0.98, ha="left", fontsize=14.2, fontweight="semibold")
            fig.text(
                0.24,
                0.93,
                "Recommended Action Plan: execute immediate fixes, then stabilize targeted exceptions.",
                ha="left",
                va="center",
                fontsize=9.0,
                color=PALETTE["gray"],
            )
            fig.text(0.24, 0.90, f"Fix Now: {fix_text}", ha="left", va="center", fontsize=8.8, color="#2D3742")
            fig.text(0.24, 0.875, f"Investigate: {investigate_text}", ha="left", va="center", fontsize=8.8, color="#2D3742")
            fig.text(0.24, 0.85, f"Defer / Batch: {defer_text}", ha="left", va="center", fontsize=8.8, color="#2D3742")

            plot_rows = action_df.iloc[::-1].copy()
            bar_colors = plot_rows["action_bucket"].map(action_palette)
            bars = ax.barh(plot_rows["display_label"], plot_rows["issue_pct"], color=bar_colors, alpha=0.90)

            ax.axvline(20, color=PALETTE["gray"], linestyle="--", linewidth=1.0, alpha=0.8)
            ax.text(20.8, len(plot_rows) - 0.4, "Systemic threshold (20%)", fontsize=8.0, color=PALETTE["gray"], va="center")

            for bar, (_, row) in zip(bars, plot_rows.iterrows()):
                y = bar.get_y() + bar.get_height() / 2
                val = float(row["issue_pct"])
                info = f"{val:.3g}% affected | Effort: {row['effort_band']}"
                if val < 1.0:
                    label_x = 2.1
                    ax.annotate(
                        info,
                        xy=(val, y),
                        xytext=(label_x, y),
                        textcoords="data",
                        ha="left",
                        va="center",
                        fontsize=8.1,
                        color="#2D3742",
                        arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
                    )
                else:
                    ax.text(val + 1.0, y, info, va="center", ha="left", fontsize=8.1, color="#2D3742")

            ax.set_xlim(0, 100)
            ax.set_xlabel("Rows Affected (%)")
            ax.set_ylabel("")
            ax.set_title("Data Quality Executive Action Board", loc="left", fontsize=12.6, pad=10, fontweight="semibold")
            ax.grid(False)
            ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.24, linewidth=0.9)

            set_professional_legend(
                ax,
                handles=[
                    Patch(facecolor=action_palette["Fix Now"], label="Fix Now"),
                    Patch(facecolor=action_palette["Investigate"], label="Investigate"),
                    Patch(facecolor=action_palette["Defer / Batch"], label="Defer / Batch"),
                ],
                loc="lower right",
                title="Action",
            )

            file_name = "02_data_validation_overview.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "02",
                file_name,
                "Validation issue priority map",
                "Which validation failures create the largest credibility risk?",
                "Executive action board ranks fix-now versus investigate/defer decisions with direct impact context.",
            )

    population_gap = dq["population_expectation_gap"].copy()
    if not population_gap.empty:
        coverage_table = population_gap.copy()
        coverage_table["coverage_domain"] = coverage_table["metric"].map(lambda x: to_business_label(str(x)))
        coverage_table["expected_text"] = coverage_table["expected_pct"].map(lambda v: f"{v:.1f}%")
        coverage_table["actual_text"] = coverage_table["actual_pct"].map(lambda v: f"{v:.1f}%")
        coverage_table["gap_text"] = coverage_table["gap_pct_points"].map(lambda v: f"{v:+.1f}pp")

        def _risk_level(gap_value: float) -> str:
            if gap_value <= -20:
                return "Critical"
            if gap_value <= -10:
                return "High"
            if gap_value < 0:
                return "Moderate"
            return "Low"

        def _executive_use(gap_value: float) -> str:
            if gap_value <= -20:
                return "Directional only; avoid precise targets"
            if gap_value <= -10:
                return "Use with explicit confidence caveat"
            if gap_value < 0:
                return "Usable with monitoring note"
            return "Decision-ready for primary narrative"

        coverage_table["risk_level"] = coverage_table["gap_pct_points"].map(_risk_level)
        coverage_table["executive_use"] = coverage_table["gap_pct_points"].map(_executive_use)
        coverage_table = coverage_table.sort_values("gap_pct_points", ascending=True).reset_index(drop=True)

        table_columns = ["Coverage Domain", "Expected", "Actual", "Gap", "Risk", "Executive Use"]
        table_values = [
            [
                wrapped_label(row["coverage_domain"], 30),
                row["expected_text"],
                row["actual_text"],
                row["gap_text"],
                row["risk_level"],
                wrapped_label(row["executive_use"], 34),
            ]
            for _, row in coverage_table.iterrows()
        ]

        fig, ax = plt.subplots(figsize=(12.6, 6.8))
        ax.axis("off")
        set_insight_title(
            ax,
            "Coverage Risk Table Prioritizes Where Recommendation Confidence Must Be Constrained",
            "Structured coverage risk grading replaces chart clutter and supports explicit executive caveats.",
        )

        table = ax.table(
            cellText=table_values,
            colLabels=table_columns,
            cellLoc="left",
            colLoc="left",
            bbox=[0.02, 0.10, 0.96, 0.72],
            colWidths=[0.24, 0.10, 0.10, 0.10, 0.10, 0.32],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(9.0)

        risk_fill = {
            "Critical": "#FBE4E2",
            "High": "#FDEBD2",
            "Moderate": "#FFF4DE",
            "Low": "#E9F7EF",
        }
        for (row_idx, col_idx), cell in table.get_celld().items():
            cell.set_edgecolor("#D6DDE3")
            cell.set_linewidth(0.8)
            if row_idx == 0:
                cell.set_facecolor(PALETTE["navy"])
                cell.get_text().set_color("white")
                cell.get_text().set_fontweight("bold")
                continue
            base_fill = "#FFFFFF" if row_idx % 2 == 1 else "#F9FBFD"
            cell.set_facecolor(base_fill)
            if col_idx in [1, 2, 3]:
                cell.get_text().set_ha("right")
            if col_idx == 4:
                risk = coverage_table.iloc[row_idx - 1]["risk_level"]
                cell.set_facecolor(risk_fill.get(risk, base_fill))
                cell.get_text().set_fontweight("semibold")

        fig.text(
            0.02,
            0.045,
            "Coverage Risk Rule: treat Critical/High gaps as caveated evidence in board-level recommendations.",
            ha="left",
            va="center",
            fontsize=8.6,
            color=PALETTE["gray"],
        )
        file_name = "03_population_expectation_gap.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "03",
            file_name,
            "Coverage risk table",
            "Where does data coverage diverge from expected governance targets?",
            "Risk-graded coverage table clarifies where recommendation confidence must be constrained.",
        )

    shift = dq["processing_subset_shift"].copy()
    if not shift.empty:
        matrix_df = shift.copy()
        matrix_df["gain_signal_pct"] = matrix_df["shift_pct"].clip(lower=0)
        matrix_df["loss_signal_pct"] = (-matrix_df["shift_pct"]).clip(lower=0)
        matrix_df["net_shift_pct"] = matrix_df["shift_pct"]

        def _fmt_metric_value(metric: str, value: float) -> str:
            m = str(metric).lower()
            if "share" in m:
                return f"{value:.1f}%"
            if "portfolio size" in m:
                return f"{int(round(value)):,}"
            if "roi" in m:
                return f"{value:.2f}x"
            if "rating" in m:
                return f"{value:.2f}"
            if "vote count" in m:
                return f"{int(round(value)):,}"
            return _compact_value(value)

        def _exec_use(row: pd.Series) -> str:
            metric = str(row["metric"])
            gain = float(row["gain_signal_pct"])
            loss = float(row["loss_signal_pct"])
            if metric == "Portfolio Size" and loss >= 50:
                return "Major representativeness cost; keep explicit confidence caveat."
            if gain >= 300:
                return "Step-change governance gain; use as primary decision evidence."
            if gain >= 30:
                return "Strong gain with manageable trade-off; monitor drift quarterly."
            if gain > 0 and gain < 10:
                return "Incremental gain; supporting signal only."
            return "Operationally neutral impact."

        matrix_df["executive_use"] = matrix_df.apply(_exec_use, axis=1)
        matrix_df = matrix_df.sort_values("net_shift_pct", ascending=False).reset_index(drop=True)

        table_columns = [
            "Transformation Dimension",
            "Before Filter",
            "After Filter",
            "Gain Signal",
            "Loss Signal",
            "Net Shift",
            "Executive Use",
        ]
        table_values = [
            [
                wrapped_label(to_business_label(str(r["metric"])), 28),
                _fmt_metric_value(str(r["metric"]), float(r["before_filter"])),
                _fmt_metric_value(str(r["metric"]), float(r["after_filter"])),
                f"{float(r['gain_signal_pct']):.1f}%",
                f"{float(r['loss_signal_pct']):.1f}%",
                f"{float(r['net_shift_pct']):+.1f}%",
                wrapped_label(str(r["executive_use"]), 36),
            ]
            for _, r in matrix_df.iterrows()
        ]

        fig, ax = plt.subplots(figsize=(12.8, 7.0))
        ax.axis("off")
        set_insight_title(
            ax,
            "Gain vs Loss Matrix Converts Filter Effects into Executive Trade-Off Decisions",
            "Rows isolate governance improvements against representativeness costs to guide scale, caveat, and monitor actions.",
        )

        table = ax.table(
            cellText=table_values,
            colLabels=table_columns,
            cellLoc="left",
            colLoc="left",
            bbox=[0.01, 0.09, 0.98, 0.74],
            colWidths=[0.22, 0.11, 0.11, 0.11, 0.11, 0.10, 0.24],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.8)

        for (row_idx, col_idx), cell in table.get_celld().items():
            cell.set_edgecolor("#D6DDE3")
            cell.set_linewidth(0.8)
            if row_idx == 0:
                cell.set_facecolor(PALETTE["navy"])
                cell.get_text().set_color("white")
                cell.get_text().set_fontweight("bold")
                continue

            base_fill = "#FFFFFF" if row_idx % 2 == 1 else "#F9FBFD"
            cell.set_facecolor(base_fill)
            if col_idx in [1, 2, 3, 4, 5]:
                cell.get_text().set_ha("right")

            data_row = matrix_df.iloc[row_idx - 1]
            if col_idx == 3:
                gain = float(data_row["gain_signal_pct"])
                if gain >= 300:
                    cell.set_facecolor("#DFF3E8")
                elif gain >= 30:
                    cell.set_facecolor("#EAF7F0")
                elif gain > 0:
                    cell.set_facecolor("#F3FBF7")
            if col_idx == 4:
                loss = float(data_row["loss_signal_pct"])
                if loss >= 50:
                    cell.set_facecolor("#FBE4E2")
                elif loss >= 20:
                    cell.set_facecolor("#FDEFEA")
                elif loss > 0:
                    cell.set_facecolor("#FFF7F4")
            if col_idx == 5:
                net = float(data_row["net_shift_pct"])
                if net >= 30:
                    cell.set_facecolor("#E6F6EC")
                elif net <= -30:
                    cell.set_facecolor("#FCE8E6")
                elif abs(net) < 10:
                    cell.set_facecolor("#F7FAFD")

        fig.text(
            0.01,
            0.043,
            "Decision Rule: prioritize rows with high Gain Signal while explicitly caveating high Loss Signal effects.",
            ha="left",
            va="center",
            fontsize=8.6,
            color=PALETTE["gray"],
        )
        file_name = "04_processing_subset_shift.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "04",
            file_name,
            "Gain vs loss matrix",
            "How strongly do governance filters reshape the analysis sample?",
            "Matrix framing clarifies where governance gains outweigh representativeness costs and where caveats are mandatory.",
        )

    scorecard = dq.get("quality_scorecard", pd.DataFrame()).copy()
    if not scorecard.empty:
        overall_row = scorecard[scorecard["quality_dimension"] == "Overall Data Credibility"]
        overall_score = float(overall_row["score_pct"].iloc[0]) if not overall_row.empty else float(scorecard["score_pct"].mean())
        overall_gap = overall_score - 90.0
        overall_status = "Strong" if overall_score >= 90 else "Needs Improvement" if overall_score >= 75 else "At Risk"

        plot_df = scorecard[scorecard["quality_dimension"] != "Overall Data Credibility"].copy()
        plot_df["quality_dimension"] = plot_df["quality_dimension"].map(lambda x: to_business_label(str(x)))
        plot_df["target_shortfall"] = (90.0 - plot_df["score_pct"]).clip(lower=0.0)
        plot_df["gap_to_target"] = plot_df["score_pct"] - 90.0
        plot_df["status_label"] = plot_df["score_pct"].map(lambda s: "Strong" if s >= 90 else "Improve")
        plot_df = plot_df.sort_values(
            ["target_shortfall", "score_pct"],
            ascending=[False, True],
        ).reset_index(drop=True)
        plot_df["priority_rank"] = np.arange(1, len(plot_df) + 1)
        plot_df["display_label"] = plot_df["quality_dimension"].str.replace(r"^\s*#\d+\s*", "", regex=True)
        plot_df["action_bucket"] = np.where(plot_df["score_pct"] >= 90, "Strong", "Improve")
        top_fix_count = min(2, int((plot_df["score_pct"] < 90).sum()))
        if top_fix_count > 0:
            fix_idx = plot_df.head(top_fix_count).index
            plot_df.loc[fix_idx, "action_bucket"] = "Fix Now"

        def _tier_color(score: float) -> str:
            if score < 75:
                return PALETTE["red"]
            if score < 85:
                return PALETTE["orange"]
            if score < 90:
                return "#E7C74D"
            return PALETTE["green"]

        impact_weight = {
            "Completeness": "High Impact",
            "Representativeness": "High Impact",
            "Validity": "Medium Impact",
            "Outlier Stability": "Medium Impact",
            "Integrity": "Low Impact",
            "Uniqueness": "Low Impact",
        }

        fig = plt.figure(figsize=(13.1, 7.2))
        gs = fig.add_gridspec(1, 2, width_ratios=[3.35, 1.45], wspace=0.06)
        ax = fig.add_subplot(gs[0, 0])
        ax_side = fig.add_subplot(gs[0, 1])
        ax_side.axis("off")
        fig.subplots_adjust(top=0.74, left=0.24, right=0.98, bottom=0.12)
        y_pos = np.arange(len(plot_df))
        bars = ax.barh(
            y_pos,
            plot_df["score_pct"],
            color=[_tier_color(float(s)) for s in plot_df["score_pct"]],
            alpha=0.95,
            zorder=2,
        )
        ax.set_yticks(y_pos)
        ax.set_yticklabels(plot_df["display_label"])
        ax.invert_yaxis()

        # Keep background minimal: subtle sub-target zone + dominant target line.
        ax.axvspan(0, 90, color="#F8FAFC", alpha=0.30, zorder=0)
        ax.axvline(90, color=PALETTE["red"], linestyle="-", linewidth=3.1, alpha=0.98, zorder=3)
        ax.text(90.6, -0.72, "Target (90)", fontsize=8.4, color=PALETTE["red"], fontweight="semibold")

        for bar, (_, row) in zip(bars, plot_df.iterrows()):
            y = bar.get_y() + bar.get_height() / 2
            score = float(row["score_pct"])
            shortfall = float(row["target_shortfall"])
            gap_txt = f"-{shortfall:.0f}" if shortfall > 0 else f"+{abs(float(row['gap_to_target'])):.0f}"
            label_txt = f"{score:.1f} ({gap_txt})"
            x_text = max(score - 1.4, 8.0)
            ax.text(
                x_text,
                y,
                label_txt,
                va="center",
                ha="right",
                fontsize=8.6,
                color="#2D3742",
                fontweight="semibold" if row["score_pct"] < 90 else "normal",
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none", "alpha": 0.88},
            )

        # subtle separators between action buckets
        ordered_buckets = plot_df["action_bucket"].tolist()
        for idx in range(1, len(ordered_buckets)):
            if ordered_buckets[idx] != ordered_buckets[idx - 1]:
                ax.axhline(idx - 0.5, color="#D8DEE5", linewidth=1.1, alpha=0.95, zorder=1)

        ax.set_xlim(0, 100)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.set_xlabel("Quality Score (0-100)")
        ax.set_ylabel("")
        ax.grid(False)
        ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.26, linewidth=0.9)
        _set_categorical_ticks(ax, axis="y", width=30)

        # Headline + KPI summary
        below_target_count = int((plot_df["score_pct"] < 90).sum())
        fig.suptitle(
            f"{below_target_count} dimensions below target drive overall quality gap",
            x=0.24,
            y=0.98,
            ha="left",
            fontsize=14.0,
            fontweight="semibold",
        )
        fig.text(
            0.26,
            0.935,
            f"Overall Score: {overall_score:.1f} ({overall_status}; {overall_gap:+.1f} vs target 90)",
            ha="left",
            va="center",
            fontsize=9.2,
            color="#2D3742",
            fontweight="semibold",
        )

        # Right-side executive panel (outside chart area)
        fix_now_items = plot_df[plot_df["action_bucket"] == "Fix Now"]["quality_dimension"].tolist()
        improve_items = plot_df[plot_df["action_bucket"] == "Improve"]["quality_dimension"].tolist()
        strong_items = plot_df[plot_df["action_bucket"] == "Strong"]["quality_dimension"].tolist()

        def _bucket_block(y: float, title: str, items: list[str], color: str) -> float:
            ax_side.text(0.02, y, title, fontsize=9.2, fontweight="semibold", color=color, ha="left", va="top")
            y -= 0.06
            if not items:
                ax_side.text(0.04, y, "None", fontsize=8.4, color=PALETTE["gray"], ha="left", va="top")
                return y - 0.07
            for item in items:
                impact = impact_weight.get(item, "Medium Impact")
                ax_side.text(0.04, y, f"- {item} ({impact})", fontsize=8.3, color="#2D3742", ha="left", va="top")
                y -= 0.052
            return y - 0.03

        y_cursor = 0.98
        y_cursor = _bucket_block(y_cursor, "Fix Now", fix_now_items, PALETTE["red"])
        y_cursor = _bucket_block(y_cursor, "Improve", improve_items, PALETTE["orange"])
        y_cursor = _bucket_block(y_cursor, "Strong", strong_items, PALETTE["green"])
        ax_side.text(0.02, y_cursor, "Key Drivers", fontsize=9.2, fontweight="semibold", color="#2D3742", ha="left", va="top")
        y_cursor -= 0.06
        ax_side.text(0.04, y_cursor, "- Completeness: missing financial data", fontsize=8.3, color=PALETTE["gray"], ha="left", va="top")
        y_cursor -= 0.05
        ax_side.text(0.04, y_cursor, "- Representativeness: filtering bias", fontsize=8.3, color=PALETTE["gray"], ha="left", va="top")

        file_name = "05_data_quality_scorecard.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "05",
            file_name,
            "Data quality scorecard",
            "Which quality dimensions are strongest and where is remediation needed?",
            "Risk-ranked scorecard highlights target gaps, priority order, and executive action focus.",
        )

    co_missing = dq.get("critical_co_missingness_matrix", pd.DataFrame()).copy()
    if not co_missing.empty:
        labels = [wrapped_label(to_business_label(x), 18) for x in co_missing.columns]
        fig, ax = plt.subplots(figsize=(10.8, 8.8))
        sns.heatmap(
            co_missing,
            cmap="YlOrRd",
            annot=True,
            fmt=".1f",
            cbar_kws={"label": "Co-missingness Percent"},
            ax=ax,
        )
        ax.set_xticklabels(labels, rotation=35, ha="right")
        ax.set_yticklabels(labels, rotation=0)
        set_insight_title(
            ax,
            "Critical Fields Show Structured Co-Missingness Patterns",
            "Missingness is not random, so imputation and inference confidence should be field-pair aware.",
        )
        file_name = "06_critical_co_missingness_heatmap.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "06",
            file_name,
            "Critical co-missingness matrix",
            "Which critical fields go missing together most often?",
            "Structured co-missingness highlights concentrated quality risk clusters.",
        )

    outliers = dq.get("outlier_diagnostics", pd.DataFrame()).copy()
    if not outliers.empty:
        plot_df = outliers.copy()
        plot_df["impact_pct"] = pd.to_numeric(plot_df["mean_shift_if_trimmed_pct"], errors="coerce").fillna(0.0)
        plot_df["outlier_share_pct"] = pd.to_numeric(plot_df["outlier_pct"], errors="coerce").fillna(0.0)
        plot_df["metric_label"] = plot_df["metric"].map(lambda x: wrapped_label(to_business_label(str(x)), 22))
        plot_df = plot_df.sort_values(["impact_pct", "outlier_share_pct"], ascending=[False, False]).head(8).reset_index(drop=True)

        def _impact_tier(value: float) -> str:
            if value >= 30:
                return "Critical"
            if value >= 15:
                return "High"
            if value >= 5:
                return "Moderate"
            return "Low"

        plot_df["impact_tier"] = plot_df["impact_pct"].map(_impact_tier)
        tier_colors = {
            "Critical": PALETTE["red"],
            "High": PALETTE["orange"],
            "Moderate": "#E7C74D",
            "Low": PALETTE["green"],
        }

        fig, ax = plt.subplots(figsize=(12.4, 7.2))
        y_pos = np.arange(len(plot_df))
        bars = ax.barh(
            y_pos,
            plot_df["impact_pct"],
            color=plot_df["impact_tier"].map(tier_colors),
            alpha=0.93,
            zorder=2,
        )
        ax.set_yticks(y_pos)
        ax.set_yticklabels(plot_df["metric_label"])
        ax.invert_yaxis()

        max_impact = float(plot_df["impact_pct"].max()) if not plot_df.empty else 0.0
        x_max = max(40.0, max_impact * 1.35)
        ax.set_xlim(0, x_max)

        if 15.0 <= x_max:
            ax.axvline(15.0, color=PALETTE["orange"], linestyle="--", linewidth=1.5, alpha=0.9, zorder=1)
            ax.text(15.3, -0.68, "High (15%)", fontsize=8.0, color=PALETTE["orange"], fontweight="semibold")
        if 30.0 <= x_max:
            ax.axvline(30.0, color=PALETTE["red"], linestyle="--", linewidth=1.8, alpha=0.9, zorder=1)
            ax.text(30.3, -0.68, "Critical (30%)", fontsize=8.0, color=PALETTE["red"], fontweight="semibold")

        for bar, (_, row) in zip(bars, plot_df.iterrows()):
            y = bar.get_y() + bar.get_height() / 2
            impact = float(row["impact_pct"])
            outlier_share = float(row["outlier_share_pct"])
            ax.text(
                impact + x_max * 0.012,
                y,
                f"{impact:.1f}% shift | {outlier_share:.1f}% outliers",
                va="center",
                ha="left",
                fontsize=8.2,
                color="#2D3742",
            )

        top_metric = to_business_label(str(plot_df.iloc[0]["metric"])) if not plot_df.empty else "N/A"
        set_insight_title(
            ax,
            "Outlier Distortion Risk Is Concentrated in a Small Set of Metrics",
            f"Ranked by mean-shift impact after trimming outliers. Highest-risk metric: {top_metric}.",
        )
        ax.set_xlabel("Mean Shift if Outliers Are Trimmed (Percent)")
        ax.set_ylabel("")
        ax.grid(False)
        ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.25, linewidth=0.9)
        _set_categorical_ticks(ax, axis="y", width=24)

        legend_handles = [
            Patch(facecolor=tier_colors["Critical"], label="Critical"),
            Patch(facecolor=tier_colors["High"], label="High"),
            Patch(facecolor=tier_colors["Moderate"], label="Moderate"),
            Patch(facecolor=tier_colors["Low"], label="Low"),
        ]
        set_professional_legend(
            ax,
            loc="lower right",
            title="Impact Tier",
            handles=legend_handles,
        )

        file_name = "07_outlier_impact_map.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "07",
            file_name,
            "Outlier risk ranking",
            "Which variables carry the highest outlier burden and impact?",
            "Ranked bar view isolates where outliers most distort KPI interpretation and remediation priority.",
        )

    corr = rel["correlation_matrix"].copy()
    if not corr.empty:
        # Keep the original heatmap as a supplemental analytical detail view.
        labels = [wrapped_label(to_business_label(x), 14) for x in corr.columns]
        fig, ax = plt.subplots(figsize=(10.4, 8.8))
        sns.heatmap(corr, cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True, fmt=".2f", ax=ax)
        ax.set_xticklabels(labels, rotation=35, ha="right")
        ax.set_yticklabels(labels, rotation=0)
        set_insight_title(
            ax,
            "Cross-Metric Relationships Reveal a Strong Budget-Revenue Backbone",
            "Associations support prioritization hypotheses but do not imply causality.",
        )
        save_figure(fig, charts_dir / "08_correlation_heatmap.png")

        # Executive chart: concise relationship table with action language.
        rel_strength = rel.get("relationship_strength", pd.DataFrame()).copy()
        if rel_strength.empty:
            corr_pairs = corr.copy()
            if not corr_pairs.empty:
                corr_pairs = corr_pairs.where(np.triu(np.ones(corr_pairs.shape), k=1).astype(bool))
                long_pairs = (
                    corr_pairs.stack()
                    .reset_index()
                    .rename(columns={"level_0": "metric_a", "level_1": "metric_b", 0: "spearman_r"})
                )
                long_pairs["relationship"] = long_pairs.apply(
                    lambda r: f"{to_business_label(str(r['metric_a']))} vs {to_business_label(str(r['metric_b']))}",
                    axis=1,
                )
                rel_strength = pd.DataFrame(
                    {
                        "relationship": long_pairs["relationship"],
                        "value": long_pairs["spearman_r"],
                        "sample_size": np.nan,
                    }
                )

        if not rel_strength.empty:
            table_df = rel_strength.copy()
            table_df["relationship"] = table_df["relationship"].map(lambda x: to_business_label(str(x)))
            table_df["spearman_r"] = pd.to_numeric(table_df["value"], errors="coerce")
            table_df["sample_size"] = pd.to_numeric(table_df.get("sample_size", np.nan), errors="coerce")
            table_df = table_df.dropna(subset=["spearman_r"]).copy()
            table_df["abs_r"] = table_df["spearman_r"].abs()
            table_df = table_df.sort_values(["abs_r", "sample_size"], ascending=[False, False]).head(8).reset_index(drop=True)

            def _strength_label(abs_r: float) -> str:
                if abs_r >= 0.70:
                    return "Very Strong"
                if abs_r >= 0.50:
                    return "Strong"
                if abs_r >= 0.30:
                    return "Moderate"
                if abs_r >= 0.15:
                    return "Weak"
                return "Very Weak"

            def _direction_label(r_val: float) -> str:
                if r_val > 0:
                    return "Positive"
                if r_val < 0:
                    return "Negative"
                return "Neutral"

            def _executive_use(abs_r: float, direction: str) -> str:
                if abs_r >= 0.70:
                    return "Primary planning signal; use in core narrative."
                if abs_r >= 0.50:
                    return "Material driver; include in capital and forecast reviews."
                if abs_r >= 0.30:
                    return "Supporting relationship; monitor alongside primary drivers."
                if direction == "Negative":
                    return "Inverse pattern is weak; contextual insight only."
                return "Low decision value; keep as contextual reference."

            table_df["strength"] = table_df["abs_r"].map(_strength_label)
            table_df["direction"] = table_df["spearman_r"].map(_direction_label)
            table_df["executive_use"] = table_df.apply(
                lambda r: _executive_use(float(r["abs_r"]), str(r["direction"])),
                axis=1,
            )
            table_df["priority"] = np.arange(1, len(table_df) + 1)

            display_rows = [
                [
                    str(int(r["priority"])),
                    wrapped_label(str(r["relationship"]), 28),
                    f"{float(r['spearman_r']):+.2f}",
                    str(r["strength"]),
                    str(r["direction"]),
                    f"{int(r['sample_size']):,}" if pd.notna(r["sample_size"]) else "N/A",
                    wrapped_label(str(r["executive_use"]), 34),
                ]
                for _, r in table_df.iterrows()
            ]

            fig, ax = plt.subplots(figsize=(12.8, 7.2))
            ax.axis("off")
            set_insight_title(
                ax,
                "Key Relationships Summary Prioritizes Decision-Relevant Associations",
                "Executive table ranks Spearman relationships by absolute strength to support focused planning decisions.",
            )

            table = ax.table(
                cellText=display_rows,
                colLabels=["Priority", "Relationship", "Spearman r", "Strength", "Direction", "Sample", "Executive Use"],
                cellLoc="left",
                colLoc="left",
                bbox=[0.01, 0.09, 0.98, 0.74],
                colWidths=[0.07, 0.23, 0.11, 0.11, 0.10, 0.10, 0.26],
            )
            table.auto_set_font_size(False)
            table.set_fontsize(8.8)

            strength_fill = {
                "Very Strong": "#FDEBD2",
                "Strong": "#FFF4DE",
                "Moderate": "#EAF7F0",
                "Weak": "#F2F6FA",
                "Very Weak": "#F8FAFD",
            }
            direction_fill = {
                "Positive": "#EAF7F0",
                "Negative": "#FDEFEA",
                "Neutral": "#F8FAFD",
            }

            for (row_idx, col_idx), cell in table.get_celld().items():
                cell.set_edgecolor("#D6DDE3")
                cell.set_linewidth(0.8)
                if row_idx == 0:
                    cell.set_facecolor(PALETTE["navy"])
                    cell.get_text().set_color("white")
                    cell.get_text().set_fontweight("bold")
                    continue

                base_fill = "#FFFFFF" if row_idx % 2 == 1 else "#F9FBFD"
                cell.set_facecolor(base_fill)
                if col_idx in [0, 2, 5]:
                    cell.get_text().set_ha("right")

                row_data = table_df.iloc[row_idx - 1]
                if col_idx == 3:
                    cell.set_facecolor(strength_fill.get(str(row_data["strength"]), base_fill))
                    cell.get_text().set_fontweight("semibold")
                if col_idx == 4:
                    cell.set_facecolor(direction_fill.get(str(row_data["direction"]), base_fill))

            fig.text(
                0.01,
                0.043,
                "Interpretation Rule: treat all relationships as directional evidence; none should be framed as causal without controlled validation.",
                ha="left",
                va="center",
                fontsize=8.6,
                color=PALETTE["gray"],
            )

            file_name = "08_key_relationships_summary.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "08",
                file_name,
                "Key relationships summary",
                "Which relationships are strongest and most decision-relevant?",
                "Ranked relationship table translates correlation strength into clear executive decision use.",
            )

    indexed_trend = trend.get("indexed_trend", pd.DataFrame()).copy()
    if not indexed_trend.empty:
        trend_df = indexed_trend.copy()
        trend_df["release_year"] = pd.to_numeric(trend_df["release_year"], errors="coerce")
        trend_df["movie_count"] = pd.to_numeric(trend_df["movie_count"], errors="coerce")
        trend_df["avg_weighted_rating"] = pd.to_numeric(trend_df["avg_weighted_rating"], errors="coerce")
        trend_df = trend_df.dropna(subset=["release_year", "movie_count", "avg_weighted_rating"]).copy()
        trend_df = trend_df.sort_values("release_year").reset_index(drop=True)
        if trend_df.empty:
            trend_df = indexed_trend.copy()

        min_coverage_threshold = 100.0
        trend_df["low_coverage"] = trend_df["movie_count"] < min_coverage_threshold

        anchor_candidates = trend_df[~trend_df["low_coverage"]]
        anchor_idx = int(anchor_candidates.index[0]) if not anchor_candidates.empty else 0
        anchor_year = int(round(float(trend_df.loc[anchor_idx, "release_year"])))

        base_movie_count = float(trend_df.loc[anchor_idx, "movie_count"])
        if base_movie_count <= 0:
            non_zero_counts = trend_df["movie_count"][trend_df["movie_count"] > 0]
            base_movie_count = float(non_zero_counts.iloc[0]) if not non_zero_counts.empty else 1.0
        base_rating = float(trend_df.loc[anchor_idx, "avg_weighted_rating"])
        if not np.isfinite(base_rating) or base_rating == 0:
            base_rating = float(trend_df["avg_weighted_rating"].dropna().iloc[0])

        trend_df["volume_index_exec"] = trend_df["movie_count"] / base_movie_count * 100.0
        trend_df["quality_index_exec"] = trend_df["avg_weighted_rating"] / base_rating * 100.0
        trend_df["volume_smooth_5y"] = trend_df["volume_index_exec"].rolling(window=5, min_periods=1).mean()
        trend_df["quality_smooth_5y"] = trend_df["quality_index_exec"].rolling(window=5, min_periods=1).mean()

        trend_df["partial_year"] = False
        tail_n = min(3, len(trend_df))
        if len(trend_df) > tail_n + 5:
            trailing_ref = float(trend_df.iloc[:-tail_n]["movie_count"].tail(5).median())
            if trailing_ref > 0:
                tail_slice = trend_df.tail(tail_n)
                partial_idx = tail_slice[tail_slice["movie_count"] < trailing_ref * 0.70].index
                trend_df.loc[partial_idx, "partial_year"] = True

        high_confidence_mask = (~trend_df["low_coverage"]) & (~trend_df["partial_year"])
        low_confidence_mask = ~high_confidence_mask

        kpi_df = trend_df[~trend_df["partial_year"]].copy()
        if kpi_df.empty:
            kpi_df = trend_df.copy()
        kpi_end = kpi_df.iloc[-1]
        volume_growth_pct = float(kpi_end["volume_index_exec"] - 100.0)
        quality_change_pct = float(kpi_end["quality_index_exec"] - 100.0)
        divergence_gap = float(kpi_end["volume_index_exec"] - kpi_end["quality_index_exec"])
        if volume_growth_pct > 0 and quality_change_pct < 0:
            net_effect = "Dilution"
        elif quality_change_pct > 0:
            net_effect = "Improvement"
        else:
            net_effect = "Mixed"

        fig, (ax_top, ax_bottom) = plt.subplots(
            2,
            1,
            figsize=(12.8, 8.4),
            sharex=True,
            gridspec_kw={"height_ratios": [3.3, 1.5]},
        )
        fig.subplots_adjust(top=0.80, left=0.11, right=0.97, bottom=0.12, hspace=0.06)

        years = trend_df["release_year"].to_numpy(dtype=float)

        regime_specs = [
            (float("-inf"), 1949.5, "Pre-1950 Low-Scale", "#F6F8FA"),
            (1949.5, 1980.5, "1950-1980 Industrial Growth", "#F9FCFF"),
            (1980.5, 2000.5, "1980-2000 Expansion", "#F7FBF9"),
            (2000.5, float("inf"), "2000+ Digital Scale", "#FFF9F2"),
        ]
        year_min = float(np.nanmin(years))
        year_max = float(np.nanmax(years))
        for start, end, label, fill_color in regime_specs:
            span_start = max(year_min, start)
            span_end = min(year_max, end)
            if span_end <= span_start:
                continue
            for axis in (ax_top, ax_bottom):
                axis.axvspan(span_start, span_end, color=fill_color, alpha=0.34, zorder=0)
            ax_top.text(
                (span_start + span_end) / 2.0,
                1.01,
                label,
                transform=ax_top.get_xaxis_transform(),
                ha="center",
                va="bottom",
                fontsize=7.5,
                color=PALETTE["gray"],
            )

        if anchor_idx > 0:
            low_start = float(trend_df.loc[0, "release_year"])
            low_end = float(trend_df.loc[anchor_idx - 1, "release_year"]) + 0.5
            for axis in (ax_top, ax_bottom):
                axis.axvspan(low_start, low_end, color="#EDF1F5", alpha=0.26, zorder=1)
            ax_top.text(
                (low_start + low_end) / 2.0,
                0.93,
                "Low coverage period - directional only",
                transform=ax_top.get_xaxis_transform(),
                ha="center",
                va="top",
                fontsize=8.1,
                color=PALETTE["gray"],
            )

        if trend_df["partial_year"].any():
            for year_value in trend_df.loc[trend_df["partial_year"], "release_year"].tolist():
                for axis in (ax_top, ax_bottom):
                    axis.axvspan(float(year_value) - 0.5, float(year_value) + 0.5, color="#FDEBD2", alpha=0.45, zorder=1)
            partial_label_year = float(trend_df.loc[trend_df["partial_year"], "release_year"].max())
            ax_top.text(
                partial_label_year,
                0.06,
                "Partial year data",
                transform=ax_top.get_xaxis_transform(),
                ha="center",
                va="bottom",
                fontsize=8.0,
                color=PALETTE["orange"],
                fontweight="semibold",
            )

        ax_count = ax_top.twinx()
        ax_count.patch.set_alpha(0.0)
        ax_count.bar(
            trend_df["release_year"],
            trend_df["movie_count"],
            width=0.88,
            color="#C6CFD8",
            alpha=0.30,
            zorder=0,
        )
        ax_count.set_ylim(0, float(trend_df["movie_count"].max()) * 1.25 if not trend_df.empty else 1.0)
        ax_count.set_yticks([])
        ax_count.grid(False)
        ax_count.spines["right"].set_visible(False)
        ax_count.spines["top"].set_visible(False)
        ax_count.spines["left"].set_visible(False)
        ax_count.set_ylabel("")

        ax_top.plot(years, trend_df["volume_index_exec"], color=PALETTE["blue"], alpha=0.20, linewidth=1.1, zorder=2)
        ax_bottom.plot(years, trend_df["quality_index_exec"], color=PALETTE["teal"], alpha=0.20, linewidth=1.1, zorder=2)

        ax_top.plot(
            years,
            trend_df["volume_smooth_5y"].where(low_confidence_mask),
            color=PALETTE["blue"],
            linewidth=2.1,
            alpha=0.38,
            zorder=3,
        )
        ax_top.plot(
            years,
            trend_df["volume_smooth_5y"].where(high_confidence_mask),
            color=PALETTE["blue"],
            linewidth=2.9,
            alpha=0.96,
            zorder=4,
        )

        ax_bottom.plot(
            years,
            trend_df["quality_smooth_5y"].where(low_confidence_mask),
            color=PALETTE["teal"],
            linewidth=2.0,
            alpha=0.38,
            zorder=3,
        )
        ax_bottom.plot(
            years,
            trend_df["quality_smooth_5y"].where(high_confidence_mask),
            color=PALETTE["teal"],
            linewidth=2.7,
            alpha=0.96,
            zorder=4,
        )

        ax_top.axhline(100, color=PALETTE["gray"], linewidth=1.2, linestyle="--", zorder=2)
        ax_bottom.axhline(100, color=PALETTE["gray"], linewidth=1.2, linestyle="--", zorder=2)

        vol_max = float(pd.to_numeric(trend_df["volume_smooth_5y"], errors="coerce").dropna().max()) if not trend_df.empty else 120.0
        ax_top.set_ylim(0, max(130.0, vol_max * 1.20))

        quality_series = pd.to_numeric(trend_df["quality_smooth_5y"], errors="coerce").dropna()
        if not quality_series.empty:
            q_low = float(quality_series.quantile(0.02))
            q_high = float(quality_series.quantile(0.98))
            ax_bottom.set_ylim(max(80.0, q_low - 2.0), min(115.0, q_high + 2.5))

        top_delta = trend_df["volume_smooth_5y"].diff()
        if not top_delta.dropna().empty:
            surge_idx = int(top_delta.idxmax())
            surge_year = float(trend_df.loc[surge_idx, "release_year"])
            surge_val = float(trend_df.loc[surge_idx, "volume_smooth_5y"])
            ax_top.annotate(
                "Rapid expansion phase",
                xy=(surge_year, surge_val),
                xytext=(surge_year + 6, min(ax_top.get_ylim()[1] * 0.92, surge_val + 18)),
                textcoords="data",
                fontsize=8.2,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
            )

        post_anchor = trend_df[trend_df["release_year"] >= anchor_year].copy()
        erosion = post_anchor[post_anchor["quality_smooth_5y"] < 100]
        if not erosion.empty:
            erosion_idx = int(erosion.index[0])
            erosion_year = float(trend_df.loc[erosion_idx, "release_year"])
            erosion_val = float(trend_df.loc[erosion_idx, "quality_smooth_5y"])
            ax_bottom.annotate(
                "Quality erosion begins",
                xy=(erosion_year, erosion_val),
                xytext=(erosion_year + 7, max(ax_bottom.get_ylim()[0] + 1.0, erosion_val - 4.5)),
                textcoords="data",
                fontsize=8.2,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
            )

        ax_top.set_ylabel(f"Volume Index (Base {anchor_year}=100)")
        ax_bottom.set_ylabel(f"Quality Index (Base {anchor_year}=100)")
        ax_bottom.set_xlabel("Release Year")

        for axis in (ax_top, ax_bottom):
            axis.grid(False)
            axis.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.22, linewidth=0.85)
            axis.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.08, linewidth=0.75)

        tick_start = int(np.floor(year_min / 10.0) * 10)
        tick_end = int(np.ceil(year_max / 10.0) * 10)
        ax_bottom.set_xticks(np.arange(tick_start, tick_end + 1, 10))

        legend_handles = [
            Line2D([0], [0], color=PALETTE["blue"], lw=2.9, label="Volume Index (5Y)"),
            Line2D([0], [0], color=PALETTE["teal"], lw=2.7, label="Quality Index (5Y)"),
            Line2D([0], [0], color=PALETTE["gray"], lw=1.2, linestyle="--", label="Baseline (100)"),
            Patch(facecolor="#C6CFD8", edgecolor="#C6CFD8", alpha=0.30, label="Annual Sample Size"),
        ]
        set_professional_legend(
            ax_top,
            loc="upper left",
            ncols=2,
            title="Trade-Off Evidence",
            handles=legend_handles,
        )

        final_year = int(round(float(kpi_end["release_year"])))
        fig.suptitle(
            "Content volume growth outpaced quality after coverage stabilized",
            x=0.11,
            y=0.975,
            ha="left",
            fontsize=14.2,
            fontweight="semibold",
        )
        fig.text(
            0.11,
            0.939,
            f"Volume Growth: {volume_growth_pct:+.0f}%   |   Quality Change: {quality_change_pct:+.1f}%   |   Net Effect: {net_effect}",
            ha="left",
            va="center",
            fontsize=9.3,
            color="#2D3742",
            fontweight="semibold",
        )
        fig.text(
            0.11,
            0.915,
            f"Divergence Gap: {divergence_gap:+.1f} index points by {final_year} (anchor year {anchor_year})",
            ha="left",
            va="center",
            fontsize=8.7,
            color=PALETTE["gray"],
        )

        file_name = "09_indexed_trend_evolution.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "09",
            file_name,
            "Volume-quality trade-off trend",
            "Has portfolio scale growth outpaced quality once data coverage is decision-grade?",
            "Confidence-aware trend view shows structural volume expansion with quality erosion versus baseline.",
        )

    scatter_df = movies_filtered[["budget_clean", "revenue_clean"]].dropna().copy()
    scatter_df = scatter_df[(scatter_df["budget_clean"] > 0) & (scatter_df["revenue_clean"] > 0)].copy()
    if not scatter_df.empty:
        max_points = 3500
        if len(scatter_df) > max_points:
            plot_points = scatter_df.sample(n=max_points, random_state=42).copy()
        else:
            plot_points = scatter_df.copy()

        profile_frame = scatter_df.copy()
        profile_frame["roi_ratio"] = profile_frame["revenue_clean"] / profile_frame["budget_clean"]
        profile_frame["budget_quintile"] = pd.qcut(
            profile_frame["budget_clean"],
            q=5,
            labels=[f"Q{i}" for i in range(1, 6)],
            duplicates="drop",
        )
        quintile_profile = (
            profile_frame.groupby("budget_quintile", observed=True, as_index=False)
            .agg(
                movie_count=("budget_clean", "size"),
                median_budget=("budget_clean", "median"),
                median_revenue=("revenue_clean", "median"),
                revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                median_roi=("roi_ratio", "median"),
            )
            .sort_values("median_budget")
            .reset_index(drop=True)
        )
        if quintile_profile.empty:
            quintile_profile = pd.DataFrame(
                {
                    "movie_count": [len(scatter_df)],
                    "median_budget": [float(scatter_df["budget_clean"].median())],
                    "median_revenue": [float(scatter_df["revenue_clean"].median())],
                    "revenue_p25": [float(scatter_df["revenue_clean"].quantile(0.25))],
                    "revenue_p75": [float(scatter_df["revenue_clean"].quantile(0.75))],
                    "median_roi": [float((scatter_df["revenue_clean"] / scatter_df["budget_clean"]).median())],
                }
            )

        x_min = max(1.0, float(scatter_df["budget_clean"].quantile(0.01)))
        x_max = float(scatter_df["budget_clean"].quantile(0.99))
        y_min = max(1.0, float(scatter_df["revenue_clean"].quantile(0.01)))
        y_max = float(scatter_df["revenue_clean"].quantile(0.99))

        fig, ax = plt.subplots(figsize=(12.4, 7.2))
        fig.subplots_adjust(top=0.80, left=0.11, right=0.90, bottom=0.13)
        ax.scatter(
            plot_points["budget_clean"],
            plot_points["revenue_clean"],
            color=PALETTE["gray"],
            alpha=0.08,
            s=10,
            edgecolors="none",
            zorder=1,
        )

        x_line = np.logspace(np.log10(x_min), np.log10(x_max), 260)
        break_even = np.clip(x_line, y_min, y_max)
        ax.fill_between(
            x_line,
            y_min,
            break_even,
            color="#FBE8E6",
            alpha=0.45,
            zorder=0,
        )
        ax.plot(
            x_line,
            break_even,
            linestyle="--",
            color=PALETTE["red"],
            linewidth=1.5,
            zorder=2,
        )
        be_idx = int(len(x_line) * 0.68)
        ax.text(
            x_line[be_idx] * 0.82,
            break_even[be_idx] * 0.73,
            "Break-even",
            fontsize=8.2,
            color=PALETTE["red"],
            fontweight="semibold",
            bbox={"boxstyle": "round,pad=0.14", "facecolor": "white", "edgecolor": "none", "alpha": 0.88},
        )
        ax.text(
            x_min * 1.25,
            y_min * 1.18,
            "Loss zone",
            fontsize=8.1,
            color=PALETTE["red"],
            fontweight="semibold",
        )

        band_width = pd.to_numeric(quintile_profile["revenue_p75"], errors="coerce") - pd.to_numeric(
            quintile_profile["revenue_p25"], errors="coerce"
        )
        band_width = band_width.fillna(0.0).clip(lower=0.0)
        width_min = float(band_width.min())
        width_max = float(band_width.max())
        width_denom = max(width_max - width_min, 1e-9)

        median_budget_vals = pd.to_numeric(quintile_profile["median_budget"], errors="coerce").to_numpy(dtype=float)
        p25_vals = pd.to_numeric(quintile_profile["revenue_p25"], errors="coerce").to_numpy(dtype=float)
        p75_vals = pd.to_numeric(quintile_profile["revenue_p75"], errors="coerce").to_numpy(dtype=float)
        median_revenue_vals = pd.to_numeric(quintile_profile["median_revenue"], errors="coerce").to_numpy(dtype=float)

        for i in range(max(0, len(quintile_profile) - 1)):
            seg_alpha = 0.10 + 0.24 * max(
                float((band_width.iloc[i] - width_min) / width_denom),
                float((band_width.iloc[i + 1] - width_min) / width_denom),
            )
            ax.fill_between(
                median_budget_vals[i : i + 2],
                p25_vals[i : i + 2],
                p75_vals[i : i + 2],
                color=PALETTE["blue"],
                alpha=seg_alpha,
                zorder=2,
            )
        if len(quintile_profile) == 1:
            ax.fill_between(
                median_budget_vals,
                p25_vals,
                p75_vals,
                color=PALETTE["blue"],
                alpha=0.18,
                zorder=2,
            )

        ax.plot(
            median_budget_vals,
            median_revenue_vals,
            color=PALETTE["navy"],
            linewidth=3.2,
            marker="o",
            markersize=6.8,
            zorder=4,
        )
        if len(median_budget_vals) > 0:
            ax.annotate(
                "Median revenue",
                xy=(median_budget_vals[-1], median_revenue_vals[-1]),
                xytext=(10, 0),
                textcoords="offset points",
                color=PALETTE["navy"],
                fontsize=8.5,
                fontweight="semibold",
                va="center",
                ha="left",
            )

        if len(quintile_profile) >= 3:
            band_mid_idx = max(1, min(len(quintile_profile) - 2, int(len(quintile_profile) // 2)))
            band_mid_x = float(quintile_profile.loc[band_mid_idx, "median_budget"])
            band_mid_y = float(quintile_profile.loc[band_mid_idx, "revenue_p75"])
            ax.text(
                band_mid_x * 0.92,
                band_mid_y * 1.18,
                "Outcome variability (IQR)",
                fontsize=8.0,
                color=PALETTE["blue"],
                fontweight="semibold",
                bbox={"boxstyle": "round,pad=0.14", "facecolor": "white", "edgecolor": "none", "alpha": 0.88},
            )

        ax_roi = ax.twinx()
        roi_vals = pd.to_numeric(quintile_profile["median_roi"], errors="coerce").to_numpy(dtype=float)
        ax_roi.plot(
            median_budget_vals,
            roi_vals,
            color=PALETTE["teal"],
            linewidth=2.0,
            marker="s",
            markersize=5.6,
            linestyle="-.",
            alpha=0.95,
            zorder=5,
        )
        if len(median_budget_vals) > 0:
            ax_roi.annotate(
                "Median ROI",
                xy=(median_budget_vals[-1], roi_vals[-1]),
                xytext=(8, -2),
                textcoords="offset points",
                color=PALETTE["teal"],
                fontsize=8.3,
                fontweight="semibold",
                va="center",
                ha="left",
            )
        roi_series = pd.Series(roi_vals).replace([np.inf, -np.inf], np.nan).dropna()
        if not roi_series.empty:
            roi_low = max(0.0, float(roi_series.quantile(0.05) * 0.80))
            roi_high = float(roi_series.quantile(0.95) * 1.20)
            if roi_high <= roi_low:
                roi_high = roi_low + 0.5
            ax_roi.set_ylim(roi_low, roi_high)
        ax_roi.set_ylabel("Median ROI (Revenue/Budget, x)")
        ax_roi.grid(False)
        ax_roi.spines["top"].set_visible(False)

        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_xlabel("Budget (Log Scale)")
        ax.set_ylabel("Revenue (Log Scale)")
        currency_formatter(ax.xaxis)
        currency_formatter(ax.yaxis)
        ax.xaxis.set_minor_locator(NullLocator())
        ax.yaxis.set_minor_locator(NullLocator())
        y_major_ticks = np.array([1e5, 1e6, 1e7, 1e8, 1e9], dtype=float)
        y_visible = y_major_ticks[(y_major_ticks >= y_min) & (y_major_ticks <= y_max)]
        if y_visible.size >= 3:
            ax.set_yticks(y_visible)
        ax.grid(False)
        ax.grid(True, axis="both", which="major", color="#BEC7CF", alpha=0.16, linewidth=0.82)

        if len(median_budget_vals) >= 3:
            mid_idx = int(len(median_budget_vals) // 2)
            high_idx = len(median_budget_vals) - 1
            ax.annotate(
                "Variance remains wide\nat high spend",
                xy=(median_budget_vals[high_idx], p75_vals[high_idx]),
                xytext=(median_budget_vals[high_idx] * 0.62, p75_vals[high_idx] * 1.15),
                textcoords="data",
                fontsize=8.1,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
            )

        medians_above_break_even = float((quintile_profile["median_revenue"] > quintile_profile["median_budget"]).mean() * 100)
        min_bin_n = int(quintile_profile["movie_count"].min()) if "movie_count" in quintile_profile.columns else 0
        max_bin_n = int(quintile_profile["movie_count"].max()) if "movie_count" in quintile_profile.columns else 0
        fig.suptitle(
            "Higher budgets increase expected revenue but do not reduce outcome variability or guarantee efficiency",
            x=0.11,
            y=0.975,
            ha="left",
            fontsize=14.0,
            fontweight="semibold",
        )
        fig.text(
            0.11,
            0.938,
            "Key Insight: Budget increases scale, but return consistency remains high-variance across all spend tiers.",
            ha="left",
            va="center",
            fontsize=9.1,
            color="#2D3742",
            fontweight="semibold",
        )
        fig.text(
            0.11,
            0.915,
            f"Sample Context: N={len(scatter_df):,} films; quintile bin size range {min_bin_n:,}-{max_bin_n:,}; median above break-even in {medians_above_break_even:.0f}% of tiers.",
            ha="left",
            va="center",
            fontsize=8.5,
            color=PALETTE["gray"],
        )

        set_insight_title(
            ax,
            "Risk-Adjusted Budget Efficiency Curve",
            "Primary line shows median revenue, band shows outcome variability, and ROI overlay exposes efficiency stability.",
        )
        file_name = "10_budget_vs_revenue_hexbin.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "10",
            file_name,
            "Risk-adjusted budget efficiency curve",
            "Does increasing budget improve return reliability and efficiency?",
            "Budget raises expected revenue, but dispersion and ROI behavior confirm persistent predictability risk.",
        )

    roi_metrics = (
        movies_filtered.dropna(subset=["budget_band", "roi"])
        .groupby("budget_band", as_index=False, observed=True)
        .agg(
            movie_count=("movie_id", "nunique"),
            median_roi=("roi", "median"),
            p25_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
            p75_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
            profitable_share_pct=("roi", lambda s: float((pd.to_numeric(s, errors="coerce") > 0).mean() * 100)),
        )
        .sort_values("median_roi", ascending=False)
        .reset_index(drop=True)
    )
    if not roi_metrics.empty:
        plot_df = movies_filtered.dropna(subset=["budget_band", "roi"]).copy()
        budget_order = ["Micro", "Low", "Mid", "High", "Blockbuster"]
        roi_metrics["budget_band"] = roi_metrics["budget_band"].astype(str)
        roi_metrics["order_key"] = roi_metrics["budget_band"].map({b: i for i, b in enumerate(budget_order)}).fillna(99).astype(int)
        roi_metrics = roi_metrics.sort_values(["order_key", "median_roi"], ascending=[True, False]).reset_index(drop=True)
        roi_metrics = roi_metrics.drop(columns=["order_key"])
        x = np.arange(len(roi_metrics), dtype=float)
        tier_colors = sns.color_palette("Blues", n_colors=len(roi_metrics) + 2)[2:]

        p25_vals = pd.to_numeric(roi_metrics["p25_roi"], errors="coerce").to_numpy(dtype=float)
        p75_vals = pd.to_numeric(roi_metrics["p75_roi"], errors="coerce").to_numpy(dtype=float)
        median_vals = pd.to_numeric(roi_metrics["median_roi"], errors="coerce").to_numpy(dtype=float)
        share_vals = pd.to_numeric(roi_metrics["profitable_share_pct"], errors="coerce").to_numpy(dtype=float)
        n_vals = pd.to_numeric(roi_metrics["movie_count"], errors="coerce").to_numpy(dtype=float)
        risk_width = np.maximum(0.0, p75_vals - p25_vals)
        rw_min = float(np.nanmin(risk_width)) if np.isfinite(risk_width).any() else 0.0
        rw_max = float(np.nanmax(risk_width)) if np.isfinite(risk_width).any() else 1.0
        rw_den = max(rw_max - rw_min, 1e-9)

        fig, (ax_top, ax_bottom) = plt.subplots(
            2,
            1,
            figsize=(12.4, 8.2),
            sharex=True,
            gridspec_kw={"height_ratios": [2.9, 1.3]},
        )

        roi_valid = pd.to_numeric(plot_df["roi"], errors="coerce").dropna()
        if not roi_valid.empty:
            roi_low = float(roi_valid.quantile(0.04))
            roi_high = float(roi_valid.quantile(0.96))
            roi_low = min(roi_low, -0.6)
            roi_high = max(roi_high, 4.0)
            if roi_high > roi_low:
                margin = (roi_high - roi_low) * 0.12
                y_min = roi_low - margin
                y_max = roi_high + margin
            else:
                y_min, y_max = -1.0, 5.0
        else:
            y_min, y_max = -1.0, 5.0
        y_max = max(y_max, 3.5)
        ax_top.set_ylim(y_min, y_max)
        ax_top.set_xlim(-0.65, len(roi_metrics) - 0.35)

        # Decision zones: loss / moderate / high-return
        ax_top.axhspan(y_min, 0, color="#FBE8E6", alpha=0.42, zorder=0)
        ax_top.axhspan(0, min(3.0, y_max), color="#FFF4DE", alpha=0.28, zorder=0)
        if y_max > 3.0:
            ax_top.axhspan(3.0, y_max, color="#EAF7F0", alpha=0.24, zorder=0)

        for xi in x:
            ax_top.axvline(xi, color="#DCE3EA", linewidth=0.8, alpha=0.45, zorder=0)
            ax_bottom.axvline(xi, color="#E2E8EF", linewidth=0.8, alpha=0.40, zorder=0)

        for i, xi in enumerate(x):
            rw_norm = float((risk_width[i] - rw_min) / rw_den) if np.isfinite(risk_width[i]) else 0.0
            iqr_color = plt.cm.OrRd(0.35 + 0.55 * rw_norm)
            ax_top.vlines(
                xi,
                p25_vals[i],
                p75_vals[i],
                color=iqr_color,
                linewidth=3.2,
                alpha=0.95,
                zorder=3,
            )
        ax_top.plot(x, median_vals, color=PALETTE["navy"], linewidth=2.0, alpha=0.90, zorder=4)
        ax_top.scatter(
            x,
            median_vals,
            color=tier_colors,
            s=92,
            edgecolors="white",
            linewidth=0.9,
            zorder=5,
        )
        ax_top.axhline(0, color=PALETTE["red"], linewidth=1.6, linestyle="--", zorder=2)
        ax_top.set_ylabel("ROI (x of Budget)")
        ax_top.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}x"))
        ax_top.grid(False)
        ax_top.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.20, linewidth=0.88)
        top_ticks = np.array([-1, 0, 1, 3, 5, 8, 12, 16], dtype=float)
        visible_ticks = top_ticks[(top_ticks >= y_min) & (top_ticks <= y_max)]
        if visible_ticks.size >= 3:
            ax_top.set_yticks(visible_ticks)

        # Direct labels and selective annotations (no legend box).
        ax_top.text(
            x[-1] + 0.10,
            median_vals[-1],
            "Median ROI",
            fontsize=8.4,
            color=PALETTE["navy"],
            fontweight="semibold",
            va="center",
        )
        widest_idx = int(np.nanargmax(risk_width)) if len(risk_width) else 0
        iqr_label_y = float(p25_vals[widest_idx] + 0.58 * max(0.0, risk_width[widest_idx]))
        iqr_label_y = min(iqr_label_y, y_max - 0.8)
        ax_top.text(
            x[widest_idx] + 0.10,
            iqr_label_y,
            "IQR (risk range)",
            fontsize=8.2,
            color=PALETTE["orange"],
            fontweight="semibold",
            va="bottom",
            clip_on=True,
        )
        ax_top.text(
            x[-1] - 0.05,
            0.10,
            "Break-even (ROI = 0x)",
            fontsize=8.2,
            color=PALETTE["red"],
            fontweight="semibold",
            va="bottom",
            ha="right",
        )

        max_idx = int(np.nanargmax(median_vals)) if len(median_vals) else 0
        min_idx = int(np.nanargmin(median_vals)) if len(median_vals) else 0
        if len(median_vals):
            ax_top.annotate(
                f"Highest ROI: {roi_metrics.loc[max_idx, 'budget_band']} ({median_vals[max_idx]:.1f}x)",
                xy=(x[max_idx], median_vals[max_idx]),
                xytext=(x[max_idx] - 0.35, median_vals[max_idx] + (y_max - y_min) * 0.10),
                textcoords="data",
                fontsize=8.0,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
                annotation_clip=True,
            )
            ax_top.annotate(
                f"Lowest ROI: {roi_metrics.loc[min_idx, 'budget_band']} ({median_vals[min_idx]:.1f}x)",
                xy=(x[min_idx], median_vals[min_idx]),
                xytext=(x[min_idx] - 0.45, median_vals[min_idx] - (y_max - y_min) * 0.10),
                textcoords="data",
                fontsize=8.0,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
                annotation_clip=True,
            )

        bars = ax_bottom.bar(
            x,
            share_vals,
            color=tier_colors,
            alpha=0.86,
            zorder=2,
        )
        # Approximate 95% CI for profitable-share (binomial).
        p = np.clip(share_vals / 100.0, 0.0, 1.0)
        n_safe = np.where(n_vals > 0, n_vals, np.nan)
        ci = 1.96 * np.sqrt((p * (1 - p)) / n_safe) * 100.0
        ci = np.nan_to_num(ci, nan=0.0)
        ax_bottom.errorbar(
            x,
            share_vals,
            yerr=ci,
            fmt="none",
            ecolor="#2D3742",
            elinewidth=1.0,
            capsize=3,
            alpha=0.85,
            zorder=4,
        )

        # Label only standout win-rate for reduced noise.
        standout_idx = int(np.nanargmax(share_vals)) if len(share_vals) else 0
        if len(share_vals):
            ax_bottom.text(
                x[standout_idx],
                share_vals[standout_idx] + 2.8,
                f"{share_vals[standout_idx]:.0f}%\n({int(n_vals[standout_idx]):,})",
                ha="center",
                va="bottom",
                fontsize=8.0,
                color="#4E5B68",
                fontweight="semibold",
            )
        ax_bottom.set_ylim(0, 100)
        ax_bottom.set_ylabel("Profitable Share")
        ax_bottom.set_xlabel("Budget Band")
        ax_bottom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax_bottom.grid(False)
        ax_bottom.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.22, linewidth=0.9)
        ax_bottom.set_xticks(x)
        ax_bottom.set_xticklabels([wrapped_label(str(b), width=12) for b in roi_metrics["budget_band"]])
        for spine in ["top", "right"]:
            ax_bottom.spines[spine].set_visible(False)

        set_insight_title(
            ax_top,
            "Blockbusters deliver the most consistent returns, while micro-budget films offer higher but volatile upside",
            "ROI dispersion and win rates reveal a clear risk-return trade-off across budget tiers.",
        )
        ax_top.text(
            0.63,
            0.98,
            "Implication:\nCore allocation: Blockbuster\nOptional upside bets: Micro\nMid-tier: efficiency review",
            transform=ax_top.transAxes,
            ha="left",
            va="top",
            fontsize=8.3,
            color="#2D3742",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "#F9FBFD", "edgecolor": "#D6DDE3", "alpha": 0.96},
        )
        fig.text(
            0.09,
            0.045,
            "Win-rate error bars show approximate 95% confidence intervals.",
            ha="left",
            va="center",
            fontsize=8.2,
            color=PALETTE["gray"],
        )

        file_name = "11_roi_distribution_by_budget_band.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "11",
            file_name,
            "ROI decision profile by budget tier",
            "Which budget tiers combine higher central ROI and higher win-rate?",
            "Risk-return framing shows blockbuster consistency versus micro-budget upside volatility for allocation decisions.",
        )

    confidence_df = movies_filtered[["weighted_rating", "vote_count_clean", "audience_confidence"]].dropna().copy()
    confidence_df = confidence_df[
        (pd.to_numeric(confidence_df["vote_count_clean"], errors="coerce") > 0)
        & (pd.to_numeric(confidence_df["weighted_rating"], errors="coerce").between(0, 10))
    ].copy()
    if not confidence_df.empty:
        conf_df = confidence_df.copy()
        conf_df["weighted_rating"] = pd.to_numeric(conf_df["weighted_rating"], errors="coerce")
        conf_df["vote_count_clean"] = pd.to_numeric(conf_df["vote_count_clean"], errors="coerce")
        conf_df["audience_confidence"] = pd.to_numeric(conf_df["audience_confidence"], errors="coerce").clip(lower=0, upper=100)
        conf_df = conf_df.dropna(subset=["weighted_rating", "vote_count_clean", "audience_confidence"]).copy()

        x_vals = conf_df["weighted_rating"].to_numpy(dtype=float)
        votes = conf_df["vote_count_clean"].clip(lower=1).to_numpy(dtype=float)
        y_vals = np.log10(votes)
        z_vals = conf_df["audience_confidence"].to_numpy(dtype=float)

        x_min = max(4.5, float(np.nanpercentile(x_vals, 1)))
        x_max = min(9.2, float(np.nanpercentile(x_vals, 99)))
        y_min = float(np.nanpercentile(y_vals, 1))
        y_max = float(np.nanpercentile(y_vals, 99))
        if x_max <= x_min:
            x_min, x_max = 5.0, 8.8
        if y_max <= y_min:
            y_min, y_max = np.log10(100), np.log10(100000)

        x_bins = np.linspace(x_min, x_max, 36)
        y_bins = np.linspace(y_min, y_max, 34)
        conf_sum, x_edges, y_edges = np.histogram2d(x_vals, y_vals, bins=[x_bins, y_bins], weights=z_vals)
        conf_count, _, _ = np.histogram2d(x_vals, y_vals, bins=[x_bins, y_bins])
        mean_conf = np.divide(
            conf_sum,
            conf_count,
            out=np.full_like(conf_sum, np.nan, dtype=float),
            where=conf_count >= 6,
        )

        zone_colors = ListedColormap(["#FBE8E6", "#FDEBD2", "#FFF4DE", "#EAF7F0", "#DFF3E8"])
        zone_bounds = [0, 55, 65, 75, 85, 100]
        zone_norm = BoundaryNorm(zone_bounds, zone_colors.N)

        fig, ax = plt.subplots(figsize=(12.1, 7.2))
        fig.subplots_adjust(left=0.09, right=0.92, top=0.80, bottom=0.15)
        zone_map = ax.pcolormesh(
            x_edges,
            y_edges,
            mean_conf.T,
            cmap=zone_colors,
            norm=zone_norm,
            shading="auto",
            alpha=0.97,
        )
        cbar = plt.colorbar(zone_map, ax=ax, pad=0.02, ticks=[55, 65, 75, 85, 95])
        cbar.set_label("Audience Confidence Band")

        x_centers = (x_edges[:-1] + x_edges[1:]) / 2.0
        y_centers = (y_edges[:-1] + y_edges[1:]) / 2.0
        xx, yy = np.meshgrid(x_centers, y_centers, indexing="ij")
        contour_data = np.ma.masked_invalid(mean_conf)
        contours = ax.contour(
            xx,
            yy,
            contour_data,
            levels=[60, 70, 80],
            colors=["#8A96A3", "#5F6B76", "#33404C"],
            linewidths=[1.0, 1.0, 1.2],
            linestyles=["--", "-", "-"],
            alpha=0.95,
        )
        ax.text(
            0.015,
            0.965,
            "Confidence contours: 60 / 70 / 80",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=8.0,
            color="#5F6B76",
            bbox={"boxstyle": "round,pad=0.20", "facecolor": "white", "edgecolor": "#D6DDE3", "alpha": 0.88},
        )

        rating_cut = 7.0
        votes_cut = 5000.0
        y_cut = np.log10(votes_cut)
        ax.axvline(rating_cut, color=PALETTE["green"], linewidth=1.4, linestyle="--", alpha=0.95, zorder=3)
        ax.axhline(y_cut, color=PALETTE["green"], linewidth=1.4, linestyle="--", alpha=0.95, zorder=3)
        ax.fill_between(
            np.linspace(rating_cut, x_max, 120),
            y_cut,
            y_max,
            color="#DFF3E8",
            alpha=0.34,
            zorder=1,
        )
        ax.text(
            rating_cut + 0.08,
            y_cut + 0.06,
            "High confidence zone",
            fontsize=8.2,
            color=PALETTE["green"],
            fontweight="semibold",
        )
        ax.text(
            x_min + 0.10,
            y_min + 0.08,
            "Low confidence zone",
            fontsize=8.1,
            color=PALETTE["red"],
            fontweight="semibold",
        )
        ax.text(
            (x_min + rating_cut) / 2.0,
            y_cut + 0.03,
            "Moderate confidence",
            fontsize=8.0,
            color=PALETTE["orange"],
            fontweight="semibold",
            ha="center",
        )

        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_xlabel("Rating Quality (Weighted Rating)", labelpad=4)
        ax.set_ylabel("Voting Depth (Votes)")

        vote_ticks = np.array([100, 500, 1000, 5000, 10000, 50000, 100000], dtype=float)
        y_tick_positions = np.log10(vote_ticks)
        tick_mask = (y_tick_positions >= y_min) & (y_tick_positions <= y_max)
        if tick_mask.any():
            shown_votes = vote_ticks[tick_mask]
            shown_pos = y_tick_positions[tick_mask]
            ax.set_yticks(shown_pos)
            ax.set_yticklabels([_compact_value(v).replace(".0", "") for v in shown_votes])

        ax.set_xticks(np.arange(np.floor(x_min * 2) / 2, np.ceil(x_max * 2) / 2 + 0.001, 0.5))
        ax.grid(False)
        ax.grid(True, axis="both", which="major", color="#BEC7CF", alpha=0.16, linewidth=0.8)

        set_insight_title(
            ax,
            "High audience confidence requires both strong ratings and sufficient voting depth",
            "High ratings alone are insufficient; confidence increases significantly only when supported by larger vote volumes.",
        )
        fig.text(
            0.01,
            0.018,
            "Decision Rule: treat ratings above 7.0 as reliable only when supported by more than 5,000 votes.",
            ha="left",
            va="center",
            fontsize=8.3,
            color=PALETTE["gray"],
        )

        file_name = "12_audience_confidence_density.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "12",
            file_name,
            "Confidence zone map",
            "How do rating quality and voting depth combine into reliable audience confidence?",
            "Decision zones clarify when rating signals are reliable versus low-confidence noise.",
        )

    decile = rel["rating_decile_profile"].copy()
    if not decile.empty:
        decile = decile.copy().sort_values("decile_rank").reset_index(drop=True)
        x = pd.to_numeric(decile["decile_rank"], errors="coerce").to_numpy(dtype=float)
        median_rev = pd.to_numeric(decile["median_revenue"], errors="coerce").to_numpy(dtype=float)
        p25_rev = pd.to_numeric(decile["p25_revenue"], errors="coerce").to_numpy(dtype=float)
        p75_rev = pd.to_numeric(decile["p75_revenue"], errors="coerce").to_numpy(dtype=float)
        n_vals = pd.to_numeric(decile["movie_count"], errors="coerce").fillna(0).astype(int).to_numpy()

        iqr_width = np.maximum(0.0, p75_rev - p25_rev)
        rw_min = float(np.nanmin(iqr_width)) if np.isfinite(iqr_width).any() else 0.0
        rw_max = float(np.nanmax(iqr_width)) if np.isfinite(iqr_width).any() else 1.0
        rw_den = max(rw_max - rw_min, 1e-9)

        # Stabilization view: trimmed median (exclude upper 5% revenue in each decile).
        trim_df = movies_filtered[["weighted_rating", "revenue_clean"]].dropna().copy()
        trim_df = trim_df[(trim_df["weighted_rating"].between(0, 10)) & (trim_df["revenue_clean"] > 0)].copy()
        trimmed_profile = pd.DataFrame(columns=["decile_rank", "trimmed_median_revenue"])
        if not trim_df.empty:
            trim_df["decile_rank"] = pd.qcut(
                trim_df["weighted_rating"],
                q=10,
                labels=list(range(1, 11)),
                duplicates="drop",
            )
            trimmed_profile = (
                trim_df.groupby("decile_rank", observed=True, as_index=False)
                .agg(
                    trimmed_median_revenue=(
                        "revenue_clean",
                        lambda s: float(pd.to_numeric(s, errors="coerce")[pd.to_numeric(s, errors="coerce") <= pd.to_numeric(s, errors="coerce").quantile(0.95)].median()),
                    )
                )
                .reset_index(drop=True)
            )
            trimmed_profile["decile_rank"] = pd.to_numeric(trimmed_profile["decile_rank"], errors="coerce")
        trimmed_map = dict(zip(trimmed_profile.get("decile_rank", []), trimmed_profile.get("trimmed_median_revenue", [])))
        trimmed_median = np.array([trimmed_map.get(int(v), np.nan) for v in x], dtype=float)

        overall_median = float(pd.to_numeric(movies_filtered["revenue_clean"], errors="coerce").dropna().median())

        fig, ax = plt.subplots(figsize=(12.2, 7.0))
        fig.subplots_adjust(top=0.79, left=0.10, right=0.98, bottom=0.15)

        # Risk-aware IQR shading: wider spread = stronger emphasis.
        for i in range(max(0, len(x) - 1)):
            seg_alpha = 0.10 + 0.26 * max(
                float((iqr_width[i] - rw_min) / rw_den),
                float((iqr_width[i + 1] - rw_min) / rw_den),
            )
            ax.fill_between(
                x[i : i + 2],
                p25_rev[i : i + 2],
                p75_rev[i : i + 2],
                color=PALETTE["blue"],
                alpha=seg_alpha,
                zorder=1,
            )
        if len(x) == 1:
            ax.fill_between(x, p25_rev, p75_rev, color=PALETTE["blue"], alpha=0.18, zorder=1)

        ax.plot(x, median_rev, color=PALETTE["navy"], marker="o", linewidth=2.8, markersize=6.8, zorder=4)
        if np.isfinite(trimmed_median).any():
            ax.plot(
                x,
                trimmed_median,
                color=PALETTE["teal"],
                linestyle="--",
                linewidth=1.6,
                alpha=0.95,
                zorder=3,
            )

        ax.axhline(overall_median, color=PALETTE["gray"], linewidth=1.2, linestyle="--", alpha=0.95, zorder=2)
        ax.text(
            x[-1] + 0.05,
            overall_median,
            "Overall median",
            fontsize=8.1,
            color=PALETTE["gray"],
            va="center",
            ha="left",
        )

        # Direct labels and focused annotations.
        ax.text(
            x[-1] + 0.05,
            median_rev[-1],
            "Median revenue",
            fontsize=8.3,
            color=PALETTE["navy"],
            fontweight="semibold",
            va="center",
            ha="left",
        )
        widest_idx = int(np.nanargmax(iqr_width)) if len(iqr_width) else 0
        ax.text(
            x[widest_idx] + 0.10,
            p75_rev[widest_idx],
            "IQR risk range",
            fontsize=8.0,
            color=PALETTE["blue"],
            fontweight="semibold",
            va="bottom",
        )

        uplift_idx = np.where(median_rev > overall_median)[0]
        if uplift_idx.size > 0:
            start_idx = int(uplift_idx[0])
            ax.annotate(
                f"Revenue uplift begins (Decile {int(x[start_idx])})",
                xy=(x[start_idx], median_rev[start_idx]),
                xytext=(x[start_idx] - 1.4, median_rev[start_idx] * 1.22),
                textcoords="data",
                fontsize=8.0,
                color="#2D3742",
                arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
            )

        top_idx = int(np.nanargmax(median_rev)) if len(median_rev) else 0
        ax.annotate(
            "Top decile: high upside,\nwide dispersion",
            xy=(x[top_idx], median_rev[top_idx]),
            xytext=(x[top_idx] - 1.8, p75_rev[top_idx] * 0.90),
            textcoords="data",
            fontsize=8.0,
            color="#2D3742",
            arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.9},
        )

        if np.isfinite(trimmed_median[top_idx]):
            trim_gap = median_rev[top_idx] - trimmed_median[top_idx]
            if trim_gap > 0:
                ax.text(
                    x[top_idx] - 0.15,
                    trimmed_median[top_idx] * 1.02,
                    f"Trimmed median: {_compact_value(trimmed_median[top_idx])}",
                    fontsize=7.9,
                    color=PALETTE["teal"],
                    ha="right",
                    va="bottom",
                )

        ax.set_xticks(x)
        ax.set_xticklabels([f"{int(d)}\n({int(n):,})" for d, n in zip(x, n_vals)])
        ax.set_xlabel("Weighted Rating Decile (Low to High)\n(Sample size in parentheses)")
        ax.set_ylabel("Median Revenue")
        currency_formatter(ax.yaxis)
        ax.grid(False)
        ax.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.18, linewidth=0.85)
        ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.08, linewidth=0.75)

        fig.text(
            0.70,
            0.88,
            "Implication:\nPrioritize high-quality content\nExpect top-tier variability\nAvoid average-only planning",
            ha="left",
            va="top",
            fontsize=8.2,
            color="#2D3742",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "#F9FBFD", "edgecolor": "#D6DDE3", "alpha": 0.96},
        )

        set_insight_title(
            ax,
            "Higher-rated films generate stronger median revenue, with significant upside at the top decile",
            "Revenue improves with audience quality, while upper-tier dispersion indicates higher upside with less predictability.",
        )
        file_name = "13_revenue_by_rating_decile.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "13",
            file_name,
            "Revenue profile by rating decile",
            "Does audience quality signal align with monetization outcomes?",
            "Quality-aligned revenue uplift is clear, but top-decile variability requires risk-adjusted expectation setting.",
        )

    genre_expanded = comp["genre_expanded"].copy()
    if not genre_expanded.empty:
        genre_df = genre_expanded.dropna(subset=["genre", "movie_id", "weighted_rating", "revenue_clean"]).copy()
        genre_df["weighted_rating"] = pd.to_numeric(genre_df["weighted_rating"], errors="coerce")
        genre_df["revenue_clean"] = pd.to_numeric(genre_df["revenue_clean"], errors="coerce")
        genre_df = genre_df[(genre_df["weighted_rating"].between(0, 10)) & (genre_df["revenue_clean"] > 0)].copy()

        if not genre_df.empty:
            genre_profile = (
                genre_df.groupby("genre", as_index=False)
                .agg(
                    movie_count=("movie_id", "nunique"),
                    median_rating=("weighted_rating", "median"),
                    median_revenue=("revenue_clean", "median"),
                    revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                    revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                )
                .reset_index(drop=True)
            )
            genre_profile["revenue_iqr"] = (genre_profile["revenue_p75"] - genre_profile["revenue_p25"]).clip(lower=0.0)
            genre_profile = genre_profile[genre_profile["movie_count"] >= 35].copy()
            if genre_profile.empty:
                genre_profile = (
                    genre_df.groupby("genre", as_index=False)
                    .agg(
                        movie_count=("movie_id", "nunique"),
                        median_rating=("weighted_rating", "median"),
                        median_revenue=("revenue_clean", "median"),
                        revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                        revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                    )
                    .reset_index(drop=True)
                )
                genre_profile["revenue_iqr"] = (genre_profile["revenue_p75"] - genre_profile["revenue_p25"]).clip(lower=0.0)

            # Keep chart readable and decision-focused.
            genre_profile = genre_profile.sort_values("movie_count", ascending=False).head(12).reset_index(drop=True)

            overall_rating = float(pd.to_numeric(movies_filtered["weighted_rating"], errors="coerce").dropna().median())
            overall_revenue = float(pd.to_numeric(movies_filtered["revenue_clean"], errors="coerce").dropna().median())
            genre_profile["quadrant"] = np.select(
                [
                    (genre_profile["median_rating"] >= overall_rating) & (genre_profile["median_revenue"] >= overall_revenue),
                    (genre_profile["median_rating"] < overall_rating) & (genre_profile["median_revenue"] >= overall_revenue),
                    (genre_profile["median_rating"] >= overall_rating) & (genre_profile["median_revenue"] < overall_revenue),
                ],
                [
                    "Premium Core",
                    "Commercial / Low Quality",
                    "Critical Darlings",
                ],
                default="Low Priority",
            )

            counts = pd.to_numeric(genre_profile["movie_count"], errors="coerce").fillna(0.0)
            cnt_min, cnt_max = float(counts.min()), float(counts.max())
            cnt_span = max(cnt_max - cnt_min, 1e-9)
            bubble_sizes = 120 + ((counts - cnt_min) / cnt_span) * 560

            risk_vals = pd.to_numeric(genre_profile["revenue_iqr"], errors="coerce").fillna(0.0)
            fig, ax = plt.subplots(figsize=(12.8, 7.4))
            fig.subplots_adjust(top=0.80, left=0.10, right=0.94, bottom=0.13)
            sc = ax.scatter(
                genre_profile["median_rating"],
                genre_profile["median_revenue"],
                s=bubble_sizes,
                c=risk_vals,
                cmap="YlOrRd",
                alpha=0.88,
                edgecolors="#2D3742",
                linewidths=0.8,
                zorder=3,
            )

            ax.axvline(overall_rating, color=PALETTE["gray"], linestyle="--", linewidth=1.2, alpha=0.9, zorder=2)
            ax.axhline(overall_revenue, color=PALETTE["gray"], linestyle="--", linewidth=1.2, alpha=0.9, zorder=2)

            # Quadrant labels
            quadrant_style = dict(fontsize=8.0, color="#4E5B68", fontweight="semibold")
            ax.text(0.985, 0.965, "Premium Core\n(Invest heavily)", transform=ax.transAxes, ha="right", va="top", **quadrant_style)
            ax.text(0.015, 0.965, "Commercial / Low Quality\n(Optimize control)", transform=ax.transAxes, ha="left", va="top", **quadrant_style)
            ax.text(0.985, 0.065, "Critical Darlings\n(Selective bets)", transform=ax.transAxes, ha="right", va="bottom", **quadrant_style)
            ax.text(0.015, 0.12, "Low Priority\n(Deprioritize)", transform=ax.transAxes, ha="left", va="bottom", **quadrant_style)

            # Selective labels only: top-right leaders, key underperformer, and highest-risk outlier.
            top_right = genre_profile[genre_profile["quadrant"] == "Premium Core"].sort_values("median_revenue", ascending=False).head(3)
            under = genre_profile[genre_profile["quadrant"] == "Low Priority"].sort_values("median_revenue", ascending=True).head(1)
            risk_outlier = genre_profile.sort_values("revenue_iqr", ascending=False).head(1)
            label_rows = pd.concat([top_right, under, risk_outlier], ignore_index=True).drop_duplicates(subset=["genre"])
            top_right_names = top_right["genre"].tolist()
            quad_seen: dict[str, int] = {}
            for idx, row in label_rows.iterrows():
                x = float(row["median_rating"])
                y = float(row["median_revenue"])
                quadrant = str(row.get("quadrant", ""))
                seen = quad_seen.get(quadrant, 0)
                quad_seen[quadrant] = seen + 1
                y_offset = 10 if y >= overall_revenue else -14
                x_offset = 8 if x >= overall_rating else -8
                low_cut = float(np.nanpercentile(genre_profile["median_revenue"], 20))
                if y <= low_cut:
                    y_offset = 8
                if len(top_right_names) > 0 and str(row["genre"]) == str(top_right_names[0]):
                    x_offset, y_offset = 8, 16
                if len(top_right_names) > 1 and str(row["genre"]) == str(top_right_names[1]):
                    x_offset, y_offset = 24, 2
                if len(top_right_names) > 2 and str(row["genre"]) == str(top_right_names[2]):
                    x_offset, y_offset = 8, 28
                if not under.empty and str(row["genre"]) == str(under.iloc[0]["genre"]):
                    x_offset, y_offset = 10, 6
                if y_offset > 0:
                    y_offset += seen * 9
                else:
                    y_offset -= seen * 8
                ax.annotate(
                    f"{row['genre']} (n={int(row['movie_count']):,})",
                    xy=(x, y),
                    xytext=(x_offset, y_offset),
                    textcoords="offset points",
                    fontsize=8.0,
                    color="#2D3742",
                    ha="left" if x_offset > 0 else "right",
                    va="bottom" if y_offset > 0 else "top",
                    arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.8},
                )

            # Executive benchmark / encoding notes
            ax.text(
                0.36,
                0.015,
                "Bubble size = film volume (n)  |  Color = revenue dispersion (IQR risk)",
                transform=ax.transAxes,
                fontsize=8.1,
                color=PALETTE["gray"],
                ha="center",
                va="bottom",
            )

            cbar = plt.colorbar(sc, ax=ax, pad=0.015)
            cbar.set_label("Revenue Dispersion (IQR)")
            cbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: _compact_value(v)))

            ax.set_xlabel("Median Quality (Weighted Rating)")
            ax.set_ylabel("Median Revenue")
            if float(genre_profile["median_revenue"].max()) / max(float(genre_profile["median_revenue"].min()), 1.0) > 12:
                ax.set_yscale("log")
            currency_formatter(ax.yaxis)
            ax.grid(False)
            ax.grid(True, axis="both", which="major", color="#BEC7CF", alpha=0.14, linewidth=0.8)

            # Insight-led title, dynamic to actual leaders/laggards.
            leaders = top_right["genre"].tolist()
            laggard = under["genre"].iloc[0] if not under.empty else genre_profile.sort_values("median_revenue").iloc[0]["genre"]
            if len(leaders) >= 2:
                title_text = f"{leaders[0]} and {leaders[1]} lead on both quality and revenue, while {laggard} trails on both"
            elif len(leaders) == 1:
                title_text = f"{leaders[0]} leads on both quality and revenue, while {laggard} trails on both"
            else:
                title_text = "Genre allocation differs materially by combined quality and commercial performance"

            set_insight_title(
                ax,
                title_text,
                "High-performing genres combine audience reception and monetization strength, while weak quadrants require selective exposure.",
            )
            fig.text(
                0.72,
                0.89,
                "Executive Takeaway:\nIncrease allocation in Premium Core genres.\nKeep selective bets for Critical Darlings.\nConstrain Low Priority exposure unless strategic.",
                ha="left",
                va="top",
                fontsize=8.2,
                color="#2D3742",
                bbox={"boxstyle": "round,pad=0.30", "facecolor": "#F9FBFD", "edgecolor": "#D6DDE3", "alpha": 0.96},
            )

            file_name = "14_rating_distribution_by_genre.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "14",
                file_name,
                "Genre performance matrix",
                "Which genres deserve incremental investment based on quality and commercial outcomes?",
                "Quadrant framing converts genre quality-revenue signals into a portfolio allocation decision map.",
            )

    # Charts 15-17: unified allocation model (scale + efficiency + quality + risk).
    genre_alloc_base = comp["genre_expanded"].copy()
    if not genre_alloc_base.empty:
        alloc_df = genre_alloc_base.dropna(subset=["genre", "movie_id", "revenue_clean", "roi", "weighted_rating"]).copy()
        alloc_df["revenue_clean"] = pd.to_numeric(alloc_df["revenue_clean"], errors="coerce")
        alloc_df["roi"] = pd.to_numeric(alloc_df["roi"], errors="coerce")
        alloc_df["weighted_rating"] = pd.to_numeric(alloc_df["weighted_rating"], errors="coerce")
        alloc_df = alloc_df[
            (alloc_df["revenue_clean"] > 0)
            & alloc_df["roi"].notna()
            & alloc_df["weighted_rating"].between(0, 10)
        ].copy()

        def _trimmed(series: pd.Series, q_low: float = 0.05, q_high: float = 0.95) -> pd.Series:
            vals = pd.to_numeric(series, errors="coerce").dropna()
            if vals.empty:
                return vals
            lo = float(vals.quantile(q_low))
            hi = float(vals.quantile(q_high))
            trimmed = vals[(vals >= lo) & (vals <= hi)]
            return trimmed if not trimmed.empty else vals

        if not alloc_df.empty:
            genre_alloc = (
                alloc_df.groupby("genre", as_index=False)
                .agg(
                    movie_count=("movie_id", "nunique"),
                    median_revenue=("revenue_clean", "median"),
                    revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                    revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                    median_rating=("weighted_rating", "median"),
                    trimmed_roi=("roi", lambda s: float(_trimmed(s).median())),
                    roi_p25=("roi", lambda s: float(_trimmed(s).quantile(0.25))),
                    roi_p75=("roi", lambda s: float(_trimmed(s).quantile(0.75))),
                    profitable_share_pct=("roi", lambda s: float((pd.to_numeric(s, errors="coerce") > 0).mean() * 100)),
                )
                .reset_index(drop=True)
            )
            genre_alloc["revenue_iqr"] = (genre_alloc["revenue_p75"] - genre_alloc["revenue_p25"]).clip(lower=0.0)
            genre_alloc["roi_iqr"] = (genre_alloc["roi_p75"] - genre_alloc["roi_p25"]).clip(lower=0.0)

            # Keep strategic coverage broad but readable.
            genre_alloc = genre_alloc[genre_alloc["movie_count"] >= 30].copy()
            if genre_alloc.empty:
                genre_alloc = (
                    alloc_df.groupby("genre", as_index=False)
                    .agg(
                        movie_count=("movie_id", "nunique"),
                        median_revenue=("revenue_clean", "median"),
                        revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                        revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                        median_rating=("weighted_rating", "median"),
                        trimmed_roi=("roi", lambda s: float(_trimmed(s).median())),
                        roi_p25=("roi", lambda s: float(_trimmed(s).quantile(0.25))),
                        roi_p75=("roi", lambda s: float(_trimmed(s).quantile(0.75))),
                        profitable_share_pct=("roi", lambda s: float((pd.to_numeric(s, errors="coerce") > 0).mean() * 100)),
                    )
                    .reset_index(drop=True)
                )
                genre_alloc["revenue_iqr"] = (genre_alloc["revenue_p75"] - genre_alloc["revenue_p25"]).clip(lower=0.0)
                genre_alloc["roi_iqr"] = (genre_alloc["roi_p75"] - genre_alloc["roi_p25"]).clip(lower=0.0)

            genre_alloc = genre_alloc.sort_values("movie_count", ascending=False).head(12).reset_index(drop=True)

            overall_median_revenue = float(pd.to_numeric(alloc_df["revenue_clean"], errors="coerce").dropna().median())
            overall_trimmed_roi = float(_trimmed(alloc_df["roi"]).median())
            genre_alloc["allocation_zone"] = np.select(
                [
                    (genre_alloc["median_revenue"] >= overall_median_revenue) & (genre_alloc["trimmed_roi"] >= overall_trimmed_roi),
                    (genre_alloc["median_revenue"] < overall_median_revenue) & (genre_alloc["trimmed_roi"] >= overall_trimmed_roi),
                    (genre_alloc["median_revenue"] >= overall_median_revenue) & (genre_alloc["trimmed_roi"] < overall_trimmed_roi),
                ],
                [
                    "Core Investment",
                    "Selective Bets",
                    "Optimize",
                ],
                default="Deprioritize",
            )

            roi_iqr_q1 = float(genre_alloc["roi_iqr"].quantile(0.33))
            roi_iqr_q2 = float(genre_alloc["roi_iqr"].quantile(0.66))
            genre_alloc["risk_tier"] = genre_alloc["roi_iqr"].map(
                lambda v: "High" if v >= roi_iqr_q2 else "Moderate" if v >= roi_iqr_q1 else "Low"
            )
            zone_order = {"Core Investment": 1, "Selective Bets": 2, "Optimize": 3, "Deprioritize": 4}
            action_map = {
                "Core Investment": "Increase allocation",
                "Selective Bets": "Selective scale-up",
                "Optimize": "Efficiency correction",
                "Deprioritize": "Limit exposure",
            }
            genre_alloc["recommended_action"] = genre_alloc["allocation_zone"].map(action_map)

            def _zscore(series: pd.Series) -> pd.Series:
                s = pd.to_numeric(series, errors="coerce")
                std = float(s.std(ddof=0))
                if not np.isfinite(std) or std == 0:
                    return pd.Series(np.zeros(len(s)), index=s.index)
                return (s - float(s.mean())) / std

            priority_raw = (
                _zscore(np.log1p(genre_alloc["median_revenue"]))
                + _zscore(genre_alloc["trimmed_roi"])
                + 0.55 * _zscore(genre_alloc["median_rating"])
                - 0.50 * _zscore(np.log1p(genre_alloc["roi_iqr"]))
            )
            p_min = float(priority_raw.min())
            p_span = max(float(priority_raw.max()) - p_min, 1e-9)
            genre_alloc["allocation_priority_score"] = ((priority_raw - p_min) / p_span * 100.0).round(1)

            # Chart 15: Genre Allocation Matrix
            fig, ax = plt.subplots(figsize=(12.8, 7.3))
            fig.subplots_adjust(top=0.80, left=0.09, right=0.92, bottom=0.13)

            count_vals = pd.to_numeric(genre_alloc["movie_count"], errors="coerce").fillna(0.0)
            cnt_min, cnt_max = float(count_vals.min()), float(count_vals.max())
            cnt_span = max(cnt_max - cnt_min, 1e-9)
            bubble_sizes = 150 + ((count_vals - cnt_min) / cnt_span) * 620

            risk_vals = pd.to_numeric(genre_alloc["roi_iqr"], errors="coerce").fillna(0.0)
            rv_min, rv_max = float(risk_vals.min()), float(risk_vals.max())
            rv_span = max(rv_max - rv_min, 1e-9)
            edge_lw = 0.7 + ((risk_vals - rv_min) / rv_span) * 1.9

            x_min_data = float(pd.to_numeric(genre_alloc["median_revenue"], errors="coerce").min())
            x_max_data = float(pd.to_numeric(genre_alloc["median_revenue"], errors="coerce").max())
            y_min_data = float(pd.to_numeric(genre_alloc["trimmed_roi"], errors="coerce").min())
            y_max_data = float(pd.to_numeric(genre_alloc["trimmed_roi"], errors="coerce").max())
            x_lo = max(1_000_000.0, x_min_data * 0.75)
            x_hi = x_max_data * 1.20
            y_lo = min(-0.10, y_min_data - 0.10)
            y_hi = max(1.90, y_max_data + 0.08)

            ax.set_xscale("log")
            ax.set_xlim(x_lo, x_hi)
            ax.set_ylim(y_lo, y_hi)

            # Subtle zone shading makes the matrix decision-oriented without cluttering marks.
            ax.fill_between([x_lo, overall_median_revenue], overall_trimmed_roi, y_hi, color="#EAF2FB", alpha=0.42, zorder=0)
            ax.fill_between([overall_median_revenue, x_hi], overall_trimmed_roi, y_hi, color="#EAF7F0", alpha=0.40, zorder=0)
            ax.fill_between([x_lo, overall_median_revenue], y_lo, overall_trimmed_roi, color="#FBEDEE", alpha=0.30, zorder=0)
            ax.fill_between([overall_median_revenue, x_hi], y_lo, overall_trimmed_roi, color="#FFF5E8", alpha=0.32, zorder=0)

            sc = ax.scatter(
                genre_alloc["median_revenue"],
                genre_alloc["trimmed_roi"],
                s=bubble_sizes,
                c=genre_alloc["median_rating"],
                cmap="YlGnBu",
                alpha=0.92,
                edgecolors="#2D3742",
                linewidths=edge_lw,
                zorder=3,
            )

            ax.axvline(overall_median_revenue, color=PALETTE["gray"], linestyle="--", linewidth=1.2, alpha=0.95, zorder=2)
            ax.axhline(overall_trimmed_roi, color=PALETTE["gray"], linestyle="--", linewidth=1.2, alpha=0.95, zorder=2)
            ax.axhline(0, color=PALETTE["red"], linestyle="--", linewidth=1.1, alpha=0.85, zorder=2)
            ax.text(overall_median_revenue * 1.01, y_hi - 0.03, "Median Scale", fontsize=7.6, color="#6A7886", ha="left", va="top")
            ax.text(x_lo * 1.02, overall_trimmed_roi + 0.02, "Median ROI", fontsize=7.6, color="#6A7886", ha="left", va="bottom")

            ax.text(0.94, 0.065, "OPTIMIZE", transform=ax.transAxes, ha="right", va="bottom", fontsize=8.0, color="#4E5B68", fontweight="semibold")
            ax.text(0.03, 0.065, "DEPRIORITIZE", transform=ax.transAxes, ha="left", va="bottom", fontsize=8.0, color="#4E5B68", fontweight="semibold")

            core = genre_alloc[genre_alloc["allocation_zone"] == "Core Investment"].sort_values("allocation_priority_score", ascending=False).head(2)
            selective = genre_alloc[genre_alloc["allocation_zone"] == "Selective Bets"].sort_values("allocation_priority_score", ascending=False).head(1)
            largest = genre_alloc.sort_values("movie_count", ascending=False).head(1)
            labels_df = pd.concat([core, selective, largest], ignore_index=True).drop_duplicates(subset=["genre"])

            right_edge_threshold = float(genre_alloc["median_revenue"].quantile(0.85))
            slot_counts = {"upper": 0, "lower": 0}
            for _, row in labels_df.sort_values(["trimmed_roi", "median_revenue"], ascending=[False, True]).iterrows():
                x_val = float(row["median_revenue"])
                y_val = float(row["trimmed_roi"])
                near_right_edge = x_val >= right_edge_threshold
                dx = -12 if near_right_edge else (10 if x_val >= overall_median_revenue else -10)
                dy_base = 10 if y_val >= overall_trimmed_roi else -10
                band_key = "upper" if y_val >= overall_trimmed_roi else "lower"
                slot = slot_counts[band_key]
                dy = dy_base + (slot * 10 if dy_base > 0 else -slot * 10)
                slot_counts[band_key] += 1

                ax.annotate(
                    str(row["genre"]),
                    xy=(x_val, y_val),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    fontsize=7.9,
                    color="#2D3742",
                    ha="left" if dx > 0 else "right",
                    va="bottom" if dy > 0 else "top",
                    arrowprops={"arrowstyle": "-", "color": "#9AA5B1", "lw": 0.8},
                )

            size_refs = np.quantile(count_vals, [0.20, 0.55, 0.90])
            size_handles = []
            for n in np.unique(np.round(size_refs).astype(int)):
                marker_area = 150 + ((float(n) - cnt_min) / cnt_span) * 620
                marker_size = np.sqrt(max(marker_area, 40.0))
                size_handles.append(
                    Line2D(
                        [0],
                        [0],
                        marker="o",
                        linestyle="none",
                        markerfacecolor="#7EA5BE",
                        markeredgecolor="#4E5B68",
                        markeredgewidth=0.8,
                        alpha=0.65,
                        markersize=marker_size / 2.35,
                        label=f"n={int(n):,}",
                    )
                )
            size_legend = ax.legend(
                handles=size_handles,
                title="Bubble Size",
                loc="lower left",
                frameon=True,
                facecolor="white",
                framealpha=0.95,
                fontsize=7.2,
                title_fontsize=7.2,
                borderpad=0.35,
            )
            ax.add_artist(size_legend)

            cbar = plt.colorbar(sc, ax=ax, pad=0.015)
            cbar.set_label("Median Quality (Weighted Rating)")
            cbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}"))

            x_tick_candidates = [20_000_000, 30_000_000, 40_000_000, 60_000_000, 80_000_000, 100_000_000, 140_000_000, 180_000_000]
            xticks = [v for v in x_tick_candidates if x_lo <= v <= x_hi]
            if len(xticks) > 4:
                idx = np.linspace(0, len(xticks) - 1, 4).round().astype(int)
                xticks = [xticks[int(i)] for i in idx]
            if len(xticks) < 3:
                xticks = sorted(list({float(x_lo), float(overall_median_revenue), float(x_hi)}))
            ax.xaxis.set_major_locator(FixedLocator(xticks))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${_compact_value(float(v))}"))

            ax.set_xlabel("Median Revenue (Scale)")
            ax.set_ylabel("Trimmed ROI (5-95%, Efficiency)")
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}x"))
            ax.grid(False)
            ax.grid(True, axis="both", which="major", color="#BEC7CF", alpha=0.14, linewidth=0.8)
            ax.xaxis.set_minor_locator(NullLocator())

            fig.text(
                0.01,
                0.045,
                "Bubble size = genre volume (n) | Color = median rating | Border thickness = ROI volatility (IQR).",
                ha="left",
                va="center",
                fontsize=8.2,
                color=PALETTE["gray"],
            )
            set_insight_title(
                ax,
                "Only a few genres combine scale and efficiency, while most exhibit trade-offs between revenue and returns",
                "Genre performance is non-uniform: high-revenue segments are not always the most efficient, requiring balanced allocation.",
            )

            file_name = "15_genre_ranking_avg_revenue.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "15",
                file_name,
                "Genre allocation matrix",
                "Which genres combine scale and efficiency for capital allocation?",
                "Matrix view integrates scale, efficiency, quality, and risk into one allocation decision framework.",
            )

            # Chart 16: Allocation Action Table (replaces standalone rating ranking).
            table_df = genre_alloc.copy()
            table_df["zone_rank"] = table_df["allocation_zone"].map(zone_order).fillna(9).astype(int)
            table_df = table_df.sort_values(["zone_rank", "allocation_priority_score"], ascending=[True, False]).reset_index(drop=True)
            table_df = table_df.head(12)
            table_rows = [
                [
                    str(r["genre"]),
                    str(r["allocation_zone"]),
                    _compact_value(float(r["median_revenue"])),
                    f"{float(r['trimmed_roi']):.2f}x",
                    f"{float(r['median_rating']):.2f}",
                    str(r["risk_tier"]),
                    f"{int(r['movie_count']):,}",
                    str(r["recommended_action"]),
                ]
                for _, r in table_df.iterrows()
            ]

            fig, ax = plt.subplots(figsize=(12.9, 7.2))
            ax.axis("off")
            set_insight_title(
                ax,
                "Genre Allocation Decision Table Converts Trade-Offs into Action",
                "Single framework combines scale, efficiency, quality, and volatility for portfolio planning.",
            )
            table = ax.table(
                cellText=table_rows,
                colLabels=["Genre", "Allocation Zone", "Median Revenue", "Trimmed ROI", "Median Rating", "Risk", "Volume (n)", "Recommended Action"],
                cellLoc="left",
                colLoc="left",
                bbox=[0.01, 0.10, 0.98, 0.74],
                colWidths=[0.14, 0.17, 0.12, 0.10, 0.10, 0.08, 0.10, 0.19],
            )
            table.auto_set_font_size(False)
            table.set_fontsize(8.7)

            zone_fill = {
                "Core Investment": "#EAF7F0",
                "Selective Bets": "#FFF4DE",
                "Optimize": "#FDEBD2",
                "Deprioritize": "#FBE8E6",
            }
            risk_fill = {"Low": "#EAF7F0", "Moderate": "#FFF4DE", "High": "#FBE8E6"}
            for (r_idx, c_idx), cell in table.get_celld().items():
                cell.set_edgecolor("#D6DDE3")
                cell.set_linewidth(0.8)
                if r_idx == 0:
                    cell.set_facecolor(PALETTE["navy"])
                    cell.get_text().set_color("white")
                    cell.get_text().set_fontweight("bold")
                    continue
                base = "#FFFFFF" if r_idx % 2 == 1 else "#F9FBFD"
                cell.set_facecolor(base)
                if c_idx in [2, 3, 4, 6]:
                    cell.get_text().set_ha("right")
                row_data = table_df.iloc[r_idx - 1]
                if c_idx == 1:
                    cell.set_facecolor(zone_fill.get(str(row_data["allocation_zone"]), base))
                    cell.get_text().set_fontweight("semibold")
                if c_idx == 5:
                    cell.set_facecolor(risk_fill.get(str(row_data["risk_tier"]), base))

            fig.text(
                0.01,
                0.045,
                "Action rule: prioritize Core Investment, fund Selective Bets selectively, optimize scale-only genres, and constrain Deprioritize zones.",
                ha="left",
                va="center",
                fontsize=8.4,
                color=PALETTE["gray"],
            )
            file_name = "16_genre_ranking_avg_weighted_rating.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "16",
                file_name,
                "Genre allocation action table",
                "How should each genre be managed given scale-efficiency trade-offs?",
                "Action table operationalizes the allocation matrix into concrete genre-level decisions.",
            )

            # Chart 17: Allocation Priority Ranking (replaces raw ROI ranking).
            rank_df = genre_alloc.sort_values("allocation_priority_score", ascending=False).reset_index(drop=True)
            zone_colors = {
                "Core Investment": PALETTE["green"],
                "Selective Bets": "#2F80B7",
                "Optimize": PALETTE["orange"],
                "Deprioritize": PALETTE["red"],
            }
            bar_colors = rank_df["allocation_zone"].map(zone_colors).fillna(PALETTE["gray"])

            fig, ax = plt.subplots(figsize=(12.5, 7.0))
            y_pos = np.arange(len(rank_df))
            bars = ax.barh(y_pos, rank_df["allocation_priority_score"], color=bar_colors, alpha=0.88, zorder=2)
            ax.axvline(65, color=PALETTE["green"], linewidth=1.0, linestyle="--", alpha=0.8)
            ax.axvline(40, color=PALETTE["orange"], linewidth=1.0, linestyle="--", alpha=0.8)
            ax.text(65.4, 0.98, "Core threshold", transform=ax.get_xaxis_transform(), fontsize=7.8, color=PALETTE["green"], ha="left", va="top")
            ax.text(40.4, 0.98, "Optimize threshold", transform=ax.get_xaxis_transform(), fontsize=7.8, color=PALETTE["orange"], ha="left", va="top")
            for bar, (_, row) in zip(bars, rank_df.iterrows()):
                val = float(row["allocation_priority_score"])
                label_x = val + 1.2
                label_ha = "left"
                label_color = "#2D3742"
                if val >= 96:
                    label_x = val - 1.2
                    label_ha = "right"
                    label_color = "white"
                ax.text(
                    label_x,
                    bar.get_y() + bar.get_height() / 2.0,
                    f"{val:.0f}",
                    va="center",
                    ha=label_ha,
                    fontsize=8.0,
                    color=label_color,
                )

            ax.set_xlim(0, 100)
            ax.set_yticks(y_pos, rank_df["genre"])
            ax.invert_yaxis()
            ax.set_xlabel("Allocation Priority Score (0-100)")
            ax.set_ylabel("")
            _set_categorical_ticks(ax, axis="y", width=18)
            ax.grid(False)
            ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.20, linewidth=0.85)
            set_professional_legend(
                ax,
                handles=[
                    Patch(facecolor=zone_colors["Core Investment"], label="Core Investment"),
                    Patch(facecolor=zone_colors["Selective Bets"], label="Selective Bets"),
                    Patch(facecolor=zone_colors["Optimize"], label="Optimize"),
                    Patch(facecolor=zone_colors["Deprioritize"], label="Deprioritize"),
                ],
                loc="lower right",
                title="Allocation Zone",
            )
            set_insight_title(
                ax,
                "Genre priorities should balance scale, efficiency, quality, and volatility in one score",
                "Composite ranking prevents over-allocation to high-scale but structurally inefficient segments.",
            )

            file_name = "17_genre_ranking_avg_roi.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "17",
                file_name,
                "Genre allocation priority ranking",
                "Which genres should be prioritized after balancing scale, efficiency, quality, and risk?",
                "Priority score translates the matrix into sequenced capital-allocation decisions.",
            )

    company_detail = adv["company_concentration_detail"].copy()
    if not company_detail.empty:
        detail = company_detail.copy()
        detail["total_value"] = pd.to_numeric(detail["total_value"], errors="coerce")
        detail["share_pct"] = pd.to_numeric(detail["share_pct"], errors="coerce")
        detail["share_fraction"] = pd.to_numeric(detail["share_fraction"], errors="coerce")
        detail = detail.dropna(subset=["group_name", "total_value", "share_pct"]).sort_values("total_value", ascending=False).reset_index(drop=True)

        total_groups = int(len(detail))
        top_n = int(min(10, total_groups))
        top = detail.head(top_n).copy()
        if total_groups > top_n:
            others = pd.DataFrame(
                [
                    {
                        "group_name": f"Others ({total_groups - top_n})",
                        "total_value": float(detail.loc[top_n:, "total_value"].sum()),
                        "share_pct": float(detail.loc[top_n:, "share_pct"].sum()),
                        "share_fraction": float(detail.loc[top_n:, "share_fraction"].sum()) if "share_fraction" in detail.columns else np.nan,
                    }
                ]
            )
            pareto = pd.concat([top[["group_name", "total_value", "share_pct", "share_fraction"]], others], ignore_index=True)
        else:
            pareto = top[["group_name", "total_value", "share_pct", "share_fraction"]].copy()
        pareto["cum_share_pct"] = pareto["share_pct"].cumsum()
        pareto["label"] = pareto["group_name"].map(lambda s: wrapped_label(str(s), width=20))

        # Governance metrics (computed on full distribution, not only displayed rows).
        top3_share = float(detail["share_pct"].head(min(3, total_groups)).sum())
        top5_share = float(detail["share_pct"].head(min(5, total_groups)).sum())
        top10_share = float(detail["share_pct"].head(min(10, total_groups)).sum())
        if "share_fraction" in detail.columns and detail["share_fraction"].notna().any():
            hhi = float((detail["share_fraction"].fillna(0.0) ** 2).sum() * 10000.0)
        else:
            sf = detail["share_pct"].fillna(0.0) / 100.0
            hhi = float((sf ** 2).sum() * 10000.0)
        hhi_band = "High" if hhi >= 2500 else "Moderate" if hhi >= 1500 else "Low"

        if top10_share >= 70:
            insight_title = "Revenue is heavily concentrated in a small partner set and exceeds governance comfort levels"
            insight_subtitle = "Current partner mix is top-heavy and requires active diversification controls."
            decision_statement = "Decision: Concentration is above policy tolerance; execute diversification and contingency plans for top partners."
        elif top10_share >= 50:
            insight_title = "Revenue is moderately concentrated and approaching governance thresholds"
            insight_subtitle = "Partner dependence is material and should be monitored with preemptive mitigation."
            decision_statement = "Decision: Concentration is in watchlist range; diversify selectively and track concentration monthly."
        else:
            insight_title = "Revenue concentration is below governance risk thresholds, supported by a broad partner tail"
            insight_subtitle = "No immediate concentration breach is visible, but partner concentration should remain under routine governance review."
            decision_statement = "Decision: Concentration is within tolerance; maintain monitoring and avoid incremental over-reliance on top partners."

        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(13.4, 7.2),
            gridspec_kw={"width_ratios": [5.45, 1.45]},
        )
        fig.subplots_adjust(top=0.80, left=0.08, right=0.98, bottom=0.29, wspace=0.02)
        ax_side.set_axis_off()

        x = np.arange(len(pareto))
        top_color = PALETTE["blue"]
        mid_color = "#8FBAD9"
        tail_color = "#CCD5DE"
        bar_colors = [top_color if i < min(3, top_n) else mid_color if i < top_n else tail_color for i in range(len(pareto))]

        ax.axhspan(0, 60, color="#EAF7F0", alpha=0.22, zorder=0)
        bars = ax.bar(x, pareto["share_pct"], color=bar_colors, alpha=0.95, edgecolor="#4E5B68", linewidth=0.35, zorder=2)
        if total_groups > top_n and len(bars) > 0:
            bars[-1].set_hatch("//")
            bars[-1].set_edgecolor("#6B7785")
            bars[-1].set_linewidth(0.55)
        ax.plot(
            x,
            pareto["cum_share_pct"],
            color=PALETTE["navy"],
            marker="o",
            markersize=5.8,
            linewidth=2.8,
            zorder=4,
        )
        ax.fill_between(x, np.zeros(len(pareto)), pareto["cum_share_pct"].to_numpy(), color=PALETTE["navy"], alpha=0.08, zorder=1)

        # Zoom inset to make low-share top partners readable despite the large Others bar.
        if top_n >= 4:
            zoom_df = pareto.iloc[:top_n].copy()
            ax_zoom = ax.inset_axes([0.05, 0.60, 0.46, 0.33])
            zx = np.arange(len(zoom_df))
            zoom_colors = [top_color if i < min(3, top_n) else mid_color for i in range(len(zoom_df))]
            zbars = ax_zoom.bar(zx, zoom_df["share_pct"], color=zoom_colors, alpha=0.96, edgecolor="#4E5B68", linewidth=0.3, zorder=2)
            zmax = max(4.5, float(zoom_df["share_pct"].max()) * 1.45)
            ax_zoom.set_ylim(0, zmax)
            ax_zoom.set_xlim(-0.5, len(zoom_df) - 0.5)
            ax_zoom.set_xticks([])
            ax_zoom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
            ax_zoom.tick_params(axis="y", labelsize=6.5)
            ax_zoom.grid(True, axis="y", which="major", color="#C1CBD3", alpha=0.30, linewidth=0.7)
            ax_zoom.set_title("Top 10 partner shares (zoom)", loc="left", fontsize=7.1, pad=1.8, color="#5A6672")
            for idx, patch in enumerate(zbars):
                h = float(patch.get_height())
                if idx >= min(5, len(zbars)):
                    break
                ax_zoom.text(
                    patch.get_x() + patch.get_width() / 2.0,
                    h + (zmax * 0.035),
                    f"{h:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=6.6,
                    color="#4E5B68",
                )
            for spine_name in ["top", "right"]:
                ax_zoom.spines[spine_name].set_visible(False)
            ax_zoom.spines["left"].set_alpha(0.45)
            ax_zoom.spines["bottom"].set_alpha(0.45)

        threshold_specs = [
            (50, "Moderate threshold (50%)", "#6A7886"),
            (70, "High threshold (70%)", "#D08938"),
            (80, "Critical threshold (80%)", "#C23B33"),
        ]
        for y_thr, label, col in threshold_specs:
            ax.axhline(y_thr, color=col, linestyle="--", linewidth=1.0, alpha=0.78, zorder=1)

        for k in [5, 10]:
            if total_groups >= k:
                x_cut = min(k, top_n) - 0.5
                if x_cut >= -0.5:
                    ax.axvline(x_cut, color="#9AA5B1", linestyle=":", linewidth=0.9, alpha=0.85, zorder=1)
                ax.text(x_cut + 0.03, 1.7, f"Top {k} cut", fontsize=7.2, color="#6A7886", ha="left", va="bottom")

        if top_n >= 5:
            y_inflect = float(pareto.loc[min(4, len(pareto) - 1), "cum_share_pct"])
            ax.annotate(
                "Contribution flattens after Top 5 partners",
                xy=(min(4, len(pareto) - 1), y_inflect),
                xytext=(min(6.4, len(pareto) - 2.0), min(92.0, y_inflect + 9.0)),
                fontsize=8.0,
                color="#2D3742",
                ha="left",
                va="bottom",
                arrowprops={"arrowstyle": "-", "color": "#7A8794", "lw": 0.9},
            )

        # Directly label the curve and tail contribution to keep interpretation on-chart.
        curve_anchor_idx = min(max(top_n - 2, 0), len(pareto) - 1)
        ax.text(
            max(curve_anchor_idx - 0.9, 0.4),
            float(pareto.loc[curve_anchor_idx, "cum_share_pct"]) + 2.6,
            "Cumulative share curve",
            fontsize=8.0,
            color=PALETTE["navy"],
            ha="left",
            va="bottom",
        )
        if total_groups > top_n:
            others_share = float(pareto.loc[len(pareto) - 1, "share_pct"])
            ax.annotate(
                f"Long tail (Others): {others_share:.1f}%",
                xy=(len(pareto) - 1, others_share),
                xytext=(max(len(pareto) - 2.9, 0.2), min(96.0, others_share + 8.0)),
                fontsize=8.0,
                color="#4E5B68",
                ha="left",
                va="bottom",
                arrowprops={"arrowstyle": "-", "color": "#7A8794", "lw": 0.9},
            )

        # Light value labels only for the top 3 bars to preserve focus without clutter.
        for idx, patch in enumerate(bars):
            if idx >= min(3, len(bars)):
                break
            h = float(patch.get_height())
            ax.text(
                patch.get_x() + patch.get_width() / 2.0,
                h + 1.0,
                f"{h:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.4,
                color="#4E5B68",
            )

        kpi_text = (
            "Concentration KPI\n"
            f"Top 3 share: {top3_share:.1f}%\n"
            f"Top 5 share: {top5_share:.1f}%\n"
            f"Top 10 share: {top10_share:.1f}%\n"
            f"HHI: {hhi:.0f} ({hhi_band})"
        )
        ax_side.text(
            0.03,
            0.97,
            kpi_text,
            ha="left",
            va="top",
            fontsize=8.2,
            color="#2D3742",
            bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.30"},
        )

        threshold_status = (
            f"Threshold status\n"
            f"50% moderate: {'Breach' if top10_share >= 50 else 'Clear'}\n"
            f"70% high: {'Breach' if top10_share >= 70 else 'Clear'}\n"
            f"80% critical: {'Breach' if top10_share >= 80 else 'Clear'}\n"
            f"Target (Top 10 < 60%): {'Met' if top10_share < 60 else 'Not met'}"
        )
        ax_side.text(
            0.03,
            0.67,
            threshold_status,
            ha="left",
            va="top",
            fontsize=7.7,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
        )

        guide_legend = set_professional_legend(
            ax_side,
            handles=[
                Patch(facecolor=top_color, edgecolor="#4E5B68", label="Top 3 bars"),
                Patch(facecolor=mid_color, edgecolor="#4E5B68", label="Top 4-10 bars"),
                Patch(facecolor=tail_color, edgecolor="#6B7785", hatch="//", label="Others bar"),
                Line2D([0], [0], color=PALETTE["navy"], lw=2.6, marker="o", markersize=5.0, label="Cumulative line"),
                Line2D([0], [0], color="#6A7886", lw=1.0, linestyle="--", label="50% moderate"),
                Line2D([0], [0], color="#D08938", lw=1.0, linestyle="--", label="70% high"),
                Line2D([0], [0], color="#C23B33", lw=1.0, linestyle="--", label="80% critical"),
                Patch(facecolor="#EAF7F0", edgecolor="none", alpha=0.35, label="Target zone (<60%)"),
            ],
            loc="upper left",
            outside=False,
            bbox_to_anchor=(0.03, 0.39),
            title="Guide",
        )
        if guide_legend:
            ax_side.add_artist(guide_legend)

        ax.set_xlim(-0.55, len(pareto) - 0.45)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Revenue Share (Percent)")
        ax.set_xlabel("Production Company (Top 10 + Others)", labelpad=8)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.set_xticks(x)
        ax.set_xticklabels(pareto["label"], rotation=24, ha="right")
        ax.tick_params(axis="x", labelsize=8.6, pad=4)
        ax.grid(False)
        ax.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.24, linewidth=0.9)

        fig.text(
            0.01,
            0.014,
            decision_statement,
            ha="left",
            va="bottom",
            fontsize=7.8,
            color=PALETTE["gray"],
        )
        set_insight_title(
            ax,
            insight_title,
            "Concentration profile and policy thresholds provide explicit decision boundaries for partner-risk governance.",
        )
        file_name = "18_production_company_revenue_pareto.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "18",
            file_name,
            "Partner concentration governance pareto",
            "How concentrated is revenue among production companies?",
            "Top-share thresholds and concentration metrics convert Pareto shape into governance action signals.",
        )

    completeness = dq["completeness_band_distribution"].copy()
    if not completeness.empty:
        confidence_map = {
            "High": "Decision-grade",
            "Moderate": "Use with caution",
            "Low": "Directional only",
            "Very Low": "Directional only",
            "Unknown": "Directional only",
        }
        coverage = movies_all[["movie_id", "completeness_band", "revenue_clean", "vote_count_clean", "weighted_rating", "popularity_clean"]].copy()
        coverage["completeness_band"] = coverage["completeness_band"].astype("object").fillna("Unknown")
        coverage["confidence_segment"] = coverage["completeness_band"].map(confidence_map).fillna("Directional only")
        revenue = pd.to_numeric(coverage["revenue_clean"], errors="coerce").clip(lower=0.0)
        votes = pd.to_numeric(coverage["vote_count_clean"], errors="coerce")
        weighted_rating = pd.to_numeric(coverage["weighted_rating"], errors="coerce")
        popularity = pd.to_numeric(coverage["popularity_clean"], errors="coerce")

        # Use revenue when present; fallback to calibrated engagement to avoid tautological 100% high-completeness revenue coverage.
        engagement = (votes.fillna(0.0) * weighted_rating.fillna(0.0)).clip(lower=0.0)
        overlap_mask = revenue.notna() & (revenue > 0) & (engagement > 0)
        if int(overlap_mask.sum()) > 0:
            scale = float(np.nanmedian(revenue[overlap_mask]) / max(np.nanmedian(engagement[overlap_mask]), 1e-9))
        else:
            scale = 1.0
        impact_value = np.where(revenue.notna() & (revenue > 0), revenue, engagement * scale)
        impact_value = np.where(np.isfinite(impact_value), impact_value, 0.0)
        impact_value = np.clip(impact_value, 0.0, None)
        impact_value = np.where(impact_value > 0, impact_value, popularity.fillna(0.0) * 1_000_000.0)
        coverage["impact_value"] = impact_value

        seg = (
            coverage.groupby("confidence_segment", as_index=False)
            .agg(movie_count=("movie_id", "nunique"), impact_total=("impact_value", "sum"))
            .reset_index(drop=True)
        )
        order = ["Decision-grade", "Use with caution", "Directional only"]
        seg["confidence_segment"] = pd.Categorical(seg["confidence_segment"], categories=order, ordered=True)
        seg = seg.sort_values("confidence_segment").set_index("confidence_segment")
        seg = seg.reindex(order).fillna({"movie_count": 0, "impact_total": 0.0})

        total_movies = float(seg["movie_count"].sum())
        total_impact = float(seg["impact_total"].sum())
        seg["decision_share_pct"] = np.where(total_movies > 0, seg["movie_count"] / total_movies * 100.0, 0.0)
        seg["impact_share_pct"] = np.where(total_impact > 0, seg["impact_total"] / total_impact * 100.0, 0.0)

        high_dec = float(seg.loc["Decision-grade", "decision_share_pct"])
        high_imp = float(seg.loc["Decision-grade", "impact_share_pct"])
        mod_plus_dec = float(seg.loc[["Decision-grade", "Use with caution"], "decision_share_pct"].sum())
        mod_plus_imp = float(seg.loc[["Decision-grade", "Use with caution"], "impact_share_pct"].sum())
        low_dec = float(seg.loc["Directional only", "decision_share_pct"])
        low_imp = float(seg.loc["Directional only", "impact_share_pct"])

        if high_dec < 35:
            title = "Most portfolio decisions rely on moderate-quality data, with limited high-confidence coverage"
        elif high_dec < 55:
            title = "Decision coverage is balanced, but high-confidence support remains below leadership comfort"
        else:
            title = "A majority of decisions are supported by high-confidence data coverage"

        fig, ax = plt.subplots(figsize=(12.4, 7.0))
        fig.subplots_adjust(top=0.78, left=0.13, right=0.86, bottom=0.24)

        y_positions = np.array([0.34, 0.0])
        metric_cols = ["decision_share_pct", "impact_share_pct"]
        metric_labels = ["Decision support coverage (rows)", "Business impact coverage (weighted proxy)"]
        seg_colors = {
            "Decision-grade": PALETTE["green"],
            "Use with caution": PALETTE["orange"],
            "Directional only": PALETTE["red"],
        }

        left = np.zeros(2)
        for segment_name in order:
            vals = np.array([float(seg.loc[segment_name, metric_cols[0]]), float(seg.loc[segment_name, metric_cols[1]])])
            ax.barh(
                y_positions,
                vals,
                left=left,
                height=0.24,
                color=seg_colors[segment_name],
                alpha=0.90,
                edgecolor="white",
                linewidth=1.0,
                zorder=2,
            )
            for i, v in enumerate(vals):
                if v >= 6.0:
                    ax.text(
                        left[i] + v / 2.0,
                        y_positions[i],
                        f"{v:.0f}%",
                        ha="center",
                        va="center",
                        fontsize=8.0,
                        color="white" if segment_name != "Use with caution" else "#2D3742",
                        fontweight="semibold",
                        zorder=3,
                    )
            left += vals

        ax.axvline(80, color="#6A7886", linestyle="--", linewidth=1.1, alpha=0.9, zorder=1)
        ax.text(
            59.5,
            y_positions[0] + 0.15,
            "80% coverage threshold",
            fontsize=7.8,
            color="#4E5B68",
            ha="left",
            va="bottom",
        )

        ax.set_xlim(0, 100)
        ax.set_ylim(-0.18, 0.56)
        ax.set_xlabel("Coverage Share (Percent)", labelpad=2)
        ax.set_ylabel("")
        ax.set_yticks(y_positions)
        ax.set_yticklabels(metric_labels)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.grid(False)
        ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.20, linewidth=0.9)

        set_professional_legend(
            ax,
            handles=[
                Patch(facecolor=seg_colors["Decision-grade"], label="Decision-grade"),
                Patch(facecolor=seg_colors["Use with caution"], label="Use with caution"),
                Patch(facecolor=seg_colors["Directional only"], label="Directional only"),
            ],
            loc="center left",
            outside=True,
            bbox_to_anchor=(1.01, 0.30),
            title="Confidence Segment",
        )
        implication_text = (
            f"Implication: High-confidence coverage {high_dec:.1f}% rows / {high_imp:.1f}% impact; "
            f"Moderate+ {mod_plus_dec:.1f}% rows / {mod_plus_imp:.1f}% impact; "
            f"Directional-only {low_dec:.1f}% rows / {low_imp:.1f}% impact."
        )
        fig.text(
            0.01,
            0.018,
            implication_text,
            ha="left",
            va="center",
            fontsize=8.1,
            color=PALETTE["gray"],
        )
        set_insight_title(
            ax,
            title,
            "Decision-confidence segmentation ties completeness quality to both decision coverage and business-impact weighting.",
        )
        file_name = "19_completeness_band_distribution.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "19",
            file_name,
            "Decision confidence segmentation",
            "How much decision and business-impact coverage is supported by high-confidence data?",
            "Coverage comparison shows how much business impact rests on decision-grade versus directional-quality evidence.",
        )

    country_expanded = comp.get("country_expanded", pd.DataFrame()).copy()
    if not country_expanded.empty:
        def _trimmed_median(series: pd.Series) -> float:
            s = pd.to_numeric(series, errors="coerce").dropna()
            if s.empty:
                return np.nan
            q05 = float(s.quantile(0.05))
            q95 = float(s.quantile(0.95))
            trimmed = s[(s >= q05) & (s <= q95)]
            if trimmed.empty:
                trimmed = s
            return float(trimmed.median())

        country_base = country_expanded[["name", "movie_id", "revenue_clean"]].copy()
        country_base["revenue_clean"] = pd.to_numeric(country_base["revenue_clean"], errors="coerce")
        country_base = country_base.dropna(subset=["name", "movie_id"]).copy()

        country_stats = (
            country_base.groupby("name", as_index=False)
            .agg(
                movie_count=("movie_id", "nunique"),
                total_revenue=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").fillna(0.0).sum())),
                trimmed_median_revenue=("revenue_clean", _trimmed_median),
                revenue_p25=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").dropna().quantile(0.25))),
                revenue_p75=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").dropna().quantile(0.75))),
            )
            .reset_index(drop=True)
        )
        country_stats["revenue_iqr"] = (country_stats["revenue_p75"] - country_stats["revenue_p25"]).clip(lower=0.0)
        country_stats = country_stats.query("movie_count >= 10 and total_revenue > 0").copy()

        if not country_stats.empty:
            country_stats = country_stats.sort_values("total_revenue", ascending=False).reset_index(drop=True)
            total_rev = float(country_stats["total_revenue"].sum())
            country_stats["revenue_share_pct"] = np.where(total_rev > 0, country_stats["total_revenue"] / total_rev * 100.0, 0.0)
            portfolio_median = float(pd.to_numeric(country_stats["trimmed_median_revenue"], errors="coerce").median())
            country_stats["performance_index"] = country_stats["trimmed_median_revenue"] / max(portfolio_median, 1e-9) * 100.0
            country_stats["volatility_ratio"] = country_stats["revenue_iqr"] / country_stats["trimmed_median_revenue"].clip(lower=1.0)

            top_n = int(min(10, len(country_stats)))
            display_df = country_stats.head(top_n).copy()
            tail_df = country_stats.iloc[top_n:].copy()
            if not tail_df.empty:
                tail_rows = country_base[country_base["name"].isin(tail_df["name"])].copy()
                tail_trimmed = _trimmed_median(tail_rows["revenue_clean"])
                tail_q25 = float(pd.to_numeric(tail_rows["revenue_clean"], errors="coerce").dropna().quantile(0.25))
                tail_q75 = float(pd.to_numeric(tail_rows["revenue_clean"], errors="coerce").dropna().quantile(0.75))
                display_df = pd.concat(
                    [
                        display_df,
                        pd.DataFrame(
                            [
                                {
                                    "name": f"Other markets ({len(tail_df)})",
                                    "movie_count": int(tail_df["movie_count"].sum()),
                                    "total_revenue": float(tail_df["total_revenue"].sum()),
                                    "trimmed_median_revenue": tail_trimmed,
                                    "revenue_p25": tail_q25,
                                    "revenue_p75": tail_q75,
                                    "revenue_iqr": max(tail_q75 - tail_q25, 0.0),
                                    "revenue_share_pct": float(tail_df["revenue_share_pct"].sum()),
                                    "performance_index": float(tail_trimmed / max(portfolio_median, 1e-9) * 100.0),
                                    "volatility_ratio": float(tail_df["volatility_ratio"].median()),
                                }
                            ]
                        ),
                    ],
                    ignore_index=True,
                )

            display_df["is_others"] = display_df["name"].str.startswith("Other markets")
            display_df = pd.concat(
                [
                    display_df[~display_df["is_others"]].sort_values("revenue_share_pct", ascending=False),
                    display_df[display_df["is_others"]],
                ],
                ignore_index=True,
            )

            vr_q1 = float(country_stats["volatility_ratio"].quantile(0.33))
            vr_q2 = float(country_stats["volatility_ratio"].quantile(0.66))
            display_df["risk_tier"] = display_df["volatility_ratio"].map(
                lambda v: "High variability" if v >= vr_q2 else "Moderate variability" if v >= vr_q1 else "Low variability"
            )

            perf_vals = pd.to_numeric(display_df["performance_index"], errors="coerce").to_numpy(dtype=float)
            perf_cap = float(np.clip(np.nanpercentile(perf_vals, 95), 160.0, 260.0))
            display_df["performance_plot"] = np.minimum(perf_vals, perf_cap)

            label_main = display_df[
                (display_df["revenue_share_pct"] >= 10)
                | (display_df["performance_index"] >= 120)
                | (display_df["is_others"])
            ].copy()
            top_perf = display_df.sort_values("performance_index", ascending=False).head(1)
            label_main = label_main.sort_values(["revenue_share_pct", "performance_index"], ascending=[False, False]).head(5)
            label_candidates = pd.concat([label_main, top_perf], ignore_index=True).drop_duplicates(subset=["name"])
            display_df["label_me"] = display_df["name"].isin(label_candidates["name"])

            count_vals = pd.to_numeric(display_df["movie_count"], errors="coerce").fillna(0.0)
            c_min, c_max = float(count_vals.min()), float(count_vals.max())
            c_span = max(c_max - c_min, 1e-9)
            dot_sizes = 120 + ((count_vals - c_min) / c_span) * 440

            risk_colors = {
                "Low variability": "#3F9361",
                "Moderate variability": "#C8872E",
                "High variability": "#C64A45",
            }
            dot_colors = [
                "#AEB9C3" if bool(r["is_others"]) else risk_colors.get(str(r["risk_tier"]), PALETTE["gray"])
                for _, r in display_df.iterrows()
            ]

            x_max = min(max(float(display_df["revenue_share_pct"].max()) * 1.18, 26.0), 100.0)
            y_min = max(min(float(display_df["performance_plot"].min()) - 20.0, 92.0), 45.0)
            y_max = max(float(display_df["performance_plot"].max()) + 20.0, 165.0)

            fig, (ax, ax_side) = plt.subplots(
                1,
                2,
                figsize=(13.2, 7.4),
                gridspec_kw={"width_ratios": [5.25, 1.15]},
            )
            fig.subplots_adjust(top=0.80, left=0.09, right=0.98, bottom=0.18, wspace=0.02)
            ax_side.set_axis_off()

            if x_max > 20:
                ax.axvspan(20, x_max, color="#F8E3E1", alpha=0.55, zorder=0)
            if x_max > 10:
                ax.axvspan(10, min(20, x_max), color="#FCF0DF", alpha=0.65, zorder=0)

            ax.axvline(10, color="#7A8693", linestyle="--", linewidth=1.0, alpha=0.9, zorder=1)
            ax.axvline(20, color="#C64A45", linestyle="--", linewidth=1.1, alpha=0.9, zorder=1)
            ax.axhline(100, color="#5A6B7C", linestyle="--", linewidth=1.0, alpha=0.85, zorder=1)

            key_high_share = display_df.sort_values("revenue_share_pct", ascending=False).head(2)["name"].tolist()
            key_growth = (
                display_df[display_df["revenue_share_pct"] < 10]
                .sort_values("performance_index", ascending=False)
                .head(1)["name"]
                .tolist()
            )
            key_others = display_df.loc[display_df["is_others"], "name"].tolist()
            label_names = list(dict.fromkeys(key_high_share + key_growth + key_others))
            highlight_mask = display_df["name"].isin(label_names)

            ax.scatter(
                display_df.loc[~highlight_mask, "revenue_share_pct"],
                display_df.loc[~highlight_mask, "performance_plot"],
                s=dot_sizes[~highlight_mask.to_numpy()] * 0.88,
                c=np.array(dot_colors, dtype=object)[~highlight_mask.to_numpy()],
                edgecolors="#536273",
                linewidths=0.7,
                alpha=0.56,
                zorder=2,
            )
            ax.scatter(
                display_df.loc[highlight_mask, "revenue_share_pct"],
                display_df.loc[highlight_mask, "performance_plot"],
                s=dot_sizes[highlight_mask.to_numpy()] * 1.03,
                c=np.array(dot_colors, dtype=object)[highlight_mask.to_numpy()],
                edgecolors="#324150",
                linewidths=1.0,
                alpha=0.95,
                zorder=3,
            )

            label_df = display_df[display_df["name"].isin(label_names)].copy()
            country_label_map = {
                "United States of America": "USA",
                "United States Of America": "USA",
                "United Kingdom": "UK",
            }
            for _, row in label_df.iterrows():
                share = float(row["revenue_share_pct"])
                perf = float(row["performance_plot"])
                if bool(row["is_others"]):
                    dx, dy = 12, -10
                elif share >= 25:
                    dx, dy = 10, 10
                elif perf >= 200:
                    dx, dy = 10, -10
                elif perf < 110:
                    dx, dy = 10, -10
                else:
                    dx, dy = 10, 8
                if bool(row["is_others"]):
                    label = f"Other markets ({share:.1f}%)"
                else:
                    display_name = country_label_map.get(str(row["name"]), str(row["name"]))
                    label = f"{display_name} ({share:.1f}%)"
                ax.annotate(
                    label,
                    xy=(share, perf),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    fontsize=8.0,
                    color="#2E3A45",
                    ha="left",
                    va="center",
                    arrowprops={"arrowstyle": "-", "color": "#A8B4C0", "lw": 0.75, "alpha": 0.85},
                    zorder=4,
                )

            ax.set_xlim(0, x_max)
            ax.set_ylim(y_min, y_max)
            ax.set_xlabel("Revenue Share of Portfolio")
            ax.set_ylabel("Performance Index (Trimmed Median Revenue, Portfolio = 100)")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
            ax.grid(True, axis="both", which="major", color="#C2CAD2", alpha=0.20, linewidth=0.8)
            ax.text(10.2, 0.985, "Watch threshold (10%)", transform=ax.get_xaxis_transform(), fontsize=7.3, color="#6D7A86", ha="left", va="top")
            ax.text(20.2, 0.945, "Concentration risk (20%)", transform=ax.get_xaxis_transform(), fontsize=7.3, color="#C64A45", ha="left", va="top")
            ax.text(0.6, 101.8, "Portfolio baseline (100)", fontsize=7.3, color="#5A6B7C", ha="left", va="bottom")

            top3_share = float(country_stats["revenue_share_pct"].head(min(3, len(country_stats))).sum())
            top5_share = float(country_stats["revenue_share_pct"].head(min(5, len(country_stats))).sum())
            largest_share = float(country_stats["revenue_share_pct"].iloc[0]) if len(country_stats) else 0.0

            if top3_share >= 60:
                title = "Revenue exposure is concentrated in a few markets, with selective underexposed markets outperforming baseline"
                decision = "Decision: Reduce single-market dependency while scaling high-performing underexposed markets."
            elif top3_share >= 45:
                title = "Revenue exposure is moderately concentrated, with clear performance spread across markets"
                decision = "Decision: Hold core markets and rebalance incrementally toward stronger underweight markets."
            else:
                title = "Revenue exposure is diversified, with distinct opportunities to optimize geographic mix"
                decision = "Decision: Concentration risk is controlled; prioritize stable high-performance markets."

            set_insight_title(
                ax,
                title,
                "X-axis shows dependency exposure, Y-axis shows normalized market performance, color shows stability, and bubble size reflects title volume.",
            )

            kpi_text = (
                "Concentration KPIs\n"
                f"Top 3 share: {top3_share:.1f}%\n"
                f"Top 5 share: {top5_share:.1f}%\n"
                f"Largest market: {largest_share:.1f}%"
            )
            ax_side.text(
                0.03,
                0.97,
                kpi_text,
                ha="left",
                va="top",
                fontsize=8.3,
                color="#2D3742",
                bbox={"facecolor": "white", "edgecolor": "#D5DDE5", "boxstyle": "round,pad=0.34"},
            )

            action_text = (
                "Action priorities\n"
                "1) x >= 20%: concentration control\n"
                "2) x < 10% and y > 100: scale candidates\n"
                "3) y < 100: optimize or deprioritize\n"
                "Implication: de-risk core and scale selective outperformers.\n"
                "Note: performance index capped at P95."
            )
            ax_side.text(
                0.03,
                0.66,
                action_text,
                ha="left",
                va="top",
                fontsize=7.8,
                color="#3A4652",
                bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
            )

            stability_legend = set_professional_legend(
                ax_side,
                handles=[
                    Line2D([0], [0], marker="o", color="none", markerfacecolor=risk_colors["Low variability"], markeredgecolor="#324150", markersize=8, label="Low var"),
                    Line2D([0], [0], marker="o", color="none", markerfacecolor=risk_colors["Moderate variability"], markeredgecolor="#324150", markersize=8, label="Moderate var"),
                    Line2D([0], [0], marker="o", color="none", markerfacecolor=risk_colors["High variability"], markeredgecolor="#324150", markersize=8, label="High var"),
                    Line2D([0], [0], marker="o", color="none", markerfacecolor="#AEB9C3", markeredgecolor="#324150", markersize=8, label="Other"),
                ],
                loc="upper left",
                outside=False,
                bbox_to_anchor=(0.03, 0.37),
                title="Stability Tier",
            )
            if stability_legend:
                ax_side.add_artist(stability_legend)

            size_quantiles = sorted({int(np.round(v)) for v in np.quantile(count_vals, [0.25, 0.60, 0.90]) if v > 0})
            if len(size_quantiles) >= 2:
                size_handles = []
                for q in size_quantiles[-3:]:
                    scaled = 120 + ((q - c_min) / c_span) * 440
                    size_handles.append(
                        Line2D(
                            [0],
                            [0],
                            marker="o",
                            color="none",
                            markerfacecolor="#D3DAE1",
                            markeredgecolor="#7C8894",
                            markersize=max(np.sqrt(scaled) / 1.6, 4.8),
                            label=f"n={q:,}",
                        )
                    )
                set_professional_legend(
                    ax_side,
                    handles=size_handles,
                    loc="upper left",
                    outside=False,
                    bbox_to_anchor=(0.03, 0.08),
                    title="Market Volume",
                )

            file_name = "20_country_revenue_concentration.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "20",
                file_name,
                "Geographic risk-opportunity matrix",
                "Where is revenue exposure concentrated, and which underexposed markets outperform baseline?",
                "Single-view matrix combines exposure, performance, stability, and market volume to guide geographic allocation decisions.",
            )

    representation = dq.get("representation_imbalance", pd.DataFrame()).copy()
    if not representation.empty:
        dim_cfg = [
            ("Original Language", "original_language", 10),
            ("Release Decade", "release_decade", 8),
            ("Budget Band", "budget_band", 6),
            ("Audience Confidence Tier", "audience_confidence_tier", 5),
        ]
        count_rows: list[dict[str, Any]] = []
        for dim_name, col_name, top_n in dim_cfg:
            if col_name not in movies_all.columns or col_name not in movies_filtered.columns:
                continue
            raw_series = movies_all[col_name].astype("string").fillna("Unknown").astype(str)
            filt_series = movies_filtered[col_name].astype("string").fillna("Unknown").astype(str)
            top_categories = raw_series.value_counts().head(top_n).index.tolist()
            raw_bucketed = raw_series.where(raw_series.isin(top_categories), other="Other")
            filt_bucketed = filt_series.where(filt_series.isin(top_categories), other="Other")
            raw_counts = raw_bucketed.value_counts()
            filt_counts = filt_bucketed.value_counts()
            all_categories = sorted(set(raw_counts.index).union(set(filt_counts.index)))
            for cat in all_categories:
                count_rows.append(
                    {
                        "dimension": dim_name,
                        "category": str(cat),
                        "raw_n": int(raw_counts.get(cat, 0)),
                        "filtered_n": int(filt_counts.get(cat, 0)),
                    }
                )
        count_df = pd.DataFrame(count_rows)
        full_df = representation.copy()
        if not count_df.empty:
            full_df = full_df.merge(count_df, on=["dimension", "category"], how="left")
        full_df["raw_n"] = pd.to_numeric(full_df.get("raw_n", 0), errors="coerce").fillna(0).astype(int)
        full_df["filtered_n"] = pd.to_numeric(full_df.get("filtered_n", 0), errors="coerce").fillna(0).astype(int)
        full_df["sample_min"] = full_df[["raw_n", "filtered_n"]].min(axis=1)

        p_raw = (pd.to_numeric(full_df["raw_pct"], errors="coerce").fillna(0.0) / 100.0).clip(lower=0.0, upper=1.0)
        p_filt = (pd.to_numeric(full_df["filtered_pct"], errors="coerce").fillna(0.0) / 100.0).clip(lower=0.0, upper=1.0)
        n_raw = pd.to_numeric(full_df["raw_n"], errors="coerce").clip(lower=1)
        n_filt = pd.to_numeric(full_df["filtered_n"], errors="coerce").clip(lower=1)
        se = np.sqrt((p_raw * (1.0 - p_raw) / n_raw) + (p_filt * (1.0 - p_filt) / n_filt)) * 100.0
        full_df["ci95_pp"] = (1.96 * se).clip(upper=12.0)

        def _rep_action(abs_gap: float) -> str:
            if abs_gap >= 20:
                return "Correct now"
            if abs_gap >= 10:
                return "Monitor"
            if abs_gap >= 5:
                return "Watch"
            return "Accept"

        full_df["action_tag"] = full_df["abs_gap_pct_points"].map(lambda v: _rep_action(float(v)))
        plot_df = full_df.sort_values("abs_gap_pct_points", ascending=False).head(12).reset_index(drop=True)

        x_lim = max(24.0, min(65.0, float(plot_df["abs_gap_pct_points"].max()) * 1.55))
        max_abs = max(float(plot_df["abs_gap_pct_points"].max()), 1.0)
        bar_colors: list[tuple[float, float, float]] = []
        for _, r in plot_df.iterrows():
            intensity = 0.35 + 0.65 * (float(r["abs_gap_pct_points"]) / max_abs)
            if float(r["gap_pct_points"]) >= 0:
                base = np.array([62.0, 126.0, 174.0]) / 255.0
            else:
                base = np.array([198.0, 80.0, 74.0]) / 255.0
            color = tuple(((1.0 - intensity) * np.array([1.0, 1.0, 1.0])) + (intensity * base))
            bar_colors.append(color)

        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(13.4, 7.5),
            gridspec_kw={"width_ratios": [5.35, 1.55]},
        )
        fig.subplots_adjust(top=0.82, left=0.15, right=0.98, bottom=0.14, wspace=0.02)
        ax_side.set_axis_off()

        ax.axvspan(-5, 5, color="#EEF2F6", alpha=0.75, zorder=0)
        ax.axvspan(10, 20, color="#FDF1DF", alpha=0.55, zorder=0)
        ax.axvspan(-20, -10, color="#FDF1DF", alpha=0.55, zorder=0)
        ax.axvspan(20, x_lim, color="#FBE3E1", alpha=0.55, zorder=0)
        ax.axvspan(-x_lim, -20, color="#FBE3E1", alpha=0.55, zorder=0)
        for thr, col in [(-20, "#C64A45"), (-10, "#C8872E"), (-5, "#7E8A97"), (0, "#4D5966"), (5, "#7E8A97"), (10, "#C8872E"), (20, "#C64A45")]:
            ax.axvline(thr, color=col, linestyle="--" if thr != 0 else "-", linewidth=1.0 if thr != 0 else 1.2, alpha=0.85, zorder=1)

        y = np.arange(len(plot_df))
        bars = ax.barh(y, plot_df["gap_pct_points"], color=bar_colors, edgecolor="#4A5664", linewidth=0.6, zorder=2)
        ax.errorbar(
            plot_df["gap_pct_points"],
            y,
            xerr=plot_df["ci95_pp"],
            fmt="none",
            ecolor="#6F7C88",
            elinewidth=0.85,
            capsize=2.3,
            alpha=0.72,
            zorder=3,
        )

        dim_short = {
            "Original Language": "Language",
            "Release Decade": "Decade",
            "Budget Band": "Budget",
            "Audience Confidence Tier": "Confidence",
        }
        category_labels = [
            wrapped_label(
                f"{dim_short.get(str(r['dimension']), str(r['dimension']))} | {str(r['category'])}",
                width=24,
            )
            for _, r in plot_df.iterrows()
        ]
        ax.set_yticks(y)
        ax.set_yticklabels(category_labels)
        ax.invert_yaxis()
        ax.set_xlim(-x_lim, x_lim)
        ax.set_xlabel("Filtered Minus Raw Share (Percentage Points)")
        ax.set_ylabel("Segment")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
        ax.grid(True, axis="x", which="major", color="#C2CBD3", alpha=0.22, linewidth=0.8)

        for i, r in plot_df.iterrows():
            gap = float(r["gap_pct_points"])
            ci = float(r["ci95_pp"])
            txt = f"{gap:+.1f}pp"
            if int(r["sample_min"]) < 100:
                txt += " \u2020"
            margin = 1.0
            if gap >= 0:
                x_txt = gap + ci + margin
                ha = "left"
            else:
                x_txt = gap - ci - margin
                ha = "right"
            if gap > x_lim - 4:
                x_txt = gap - 0.8
                ha = "right"
            if gap < -x_lim + 4:
                x_txt = gap + 0.8
                ha = "left"
            ax.text(x_txt, i, txt, ha=ha, va="center", fontsize=7.6, color="#2F3A45", zorder=4)

        material_count = int((full_df["abs_gap_pct_points"] >= 20).sum())
        monitor_count = int(((full_df["abs_gap_pct_points"] >= 10) & (full_df["abs_gap_pct_points"] < 20)).sum())
        distortion_pct = (material_count / max(len(full_df), 1)) * 100.0
        kpi_text = (
            "Bias Distortion KPI\n"
            f"Segments >= |20pp|: {material_count}/{len(full_df)} ({distortion_pct:.0f}%)\n"
            f"Segments 10-20pp: {monitor_count}\n"
            f"Largest shift: {float(full_df['gap_pct_points'].iloc[full_df['abs_gap_pct_points'].idxmax()]):+.1f}pp"
        )
        ax_side.text(
            0.03,
            0.97,
            kpi_text,
            ha="left",
            va="top",
            fontsize=8.1,
            color="#2E3A45",
            bbox={"facecolor": "white", "edgecolor": "#D7DFE6", "boxstyle": "round,pad=0.32"},
        )

        top3 = full_df.sort_values("abs_gap_pct_points", ascending=False).head(3)
        top_lines: list[str] = []
        for _, r in top3.iterrows():
            dim_lbl = dim_short.get(str(r["dimension"]), str(r["dimension"]))
            cat_lbl = str(r["category"])
            top_lines.append(
                f"- {dim_lbl} | {cat_lbl}: {float(r['gap_pct_points']):+.1f}pp"
            )
            top_lines.append(
                f"  n {int(r['raw_n']):,}->{int(r['filtered_n']):,} | {str(r['action_tag'])}"
            )
        action_box = "Top Material Segments\n" + "\n".join(top_lines)
        ax_side.text(
            0.03,
            0.66,
            action_box,
            ha="left",
            va="top",
            fontsize=7.5,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
        )

        zone_legend = set_professional_legend(
            ax_side,
            handles=[
                Patch(facecolor="#5F93BA", edgecolor="#5F93BA", label="Overrepresented"),
                Patch(facecolor="#C65A53", edgecolor="#C65A53", label="Underrepresented"),
                Line2D([0], [0], color="#C8872E", lw=1.1, linestyle="--", label="|10pp| monitor"),
                Line2D([0], [0], color="#C64A45", lw=1.1, linestyle="--", label="|20pp| correction"),
            ],
            loc="upper left",
            outside=False,
            bbox_to_anchor=(0.03, 0.37),
            title="Interpretation",
        )
        if zone_legend:
            ax_side.add_artist(zone_legend)
        ax_side.text(
            0.03,
            0.08,
            wrapped_label("\u2020 Low-sample marker: min(raw n, filtered n) < 100", width=34),
            ha="left",
            va="top",
            fontsize=7.2,
            color="#6A7784",
        )

        set_insight_title(
            ax,
            "Filtering introduces material representation bias across key segments, requiring downstream adjustment",
            "Bars show filtered-minus-raw share with 95% confidence intervals and sample-size context for action prioritization.",
        )
        file_name = "21_representation_imbalance.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "21",
            file_name,
            "Representation bias decision control",
            "Where does filtering create material representation bias that can affect decision reliability?",
            "Materiality thresholds, confidence intervals, and sample-size context convert bias diagnostics into clear action priorities.",
        )

    risks = dq.get("credibility_risk_register", pd.DataFrame()).copy()
    if not risks.empty:
        plot_df = risks.copy()
        plot_df["current_value_abs"] = pd.to_numeric(plot_df["current_value"], errors="coerce").abs().fillna(0.0)
        sev_map = {"low": 1.0, "medium": 2.0, "high": 3.0}
        plot_df["sev_num"] = plot_df["severity"].map(sev_map).fillna(1.0)
        max_abs = max(float(plot_df["current_value_abs"].max()), 1.0)
        plot_df["norm_magnitude"] = plot_df["current_value_abs"] / max_abs
        rank_scale = max(float(plot_df["priority_rank"].max() - 1), 1.0)
        plot_df["rank_component"] = 1.0 - ((pd.to_numeric(plot_df["priority_rank"], errors="coerce").fillna(1.0) - 1.0) / rank_scale)
        plot_df["sev_norm"] = plot_df["sev_num"] / 3.0
        plot_df["likelihood_score"] = (100.0 * (0.58 * plot_df["sev_norm"] + 0.24 * plot_df["norm_magnitude"] + 0.18 * plot_df["rank_component"])).clip(0, 100)
        plot_df["impact_score"] = (100.0 * (0.34 * plot_df["sev_norm"] + 0.56 * plot_df["norm_magnitude"] + 0.10 * plot_df["rank_component"])).clip(0, 100)
        plot_df["business_exposure"] = (plot_df["current_value_abs"] / max_abs * 100.0).clip(0.0, 100.0)
        plot_df["bubble_size"] = 240.0 + (plot_df["business_exposure"] * 6.2)

        def _risk_action(impact: float, likelihood: float) -> str:
            if impact >= 70 and likelihood >= 65:
                return "Act now"
            if impact >= 60 or likelihood >= 60:
                return "Mitigate"
            if impact >= 40 or likelihood >= 40:
                return "Monitor"
            return "Accept"

        def _owner(risk_name: str) -> str:
            low = risk_name.lower()
            if "validation" in low:
                return "Data Engineering"
            if "join" in low:
                return "Data Platform"
            if "coverage" in low or "imbalance" in low or "representative" in low:
                return "Data Governance"
            if "outlier" in low:
                return "Analytics"
            return "BI Governance"

        timeline_map = {"Act now": "0-30d", "Mitigate": "30-60d", "Monitor": "Quarterly", "Accept": "Semiannual"}
        plot_df["action_tag"] = plot_df.apply(lambda r: _risk_action(float(r["impact_score"]), float(r["likelihood_score"])), axis=1)
        plot_df["action_priority"] = plot_df["action_tag"].map({"Act now": 0, "Mitigate": 1, "Monitor": 2, "Accept": 3}).fillna(4).astype(int)
        plot_df["owner"] = plot_df["risk_name"].map(_owner)
        plot_df["timeline"] = plot_df["action_tag"].map(timeline_map)
        plot_df = plot_df.sort_values(["impact_score", "likelihood_score"], ascending=False).reset_index(drop=True)

        action_colors = {"Act now": "#C64A45", "Mitigate": "#D1862C", "Monitor": "#C2A746", "Accept": "#4F8A5B"}
        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(13.4, 7.4),
            gridspec_kw={"width_ratios": [5.35, 1.65]},
        )
        fig.subplots_adjust(top=0.81, left=0.10, right=0.98, bottom=0.14, wspace=0.02)
        ax_side.set_axis_off()

        ax.axvspan(60, 100, color="#FDECE9", alpha=0.30, zorder=0)
        ax.axhspan(60, 100, color="#FDE9E6", alpha=0.25, zorder=0)
        ax.axvspan(0, 40, color="#EEF6EE", alpha=0.20, zorder=0)
        ax.axhspan(0, 40, color="#EEF6EE", alpha=0.20, zorder=0)
        ax.axvline(60, color="#A45650", linestyle="--", linewidth=1.1, alpha=0.9, zorder=1)
        ax.axhline(60, color="#A45650", linestyle="--", linewidth=1.1, alpha=0.9, zorder=1)
        ax.axvline(40, color="#8A97A3", linestyle=":", linewidth=0.9, alpha=0.8, zorder=1)
        ax.axhline(40, color="#8A97A3", linestyle=":", linewidth=0.9, alpha=0.8, zorder=1)

        ax.scatter(
            plot_df["likelihood_score"],
            plot_df["impact_score"],
            s=plot_df["bubble_size"],
            c=plot_df["action_tag"].map(action_colors),
            edgecolors="#364453",
            linewidths=0.9,
            alpha=0.92,
            zorder=3,
        )
        offsets = [(10, 10), (10, -10), (-10, 10), (-10, -10), (12, 0), (-12, 0), (8, 12), (-8, -12)]
        for i, (_, r) in enumerate(plot_df.iterrows()):
            dx, dy = offsets[i % len(offsets)]
            ha = "left" if dx >= 0 else "right"
            label = wrapped_label(str(r["risk_name"]).replace(" Risk", ""), width=20)
            ax.annotate(
                label,
                xy=(float(r["likelihood_score"]), float(r["impact_score"])),
                xytext=(dx, dy),
                textcoords="offset points",
                fontsize=7.7,
                color="#2F3A45",
                ha=ha,
                va="center",
                arrowprops={"arrowstyle": "-", "color": "#A9B4BE", "lw": 0.75, "alpha": 0.85},
                zorder=4,
            )

        ax.set_xlim(0, 102)
        ax.set_ylim(0, 100)
        ax.set_xlabel("Likelihood of Recurrence (0-100)")
        ax.set_ylabel("Impact Severity Score (0-100)")
        ax.xaxis.set_major_locator(FixedLocator([0, 25, 50, 75, 100]))
        ax.yaxis.set_major_locator(FixedLocator([0, 25, 50, 75, 100]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):d}"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):d}"))
        ax.grid(True, axis="both", which="major", color="#C2CBD3", alpha=0.22, linewidth=0.8)
        ax.text(62, 96, "Immediate action zone", fontsize=7.3, color="#A45650", ha="left", va="top")
        ax.text(3, 4, "Accept / low criticality", fontsize=7.1, color="#5A7A5E", ha="left", va="bottom")

        act_now_count = int((plot_df["action_tag"] == "Act now").sum())
        mitigate_count = int((plot_df["action_tag"] == "Mitigate").sum())
        monitor_count = int((plot_df["action_tag"] == "Monitor").sum())
        summary_text = (
            "Risk Summary\n"
            f"Act now: {act_now_count}\n"
            f"Mitigate: {mitigate_count}\n"
            f"Monitor: {monitor_count}\n"
            f"Top exposure: {to_business_label(str(plot_df.iloc[0]['risk_name']))}"
        )
        ax_side.text(
            0.03,
            0.97,
            summary_text,
            ha="left",
            va="top",
            fontsize=8.1,
            color="#2F3A45",
            bbox={"facecolor": "white", "edgecolor": "#D7DFE6", "boxstyle": "round,pad=0.33"},
        )

        top_actions = plot_df[plot_df["action_tag"].isin(["Act now", "Mitigate"])].copy()
        if top_actions.empty:
            top_actions = plot_df.copy()
        top_actions = top_actions.sort_values(["action_priority", "impact_score", "likelihood_score"], ascending=[True, False, False]).head(4)
        action_lines = ["Execution owners"]
        for _, r in top_actions.iterrows():
            action_lines.append(
                f"- {to_business_label(str(r['risk_name']))}: {str(r['owner'])} | {str(r['timeline'])} | {str(r['action_tag'])}"
            )
        ax_side.text(
            0.03,
            0.68,
            "\n".join(action_lines),
            ha="left",
            va="top",
            fontsize=7.4,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
        )

        action_legend = set_professional_legend(
            ax_side,
            handles=[
                Patch(facecolor=action_colors["Act now"], label="Act now"),
                Patch(facecolor=action_colors["Mitigate"], label="Mitigate"),
                Patch(facecolor=action_colors["Monitor"], label="Monitor"),
                Patch(facecolor=action_colors["Accept"], label="Accept"),
            ],
            loc="upper left",
            outside=False,
            bbox_to_anchor=(0.03, 0.40),
            title="Action Status",
        )
        if action_legend:
            ax_side.add_artist(action_legend)

        exposure_q = sorted({int(np.round(v)) for v in np.quantile(plot_df["current_value_abs"], [0.3, 0.6, 0.9]) if v > 0})
        if len(exposure_q) >= 2:
            size_handles = []
            for q in exposure_q[-3:]:
                s_val = 240.0 + ((q / max_abs) * 100.0 * 6.2)
                size_handles.append(
                    Line2D(
                        [0],
                        [0],
                        marker="o",
                        color="none",
                        markerfacecolor="#D3DAE1",
                        markeredgecolor="#7C8894",
                        markersize=max(np.sqrt(s_val) / 1.7, 4.8),
                        label=f"{q:.1f}",
                    )
                )
            set_professional_legend(
                ax_side,
                handles=size_handles,
                loc="upper left",
                outside=False,
                bbox_to_anchor=(0.03, 0.12),
                title="Exposure Magnitude",
            )

        set_insight_title(
            ax,
            "Data credibility risks are concentrated in high-impact actionable zones requiring targeted remediation",
            "Risk matrix links impact, likelihood, and business exposure to owner-level execution priorities.",
        )
        file_name = "22_credibility_risk_register.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "22",
            file_name,
            "Credibility risk governance matrix",
            "Which credibility risks combine high impact and likelihood and require immediate owned action?",
            "Likelihood-impact matrix turns diagnostics into a risk-governance dashboard with owners and timelines.",
        )

    missing_detail = dq.get("missingness", pd.DataFrame()).copy()
    if not missing_detail.empty:
        risk_df = missing_detail.copy()
        risk_df["field"] = risk_df["field"].astype(str)
        risk_df["missing_pct"] = pd.to_numeric(risk_df["missing_pct"], errors="coerce").fillna(0.0).clip(lower=0.0, upper=100.0)

        def _field_role(field_name: str) -> str:
            f = str(field_name).lower()
            if any(tok in f for tok in ["revenue", "budget", "profit", "roi"]):
                return "Financial"
            if any(tok in f for tok in ["vote", "rating", "popularity"]):
                return "Audience / Engagement"
            if any(tok in f for tok in ["id", "title", "release", "date"]):
                return "Identity / Keys"
            return "Metadata / Descriptive"

        role_weights = {
            "Financial": 1.35,
            "Audience / Engagement": 1.15,
            "Identity / Keys": 1.00,
            "Metadata / Descriptive": 0.70,
        }
        role_short = {
            "Financial": "Financial",
            "Audience / Engagement": "Audience",
            "Identity / Keys": "Identity",
            "Metadata / Descriptive": "Metadata",
        }
        risk_df["domain"] = risk_df["field"].map(_field_role)
        risk_df["criticality_weight"] = risk_df["domain"].map(role_weights).fillna(0.70)
        risk_df["weighted_exposure"] = (risk_df["missing_pct"] * risk_df["criticality_weight"]).round(2)

        risk_df["action_state"] = "Monitor"
        risk_df.loc[risk_df["weighted_exposure"] >= 15, "action_state"] = "Targeted cleanup"
        risk_df.loc[
            (risk_df["weighted_exposure"] >= 45)
            | ((risk_df["missing_pct"] >= 50) & (risk_df["criticality_weight"] >= 1.0)),
            "action_state",
        ] = "Immediate remediation"

        candidate = risk_df[(risk_df["weighted_exposure"] >= 5) | (risk_df["action_state"] != "Monitor")].copy()
        if candidate.empty:
            candidate = risk_df.nlargest(min(8, len(risk_df)), "weighted_exposure").copy()
        top_risk = (
            candidate.sort_values("weighted_exposure", ascending=False)
            .head(min(10, len(candidate)))
            .sort_values("weighted_exposure", ascending=True)
            .reset_index(drop=True)
        )

        action_colors = {
            "Immediate remediation": PALETTE["red"],
            "Targeted cleanup": PALETTE["orange"],
            "Monitor": "#7A8794",
        }
        bar_colors = top_risk["action_state"].map(action_colors).fillna("#7A8794")

        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(13.6, 7.2),
            gridspec_kw={"width_ratios": [5.1, 2.0]},
        )
        fig.subplots_adjust(top=0.80, left=0.10, right=0.98, bottom=0.15, wspace=0.03)
        ax_side.set_axis_off()

        y_labels = top_risk["field"].map(lambda x: wrapped_label(to_business_label(str(x)), 24))
        bars = ax.barh(y_labels, top_risk["weighted_exposure"], color=bar_colors, alpha=0.92, edgecolor="#4E5B68", linewidth=0.35)
        x_max = max(float(top_risk["weighted_exposure"].max()) * 1.34, 26.0)
        ax.set_xlim(0, x_max)
        ax.set_xlabel("Criticality-Weighted Missingness Exposure (Index Points)")
        ax.set_ylabel("")
        ax.grid(False)
        ax.grid(True, axis="x", which="major", color="#C3CCD4", alpha=0.28, linewidth=0.9)

        # Action thresholds convert this from inventory to prioritization.
        ax.axvline(15, color=PALETTE["orange"], linestyle="--", linewidth=1.15, alpha=0.9, zorder=1)
        ax.axvline(45, color=PALETTE["red"], linestyle="--", linewidth=1.35, alpha=0.9, zorder=1)
        ax.text(15.5, 0.98, "Targeted cleanup", transform=ax.get_xaxis_transform(), fontsize=8.0, color=PALETTE["orange"], ha="left", va="top")
        ax.text(45.5, 0.98, "Immediate remediation", transform=ax.get_xaxis_transform(), fontsize=8.0, color=PALETTE["red"], ha="left", va="top")

        for patch, (_, row) in zip(bars, top_risk.iterrows()):
            v = float(patch.get_width())
            y = patch.get_y() + patch.get_height() / 2.0
            ax.text(
                min(v + (x_max * 0.012), x_max - 0.5),
                y,
                f"{row['missing_pct']:.1f}% missing | {role_short.get(str(row['domain']), 'Metadata')}",
                ha="left",
                va="center",
                fontsize=7.9,
                color="#2F3B47",
            )

        total_exposure = max(float(risk_df["weighted_exposure"].sum()), 1e-9)
        immediate_share = float(risk_df.loc[risk_df["action_state"] == "Immediate remediation", "weighted_exposure"].sum() / total_exposure * 100.0)
        targeted_share = float(risk_df.loc[risk_df["action_state"] == "Targeted cleanup", "weighted_exposure"].sum() / total_exposure * 100.0)
        material_fields = int((risk_df["weighted_exposure"] >= 15).sum())
        top_examples = (
            risk_df.sort_values("weighted_exposure", ascending=False)
            .head(min(4, len(risk_df)))["field"]
            .map(lambda x: to_business_label(str(x)))
            .tolist()
        )

        kpi_text = (
            "Risk Concentration\n"
            f"Immediate exposure: {immediate_share:.1f}%\n"
            f"Targeted exposure: {targeted_share:.1f}%\n"
            f"Material fields (>=15): {material_fields}/{len(risk_df)}"
        )
        ax_side.text(
            0.04,
            0.96,
            kpi_text,
            ha="left",
            va="top",
            fontsize=8.3,
            color="#2D3742",
            bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.30"},
        )

        exemplars = "Critical exemplars\n" + "\n".join([f"- {wrapped_label(x, 24)}" for x in top_examples])
        ax_side.text(
            0.04,
            0.63,
            exemplars,
            ha="left",
            va="top",
            fontsize=7.9,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
        )

        state_legend = set_professional_legend(
            ax_side,
            handles=[
                Patch(facecolor=action_colors["Immediate remediation"], edgecolor="#4E5B68", label="Immediate remediation"),
                Patch(facecolor=action_colors["Targeted cleanup"], edgecolor="#4E5B68", label="Targeted cleanup"),
                Patch(facecolor=action_colors["Monitor"], edgecolor="#4E5B68", label="Monitor"),
            ],
            loc="upper left",
            outside=False,
            bbox_to_anchor=(0.04, 0.32),
            title="Action State",
        )
        if state_legend:
            ax_side.add_artist(state_legend)

        if immediate_share >= 35:
            decision_note = "Decision: Prioritize immediate remediation in critical financial and audience fields before broad quality cleanup."
        elif targeted_share >= 45:
            decision_note = "Decision: Run targeted cleanup on material fields and keep low-exposure bands under monitoring control."
        else:
            decision_note = "Decision: Current missingness risk is manageable; maintain monitoring and focused fixes for the top exposed fields."
        fig.text(0.012, 0.035, decision_note, ha="left", va="center", fontsize=8.2, color=PALETTE["gray"])

        set_insight_title(
            ax,
            "Critical missingness risk is concentrated in a small set of business-exposed fields",
            "Weighted exposure reframes missingness from field inventory into remediation priority and action state.",
        )
        file_name = "23_missingness_band_distribution.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "23",
            file_name,
            "Critical-field missingness risk concentration",
            "Which missing fields drive the highest business-exposed data risk and should be fixed first?",
            "Weighted missingness exposure shows where remediation sequencing should focus for decision reliability gains.",
        )

    join_integrity = dq.get("join_integrity", pd.DataFrame()).copy()
    if not join_integrity.empty:
        plot_df = join_integrity.copy()
        plot_df["dimension_table"] = plot_df["dimension_table"].astype(str)
        plot_df["linkage_pct"] = pd.to_numeric(plot_df["linkage_pct"], errors="coerce").fillna(0.0).clip(lower=0.0, upper=100.0)
        plot_df["orphan_pct"] = pd.to_numeric(plot_df["orphan_pct"], errors="coerce").fillna(0.0).clip(lower=0.0, upper=100.0)

        link_ok, link_warn = 99.5, 98.0
        orphan_ok, orphan_warn = 0.5, 2.0

        def _integrity_status(linkage: float, orphan: float) -> str:
            if linkage >= link_ok and orphan <= orphan_ok:
                return "Accept"
            if linkage >= link_warn and orphan <= orphan_warn:
                return "Monitor"
            return "Act now"

        plot_df["status"] = plot_df.apply(lambda r: _integrity_status(float(r["linkage_pct"]), float(r["orphan_pct"])), axis=1)
        plot_df["risk_index"] = (
            np.clip(link_ok - plot_df["linkage_pct"], a_min=0, a_max=None) * 2.0
            + np.clip(plot_df["orphan_pct"] - orphan_ok, a_min=0, a_max=None)
        )
        plot_df = plot_df.sort_values(["status", "risk_index", "orphan_pct"], ascending=[True, False, False]).reset_index(drop=True)

        status_colors = {
            "Act now": PALETTE["red"],
            "Monitor": PALETTE["orange"],
            "Accept": PALETTE["green"],
        }
        owner_map = {
            "genres": "Data Platform",
            "production_companies": "Metadata Ops",
            "production_countries": "Metadata Ops",
            "spoken_languages": "Data Platform",
        }
        timeline_map = {
            "Act now": "Immediate",
            "Monitor": "Current quarter",
            "Accept": "Routine monitoring",
        }
        action_map = {
            "Act now": "Fix join path",
            "Monitor": "Track drift",
            "Accept": "No escalation",
        }
        plot_df["owner"] = plot_df["dimension_table"].map(owner_map).fillna("Data Platform")
        plot_df["timeline"] = plot_df["status"].map(timeline_map).fillna("Current quarter")
        plot_df["action"] = plot_df["status"].map(action_map).fillna("Track drift")

        exceptions = plot_df[plot_df["status"] != "Accept"].copy()

        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(13.0, 6.8),
            gridspec_kw={"width_ratios": [4.9, 2.1]},
        )
        fig.subplots_adjust(top=0.80, left=0.12, right=0.98, bottom=0.14, wspace=0.03)
        ax_side.set_axis_off()

        y = np.arange(len(plot_df))
        ax.barh(y, np.repeat(100.0, len(plot_df)), color="#EEF2F5", edgecolor="none", height=0.62, zorder=0)
        ax.barh(
            y,
            plot_df["linkage_pct"],
            color=plot_df["status"].map(status_colors).fillna("#7A8794"),
            edgecolor="#4E5B68",
            linewidth=0.35,
            alpha=0.92,
            height=0.62,
            zorder=2,
        )
        ax.set_yticks(y)
        ax.set_yticklabels(plot_df["dimension_table"].map(lambda x: to_business_label(str(x))))
        ax.invert_yaxis()
        ax.set_xlim(0, 101.5)
        ax.set_xlabel("Linkage Percent")
        ax.set_ylabel("")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}%"))
        ax.grid(False)
        ax.grid(True, axis="x", which="major", color="#C3CCD4", alpha=0.28, linewidth=0.9)

        ax.axvline(link_warn, color=PALETTE["orange"], linestyle="--", linewidth=1.2, alpha=0.9, zorder=1)
        ax.axvline(link_ok, color=PALETTE["green"], linestyle="--", linewidth=1.2, alpha=0.9, zorder=1)

        for idx, row in plot_df.iterrows():
            y_pos = float(idx)
            ax.text(
                min(float(row["linkage_pct"]) + 0.8, 100.9),
                y_pos,
                f"Orphan {float(row['orphan_pct']):.2f}%",
                ha="left",
                va="center",
                fontsize=7.8,
                color="#3A4652",
            )

        policy_text = (
            "Control policy\n"
            "Accept: linkage >= 99.5% and orphan <= 0.5%\n"
            "Monitor: linkage 98.0-99.5% or orphan 0.5-2.0%\n"
            "Act now: linkage < 98.0% or orphan > 2.0%"
        )
        ax_side.text(
            0.03,
            0.96,
            policy_text,
            ha="left",
            va="top",
            fontsize=7.8,
            color="#2D3742",
            bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.30"},
        )

        if exceptions.empty:
            exception_text = (
                "Exception register\n"
                "No joins breached warning thresholds.\n"
                "All core joins remain within policy tolerance."
            )
            decision_note = "Decision: No remediation escalation required; continue monthly integrity monitoring."
        else:
            lines = ["Exception register"]
            for _, r in exceptions.head(4).iterrows():
                lines.append(
                    f"- {to_business_label(str(r['dimension_table']))}: {str(r['status'])} | {str(r['owner'])} | {str(r['timeline'])}"
                )
            exception_text = "\n".join(lines)
            decision_note = "Decision: Assign owners for active join exceptions and track recovery to policy thresholds."

        ax_side.text(
            0.03,
            0.58,
            exception_text,
            ha="left",
            va="top",
            fontsize=7.8,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
        )

        status_legend = set_professional_legend(
            ax_side,
            handles=[
                Patch(facecolor=status_colors["Act now"], edgecolor="#4E5B68", label="Act now"),
                Patch(facecolor=status_colors["Monitor"], edgecolor="#4E5B68", label="Monitor"),
                Patch(facecolor=status_colors["Accept"], edgecolor="#4E5B68", label="Accept"),
            ],
            loc="upper left",
            outside=False,
            bbox_to_anchor=(0.03, 0.24),
            title="Status",
        )
        if status_legend:
            ax_side.add_artist(status_legend)

        fig.text(0.012, 0.035, decision_note, ha="left", va="center", fontsize=8.1, color=PALETTE["gray"])
        set_insight_title(
            ax,
            "Core join integrity is governed by threshold-based exception monitoring",
            "Healthy controls are compressed, while breaches are elevated with status, ownership, and action context.",
        )
        file_name = "24_join_integrity_heatmap.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "24",
            file_name,
            "Join integrity exception monitor",
            "Which join pathways breach integrity thresholds and require escalation?",
            "Threshold-driven status and exception ownership convert join diagnostics into governance action.",
        )

    decade_dist = dist.get("release_decade_distribution", pd.DataFrame()).copy()
    if not decade_dist.empty:
        fig = None
        rev_src = movies_filtered[["movie_id", "release_decade", "revenue_clean"]].copy()
        rev_src["release_decade"] = pd.to_numeric(rev_src["release_decade"], errors="coerce")
        rev_src["revenue_clean"] = pd.to_numeric(rev_src["revenue_clean"], errors="coerce")
        rev_src = rev_src.dropna(subset=["release_decade", "revenue_clean"])
        if not rev_src.empty:
            decade_profile = (
                rev_src.groupby("release_decade", as_index=False)
                .agg(
                    movie_count=("movie_id", "nunique"),
                    median_revenue=("revenue_clean", "median"),
                    p25_revenue=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                    p75_revenue=("revenue_clean", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                    total_revenue=("revenue_clean", "sum"),
                )
                .sort_values("release_decade")
                .reset_index(drop=True)
            )
            decade_profile["release_decade"] = decade_profile["release_decade"].round().astype(int)
            if not decade_profile.empty:
                min_stable_n = 50
                decade_profile["low_sample"] = decade_profile["movie_count"] < min_stable_n
                stable = decade_profile[~decade_profile["low_sample"]].copy()
                baseline = stable.iloc[0] if not stable.empty else decade_profile.iloc[0]
                base_decade = int(baseline["release_decade"])
                base_count = max(float(baseline["movie_count"]), 1.0)
                base_median = max(float(baseline["median_revenue"]), 1e-9)

                decade_profile["volume_index"] = decade_profile["movie_count"] / base_count * 100.0
                decade_profile["median_revenue_index"] = decade_profile["median_revenue"] / base_median * 100.0
                decade_profile["p25_index"] = decade_profile["p25_revenue"] / base_median * 100.0
                decade_profile["p75_index"] = decade_profile["p75_revenue"] / base_median * 100.0

                x = np.arange(len(decade_profile))
                labels = [f"{int(d)}s" for d in decade_profile["release_decade"]]
                bar_colors = np.where(decade_profile["low_sample"], "#C8D1DA", PALETTE["blue"])

                fig, (ax_top, ax_bottom) = plt.subplots(
                    2,
                    1,
                    figsize=(12.8, 7.7),
                    sharex=True,
                    gridspec_kw={"height_ratios": [1.0, 1.28]},
                )
                fig.subplots_adjust(top=0.82, left=0.09, right=0.98, bottom=0.16, hspace=0.08)

                bars = ax_top.bar(x, decade_profile["movie_count"], color=bar_colors, alpha=0.86, edgecolor="#55616E", linewidth=0.35)
                ax_top.set_ylabel("Film Count (n)")
                ax_top.grid(False)
                ax_top.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.23, linewidth=0.9)
                ax_top.set_xlim(-0.55, len(decade_profile) - 0.45)
                for patch, (_, row) in zip(bars, decade_profile.iterrows()):
                    if bool(row["low_sample"]):
                        continue
                    h = float(patch.get_height())
                    ax_top.text(
                        patch.get_x() + patch.get_width() / 2.0,
                        h + max(float(decade_profile["movie_count"].max()) * 0.01, 1.5),
                        f"n={int(row['movie_count'])}",
                        ha="center",
                        va="bottom",
                        fontsize=7.0,
                        color="#4E5B68",
                    )

                # Low-sample decades are explicitly de-emphasized in both panels.
                low_idx = np.where(decade_profile["low_sample"].to_numpy())[0].tolist()
                if low_idx:
                    seg_start = low_idx[0]
                    seg_prev = low_idx[0]
                    segments: list[tuple[int, int]] = []
                    for idx in low_idx[1:]:
                        if idx == seg_prev + 1:
                            seg_prev = idx
                        else:
                            segments.append((seg_start, seg_prev))
                            seg_start = idx
                            seg_prev = idx
                    segments.append((seg_start, seg_prev))
                    for s, e in segments:
                        ax_top.axvspan(s - 0.5, e + 0.5, color="#DDE4EA", alpha=0.26, zorder=0)
                        ax_bottom.axvspan(s - 0.5, e + 0.5, color="#DDE4EA", alpha=0.26, zorder=0)

                # Regime segmentation adds structural story context.
                regime_specs = [
                    ("Pre-1960", -np.inf, 1960, "#EEF4FA"),
                    ("1960-1990", 1960, 1990, "#F4F7FB"),
                    ("1990-2010", 1990, 2010, "#EEF7F3"),
                    ("2010+", 2010, np.inf, "#F8F5EE"),
                ]
                for regime_name, lower, upper, _regime_col in regime_specs:
                    idxs = decade_profile[
                        (decade_profile["release_decade"] >= lower) & (decade_profile["release_decade"] < upper)
                    ].index.tolist()
                    if not idxs:
                        continue
                    s, e = min(idxs), max(idxs)
                    mid = (s + e) / 2.0
                    ax_bottom.text(
                        mid,
                        1.01,
                        regime_name,
                        transform=ax_bottom.get_xaxis_transform(),
                        ha="center",
                        va="bottom",
                        fontsize=7.6,
                        color="#6A7886",
                    )

                median_line = ax_bottom.plot(
                    x,
                    decade_profile["median_revenue_index"],
                    color=PALETTE["navy"],
                    marker="o",
                    linewidth=2.5,
                    markersize=5.2,
                    zorder=4,
                    label="Median revenue per film (index)",
                )[0]
                iqr_band = ax_bottom.fill_between(
                    x,
                    decade_profile["p25_index"],
                    decade_profile["p75_index"],
                    color=PALETTE["blue"],
                    alpha=0.17,
                    zorder=2,
                    label="IQR (P25-P75) around median",
                )
                baseline_line = ax_bottom.axhline(100, color=PALETTE["gray"], linewidth=1.1, linestyle="--", zorder=1)

                ax_bottom.set_ylabel(f"Index (Baseline {base_decade}s = 100)")
                ax_bottom.set_xlabel("Release Decade")
                ax_bottom.set_xticks(x)
                ax_bottom.set_xticklabels(labels, rotation=24, ha="right")
                ax_bottom.grid(False)
                ax_bottom.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.23, linewidth=0.9)

                finite_vals = np.concatenate(
                    [
                        decade_profile["median_revenue_index"].to_numpy(dtype=float),
                        decade_profile["p75_index"].to_numpy(dtype=float),
                    ]
                )
                finite_vals = finite_vals[np.isfinite(finite_vals)]
                if finite_vals.size:
                    y_hi = float(np.quantile(finite_vals, 0.97) * 1.20)
                    ax_bottom.set_ylim(0, max(140.0, y_hi))

                # Compact structural interpretation block avoids label collision.
                ax_bottom.text(
                    0.22,
                    0.96,
                    "Structural callouts\n- Post-1980: value-per-film uplift accelerates\n- 2000s+: elevated value with wider dispersion",
                    transform=ax_bottom.transAxes,
                    ha="left",
                    va="top",
                    fontsize=7.8,
                    color="#2F3B47",
                    bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.24", "alpha": 0.90},
                )

                set_professional_legend(
                    ax_bottom,
                    handles=[
                        Patch(facecolor=PALETTE["blue"], edgecolor="#55616E", alpha=0.86, label="Film count bars"),
                        Line2D([0], [0], color=PALETTE["navy"], lw=2.5, marker="o", markersize=5.2, label="Median revenue per film (index)"),
                        Patch(facecolor=PALETTE["blue"], alpha=0.17, edgecolor="none", label="IQR band (P25-P75)"),
                        Line2D([0], [0], color=PALETTE["gray"], lw=1.1, linestyle="--", label=f"Baseline {base_decade}s = 100"),
                        Patch(facecolor="#DDE4EA", edgecolor="none", alpha=0.26, label=f"Low sample (n<{min_stable_n})"),
                    ],
                    loc="upper left",
                    title="Reading Guide",
                    outside=False,
                    bbox_to_anchor=(0.005, 0.995),
                )

                fig.text(
                    0.012,
                    0.035,
                    f"Comparability note: values are indexed to the {base_decade}s baseline; low-sample decades (n<{min_stable_n}) are directional only; nominal revenue scale (not inflation-adjusted).",
                    ha="left",
                    va="center",
                    fontsize=8.0,
                    color=PALETTE["gray"],
                )

                set_insight_title(
                    ax_top,
                    "Portfolio scale expanded significantly, while value dynamics shifted by distinct historical regimes",
                    "Separating output volume from indexed revenue dynamics reduces false correlation and clarifies structural era effects.",
                )
        if fig is not None:
            file_name = "25_decade_composition_and_revenue.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "25",
                file_name,
                "Decade scale-vs-value regime view",
                "Is performance evolution driven by structural volume expansion, value per film changes, or both?",
                "Two-panel indexed regime view separates scale effects from value dynamics for more defensible long-cycle strategy decisions.",
            )

    budget_eff = adv.get("budget_decile_efficiency", pd.DataFrame()).copy()
    if not budget_eff.empty:
        decile_src = movies_filtered[["movie_id", "budget_clean", "roi"]].copy()
        decile_src["budget_clean"] = pd.to_numeric(decile_src["budget_clean"], errors="coerce")
        decile_src["roi"] = pd.to_numeric(decile_src["roi"], errors="coerce")
        decile_src = decile_src.dropna(subset=["budget_clean", "roi"])
        if not decile_src.empty:
            decile_src["budget_decile_bin"] = pd.qcut(decile_src["budget_clean"], q=10, duplicates="drop")
            decile_src["decile_rank"] = decile_src["budget_decile_bin"].cat.codes + 1

            plot_df = (
                decile_src.groupby("decile_rank", as_index=False)
                .agg(
                    movie_count=("movie_id", "nunique"),
                    median_budget=("budget_clean", "median"),
                    median_roi=("roi", "median"),
                    p25_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.25))),
                    p75_roi=("roi", lambda s: float(pd.to_numeric(s, errors="coerce").quantile(0.75))),
                    profitable_share_pct=("roi", lambda s: float((pd.to_numeric(s, errors="coerce") > 0).mean() * 100.0)),
                )
                .sort_values("decile_rank")
                .reset_index(drop=True)
            )
            if not plot_df.empty:
                p = (plot_df["profitable_share_pct"] / 100.0).clip(lower=0.0, upper=1.0)
                n = plot_df["movie_count"].clip(lower=1).astype(float)
                ci = 1.96 * np.sqrt((p * (1.0 - p)) / n) * 100.0
                plot_df["profit_ci_low"] = np.clip(plot_df["profitable_share_pct"] - ci, 0.0, 100.0)
                plot_df["profit_ci_high"] = np.clip(plot_df["profitable_share_pct"] + ci, 0.0, 100.0)
                plot_df["loss_rate_pct"] = 100.0 - plot_df["profitable_share_pct"]
                plot_df["yield_score"] = plot_df["median_roi"] * (plot_df["profitable_share_pct"] / 100.0)
                plot_df["delta_roi"] = plot_df["median_roi"].diff()

                x = plot_df["decile_rank"].to_numpy(dtype=float)
                labels = [f"D{int(v)}" for v in plot_df["decile_rank"]]
                max_decile = int(plot_df["decile_rank"].max())

                fig, (ax_top, ax_bottom) = plt.subplots(
                    2,
                    1,
                    figsize=(12.8, 7.8),
                    sharex=True,
                    gridspec_kw={"height_ratios": [1.26, 1.0]},
                )
                fig.subplots_adjust(top=0.83, left=0.09, right=0.98, bottom=0.19, hspace=0.08)

                # Investment zones: explicit decision map instead of implicit interpretation.
                zone_specs: list[tuple[int, int, str, str, str]] = []
                high_end = min(2, max_decile)
                if high_end >= 1:
                    zone_specs.append((1, high_end, "High Efficiency", "#EAF7EF", PALETTE["green"]))
                bal_start, bal_end = high_end + 1, min(6, max_decile)
                if bal_start <= bal_end:
                    zone_specs.append((bal_start, bal_end, "Balanced", "#F7F5E8", PALETTE["orange"]))
                risk_start = bal_end + 1
                if risk_start <= max_decile:
                    zone_specs.append((risk_start, max_decile, "Scale Risk", "#F9ECEA", PALETTE["red"]))

                for left, right, zone_label, zone_fill, zone_color in zone_specs:
                    for axis in (ax_top, ax_bottom):
                        axis.axvspan(left - 0.5, right + 0.5, color=zone_fill, alpha=0.42, zorder=0)
                    ax_top.text(
                        (left + right) / 2.0,
                        1.02,
                        zone_label,
                        transform=ax_top.get_xaxis_transform(),
                        ha="center",
                        va="bottom",
                        fontsize=7.8,
                        color=zone_color,
                        fontweight="semibold",
                    )

                # Panel 1: return level + return dispersion.
                iqr_band = ax_top.fill_between(
                    x,
                    plot_df["p25_roi"],
                    plot_df["p75_roi"],
                    color=PALETTE["blue"],
                    alpha=0.18,
                    zorder=1,
                )
                roi_line = ax_top.plot(
                    x,
                    plot_df["median_roi"],
                    color=PALETTE["navy"],
                    marker="o",
                    linewidth=2.8,
                    markersize=6.0,
                    zorder=3,
                )[0]
                break_even = ax_top.axhline(1.0, color=PALETTE["red"], linestyle="--", linewidth=1.4, alpha=0.9, zorder=2)
                ax_top.text(
                    0.995,
                    1.0 + 0.02,
                    "Break-even (ROI=1x)",
                    transform=ax_top.get_yaxis_transform(),
                    ha="right",
                    va="bottom",
                    fontsize=7.8,
                    color=PALETTE["red"],
                )
                ax_top.set_ylabel("ROI (x)\nMedian + IQR")
                ax_top.grid(False)
                ax_top.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.26, linewidth=0.9)

                roi_vals = np.concatenate(
                    [
                        plot_df["p25_roi"].to_numpy(dtype=float),
                        plot_df["p75_roi"].to_numpy(dtype=float),
                        plot_df["median_roi"].to_numpy(dtype=float),
                    ]
                )
                roi_vals = roi_vals[np.isfinite(roi_vals)]
                if roi_vals.size:
                    y_low = float(np.nanquantile(roi_vals, 0.03))
                    y_high = float(np.nanquantile(roi_vals, 0.97))
                    y_pad = max(0.18, (y_high - y_low) * 0.22)
                    ax_top.set_ylim(min(y_low - y_pad, 0.0), y_high + y_pad)

                # Nonlinearity callout (largest step-down in efficiency).
                if plot_df["delta_roi"].notna().any():
                    drop_row = plot_df.loc[plot_df["delta_roi"].idxmin()]
                    if float(drop_row["delta_roi"]) < 0:
                        d_to = int(drop_row["decile_rank"])
                        d_from = max(d_to - 1, 1)
                        yv = float(drop_row["median_roi"])
                        ax_top.annotate(
                            f"Sharpest drop: D{d_from} to D{d_to} ({float(drop_row['delta_roi']):.2f}x)",
                            xy=(d_to, yv),
                            xytext=(min(d_to + 1.0, max_decile - 0.1), yv + max(0.34, abs(yv) * 0.28)),
                            fontsize=7.8,
                            color="#2F3B47",
                            ha="left",
                            va="bottom",
                            arrowprops={"arrowstyle": "-", "color": "#7A8794", "lw": 0.9},
                        )

                # Panel 2: consistency + downside risk.
                ci_band = ax_bottom.fill_between(
                    x,
                    plot_df["profit_ci_low"],
                    plot_df["profit_ci_high"],
                    color=PALETTE["blue"],
                    alpha=0.16,
                    zorder=1,
                )
                profit_line = ax_bottom.plot(
                    x,
                    plot_df["profitable_share_pct"],
                    color=PALETTE["blue"],
                    marker="o",
                    linewidth=2.4,
                    markersize=5.4,
                    zorder=3,
                )[0]
                loss_line = ax_bottom.plot(
                    x,
                    plot_df["loss_rate_pct"],
                    color=PALETTE["orange"],
                    linestyle="--",
                    marker="D",
                    linewidth=1.8,
                    markersize=4.5,
                    alpha=0.92,
                    zorder=3,
                )[0]
                ax_bottom.axhline(75.0, color=PALETTE["gray"], linestyle="--", linewidth=1.0, alpha=0.85, zorder=2)
                ax_bottom.text(
                    0.995,
                    75.0 + 1.2,
                    "Consistency reference (75%)",
                    transform=ax_bottom.get_yaxis_transform(),
                    ha="right",
                    va="bottom",
                    fontsize=7.6,
                    color=PALETTE["gray"],
                )
                ax_bottom.set_ylim(0, 100)
                ax_bottom.set_ylabel("Share (%)\nwith 95% CI")
                ax_bottom.set_xlabel("Budget Decile")
                ax_bottom.grid(False)
                ax_bottom.grid(True, axis="y", which="major", color="#BEC7CF", alpha=0.26, linewidth=0.9)
                ax_bottom.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
                ax_bottom.set_xticks(x)
                ax_bottom.set_xticklabels(labels)
                ax_bottom.set_xlim(0.5, max_decile + 0.5)

                # n labels under x-axis for reliability context.
                for _, row in plot_df.iterrows():
                    ax_bottom.text(
                        float(row["decile_rank"]),
                        -0.19,
                        f"n={int(row['movie_count'])}",
                        transform=ax_bottom.get_xaxis_transform(),
                        ha="center",
                        va="top",
                        fontsize=7.0,
                        color="#5C6875",
                    )

                # Executive KPI block.
                low_tier = plot_df[plot_df["decile_rank"].isin([1, 2])]
                high_tier = plot_df[plot_df["decile_rank"] >= max(9, max_decile - 1)]
                low_roi = float(low_tier["median_roi"].mean()) if not low_tier.empty else float(plot_df["median_roi"].iloc[0])
                high_roi = float(high_tier["median_roi"].mean()) if not high_tier.empty else float(plot_df["median_roi"].iloc[-1])
                low_prof = float(low_tier["profitable_share_pct"].mean()) if not low_tier.empty else float(plot_df["profitable_share_pct"].iloc[0])
                high_prof = float(high_tier["profitable_share_pct"].mean()) if not high_tier.empty else float(plot_df["profitable_share_pct"].iloc[-1])
                best_yield_row = plot_df.loc[plot_df["yield_score"].idxmax()]
                roi_gap = low_roi - high_roi
                roi_ratio = low_roi / max(high_roi, 1e-9)
                kpi_text = (
                    "Allocation KPI\n"
                    f"Low-tier ROI (D1-2): {low_roi:.2f}x\n"
                    f"High-tier ROI (D9-10): {high_roi:.2f}x\n"
                    f"Efficiency gap: {roi_gap:.2f}x ({roi_ratio:.1f}x)\n"
                    f"Best yield zone: D{int(best_yield_row['decile_rank'])}"
                )
                ax_top.text(
                    0.995,
                    0.965,
                    kpi_text,
                    transform=ax_top.transAxes,
                    ha="right",
                    va="top",
                    fontsize=8.0,
                    color="#2D3742",
                    bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.28"},
                )

                # Direct series labels reduce legend dependence and improve ink ratio.
                ax_bottom.text(
                    max_decile + 0.18,
                    float(plot_df["profitable_share_pct"].iloc[-1]),
                    "Profitable share",
                    ha="left",
                    va="center",
                    fontsize=7.8,
                    color=PALETTE["blue"],
                )
                ax_bottom.text(
                    max_decile + 0.18,
                    float(plot_df["loss_rate_pct"].iloc[-1]),
                    "Loss rate",
                    ha="left",
                    va="center",
                    fontsize=7.8,
                    color=PALETTE["orange"],
                )
                ax_top.text(
                    max_decile + 0.18,
                    float(plot_df["median_roi"].iloc[-1]),
                    "Median ROI",
                    ha="left",
                    va="center",
                    fontsize=7.8,
                    color=PALETTE["navy"],
                )
                ax_top.set_xlim(0.5, max_decile + 1.25)
                ax_bottom.set_xlim(0.5, max_decile + 1.25)

                fig.text(
                    0.012,
                    0.035,
                    f"Decision: Allocate core capital to D1-D2 efficiency zones; treat D{max(7, max_decile-3)}-D{max_decile} as selective scale bets. Robustness note: medians and IQR used; uncertainty shown via 95% profit-share intervals.",
                    ha="left",
                    va="center",
                    fontsize=8.0,
                    color=PALETTE["gray"],
                )

                set_insight_title(
                    ax_top,
                    "Investment efficiency declines beyond low-budget tiers, with only partial recovery at scale",
                    "Two-panel return-versus-consistency view isolates allocation zones, uncertainty, and downside risk for capital planning.",
                )
                file_name = "26_budget_decile_efficiency.png"
                save_figure(fig, charts_dir / file_name)
                _register(
                    manifest_rows,
                    "26",
                    file_name,
                    "Budget allocation efficiency zones",
                    "Where do budget tiers deliver the strongest risk-adjusted return and consistency?",
                    "Separating ROI and profitability with uncertainty bands reveals clear efficiency zones and scale-risk tiers.",
                )

    segment_rel = rel.get("segment_relationships", pd.DataFrame()).copy()
    if not segment_rel.empty:
        corr_input = movies_filtered[
            ["movie_id", "budget_band", "budget_clean", "weighted_rating", "audience_confidence", "revenue_clean"]
        ].copy()
        corr_input["budget_clean"] = pd.to_numeric(corr_input["budget_clean"], errors="coerce")
        corr_input["weighted_rating"] = pd.to_numeric(corr_input["weighted_rating"], errors="coerce")
        corr_input["audience_confidence"] = pd.to_numeric(corr_input["audience_confidence"], errors="coerce")
        corr_input["revenue_clean"] = pd.to_numeric(corr_input["revenue_clean"], errors="coerce")
        corr_input["budget_band"] = corr_input["budget_band"].astype("object")
        corr_input = corr_input.dropna(subset=["budget_band"])

        if not corr_input.empty:
            driver_defs = [
                ("Budget", "budget_clean"),
                ("Rating", "weighted_rating"),
                ("Confidence", "audience_confidence"),
            ]

            def _spearman(series_x: pd.Series, series_y: pd.Series) -> float:
                if len(series_x) < 3:
                    return float("nan")
                ranked_x = series_x.rank(method="average")
                ranked_y = series_y.rank(method="average")
                return float(ranked_x.corr(ranked_y, method="pearson"))

            def _bootstrap_ci(group_df: pd.DataFrame, x_col: str, y_col: str, boots: int = 180) -> tuple[float, float, bool]:
                subset = group_df[[x_col, y_col]].dropna()
                n_local = len(subset)
                if n_local < 25:
                    return float("nan"), float("nan"), False
                x_vals = subset[x_col].to_numpy(dtype=float)
                y_vals = subset[y_col].to_numpy(dtype=float)
                idx_base = np.arange(n_local)
                seed = int(13 + (n_local * 31) + len(x_col) * 17 + len(y_col) * 11)
                rng = np.random.default_rng(seed)
                sampled = []
                for _ in range(boots):
                    draw = rng.choice(idx_base, size=n_local, replace=True)
                    r_b = _spearman(pd.Series(x_vals[draw]), pd.Series(y_vals[draw]))
                    if np.isfinite(r_b):
                        sampled.append(r_b)
                if len(sampled) < 40:
                    return float("nan"), float("nan"), False
                lo, hi = np.quantile(np.array(sampled, dtype=float), [0.025, 0.975])
                is_sig = not (float(lo) <= 0.0 <= float(hi))
                return float(lo), float(hi), bool(is_sig)

            rows = []
            for seg, seg_df in corr_input.groupby("budget_band", observed=True):
                seg_name = str(seg)
                seg_n = int(seg_df["movie_id"].nunique())
                for driver_label, x_col in driver_defs:
                    pair = seg_df[[x_col, "revenue_clean"]].dropna()
                    r_val = _spearman(pair[x_col], pair["revenue_clean"]) if len(pair) >= 3 else float("nan")
                    ci_low, ci_high, is_sig = _bootstrap_ci(seg_df, x_col, "revenue_clean")
                    rows.append(
                        {
                            "segment": seg_name,
                            "movie_count": seg_n,
                            "driver": driver_label,
                            "corr": r_val,
                            "ci_low": ci_low,
                            "ci_high": ci_high,
                            "is_significant": bool(is_sig),
                        }
                    )
            heat_long = pd.DataFrame(rows)
            if not heat_long.empty:
                unknown_n = int(heat_long.loc[heat_long["segment"] == "Unknown", "movie_count"].max()) if (heat_long["segment"] == "Unknown").any() else 0
                keep_mask = heat_long["segment"].ne("Unknown")
                if int(keep_mask.sum()) > 0:
                    heat_long = heat_long.loc[keep_mask].copy()

                segment_order = ["Micro", "Low", "Mid", "High", "Blockbuster"]
                present = heat_long["segment"].drop_duplicates().tolist()
                ordered_segments = [s for s in segment_order if s in present] + [s for s in present if s not in segment_order]
                driver_order = ["Budget", "Rating", "Confidence"]

                corr_mat = heat_long.pivot(index="segment", columns="driver", values="corr").reindex(index=ordered_segments, columns=driver_order)
                sig_mat = (
                    heat_long.pivot(index="segment", columns="driver", values="is_significant")
                    .reindex(index=ordered_segments, columns=driver_order)
                    .fillna(False)
                )
                ci_low_mat = heat_long.pivot(index="segment", columns="driver", values="ci_low").reindex(index=ordered_segments, columns=driver_order)
                ci_high_mat = heat_long.pivot(index="segment", columns="driver", values="ci_high").reindex(index=ordered_segments, columns=driver_order)
                n_by_segment = (
                    heat_long.drop_duplicates(subset=["segment"])[["segment", "movie_count"]]
                    .set_index("segment")
                    .reindex(ordered_segments)["movie_count"]
                    .fillna(0)
                    .astype(int)
                )

                annot = corr_mat.copy().astype(object)
                for i in range(corr_mat.shape[0]):
                    for j in range(corr_mat.shape[1]):
                        val = corr_mat.iat[i, j]
                        if pd.isna(val):
                            annot.iat[i, j] = "NA"
                        else:
                            annot.iat[i, j] = f"{float(val):.2f}" + ("*" if bool(sig_mat.iat[i, j]) else "")

                y_labels = [f"{seg} (n={int(n_by_segment.loc[seg])})" for seg in ordered_segments]
                cmap = ListedColormap(["#ECEFF2", "#D6E5F2", "#BED8EC", "#8CBCE0", "#4E97CB", "#1F4E79"])
                norm = BoundaryNorm([-1.0, -0.5, -0.2, 0.1, 0.3, 0.5, 1.0], cmap.N)

                fig, (ax, ax_side) = plt.subplots(
                    1,
                    2,
                    figsize=(13.2, 7.2),
                    gridspec_kw={"width_ratios": [4.9, 2.1]},
                )
                fig.subplots_adjust(top=0.81, left=0.13, right=0.98, bottom=0.15, wspace=0.03)
                ax_side.set_axis_off()

                hm = sns.heatmap(
                    corr_mat,
                    annot=False,
                    cmap=cmap,
                    norm=norm,
                    vmin=-1,
                    vmax=1,
                    linewidths=0.9,
                    linecolor="#D7DEE5",
                    cbar=True,
                    cbar_kws={"label": "Spearman r", "shrink": 0.78, "pad": 0.02},
                    ax=ax,
                )
                ax.set_xlabel("")
                ax.set_ylabel("Budget Tier Segment")
                ax.set_xticklabels(driver_order, rotation=0)
                ax.set_yticklabels(y_labels, rotation=0)

                # Grey non-significant cells to avoid over-trusting weak signals.
                for i in range(sig_mat.shape[0]):
                    for j in range(sig_mat.shape[1]):
                        if not bool(sig_mat.iat[i, j]):
                            ax.add_patch(
                                Rectangle(
                                    (j, i),
                                    1,
                                    1,
                                    facecolor="#EEF2F5",
                                    edgecolor="#D7DEE5",
                                    linewidth=0.9,
                                    alpha=0.60,
                                    zorder=3,
                                )
                            )
                            ax.text(j + 0.80, i + 0.82, "ns", fontsize=6.8, color="#7A8794", ha="center", va="center", zorder=4)

                # Re-draw annotations on top of de-emphasis patches.
                for i in range(corr_mat.shape[0]):
                    for j in range(corr_mat.shape[1]):
                        ax.text(
                            j + 0.5,
                            i + 0.5,
                            str(annot.iat[i, j]),
                            ha="center",
                            va="center",
                            fontsize=8.4,
                            color="#1F2933",
                            zorder=5,
                            fontweight="semibold" if bool(sig_mat.iat[i, j]) else "normal",
                        )

                # Highlight dominant driver per row.
                dominant_rows = []
                for i, seg in enumerate(ordered_segments):
                    row_vals = corr_mat.loc[seg]
                    if row_vals.notna().any():
                        dom_driver = row_vals.abs().idxmax()
                        j = driver_order.index(dom_driver)
                        ax.add_patch(
                            Rectangle((j + 0.03, i + 0.03), 0.94, 0.94, fill=False, edgecolor="#1F2933", linewidth=2.0, zorder=6)
                        )
                        dom_val = float(corr_mat.loc[seg, dom_driver])
                        dom_sig = bool(sig_mat.loc[seg, dom_driver])
                        dominant_rows.append(f"- {seg}: {dom_driver} ({dom_val:.2f}{'*' if dom_sig else ''})")
                    else:
                        dominant_rows.append(f"- {seg}: No stable signal")

                # Tier separators for strategic grouping.
                if "Low" in ordered_segments and "Mid" in ordered_segments:
                    ax.hlines(ordered_segments.index("Low") + 1, *ax.get_xlim(), colors="#BAC4CE", linewidth=1.2)
                if "Mid" in ordered_segments and "High" in ordered_segments:
                    ax.hlines(ordered_segments.index("Mid") + 1, *ax.get_xlim(), colors="#BAC4CE", linewidth=1.2)

                cbar = hm.collections[0].colorbar
                cbar.set_ticks([0.0, 0.2, 0.4, 0.65])
                cbar.set_ticklabels(["None/Weak", "Weak+", "Moderate+", "Strong+"])

                low_conf = float(corr_mat.loc["Low", "Confidence"]) if ("Low" in corr_mat.index and "Confidence" in corr_mat.columns) else np.nan
                block_conf = float(corr_mat.loc["Blockbuster", "Confidence"]) if ("Blockbuster" in corr_mat.index and "Confidence" in corr_mat.columns) else np.nan
                shift_text = (
                    "Driver Shift Insight\n"
                    f"Confidence: Low {low_conf:.2f} -> Blockbuster {block_conf:.2f}"
                    if pd.notna(low_conf) and pd.notna(block_conf)
                    else "Driver Shift Insight\nConfidence strengthens in higher budget tiers."
                )
                ax_side.text(
                    0.03,
                    0.96,
                    shift_text,
                    ha="left",
                    va="top",
                    fontsize=8.2,
                    color="#2D3742",
                    bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.30"},
                )

                dom_text = "Dominant driver by segment\n" + "\n".join(dominant_rows)
                ax_side.text(
                    0.03,
                    0.69,
                    dom_text,
                    ha="left",
                    va="top",
                    fontsize=7.9,
                    color="#3A4652",
                    bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
                )

                decision_rules = (
                    "Decision Rules\n"
                    "- Micro/Low: cost discipline + selective audience build\n"
                    "- Mid: balanced optimization across budget, rating, confidence\n"
                    "- High/Blockbuster: prioritize confidence-led execution"
                )
                ax_side.text(
                    0.03,
                    0.30,
                    decision_rules,
                    ha="left",
                    va="top",
                    fontsize=7.8,
                    color="#3A4652",
                    bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
                )

                if unknown_n > 0:
                    ax_side.text(
                        0.03,
                        0.10,
                        f"Note: Unknown segment excluded from main view (n={unknown_n}) due incomplete tier attribution.",
                        ha="left",
                        va="top",
                        fontsize=7.2,
                        color=PALETTE["gray"],
                    )

                fig.text(
                    0.012,
                    0.035,
                    "Executive takeaway: Driver structure shifts with scale; confidence becomes the dominant revenue signal in high-budget tiers. * indicates bootstrap 95% CI excludes zero.",
                    ha="left",
                    va="center",
                    fontsize=8.0,
                    color=PALETTE["gray"],
                )

                set_insight_title(
                    ax,
                    "Revenue drivers shift from budget-led to confidence-led as production scale increases",
                    "Significance-aware tier heatmap with sample context translates correlation diagnostics into segment-specific strategy.",
                )
                file_name = "27_segment_relationship_heatmap.png"
                save_figure(fig, charts_dir / file_name)
                _register(
                    manifest_rows,
                    "27",
                    file_name,
                    "Segment driver strategy map",
                    "How do dominant revenue drivers shift across budget tiers, and where should strategy differ?",
                    "Tier-ordered, significance-aware driver map shows confidence strengthening with scale and supports segment-specific execution rules.",
                )

    tail = dist.get("long_tail_concentration", pd.DataFrame()).copy()
    if not movies_filtered.empty:
        metric_cfg = [
            {"col": "revenue_clean", "label": "Revenue"},
            {"col": "profit", "label": "Profit"},
            {"col": "roi", "label": "ROI"},
            {"col": "vote_count_clean", "label": "Votes"},
            {"col": "popularity_clean", "label": "Popularity"},
        ]

        def _gini_nonneg(arr: np.ndarray) -> float:
            x = np.asarray(arr, dtype=float)
            x = x[np.isfinite(x)]
            x = x[x >= 0]
            if x.size == 0 or float(x.sum()) <= 0:
                return float("nan")
            x = np.sort(x)
            n = x.size
            idx = np.arange(1, n + 1, dtype=float)
            return float((2.0 * np.sum(idx * x) / (n * np.sum(x))) - ((n + 1.0) / n))

        def _top_share(arr: np.ndarray, pct: float) -> float:
            x = np.asarray(arr, dtype=float)
            x = x[np.isfinite(x)]
            x = x[x >= 0]
            if x.size == 0:
                return float("nan")
            denom = float(x.sum())
            if denom <= 0:
                return float("nan")
            x = np.sort(x)[::-1]
            k = max(int(np.ceil(x.size * pct)), 1)
            return float(x[:k].sum() / denom * 100.0)

        def _hhi_nonneg(arr: np.ndarray) -> float:
            x = np.asarray(arr, dtype=float)
            x = x[np.isfinite(x)]
            x = x[x >= 0]
            total = float(x.sum())
            if x.size == 0 or total <= 0:
                return float("nan")
            share = x / total
            return float(np.sum(share ** 2) * 10000.0)

        rows = []
        lorenz_input: dict[str, np.ndarray] = {}
        transform_notes: list[str] = []

        for cfg in metric_cfg:
            col = cfg["col"]
            if col not in movies_filtered.columns:
                continue
            raw = pd.to_numeric(movies_filtered[col], errors="coerce").dropna().to_numpy(dtype=float)
            raw = raw[np.isfinite(raw)]
            if raw.size < 30:
                continue

            if col == "roi":
                # Trust fix: heavy-tail control for ROI to avoid distorted concentration shares.
                base = np.clip(raw, 0.0, None)
                p_cap = float(np.nanquantile(base, 0.99)) if np.isfinite(base).any() else 0.0
                base = np.clip(base, 0.0, p_cap)
                base = np.log1p(base)
                transform_notes.append("ROI transformed using log1p on positive ROI after p99 winsorization.")
            elif col == "profit":
                base = np.clip(raw, 0.0, None)
                p_cap = float(np.nanquantile(base, 0.995)) if np.isfinite(base).any() else 0.0
                base = np.clip(base, 0.0, p_cap)
                transform_notes.append("Profit uses positive values with p99.5 winsorization.")
            else:
                base = np.clip(raw, 0.0, None)
                p_cap = float(np.nanquantile(base, 0.995)) if np.isfinite(base).any() else 0.0
                base = np.clip(base, 0.0, p_cap)

            base = base[np.isfinite(base)]
            base = base[base >= 0]
            if base.size < 30 or float(base.sum()) <= 0:
                continue

            top1 = _top_share(base, 0.01)
            top10 = _top_share(base, 0.10)
            gini = _gini_nonneg(base)
            hhi = _hhi_nonneg(base)

            # Robustness check: exclude top 0.1% and compare Top 10% share drift.
            trim_cut = float(np.nanquantile(base, 0.999))
            trimmed = base[base <= trim_cut]
            top10_trim = _top_share(trimmed, 0.10) if trimmed.size >= 20 else float("nan")
            stability_delta = float(top10 - top10_trim) if np.isfinite(top10) and np.isfinite(top10_trim) else float("nan")

            rows.append(
                {
                    "metric_label": cfg["label"],
                    "top1_share": top1,
                    "top10_share": top10,
                    "gini": gini,
                    "hhi": hhi,
                    "n": int(base.size),
                    "base_total": float(base.sum()),
                    "top10_trimmed": top10_trim,
                    "stability_delta": stability_delta,
                }
            )
            lorenz_input[cfg["label"]] = base

        if rows:
            plot_df = pd.DataFrame(rows).sort_values("top10_share", ascending=False).reset_index(drop=True)

            fig = plt.figure(figsize=(14.0, 7.8))
            gs = fig.add_gridspec(2, 2, width_ratios=[5.9, 2.1], height_ratios=[1.0, 1.05])
            ax = fig.add_subplot(gs[:, 0])
            ax_side = fig.add_subplot(gs[0, 1])
            ax_lorenz = fig.add_subplot(gs[1, 1])
            ax_side.set_axis_off()
            fig.subplots_adjust(top=0.81, left=0.09, right=0.98, bottom=0.15, wspace=0.07, hspace=0.15)

            y = np.arange(len(plot_df), dtype=float) * 1.15
            y_top10 = y + 0.20
            y_top1 = y - 0.20
            bars10 = ax.barh(
                y_top10,
                plot_df["top10_share"],
                height=0.32,
                color=PALETTE["blue"],
                alpha=0.90,
                edgecolor="#4E5B68",
                linewidth=0.35,
                label="Top 10% share",
            )
            bars1 = ax.barh(
                y_top1,
                plot_df["top1_share"],
                height=0.24,
                color=PALETTE["orange"],
                alpha=0.92,
                edgecolor="#4E5B68",
                linewidth=0.35,
                label="Top 1% share",
            )

            y_labels = [
                f"{row.metric_label} (n={int(row.n)})"
                for row in plot_df.itertuples()
            ]
            ax.set_yticks(y)
            ax.set_yticklabels(y_labels)
            ax.invert_yaxis()
            ax.set_xlabel("Concentration Share (%)")
            ax.set_ylabel("")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
            x_max = max(float(plot_df["top10_share"].max()) * 1.16, 34.0)
            ax.set_xlim(0, x_max)
            ax.grid(False)
            ax.grid(True, axis="x", which="major", color="#BEC7CF", alpha=0.24, linewidth=0.9)

            # Equality benchmark lines.
            ax.axvline(10.0, color=PALETTE["gray"], linestyle="--", linewidth=1.0, alpha=0.8, zorder=1)
            ax.axvline(1.0, color=PALETTE["gray"], linestyle=":", linewidth=1.0, alpha=0.8, zorder=1)
            ax.text(
                10.3,
                0.995,
                "Equal-share baseline (Top 10%=10%)",
                transform=ax.get_xaxis_transform(),
                ha="left",
                va="top",
                fontsize=7.6,
                color=PALETTE["gray"],
            )
            ax.text(1.2, 0.935, "Top 1%=1%", transform=ax.get_xaxis_transform(), ha="left", va="top", fontsize=7.1, color=PALETTE["gray"])

            for b in bars10:
                v = float(b.get_width())
                ax.text(v + 0.5, b.get_y() + b.get_height() / 2.0, f"{v:.1f}%", ha="left", va="center", fontsize=7.8, color="#2F3B47")
            for b in bars1:
                v = float(b.get_width())
                ax.text(v + 0.35, b.get_y() + b.get_height() / 2.0, f"{v:.1f}%", ha="left", va="center", fontsize=7.3, color="#5A6672")

            ax.text(
                0.995,
                0.015,
                "Blue: Top 10% share | Orange: Top 1% share",
                transform=ax.transAxes,
                ha="right",
                va="bottom",
                fontsize=7.4,
                color="#5C6875",
            )

            # Side panel: compact executive summary (reduced text density).
            metric_rows = []
            for r in plot_df.itertuples():
                metric_rows.append(
                    f"- {r.metric_label}: Top10 {r.top10_share:.1f}% | Top1 {r.top1_share:.1f}% | Gini {r.gini:.2f}"
                )
            risk_text = "Concentration Snapshot\n" + "\n".join(metric_rows[:5])
            ax_side.text(
                0.03,
                0.96,
                risk_text,
                transform=ax_side.transAxes,
                ha="left",
                va="top",
                fontsize=8.0,
                color="#2D3742",
                bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.30"},
            )

            top_metric = str(plot_df.iloc[0]["metric_label"])
            second_metric = str(plot_df.iloc[1]["metric_label"]) if len(plot_df) > 1 else top_metric
            strategy_text = (
                "Decision Implication\n"
                f"- Highest risk: {top_metric}; next: {second_metric}\n"
                "- Use stress-tested capital guardrails."
            )
            ax_side.text(
                0.03,
                0.54,
                strategy_text,
                transform=ax_side.transAxes,
                ha="left",
                va="top",
                fontsize=7.9,
                color="#3A4652",
                bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.30"},
            )

            # Top-1 zoom strip for readability at presentation scale.
            zoom_ax = ax_side.inset_axes([0.03, 0.02, 0.94, 0.19])
            zoom_y = np.arange(len(plot_df), dtype=float)
            zoom_ax.barh(
                zoom_y,
                plot_df["top1_share"],
                color=PALETTE["orange"],
                alpha=0.88,
                height=0.50,
                edgecolor="#7A8794",
                linewidth=0.3,
            )
            zoom_ax.invert_yaxis()
            zoom_ax.set_xlim(0, max(float(plot_df["top1_share"].max()) * 1.20, 8.0))
            zoom_ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
            zoom_ax.set_title("Top 1% Share (Zoom)", loc="left", fontsize=7.6, color="#5A6672", pad=1.5)
            zoom_ax.tick_params(axis="x", labelsize=6.8)
            zoom_ax.set_yticks(zoom_y)
            zoom_ax.set_yticklabels([str(m) for m in plot_df["metric_label"]], fontsize=6.4)
            zoom_ax.grid(True, axis="x", color="#C9D2DA", alpha=0.22, linewidth=0.7)
            for spine in ["top", "right"]:
                zoom_ax.spines[spine].set_visible(False)

            # Dedicated Lorenz panel (larger than inset for readability).
            top_lorenz_metrics = plot_df["metric_label"].head(min(3, len(plot_df))).tolist()
            line_colors = [PALETTE["navy"], PALETTE["teal"], PALETTE["blue"]]
            for metric_name, colr in zip(top_lorenz_metrics, line_colors):
                vals = np.sort(np.asarray(lorenz_input.get(metric_name, np.array([])), dtype=float))
                vals = vals[np.isfinite(vals)]
                vals = vals[vals >= 0]
                if vals.size == 0 or float(vals.sum()) <= 0:
                    continue
                cum_val = np.cumsum(vals) / float(vals.sum())
                cum_pop = np.arange(1, vals.size + 1, dtype=float) / vals.size
                ax_lorenz.plot(cum_pop * 100.0, cum_val * 100.0, color=colr, linewidth=1.8, label=metric_name)
            ax_lorenz.plot([0, 100], [0, 100], color=PALETTE["gray"], linestyle="--", linewidth=1.0, alpha=0.9, label="Equality")
            ax_lorenz.set_title("Lorenz Context (Top Tail-Risk Metrics)", loc="left", fontsize=8.0, color="#5A6672", pad=2.5)
            ax_lorenz.set_xlim(0, 100)
            ax_lorenz.set_ylim(0, 100)
            ax_lorenz.set_xticks([0, 50, 100])
            ax_lorenz.set_yticks([0, 50, 100])
            ax_lorenz.tick_params(axis="both", labelsize=7.2)
            ax_lorenz.grid(True, axis="both", color="#C9D2DA", alpha=0.24, linewidth=0.75)
            ax_lorenz.legend(loc="lower right", fontsize=7.0, frameon=False)

            # Formula and robustness disclosure for trustworthiness.
            robust_vals = plot_df["stability_delta"].dropna()
            robust_med = float(np.nanmedian(np.abs(robust_vals))) if not robust_vals.empty else float("nan")
            transform_note = (
                "Metric base: positive-value contribution mass; Revenue/Votes/Popularity and Profit winsorized at p99.5; "
                "ROI transformed as log1p(positive ROI) after p99 winsorization."
            )
            fig.text(
                0.012,
                0.034,
                "Formula: Top X% share = sum(metric for top X% items ranked by metric) / total metric base. "
                + f"{transform_note} Robustness: median |Top10 share change| after removing top 0.1% = {robust_med:.2f}pp.",
                ha="left",
                va="center",
                fontsize=7.7,
                color=PALETTE["gray"],
            )

            set_insight_title(
                ax,
                "A small top-tail segment captures disproportionate value, with financial metrics showing the highest concentration risk",
                "Top-tail shares, inequality metrics, and Lorenz context provide a defensible concentration-risk diagnostic for strategy selection.",
            )
            file_name = "28_long_tail_concentration.png"
            save_figure(fig, charts_dir / file_name)
            _register(
                manifest_rows,
                "28",
                file_name,
                "Tail concentration risk diagnostics",
                "How dependent is portfolio value creation on a small top-tail segment?",
                "Top 1%/10% concentration, inequality metrics, and distribution context expose structural tail-dependence risk and strategy trade-offs.",
            )
    anomalies = adv.get("structural_anomaly_profile", pd.DataFrame()).copy()
    if not anomalies.empty:
        plot_df = anomalies.copy()
        if "anomaly_short" not in plot_df.columns:
            short_map = {
                "High budget, low return tail": "High Budget / Low Return",
                "Low budget, high return outliers": "Low Budget / High Return",
                "Low confidence, high revenue cases": "Low Confidence / High Revenue",
            }
            plot_df["anomaly_short"] = plot_df["anomaly_type"].map(short_map).fillna(plot_df["anomaly_type"])
        if "orientation" not in plot_df.columns:
            plot_df["orientation"] = np.where(
                plot_df["anomaly_type"].str.lower().str.contains("high return"),
                "Opportunity",
                "Risk",
            )
        if "impact_pct" not in plot_df.columns:
            sign = np.where(plot_df["orientation"].eq("Opportunity"), 1.0, -1.0)
            plot_df["impact_pct"] = sign * pd.to_numeric(plot_df["share_pct"], errors="coerce").fillna(0.0) * 2.5
        if "exposure_pct" not in plot_df.columns:
            plot_df["exposure_pct"] = pd.to_numeric(plot_df["share_pct"], errors="coerce").fillna(0.0)
        if "expected_value_score" not in plot_df.columns:
            plot_df["expected_value_score"] = (
                pd.to_numeric(plot_df["impact_pct"], errors="coerce").fillna(0.0)
                * pd.to_numeric(plot_df["share_pct"], errors="coerce").fillna(0.0)
                / 100.0
            )
        if "low_sample_flag" not in plot_df.columns:
            plot_df["low_sample_flag"] = pd.to_numeric(plot_df.get("movie_count", 0), errors="coerce").fillna(0).astype(int) < 30

        plot_df["share_pct"] = pd.to_numeric(plot_df["share_pct"], errors="coerce").fillna(0.0).clip(lower=0.0)
        plot_df["impact_pct"] = pd.to_numeric(plot_df["impact_pct"], errors="coerce").fillna(0.0)
        plot_df["exposure_pct"] = pd.to_numeric(plot_df["exposure_pct"], errors="coerce").fillna(0.0).clip(lower=0.0)
        plot_df["movie_count"] = pd.to_numeric(plot_df.get("movie_count", 0), errors="coerce").fillna(0).astype(int)
        plot_df["expected_value_score"] = pd.to_numeric(plot_df["expected_value_score"], errors="coerce").fillna(0.0)
        plot_df = plot_df.sort_values("expected_value_score", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)

        fig, (ax, ax_side) = plt.subplots(
            1,
            2,
            figsize=(12.4, 6.6),
            gridspec_kw={"width_ratios": [7.4, 1.6]},
        )
        fig.subplots_adjust(top=0.81, left=0.08, right=0.98, bottom=0.16, wspace=0.04)
        ax_side.set_axis_off()
        ax_side.set_xlim(0, 1)
        ax_side.set_ylim(0, 1)

        x_vals = plot_df["share_pct"].to_numpy(dtype=float)
        y_vals = plot_df["impact_pct"].to_numpy(dtype=float)
        exposure = plot_df["exposure_pct"].to_numpy(dtype=float)
        exp_norm = np.zeros_like(exposure)
        if np.nanmax(exposure) > np.nanmin(exposure):
            exp_norm = (exposure - np.nanmin(exposure)) / (np.nanmax(exposure) - np.nanmin(exposure))
        sizes = 280.0 + exp_norm * 1020.0

        orient_colors = {
            "Opportunity": PALETTE["green"],
            "Risk": PALETTE["red"],
            "Investigate": PALETTE["orange"],
        }
        colors = plot_df["orientation"].map(orient_colors).fillna(PALETTE["gray"])

        freq_thr = float(np.nanmedian(x_vals)) if np.isfinite(x_vals).any() else 1.0
        x_max = max(float(np.nanmax(x_vals)) + max(float(np.nanmax(x_vals)) * 0.14, 0.22), 0.8)
        y_min = min(float(np.nanmin(y_vals)) - max(abs(float(np.nanmin(y_vals))) * 0.28, 0.35), -1.8)
        y_max = max(float(np.nanmax(y_vals)) + max(abs(float(np.nanmax(y_vals))) * 0.16, 0.35), 1.8)

        # Light decision zones to improve data-ink ratio without clutter.
        ax.axhspan(0, y_max, color="#EAF7F0", alpha=0.18, zorder=0)
        ax.axhspan(y_min, 0, color="#FBE8E6", alpha=0.16, zorder=0)
        ax.axvspan(freq_thr, x_max, color="#F6F8FA", alpha=0.55, zorder=0)

        for orientation in ["Opportunity", "Risk", "Investigate"]:
            mask = plot_df["orientation"].eq(orientation)
            if int(mask.sum()) == 0:
                continue
            alpha_vals = np.where(plot_df.loc[mask, "low_sample_flag"], 0.62, 0.90)
            ax.scatter(
                plot_df.loc[mask, "share_pct"],
                plot_df.loc[mask, "impact_pct"],
                s=sizes[mask.to_numpy()],
                c=colors[mask],
                alpha=alpha_vals,
                edgecolors="#2F3B47",
                linewidths=0.9,
                zorder=3,
            )

        ax.axvline(freq_thr, color="#748393", linestyle="--", linewidth=1.2, alpha=0.92, zorder=1)
        ax.axhline(0, color="#748393", linestyle="--", linewidth=1.2, alpha=0.92, zorder=1)
        ax.text(
            freq_thr + max(freq_thr * 0.03, 0.04),
            0.985,
            f"Frequency threshold ({freq_thr:.2f}%)",
            transform=ax.get_xaxis_transform(),
            ha="left",
            va="top",
            fontsize=7.4,
            color="#5D6A76",
        )
        ax.text(
            0.995,
            (0 - y_min) / max(y_max - y_min, 1e-9) + 0.01,
            "Impact baseline (0%)",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=7.4,
            color="#5D6A76",
        )

        ax.set_xlim(0, x_max)
        ax.set_ylim(y_min, y_max)
        ax.grid(False)
        ax.grid(True, axis="y", which="major", color="#C2CBD3", alpha=0.26, linewidth=0.9)
        ax.grid(True, axis="x", which="major", color="#D0D7DE", alpha=0.16, linewidth=0.8)
        ax.set_xlabel("Frequency (% of portfolio)")
        ax.set_ylabel("Signed Impact (% of portfolio base)")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}%"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}%"))

        # Label placements tuned to avoid overlap for clustered low-frequency points.
        label_offsets = {
            "Low Budget / High Return": (8, 8, "left", "bottom"),
            "High Budget / Low Return": (8, -13, "left", "top"),
            "Low Confidence / High Revenue": (8, 9, "left", "bottom"),
        }
        for _, r in plot_df.iterrows():
            lbl = f"{r['anomaly_short']}\n(n={int(r['movie_count'])}, impact {float(r['impact_pct']):+.2f}%)"
            if bool(r["low_sample_flag"]):
                lbl += " [low n]"
            dx, dy, ha, va = label_offsets.get(
                str(r["anomaly_short"]),
                (8, 8 if float(r["impact_pct"]) >= 0 else -10, "left", "bottom" if float(r["impact_pct"]) >= 0 else "top"),
            )
            ax.annotate(
                lbl,
                (float(r["share_pct"]), float(r["impact_pct"])),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha,
                va=va,
                fontsize=7.4,
                color="#1F2933",
                bbox={"facecolor": "white", "edgecolor": "#E4E9EE", "alpha": 0.90, "pad": 0.18},
                zorder=4,
            )

        # Executive side panel: concise, action-first.
        action_map = {"Opportunity": "Exploit", "Risk": "Control", "Investigate": "Investigate"}
        rank_lines = []
        for r in plot_df.itertuples():
            rank_lines.append(
                f"{action_map.get(r.orientation, 'Review')}: {r.anomaly_short}\n"
                f"Freq {r.share_pct:.2f}% | Impact {r.impact_pct:+.2f}% | Exposure {r.exposure_pct:.2f}% | n={int(r.movie_count)}"
            )
        priority_text = "Priority Actions\n" + "\n".join(rank_lines)
        ax_side.text(
            0.03,
            0.96,
            priority_text,
            transform=ax_side.transAxes,
            ha="left",
            va="top",
            fontsize=7.4,
            color="#2D3742",
            bbox={"facecolor": "white", "edgecolor": "#D6DDE3", "boxstyle": "round,pad=0.32"},
        )

        key_text = "Type Key\nOpportunity = Upside\nRisk = Downside\nInvestigate = Validate Signal"
        ax_side.text(
            0.03,
            0.30,
            key_text,
            transform=ax_side.transAxes,
            ha="left",
            va="top",
            fontsize=7.3,
            color="#3A4652",
            bbox={"facecolor": "white", "edgecolor": "#E0E6EC", "boxstyle": "round,pad=0.26"},
        )
        ax_side.text(
            0.03,
            0.05,
            "Bubble size = exposure share.\n[low n] = directional only (n<30).",
            transform=ax_side.transAxes,
            fontsize=7.0,
            color=PALETTE["gray"],
            ha="left",
            va="bottom",
        )

        fig.text(
            0.012,
            0.035,
            "Impact basis: Opportunity = positive profit contribution share; Risk/Investigate = signed capital or revenue exposure share. "
            "Prioritization score = Frequency x Signed Impact.",
            ha="left",
            va="center",
            fontsize=7.6,
            color=PALETTE["gray"],
        )

        set_insight_title(
            ax,
            "A small set of structural segments drives disproportionate upside and downside risk",
            "Impact-frequency prioritization turns anomaly detection into explicit exploit, control, and investigate actions.",
        )
        file_name = "29_structural_anomaly_profile.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "29",
            file_name,
            "Structural anomaly impact-priority matrix",
            "Which anomaly segments should be exploited, controlled, or investigated first based on impact and frequency?",
            "A signed impact-frequency matrix reveals that edge segments govern portfolio upside and downside more than average-case behavior.",
        )

    volatility = trend.get("volatility_regime", pd.DataFrame()).copy()
    if not volatility.empty:
        period_order = ["Pre-1960", "1960-1979", "1980-1999", "2000-2009", "2010+"]
        volatility["period"] = pd.Categorical(volatility["period"], categories=period_order, ordered=True)
        volatility = volatility.sort_values("period").reset_index(drop=True)

        for col in [
            "revenue_growth_volatility_pct",
            "output_growth_volatility_pct",
            "revenue_vol_ci_low",
            "revenue_vol_ci_high",
            "output_vol_ci_low",
            "output_vol_ci_high",
            "period_years_n",
            "revenue_obs_n",
            "output_obs_n",
        ]:
            if col in volatility.columns:
                volatility[col] = pd.to_numeric(volatility[col], errors="coerce")

        if "low_sample_flag" not in volatility.columns:
            volatility["low_sample_flag"] = False
        low_n = volatility["low_sample_flag"].fillna(False).astype(bool).to_numpy()

        x = np.arange(len(volatility), dtype=float)
        rev = volatility["revenue_growth_volatility_pct"].to_numpy(dtype=float)
        out = volatility["output_growth_volatility_pct"].to_numpy(dtype=float)
        rev_ci_low = volatility.get("revenue_vol_ci_low", pd.Series(np.nan, index=volatility.index)).to_numpy(dtype=float)
        rev_ci_high = volatility.get("revenue_vol_ci_high", pd.Series(np.nan, index=volatility.index)).to_numpy(dtype=float)
        out_ci_low = volatility.get("output_vol_ci_low", pd.Series(np.nan, index=volatility.index)).to_numpy(dtype=float)
        out_ci_high = volatility.get("output_vol_ci_high", pd.Series(np.nan, index=volatility.index)).to_numpy(dtype=float)
        rev_n = volatility.get("revenue_obs_n", pd.Series(np.nan, index=volatility.index)).fillna(0).astype(int).to_numpy()
        out_n = volatility.get("output_obs_n", pd.Series(np.nan, index=volatility.index)).fillna(0).astype(int).to_numpy()
        years_n = volatility.get("period_years_n", pd.Series(np.nan, index=volatility.index)).fillna(0).astype(int).to_numpy()
        period_names = volatility["period"].astype(str).tolist()

        fig = plt.figure(figsize=(13.2, 7.6))
        gs = fig.add_gridspec(2, 2, width_ratios=[5.8, 2.0], height_ratios=[1, 1])
        ax_top = fig.add_subplot(gs[0, 0])
        ax_bottom = fig.add_subplot(gs[1, 0], sharex=ax_top)
        ax_side = fig.add_subplot(gs[:, 1])
        ax_side.set_axis_off()
        fig.subplots_adjust(top=0.80, left=0.08, right=0.98, bottom=0.18, hspace=0.22, wspace=0.04)

        def _draw_stability_bands(ax_panel: plt.Axes) -> None:
            ax_panel.axhspan(0, 20, color="#EAF7F0", alpha=0.22, zorder=0)
            ax_panel.axhspan(20, 40, color="#FFF4DE", alpha=0.20, zorder=0)
            ax_panel.axhspan(40, 400, color="#FBE8E6", alpha=0.16, zorder=0)
            ax_panel.axhline(20, color="#6B8F74", linewidth=0.9, linestyle="--", alpha=0.65, zorder=1)
            ax_panel.axhline(40, color="#B98930", linewidth=0.9, linestyle="--", alpha=0.65, zorder=1)

        def _calc_ylim(values: np.ndarray) -> tuple[float, float]:
            finite = values[np.isfinite(values)]
            if finite.size == 0:
                return (0.0, 45.0)
            vmax = float(np.nanmax(finite))
            return (0.0, max(45.0, vmax * 1.16))

        _draw_stability_bands(ax_top)
        _draw_stability_bands(ax_bottom)

        for idx, is_low in enumerate(low_n):
            if is_low:
                ax_top.axvspan(idx - 0.35, idx + 0.35, color="#EEF1F4", alpha=0.48, zorder=0)
                ax_bottom.axvspan(idx - 0.35, idx + 0.35, color="#EEF1F4", alpha=0.48, zorder=0)

        # Revenue panel.
        rev_valid = np.isfinite(rev)
        rev_err_low = np.where(np.isfinite(rev_ci_low) & rev_valid, np.clip(rev - rev_ci_low, a_min=0.0, a_max=None), np.nan)
        rev_err_high = np.where(np.isfinite(rev_ci_high) & rev_valid, np.clip(rev_ci_high - rev, a_min=0.0, a_max=None), np.nan)
        ax_top.plot(x[rev_valid], rev[rev_valid], color=PALETTE["blue"], linewidth=2.3, marker="o", markersize=7.4, zorder=3)
        rev_has_ci = rev_valid & np.isfinite(rev_err_low) & np.isfinite(rev_err_high)
        if rev_has_ci.any():
            ax_top.errorbar(
                x[rev_has_ci],
                rev[rev_has_ci],
                yerr=[rev_err_low[rev_has_ci], rev_err_high[rev_has_ci]],
                fmt="none",
                ecolor="#2F4B66",
                elinewidth=1.0,
                capsize=3,
                alpha=0.88,
                zorder=3,
            )
        for i in range(len(x)):
            if not np.isfinite(rev[i]):
                ax_top.scatter([x[i]], [4.5], marker="x", s=44, color="#7A8794", zorder=4)
                ax_top.text(x[i], 7.0, "no rev YoY", ha="center", va="bottom", fontsize=7.0, color="#6A7682")

        # Output panel.
        out_valid = np.isfinite(out)
        out_err_low = np.where(np.isfinite(out_ci_low) & out_valid, np.clip(out - out_ci_low, a_min=0.0, a_max=None), np.nan)
        out_err_high = np.where(np.isfinite(out_ci_high) & out_valid, np.clip(out_ci_high - out, a_min=0.0, a_max=None), np.nan)
        ax_bottom.plot(x[out_valid], out[out_valid], color=PALETTE["red"], linewidth=2.3, marker="o", markersize=7.4, zorder=3)
        out_has_ci = out_valid & np.isfinite(out_err_low) & np.isfinite(out_err_high)
        if out_has_ci.any():
            ax_bottom.errorbar(
                x[out_has_ci],
                out[out_has_ci],
                yerr=[out_err_low[out_has_ci], out_err_high[out_has_ci]],
                fmt="none",
                ecolor=PALETTE["red"],
                elinewidth=1.0,
                capsize=3,
                alpha=0.88,
                zorder=3,
            )

        # Strategic annotations only (peak + latest), not every point.
        if rev_valid.any():
            rev_peak_idx = int(np.nanargmax(rev))
            ax_top.annotate(
                f"Peak {rev[rev_peak_idx]:.1f}",
                xy=(x[rev_peak_idx], rev[rev_peak_idx]),
                xytext=(x[rev_peak_idx] + 0.05, rev[rev_peak_idx] + 15),
                fontsize=8.0,
                color=PALETTE["blue"],
                arrowprops={"arrowstyle": "-", "color": "#8DA3B7", "lw": 0.9},
            )

        if out_valid.any():
            out_peak_idx = int(np.nanargmax(out))
            ax_bottom.annotate(
                f"Peak {out[out_peak_idx]:.1f}",
                xy=(x[out_peak_idx], out[out_peak_idx]),
                xytext=(x[out_peak_idx] - 0.05, out[out_peak_idx] + 6),
                fontsize=8.0,
                color=PALETTE["red"],
                arrowprops={"arrowstyle": "-", "color": "#D38A82", "lw": 0.9},
            )

        rev_ymin, rev_ymax = _calc_ylim(rev)
        out_ymin, out_ymax = _calc_ylim(out)
        ax_top.set_ylim(rev_ymin, rev_ymax)
        ax_bottom.set_ylim(out_ymin, out_ymax)

        ax_top.set_ylabel("Revenue YoY Volatility\n(Std Dev, %)")
        ax_bottom.set_ylabel("Output YoY Volatility\n(Std Dev, %)")
        ax_bottom.set_xlabel("Historical Regime", labelpad=2)
        ax_bottom.set_xlim(-0.35, len(x) - 0.35)
        ax_top.tick_params(axis="x", labelbottom=False)

        for a in [ax_top, ax_bottom]:
            a.grid(False)
            a.grid(True, axis="y", color="#C2CBD3", alpha=0.28, linewidth=0.9)
            for spine in ["top", "right"]:
                a.spines[spine].set_visible(False)

        period_labels = []
        for i, p in enumerate(period_names):
            suffix = " \u2020" if bool(low_n[i]) else ""
            period_labels.append(f"{p}{suffix}\n(years={int(years_n[i])})")
        ax_bottom.set_xticks(x)
        ax_bottom.set_xticklabels(period_labels)

        # Right-side decision layer.
        if np.isfinite(rev).any():
            rev_idx = int(np.nanargmax(rev))
            rev_peak = f"{period_names[rev_idx]} ({rev[rev_idx]:.1f}%)"
        else:
            rev_peak = "N/A"
        if np.isfinite(out).any():
            out_idx = int(np.nanargmax(out))
            out_peak = f"{period_names[out_idx]} ({out[out_idx]:.1f}%)"
        else:
            out_peak = "N/A"
        latest_idx = len(period_names) - 1
        latest_anchor_vals = [v for v in [rev[latest_idx], out[latest_idx]] if np.isfinite(v)]
        latest_anchor = max(latest_anchor_vals) if latest_anchor_vals else np.nan
        if pd.notna(latest_anchor) and latest_anchor >= 40:
            latest_posture = "Stress-test"
        elif pd.notna(latest_anchor) and latest_anchor >= 20:
            latest_posture = "Guardrail"
        else:
            latest_posture = "Baseline"
        if bool(low_n[latest_idx]):
            latest_posture = "Directional only"
        summary_text = (
            "Executive Signal\n"
            f"- Revenue peak: {rev_peak}\n"
            f"- Output peak: {out_peak}\n"
            f"- Current regime posture: {latest_posture}"
        )
        ax_side.text(
            0.02,
            0.98,
            summary_text,
            transform=ax_side.transAxes,
            ha="left",
            va="top",
            fontsize=7.8,
            color="#33404C",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "edgecolor": "#D3DBE3", "alpha": 0.95},
        )

        planning_rows = []
        mode_colors = {
            "Stress-test plan": "#B03A2E",
            "Guardrail plan": "#B98930",
            "Baseline plan": "#2E8B57",
            "Directional only": "#6A7682",
        }
        for i, p in enumerate(period_names):
            anchor_vals = [v for v in [rev[i], out[i]] if np.isfinite(v)]
            anchor = max(anchor_vals) if anchor_vals else np.nan
            if bool(low_n[i]):
                mode = "Directional only"
            elif pd.notna(anchor) and anchor >= 40:
                mode = "Stress-test plan"
            elif pd.notna(anchor) and anchor >= 20:
                mode = "Guardrail plan"
            else:
                mode = "Baseline plan"
            planning_rows.append((p, mode))
        planning_text = "Recommended Planning Mode"
        ax_side.text(
            0.02,
            0.67,
            planning_text,
            transform=ax_side.transAxes,
            ha="left",
            va="top",
            fontsize=7.7,
            color="#3A4652",
            bbox={"boxstyle": "round,pad=0.26", "facecolor": "white", "edgecolor": "#E0E6EC", "alpha": 0.95},
        )
        y0 = 0.63
        for idx, (p, mode) in enumerate(planning_rows):
            yy = y0 - idx * 0.048
            ax_side.scatter([0.03], [yy], s=26, color=mode_colors.get(mode, "#6A7682"), transform=ax_side.transAxes, zorder=3)
            ax_side.text(
                0.055,
                yy,
                f"{p}: {mode}",
                transform=ax_side.transAxes,
                ha="left",
                va="center",
                fontsize=7.5,
                color="#3A4652",
            )

        min_n = int(np.nanmin(np.where(np.isfinite(np.minimum(rev_n, out_n)), np.minimum(rev_n, out_n), np.nan)))
        low_regimes = [period_names[i] for i, f in enumerate(low_n) if f]
        n_text = (
            "Reliability Note\n"
            f"- Minimum regime n (Rev|Out): {min_n}\n"
            f"- Low-sample regimes: {', '.join(low_regimes) if low_regimes else 'None'}"
        )
        ax_side.text(
            0.02,
            0.34,
            n_text,
            transform=ax_side.transAxes,
            ha="left",
            va="top",
            fontsize=7.4,
            color="#5C6976",
            bbox={"boxstyle": "round,pad=0.24", "facecolor": "#FBFCFD", "edgecolor": "#E5EAF0", "alpha": 0.95},
        )
        ax_side.text(
            0.02,
            0.10,
            "Bands: Stable <20 | Moderate 20-40 | Volatile >40\n\u2020 indicates low-sample, directional-only interpretation.",
            transform=ax_side.transAxes,
            ha="left",
            va="bottom",
            fontsize=7.2,
            color=PALETTE["gray"],
        )

        fig.text(
            0.08,
            0.034,
            "Error bars show approximate 95% CI; trend lines reflect regime-level volatility (not year-by-year paths).",
            ha="left",
            va="center",
            fontsize=7.6,
            color=PALETTE["gray"],
        )

        set_insight_title(
            ax_top,
            "Volatility regimes are structurally different and require regime-specific planning guardrails",
            "Two-panel volatility profile separates revenue and output instability, preserving temporal intuition while adding sample-size and confidence context.",
        )
        file_name = "30_volatility_regime.png"
        save_figure(fig, charts_dir / file_name)
        _register(
            manifest_rows,
            "30",
            file_name,
            "Trend volatility regime profile",
            "How stable are growth dynamics across historical periods?",
            "Volatility context strengthens planning assumptions and risk appetite calibration.",
        )

    manifest_df = pd.DataFrame(manifest_rows).sort_values("chart_id")
    save_chart_manifest(manifest_rows, charts_dir / "chart_manifest.csv")
    return manifest_df


