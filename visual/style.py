"""Shared page layout. Page coordinates are 1/100 inch, measured from top left."""
import csv
from pathlib import Path

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
INK, MUTED, GRID = "#f4f8fb", "#bfd1db", "#2b4354"
BG, GOLD, TEAL = "#0b1d2c", "#ffb465", "#58e1ce"
NAMES = ("tracks", "range-test", "range-evidence", "straightness", "leveling",
         "clouds", "timing", "rotation", "forecasts", "cloud-motion", "conclusions")
mpl.rcdefaults()
mpl.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                     "axes.labelcolor": MUTED, "lines.solid_capstyle": "round"})


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def numbers(name):
    return np.genfromtxt(ROOT / name, names=True, dtype=None,
                         delimiter=",", encoding="utf-8")


class Page:
    def __init__(self, index, topic, title, first, second):
        self.index = index
        self.fig = plt.figure(figsize=(10, 11.5), facecolor=BG, dpi=200)
        self.text(50, 40, f"GIMBAL   /   1.1    /    {index:02d}    {topic.upper()}",
                  12, TEAL, True, width=620)
        self.text(950, 40, "Alex Boge   @alexboge", 12, MUTED, True, "right")
        self.text(47, 96, title, 31, INK, True, width=905)
        self.text(50, 148, first, 18, width=900)
        self.text(50, 183, second, 16, MUTED, width=900)
        self.line(214)

    def text(self, x, y, s, size=15, color=INK, bold=False, align="left", width=None):
        label = self.fig.text(x / 1000, 1 - y / 1150, s, size=size,
                              weight="bold" if bold else "normal",
                              ha=align, va="center", color=color)
        if width:
            extent = label.get_window_extent(self.fig.canvas.get_renderer())
            if extent.width > 2 * width:
                label.set_fontsize(size * 2 * width / extent.width)
        return label

    def line(self, y, x1=50, x2=950, color=GRID):
        self.fig.add_artist(Line2D([x1/1000, x2/1000], [1-y/1150]*2, color=color, lw=1.2))

    def axis(self, x, y, w, h):
        ax = self.fig.add_axes([x/1000, 1-(y+h)/1150, w/1000, h/1150], facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, labelcolor=MUTED, labelsize=11)
        ax.set_axisbelow(True)
        ax.grid(True, color=GRID, linewidth=0.7)
        return ax

    def save(self, takeaway, detail, limit, source):
        self.line(980)
        self.text(50, 1016, takeaway, 19, INK, True, width=900)
        self.text(50, 1055, detail, 18, TEAL, True, width=900)
        self.text(50, 1092, limit, 14, MUTED, width=900)
        self.text(50, 1127, "DrestinBlack/gimbal-reconstruction-audit    /    " + source,
                  11, MUTED, width=900)
        name = f"{self.index:02d}-{NAMES[self.index-1]}.png"
        self.fig.savefig(ROOT / "visual" / name, dpi=200)
        plt.close(self.fig)
