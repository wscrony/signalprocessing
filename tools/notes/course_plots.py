"""Render the lab's actual default data as print illustrations. Offline only."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.patches import Rectangle

COLORS = {"#000001": "#1954bc", "#000002": "#d55815", "#000003": "#007c68", "#000009": "#8893a9", "#000010": "#435574"}


def panel(fig, grid, data):
    rows = len(data["labels"])
    axes = []
    sub = grid.subgridspec(rows, 1, hspace=0.30)
    for i, label in enumerate(data["labels"]):
        axis = fig.add_subplot(sub[i, 0], sharex=axes[0] if axes else None)
        axes.append(axis)
        if i < rows - 1:
            axis.tick_params(labelbottom=False)
        if data["xlim"] and not data["equal"]:
            axis.set_xlim(*data["xlim"])
        if data["hide_y"]:
            axis.set_yticks([])
        axis.grid(True, color="#e9edf5", linewidth=0.55)
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=3, colors="#384c6a")
        axis.set_ylabel(label, labelpad=5)
        if i == rows - 1:
            axis.set_xlabel(data["xlabel"], labelpad=2)
        if data["equal"]:
            axis.set_aspect("equal", adjustable="box")
        if data["log"]:
            axis.set_yscale("log")
    for shape in data["shapes"]:
        ref = shape.get("yref", "y").split()[0]
        ax = axes[int(ref[1:] or 1) - 1]
        x0, x1, y0, y1 = (shape[key] for key in ("x0", "x1", "y0", "y1"))
        if shape["type"] == "rect":
            if "domain" in shape.get("yref", ""):
                ax.axvspan(x0, x1, color="#d6ede9", zorder=0)
            else:
                ax.add_patch(
                    Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="#f08431", linewidth=1.4, zorder=4)
                )
        elif y0 == y1:
            ax.axhline(y0, color="#586675", lw=0.95, ls="--", zorder=1)
        elif x0 == x1:
            ax.axvline(x0, color="#586675", lw=0.95, ls="--", zorder=1)
    for trace in data["traces"]:
        ax = axes[trace["row"] - 1]
        if trace["mode"] == "image":
            ax.imshow(trace["z"], vmin=0, vmax=trace["zmax"], cmap="gray", interpolation="nearest", aspect="auto")
            continue
        x, y = trace["x"], trace["y"]
        label = trace["name"] or "_"
        c = COLORS.get(trace["color"][:7], "#35445c")
        if "markers" in trace["mode"]:
            symbol = trace["symbol"] or "circle"
            marker = {"diamond": "D", "square": "s", "x": "x", "cross": "+", "triangle-up": "^"}.get(symbol, "o")
            ax.plot(
                x,
                y,
                linestyle="none",
                marker=marker,
                markersize=min(7, trace["size"] * 0.55),
                color=c,
                markerfacecolor="none" if "open" in symbol else c,
                markeredgewidth=1 if marker in ("x", "+") or "open" in symbol else 0.3,
                label=label,
            )
        if "lines" in trace["mode"]:
            ax.plot(
                x,
                y,
                color=c,
                lw=0.8 if not trace["name"] else 1.45,
                drawstyle="steps-post" if trace["step"] else "default",
                ls="--" if trace["dash"] else "-",
                label=label,
            )
    return axes


def draw(plots, path):
    height = max(len(chart["labels"]) for chart in plots)
    fig = plt.figure(figsize=(7.8, 1.98 + 0.33 * (height - 1)))
    grid = fig.add_gridspec(1, len(plots), width_ratios=[0.72 if d["equal"] else 1 for d in plots], wspace=0.32)
    axes = []
    for col, plot in enumerate(plots):
        axes.extend(panel(fig, grid[0, col], plot))
    legend = {}
    for ax in axes:
        handles, names = ax.get_legend_handles_labels()
        legend.update(zip(names, handles))
    if legend:
        fig.legend(
            legend.values(),
            legend.keys(),
            loc="upper center",
            ncol=len(legend),
            frameon=False,
            columnspacing=1.1,
            fontsize=8.6,
            handlelength=1.8,
            handletextpad=0.45,
            borderaxespad=0,
        )
    fig.subplots_adjust(left=0.09, right=0.974, top=0.82 if legend else 0.94, bottom=0.20)
    fig.savefig(path, dpi=190, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


if __name__ == "__main__":
    fontManager.addfont(sys.argv[1])
    plt.rcParams.update(
        {
            "font.family": ["NanumGothic", "DejaVu Sans"],
            "font.size": 8.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#c4cce0",
            "axes.unicode_minus": False,
        }
    )
    for source in map(Path, sys.argv[2:]):
        draw(json.loads(source.read_text()), source.with_suffix(".png"))
