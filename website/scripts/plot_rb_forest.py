"""Draw the R_b plot shown on the project page and on the NeurIPS poster.

The plot shows the same rows as the paper's R_b figure
(scripts/paper_figures.py, _plot_builder_rb_forest): the total-byte R_b of each
builder over all-correct runs, with 95% bootstrap intervals, for high-effort and
low-effort agents. Next to each panel, a column counts the finder-task pairs
with an all-correct run, out of 12. That column sits outside the plot area so
that the counts are not read as values on the R_b axis.

Run from the repository root:

    uv run --extra paper python website/scripts/plot_rb_forest.py --font-dir DIR

DIR holds IBM Plex Sans as TTF files (IBMPlexSans-Regular.ttf,
IBMPlexSans-SemiBold.ttf, IBMPlexSans-Italic.ttf), the typeface of the poster.
Without --font-dir the plot uses matplotlib's default sans-serif typeface. The
SVG stores text as outlines, so it does not need the font to display.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "runs_release/reports/artifact_conformance_consensus/impact/conditioned_builder_scores.csv"
OUTPUT = ROOT / "website/src/assets/fig_builder_rb_forest_poster.svg"

# Builders in model order, the same order in both panels.
BUILDERS = [
    ("codex_gpt5_5", "GPT-5.5"),
    ("codex_gpt5_4_mini", "GPT-5.4-mini"),
    ("claude_code_opus_4_7", "Opus 4.7"),
    ("claude_code_sonnet_4_6", "Sonnet 4.6"),
    ("claude_code_mimo_v2_5_pro", "MiMo 2.5 Pro"),
    ("claude_code_mimo_v2_5", "MiMo 2.5"),
]
PANELS = [
    ("high_effort", "high", "High-effort builders and finders"),
    ("low_effort", "low", "Low-effort builders and finders"),
]
FAMILY_COLORS = {"codex": "#2563eb", "claude": "#c2410c", "mimo": "#047857"}
TITLE = "#111827"
LABEL = "#334155"
MUTED = "#4b5563"
GRID = "#e5e7eb"
SPINE = "#d1d5db"

# Figure layout in inches. The figure keeps the aspect ratio of the poster slot.
FIG_W, FIG_H = 10.9, 5.54
LEFT, BOTTOM, TOP = 1.95, 0.78, 1.02
AXES_W = 3.2
COUNT_W = 1.0  # width of the count column to the right of each panel
GAP = 0.4  # space between the first count column and the second panel
X_MIN, X_MAX = 0.95, 2.35
X_TICKS = [1.0, 1.25, 1.5, 1.75, 2.0, 2.25]


def load_rows(source: Path) -> pd.DataFrame:
    df = pd.read_csv(source)
    df = df[
        (df["primary_panel"] == 1)
        & (df["gate"] == "perfect_run")
        & (df["metric"] == "total_bytes")
        & (df["panel_id"].isin([panel_id for panel_id, _, _ in PANELS]))
    ]
    expected = len(BUILDERS) * len(PANELS)
    if len(df) != expected:
        raise SystemExit(f"expected {expected} rows in {source}, found {len(df)}")
    return df.set_index(["panel_id", "builder_id"])


def fonts(font_dir: Path | None) -> dict[str, FontProperties]:
    if font_dir is None:
        return {
            "regular": FontProperties(family="sans-serif"),
            "semibold": FontProperties(family="sans-serif", weight="semibold"),
        }
    files = {
        "regular": font_dir / "IBMPlexSans-Regular.ttf",
        "semibold": font_dir / "IBMPlexSans-SemiBold.ttf",
        "italic": font_dir / "IBMPlexSans-Italic.ttf",
    }
    for path in files.values():
        if not path.is_file():
            raise SystemExit(f"missing font file: {path}")
        font_manager.fontManager.addfont(str(path))
    family = FontProperties(fname=files["regular"]).get_name()
    plt.rcParams.update(
        {
            "font.family": family,
            "mathtext.fontset": "custom",
            "mathtext.rm": family,
            "mathtext.it": f"{family}:italic",
        }
    )
    return {name: FontProperties(fname=path) for name, path in files.items() if name != "italic"}


def draw(df: pd.DataFrame, font: dict[str, FontProperties]) -> plt.Figure:
    plt.rcParams.update({"svg.hashsalt": "build-and-find-rb-forest", "svg.fonttype": "path"})
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    axes_h = FIG_H - BOTTOM - TOP
    for index, (panel_id, effort, title) in enumerate(PANELS):
        x0 = LEFT + index * (AXES_W + COUNT_W + GAP)
        ax = fig.add_axes((x0 / FIG_W, BOTTOM / FIG_H, AXES_W / FIG_W, axes_h / FIG_H))

        for row, (base, _) in enumerate(BUILDERS):
            record = df.loc[(panel_id, f"{base}_{effort}")]
            color = FAMILY_COLORS[record["family"]]
            ax.hlines(row, record["ci95_low"], record["ci95_high"], color=color, linewidth=4, zorder=2)
            ax.plot(
                record["score"],
                row,
                marker="o",
                markersize=13,
                markerfacecolor="white",
                markeredgecolor=color,
                markeredgewidth=3.2,
                zorder=3,
            )

        ax.set_xlim(X_MIN, X_MAX)
        ax.set_ylim(len(BUILDERS) - 0.5, -0.5)
        ax.set_xticks(X_TICKS, [f"{tick:.2f}" for tick in X_TICKS])
        ax.set_yticks(range(len(BUILDERS)), [label for _, label in BUILDERS] if index == 0 else [])
        ax.tick_params(axis="x", labelsize=13, labelcolor=MUTED, color=SPINE, length=4, pad=6)
        ax.tick_params(axis="y", labelsize=15, labelcolor=LABEL, length=0, pad=12)
        ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(SPINE)
        ax.spines["bottom"].set_linewidth(1.2)
        ax.set_xlabel(r"$R_{\mathrm{b}}$  (1 = least reading)", fontsize=15, color=LABEL, labelpad=8)
        if index == 0:
            ax.set_ylabel("Builder", fontproperties=font["semibold"], fontsize=15, color=TITLE, labelpad=14)

        # The panel title spans the plot and its count column; the column
        # header sits below it, directly above the counts.
        fig.text(
            (x0 + (AXES_W + COUNT_W) / 2) / FIG_W,
            (BOTTOM + axes_h + 0.56) / FIG_H,
            title,
            ha="center",
            va="bottom",
            fontproperties=font["semibold"],
            fontsize=16,
            color=TITLE,
        )
        count_x = (x0 + AXES_W + COUNT_W / 2) / FIG_W
        fig.text(
            count_x,
            (BOTTOM + axes_h + 0.06) / FIG_H,
            "All-correct\npairs",
            ha="center",
            va="bottom",
            multialignment="center",
            linespacing=1.15,
            fontproperties=font["semibold"],
            fontsize=13,
            color=MUTED,
        )
        to_count = blended_transform_factory(fig.transFigure, ax.transData)
        for row, (base, _) in enumerate(BUILDERS):
            record = df.loc[(panel_id, f"{base}_{effort}")]
            ax.text(
                count_x,
                row,
                f"{int(record['n_cells'])}/{int(record['max_cells'])}",
                transform=to_count,
                ha="center",
                va="center",
                fontsize=14,
                color=LABEL,
                clip_on=False,
            )
    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--font-dir", type=Path, help="folder with IBM Plex Sans TTF files")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    font = fonts(args.font_dir)
    fig = draw(load_rows(args.source), font)
    fig.savefig(args.output, format="svg", metadata={"Date": None})
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
