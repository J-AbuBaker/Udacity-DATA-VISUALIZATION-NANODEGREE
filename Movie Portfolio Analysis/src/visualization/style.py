from __future__ import annotations

import matplotlib.pyplot as plt
import seaborn as sns

PALETTE = {
    "navy": "#0F2C45",
    "blue": "#1F77B4",
    "teal": "#1B9E9A",
    "green": "#2E8B57",
    "amber": "#D98E04",
    "orange": "#E67E22",
    "red": "#C0392B",
    "gray": "#6C757D",
    "light": "#E9ECEF",
}


def apply_style() -> None:
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "figure.dpi": 130,
            "savefig.dpi": 240,
            "axes.titlesize": 15,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 28,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 9,
            "legend.frameon": False,
            "axes.edgecolor": "#DADADA",
            "grid.alpha": 0.17,
            "grid.color": "#BEC7CF",
            "grid.linewidth": 0.9,
            "axes.grid.which": "major",
            "axes.grid.axis": "y",
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.autolayout": False,
        }
    )
