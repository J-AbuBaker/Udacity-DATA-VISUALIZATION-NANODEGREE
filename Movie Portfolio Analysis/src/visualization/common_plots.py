from __future__ import annotations

import textwrap

import matplotlib.ticker as mtick
from matplotlib.axes import Axes

from src.visualization.style import PALETTE


_LABEL_MAP = {
    "roi": "ROI",
    "pct": "Percent",
    "avg": "Average",
    "std": "Standard Deviation",
    "p25": "25th Percentile",
    "p50": "Median",
    "p75": "75th Percentile",
    "p95": "95th Percentile",
    "p05": "5th Percentile",
    "vote": "Vote",
    "votes": "Votes",
    "id": "ID",
    "yoy": "Year over Year",
    "hhi": "HHI",
}


def to_business_label(value: str) -> str:
    raw = str(value).replace("_", " ").replace("-", " ").strip()
    parts = [p for p in raw.split() if p]
    normalized = []
    for part in parts:
        lower = part.lower()
        normalized.append(_LABEL_MAP.get(lower, part.title()))
    return " ".join(normalized)


def wrapped_label(value: str, width: int = 26) -> str:
    return "\n".join(textwrap.wrap(to_business_label(value), width=width))


def set_insight_title(ax, title: str, subtitle: str | None = None) -> None:
    title_clean = str(title).strip()
    title_text = "\n".join(textwrap.wrap(title_clean, width=74))
    title_lines = max(1, title_text.count("\n") + 1)
    title_len = len(title_clean)
    if title_len > 90:
        title_size = 12.0
    elif title_len > 70:
        title_size = 12.8
    else:
        title_size = 13.6
    title_pad = 42 + (title_lines - 1) * 12
    ax.set_title(title_text, loc="left", pad=title_pad, y=1.0, fontsize=title_size, fontweight="semibold")
    if subtitle:
        subtitle_text = "\n".join(textwrap.wrap(str(subtitle).strip(), width=94))
        ax.annotate(
            subtitle_text,
            xy=(0.0, 1.0),
            xycoords="axes fraction",
            xytext=(0, 11),
            textcoords="offset points",
            fontsize=9.0,
            color=PALETTE["gray"],
            va="bottom",
            ha="left",
            annotation_clip=False,
        )


def set_professional_legend(
    ax: Axes,
    *,
    loc: str = "upper left",
    title: str | None = None,
    ncols: int = 1,
    outside: bool = False,
    bbox_to_anchor: tuple[float, float] | None = None,
    handles=None,
    labels=None,
):
    if outside and bbox_to_anchor is None:
        bbox_to_anchor = (1.01, 1.0)

    legend_kwargs = {
        "loc": loc,
        "title": to_business_label(title) if title else None,
        "ncols": ncols,
        "frameon": True,
        "fancybox": False,
        "framealpha": 0.96,
        "facecolor": "white",
        "edgecolor": "#D6DDE3",
        "borderpad": 0.38,
        "labelspacing": 0.35,
        "handletextpad": 0.55,
        "columnspacing": 0.8,
        "bbox_to_anchor": bbox_to_anchor,
    }
    if handles is not None:
        legend_kwargs["handles"] = handles
    if labels is not None:
        legend_kwargs["labels"] = labels
    legend = ax.legend(**legend_kwargs)
    if legend:
        legend.get_title().set_fontsize(9)
        legend.get_title().set_fontweight("semibold")
        for text in legend.get_texts():
            text.set_fontsize(9)
    return legend


def currency_formatter(axis, decimals: int = 1, compact: bool = True) -> None:
    def _fmt(value: float, _: int) -> str:
        abs_value = abs(value)
        sign = "-" if value < 0 else ""
        if compact:
            if abs_value >= 1_000_000_000:
                return f"{sign}${abs_value/1_000_000_000:.{decimals}f}B"
            if abs_value >= 1_000_000:
                return f"{sign}${abs_value/1_000_000:.{decimals}f}M"
            if abs_value >= 1_000:
                return f"{sign}${abs_value/1_000:.{decimals}f}K"
            return f"{sign}${abs_value:.0f}"
        return f"{value:,.0f}"

    axis.set_major_formatter(mtick.FuncFormatter(_fmt))


def pct_formatter(axis, decimals: int = 0) -> None:
    axis.set_major_formatter(mtick.PercentFormatter(decimals=decimals))
