from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import pandas as pd


def save_figure(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Reserve consistent headroom so insight titles/subtitles never collide with plot area.
    if not bool(getattr(fig, "_skip_tight_layout", False)):
        rect = getattr(fig, "_tight_layout_rect", (0.0, 0.0, 1.0, 0.86))
        pad = float(getattr(fig, "_tight_layout_pad", 1.2))
        fig.tight_layout(rect=rect, pad=pad)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return path


def save_chart_manifest(rows: Iterable[dict], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest = pd.DataFrame(list(rows))
    manifest.to_csv(path, index=False)
    return path
