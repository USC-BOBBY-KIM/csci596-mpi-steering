"""Draw the two panels of proposal E1 using one axis scale and the proposal font."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets" / "fonts"
INK = "#29332e"
MUTED = "#4d5952"
COMPUTE = "#4c6256"
LOAD = "#bec6bc"
IDLE = "#8a4934"
GRID = "#d8dcd5"
PAPER = "#fdfcf9"
LOAD_TIME = 1.0

for weight in ("regular", "bold"):
    font_manager.fontManager.addfont(FONTS / f"lmsans10-{weight}.otf")

plt.rcParams.update({
    "font.family": font_manager.FontProperties(fname=FONTS / "lmsans10-regular.otf").get_name(),
    "hatch.linewidth": 0.7,
    "axes.unicode_minus": False,
})


def schedule(compute_times, finish, filename, show_wait=False):
    fig = plt.figure(figsize=(4.85, 1.96), facecolor=PAPER)
    ax = fig.add_axes([.123, .16, .831, .765], facecolor=PAPER)
    ax.set_xlim(0, 10.15)
    ax.set_ylim(-.51, 3.98)
    ax.set_xticks(range(0, 11, 2))
    ax.set_yticks([3, 2, 1, 0], ["Rank 1", "Rank 2", "Rank 3", "Rank 4"])
    ax.tick_params(axis="both", labelsize=12.1, colors=MUTED, length=0, pad=5)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=.65)
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#909c91")
    ax.spines["bottom"].set_bounds(0, 10)
    for rank, compute in enumerate(compute_times):
        y = 3 - rank
        work_end = LOAD_TIME + compute
        ax.barh(y, LOAD_TIME, height=.50, color=LOAD, lw=0)
        ax.barh(y, compute, left=LOAD_TIME, height=.50, color=COMPUTE, lw=0)
        if work_end < finish:
            ax.barh(y, finish - work_end, left=work_end, height=.50,
                    facecolor="#f7f0e7", edgecolor=IDLE, lw=.66, hatch="////")
    ax.plot([finish, finish], [-.29, 3.42], color=INK, lw=1.0, zorder=4)
    if show_wait:
        start = LOAD_TIME + compute_times[0]
        ax.plot([start, start, finish, finish], [3.29, 3.50, 3.50, 3.29],
                color=IDLE, lw=.9, clip_on=False)
        ax.text((start + finish) / 2, 3.58, "rank 1 waits", ha="center",
                va="bottom", fontsize=11.9, color=IDLE)
    else:
        ax.annotate(f"finish at {finish:.1f}", xy=(finish, 3.35),
                    xytext=(finish - .35, 3.6), ha="right", va="bottom",
                    fontsize=11.9, color=INK,
                    arrowprops={"arrowstyle": "-", "color": INK, "lw": .85,
                                "shrinkA": 1, "shrinkB": 0,
                                "connectionstyle": "angle,angleA=0,angleB=90,rad=0"})
    fig.savefig(ROOT / "figures" / filename, dpi=240, facecolor=PAPER)
    plt.close(fig)


if __name__ == "__main__":
    schedule([5, 8, 6, 9], 10.0, "static-ranks.png", show_wait=True)
    schedule([7, 7, 7, 7], 8.3, "mpi-ranks.png")
