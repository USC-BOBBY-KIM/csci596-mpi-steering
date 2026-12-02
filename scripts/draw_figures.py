"""Redraw the three presentation figures. Run with Python and Matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches

OUT = Path(__file__).resolve().parents[1] / "figures"
PAPER = "#fcfbf7"
INK = "#202825"
MUTED = "#4e5c54"
RULE = "#b7bfb4"
GREEN = "#53685b"
LIGHT = "#b7c6b9"
RED = "#863d32"
ROSE = "#eddbd1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "hatch.linewidth": 0.7,
    "axes.unicode_minus": False,
    "savefig.facecolor": PAPER,
})


def drawing(width, height):
    fig = plt.figure(figsize=(width, height), facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=PAPER)
    ax.set(xlim=(0, width), ylim=(0, height))
    ax.set_axis_off()
    return fig, ax


def export(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / name, dpi=200, facecolor=PAPER)
    plt.close(fig)


def pairings():
    fig, ax = drawing(5.9, 3.04)
    cell = 0.232
    top = 2.41
    coords = [(3, 0.32), (8, 3.1)]
    for count, left in coords:
        ax.text(left, 2.84, f"{count} languages", size=13.3, weight="bold", color=INK)
        ax.text(left, 2.58, f"{count ** 2} ordered pairs", size=10.3, color=MUTED)
        for row in range(count):
            for col in range(count):
                color = GREEN if row < 3 and col < 3 else ROSE
                border = GREEN if row < 3 and col < 3 else "#a77766"
                ax.add_patch(patches.Rectangle(
                    (left + col * cell, top - (row + 1) * cell),
                    cell - .04, cell - .04, facecolor=color, edgecolor=border, linewidth=.55,
                ))
    ax.annotate("", xy=(2.74, 1.75), xytext=(1.37, 1.75),
                arrowprops={"arrowstyle": "-|>", "color": MUTED, "lw": 1.1, "mutation_scale": 12})
    ax.text(2.055, 1.89, "+5 languages", size=8.9, color=MUTED, ha="center")
    ax.text(.32, .87, "One row per source,\none column per target.", size=9.9,
            linespacing=1.5, color=MUTED, va="top")
    ax.add_patch(patches.Rectangle((3.10, .17), .15, .15, facecolor=ROSE,
                                   edgecolor="#a77766", linewidth=.65))
    ax.text(3.35, .175, "55 additional pairs", size=9.7, va="baseline", color=INK)
    export(fig, "language-pairs.png")


def protocol():
    fig, ax = drawing(5.9, 3.12)
    left, right = .99, 4.92
    for x, title, role in [(left, "MPI rank 0", "CPU · queue + writer"),
                           (right, "Worker rank", "one GPU")]:
        ax.text(x, 2.90, title, weight="bold", size=13, color=INK, ha="center")
        ax.text(x, 2.66, role, size=9.6, color=MUTED, ha="center")
        ax.plot([x, x], [.19, 2.47], color=RULE, linestyle=(0, (3, 3)), lw=1, zorder=0)
    def message(y, sender, recipient, label):
        ax.annotate("", xy=(recipient, y), xytext=(sender, y),
                    arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.35,
                                "shrinkA": 1, "shrinkB": 1, "mutation_scale": 13})
        ax.plot(sender, y, ".", color=INK, markersize=7)
        ax.text((left + right) / 2, y + .09, label, ha="center", va="bottom", size=11, color=INK)
    message(2.20, right, left, "Request work")
    message(1.65, left, right, "Send a batch of k prompts")
    ax.add_patch(patches.Rectangle((right - .047, .94), .094, .55,
                                   facecolor=GREEN, edgecolor=GREEN, linewidth=.5))
    ax.text(right - .15, 1.19, "Generate responses", color=GREEN,
            ha="right", va="center", size=10.5, style="italic")
    message(.67, right, left, "Return results")
    ax.plot(left, .26, "s", markersize=5.8, color=RED)
    ax.text(left + .15, .26, "Write results once", va="center", size=10, color=RED)
    export(fig, "mpi-exchange.png")


def timing(width, height, name):
    fig = plt.figure(figsize=(width, height), facecolor=PAPER)
    ax = fig.add_axes([.105, .165, .85, .76], facecolor=PAPER)
    static = [5, 8, 6, 9]
    dynamic = [7, 7, 7, 7]
    load = 1
    ax.set_xlim(0, 10.18)
    ax.set_ylim(-.65, 9)
    ax.set_xticks(range(0, 11, 2))
    ax.tick_params(axis="x", colors=MUTED, labelsize=11, length=3, pad=4)
    for side in ["left", "right", "top"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.spines["bottom"].set_bounds(0, 10)
    ax.set_yticks([])
    for x in range(0, 11, 2):
        ax.axvline(x, color="#dce0d7", lw=.7, zorder=0)
    groups = [(static, 10., 7.3, "Static SLURM"), (dynamic, 8.3, 2.65, "Dynamic MPI")]
    for compute_times, finish, top, title in groups:
        ax.text(.02, top + .98, title, size=12.5, weight="bold", color=INK)
        ax.text(finish, top + .98, f"finish {finish:.1f}", ha="right", size=11.2,
                weight="bold", color=RED)
        ax.plot([finish, finish], [top - 2.75, top + .75], color=RED, lw=1.35, zorder=4)
        for i, compute in enumerate(compute_times):
            y = top - .85 * i
            ax.text(-.17, y, f"r{i + 1}", color=MUTED, va="center", ha="right", size=10)
            ax.barh(y, load, height=.56, left=0, color=LIGHT, linewidth=0, zorder=2)
            ax.barh(y, compute, height=.56, left=load, color=GREEN, linewidth=0, zorder=2)
            idle = finish - load - compute
            if idle > 0:
                ax.barh(y, idle, height=.56, left=load + compute, color=ROSE,
                        edgecolor=RED, linewidth=.6, hatch="////", zorder=3)
    ax.set_xlabel("Elapsed time (arbitrary units)", color=MUTED, fontsize=10.5, labelpad=6)
    export(fig, name)


if __name__ == "__main__":
    pairings()
    protocol()
    timing(7.25, 3.28, "schedule-trace.png")
    timing(4.35, 3.28, "schedule-trace-small.png")
