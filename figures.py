"""Render the local SVG figures from the measured coordinates and run statistics."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from analyze import ARRANGEMENTS, TM, TM6_END, WINDOWS, mask, summarize

COLORS = {"inactive": "#167d88", "active": "#b6492c"}
INK = "#162532"
PAPER = "#fffefa"
ARRANGEMENT_NAMES = {"label1": "Atto647N at 225", "label2": "Alexa488 at 225"}


def save(fig, path):
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    # Matplotlib leaves spaces at the ends of lines inside vector paths.
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")


def receptor(path, resids, coordinates):
    """Side view with the average helix axis vertical and TM3 facing TM6."""
    helix_axes = []
    for index, (low, high) in enumerate(TM):
        start, end = coordinates[np.searchsorted(resids, [low, high])]
        direction = start - end if index % 2 == 0 else end - start
        helix_axes.append(direction / np.linalg.norm(direction))
    up = np.mean(helix_axes, axis=0)
    up /= np.linalg.norm(up)
    marker_index = {resid: np.searchsorted(resids, resid) for resid in (102, 225, 228, 310)}
    right = coordinates[marker_index[228]] - coordinates[marker_index[102]]
    right -= up * (right @ up)
    right /= np.linalg.norm(right)
    core = coordinates[mask(resids, TM)].mean(axis=0)
    projection = (coordinates - core) @ np.column_stack((right, up))

    fig, ax = plt.subplots(figsize=(7.0, 5.2), layout="constrained")
    ax.set_aspect("equal")
    ax.axhspan(-13, 13, color="#edf3f5", zorder=0)
    lo, hi = projection.min(axis=0), projection.max(axis=0)
    ax.set(xlim=(min(lo[0] - 10, -39), max(hi[0] + 14, 35)),
           ylim=(min(lo[1] - 6, -33), max(hi[1] + 8, 30)))
    for level in (-13, 13):
        ax.axhline(level, color="#9aabb6", ls=(0, (4, 4)), lw=0.9, zorder=0)
    for trace in np.split(projection, np.flatnonzero(np.diff(resids) != 1) + 1):
        ax.plot(*trace.T, color="#879aa7", lw=2.15, alpha=.75, zorder=1)
    for index, interval in enumerate(TM, start=1):
        trace = projection[mask(resids, (interval,))]
        color = {3: "#167d88", 6: "#b6492c"}.get(index, "#657c8c")
        ax.plot(*trace.T, color=PAPER, lw=8.0, solid_capstyle="round", zorder=2)
        ax.plot(*trace.T, color=color, lw=6.0, solid_capstyle="round", zorder=3)

    tm6_tip = projection[mask(resids, (TM6_END,))]
    ax.plot(*tm6_tip.T, color="#88321f", lw=6.0, solid_capstyle="round", zorder=4)
    markers = {r: projection[i] for r, i in marker_index.items()}
    for first, second, color in ((102, 228, "#405662"), (225, 310, "#75538b")):
        ax.plot(*np.array([markers[first], markers[second]]).T, ls="--", lw=1.6,
                color=color, zorder=4)
    labels = {
        102: ("R102 · TM3", (-30, -9), "#0b6570"),
        228: ("E228 · TM6", (-28, -26), "#953720"),
        225: ("L225C tag site", (30, -24), "#634578"),
        310: ("Q310C tag site", (30, -6), "#634578"),
    }
    for resid, (label, anchor, color) in labels.items():
        xy = markers[resid]
        ax.scatter(*xy, s=48, c=color, edgecolors=PAPER, linewidths=1.1, zorder=5)
        ax.annotate(label, xy=xy, xytext=anchor, ha="center", va="center",
                    color=color, fontsize=10, weight="bold",
                    bbox=dict(boxstyle="round,pad=.23", fc=PAPER, ec="none", alpha=.98),
                    arrowprops=dict(arrowstyle="-", color=color, lw=1.0, shrinkB=5), zorder=6)
    ax.text(.025, .96, "Extracellular", transform=ax.transAxes, color=INK, fontsize=10, va="top")
    ax.text(.025, .21, "Cytoplasmic", transform=ax.transAxes, color=INK, fontsize=10, va="bottom")
    ax.set_axis_off()
    save(fig, path)


def distance_traces(path, records, mobile=False):
    if mobile:
        fig, stacked = plt.subplots(4, 1, figsize=(3.8, 9.5), sharex=True, layout="constrained")
        stacked[2].sharey(stacked[0])
        stacked[3].sharey(stacked[1])
        axes = stacked.reshape(2, 2).T
    else:
        fig, axes = plt.subplots(2, 2, figsize=(8.4, 5.4), sharex=True, sharey="row", layout="constrained")
    for column, arrangement in enumerate(ARRANGEMENTS):
        axes[0, column].set_title(ARRANGEMENT_NAMES[arrangement], loc="left")
        for label, state, run, time, values in records:
            if label != arrangement:
                continue
            color = COLORS[state]
            style = ("-", "--", ":")[run - 1]
            for row, ax in enumerate(axes[:, column]):
                ax.plot(time.reshape(-1, 25).mean(axis=1), values[:, row].reshape(-1, 25).mean(axis=1),
                        color=color, ls=style, lw=1.45, alpha=.88)
        axes[1, column].set_xlabel("Saved frame index")
        if mobile:
            axes[1, column].tick_params(labelbottom=True)
            axes[0, column].set_ylabel("R102–E228 (Å)")
            axes[1, column].set_ylabel("225–310 (Å)")
            axes[1, column].set_xticks((0, 250, 500, 750, 999))
    for ax in axes.flat:
        ax.axvline(499.5, color="#b7c2c8", lw=.8, zorder=0)
    axes[0, 0].set_ylabel("R102–E228 (Å)")
    axes[1, 0].set_ylabel("225–310 (Å)")
    handles = [Line2D([], [], color=color, lw=2, label=f"{state.title()}-like")
               for state, color in COLORS.items()]
    handles.extend(Line2D([], [], color=INK, lw=1.4, ls=style, label=f"Run {run}")
                   for run, style in enumerate(("-", "--", ":"), start=1))
    fig.legend(handles=handles, loc="outside lower center", ncol=3 if mobile else 5, frameon=False)
    save(fig, path)


def sensitivity_chart(path, records, mobile=False):
    _, _, rows = summarize(records)
    means = {(row["arrangement"], row["state"], row["metric"], row["window"]): row["mean"] for row in rows}
    categories = [
        ("r102_e228", "R102–E228 distance"),
        ("c225_c310", "Label-site distance"),
        ("tm6_rmsd_tm", "TM6 RMSD, seven-helix fit"),
        ("tm6_rmsd_alt", "TM6 RMSD, core fit"),
    ]
    if mobile:
        categories = [
            ("r102_e228", "R102–E228"),
            ("c225_c310", "Label sites"),
            ("tm6_rmsd_tm", "TM6 RMSD\n7-helix fit"),
            ("tm6_rmsd_alt", "TM6 RMSD\nCore fit"),
        ]
        fig, axes = plt.subplots(2, 1, figsize=(3.8, 6.0), sharex=True, sharey=True, layout="constrained")
    else:
        fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4), sharex=True, sharey=True, layout="constrained")
    chart_styles = [("#332f5b", "o", -.19, "Full run"), ("#477688", "s", 0, "First half"),
                    ("#9b541e", "^", .19, "Second half")]
    for ax, arrangement in zip(axes, ARRANGEMENTS, strict=True):
        for index, (metric, _) in enumerate(categories):
            for window, (color, marker, offset, label) in zip(WINDOWS, chart_styles, strict=True):
                delta = means[arrangement, "active", metric, window] - means[arrangement, "inactive", metric, window]
                ax.scatter(delta, index + offset, color=color, marker=marker, s=42, zorder=3,
                           label=label if index == 0 else None)
        ax.set_title(ARRANGEMENT_NAMES[arrangement], loc="left")
        ax.set_xlabel("Active-like minus inactive-like (Å)")
        if mobile:
            ax.tick_params(labelbottom=True)
            ax.set_xticks((0, 3, 6, 9, 12))
            ax.set_xlim(-0.25, 12.6)
        else:
            ax.set_xlim(0, 12)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dce3e6")
    axes[0].set_yticks(range(len(categories)), [label for _, label in categories])
    axes[0].invert_yaxis()
    handles, labels = axes[0].get_legend_handles_labels()
    legend_spacing = {"columnspacing": 1.0, "handletextpad": 0.5} if mobile else {}
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False, **legend_spacing)
    save(fig, path)


def render(output, resids, reference, records):
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "svg.hashsalt": "a2a-receptor-project", "svg.fonttype": "none",
        "figure.facecolor": PAPER, "axes.facecolor": PAPER, "font.family": "DejaVu Sans",
        "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11,
        "axes.titleweight": "bold", "font.size": 10,
    })
    receptor(output / "receptor.svg", resids, reference)
    distance_traces(output / "distances.svg", records)
    sensitivity_chart(output / "sensitivity.svg", records)
    with plt.rc_context({"font.size": 11, "axes.titlesize": 12}):
        distance_traces(output / "distances-mobile.svg", records, mobile=True)
        sensitivity_chart(output / "sensitivity-mobile.svg", records, mobile=True)
