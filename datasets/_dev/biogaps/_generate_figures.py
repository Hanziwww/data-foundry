"""Generate minimalist Nature Methods-style figures for the BioGAPs x Data Foundry v2 portfolio.

All numbers are computed programmatically from committed repository artifacts under
``datasets/_dev/biogaps/``, ``datasets/_dev/tabarena-v0pt2/``, and ``curation/records/``.
Zero external or machine-local paths are referenced.

Outputs (under ``datasets/_dev/biogaps/figures/``):
  - ``fig1_n_vs_p_landscape.{png,svg}`` (300 DPI + editable SVG)
  - ``fig2_portfolio_disposition.{png,svg}`` (300 DPI + editable SVG)
  - ``fig3_sanitization_deltas.{png,svg}`` (300 DPI + editable SVG)
"""

from __future__ import annotations

# ruff: noqa: INP001
import json
import re
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib import gridspec
from matplotlib.lines import Line2D

from data_foundry.curation import review as rv

# ---------------------------------------------------------------------------
# Repository-relative paths (strictly inside the data-foundry checkout)
# ---------------------------------------------------------------------------
BIOGAPS_DIR = Path(__file__).resolve().parent
REPO_ROOT = BIOGAPS_DIR.parents[2]
RECORDS_DIR = REPO_ROOT / "curation" / "records"
RECONCILIATION_JSON = BIOGAPS_DIR / "RECONCILIATION_MATRIX.json"
FIGURES_DIR = BIOGAPS_DIR / "figures"

OUT_FIG1_PNG = FIGURES_DIR / "fig1_n_vs_p_landscape.png"
OUT_FIG1_SVG = FIGURES_DIR / "fig1_n_vs_p_landscape.svg"
OUT_FIG2_PNG = FIGURES_DIR / "fig2_portfolio_disposition.png"
OUT_FIG2_SVG = FIGURES_DIR / "fig2_portfolio_disposition.svg"
OUT_FIG3_PNG = FIGURES_DIR / "fig3_sanitization_deltas.png"
OUT_FIG3_SVG = FIGURES_DIR / "fig3_sanitization_deltas.svg"

DPI = 300

# ---------------------------------------------------------------------------
# Restrained 5-hue Nature / Okabe-Ito scientific palette
# ---------------------------------------------------------------------------
FAMILY_SPEC: list[tuple[str, str, str]] = [
    ("F1", "F1  Clinical", "#2B5C8F"),
    ("F2", "F2  Bulk molecular", "#C85A32"),
    ("F3", "F3  Single-cell", "#2A8C82"),
    ("F4", "F4  Molecules & drugs", "#7A5195"),
    ("F5", "F5  Genome elements", "#B58900"),
]
FAMILY_ORDER = [k for k, _, _ in FAMILY_SPEC]
FAMILY_COLORS = {k: c for k, _, c in FAMILY_SPEC}
FAMILY_SHORT = {
    "F1": "F1",
    "F2": "F2",
    "F3": "F3",
    "F4": "F4",
    "F5": "F5",
    "DIST": "Dist.",
}

SPLIT_MARKERS: list[tuple[str, str, str, float]] = [
    ("iid", "IID", "o", 26.0),
    ("grouped_non_iid", "Grouped", "^", 30.0),
    ("temporal_non_iid", "Temporal", "s", 24.0),
]
SPLIT_MARKER_MAP = {k: (m, sz) for k, _, m, sz in SPLIT_MARKERS}

DISP_SPEC: list[tuple[str, str, str]] = [
    ("built_ship", "Built & ship", "#2B5C8F"),
    ("built_rec_no", "Built (rec. No)", "#D49A4A"),
    ("reused_v02", "Upstream v0.2", "#7FA6C9"),
    ("parked", "Parked", "#C7CDD4"),
    ("rejected", "Excluded", "#B85A56"),
]

BATCH_SPEC: list[tuple[str, str]] = [
    ("curator-clinical", "Batch 1: Clinical"),
    ("curator-genomics-chem", "Batch 2: Genomics & chem"),
    ("curator-sc-microbiome", "Batch 3: SC & microbiome"),
    ("curator-rna-proteomics", "Batch 4: RNA & proteomics"),
    ("curator-methyl-cfdna", "Batch 5: Methyl. & cfDNA"),
]


# ---------------------------------------------------------------------------
# Typography & Minimalist ggplot2::theme_classic() Axis Helpers
# ---------------------------------------------------------------------------
def configure_classic_rc() -> None:
    """Apply clean, unboxed Nature Methods / ggplot2 theme_classic defaults."""
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "font.size": 8.5,
            "mathtext.fontset": "dejavusans",
            "axes.facecolor": "#FFFFFF",
            "figure.facecolor": "#FFFFFF",
            "savefig.facecolor": "#FFFFFF",
            "axes.edgecolor": "#222222",
            "axes.linewidth": 0.65,
            "axes.labelcolor": "#222222",
            "axes.labelsize": 8.8,
            "xtick.color": "#333333",
            "ytick.color": "#333333",
            "xtick.labelsize": 7.8,
            "ytick.labelsize": 7.8,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "xtick.major.width": 0.65,
            "ytick.major.width": 0.65,
            "xtick.minor.size": 1.8,
            "ytick.minor.size": 1.8,
            "xtick.minor.width": 0.45,
            "ytick.minor.width": 0.45,
            "text.color": "#222222",
            "legend.frameon": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def theme_classic(ax: plt.Axes, *, grid_axis: str | None = None) -> None:
    """Apply classic open top/right spines with optional faint quantitative hairline grid."""
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.65)
    ax.spines["bottom"].set_linewidth(0.65)
    ax.set_axisbelow(True)
    if grid_axis is not None:
        ax.grid(visible=True, axis=grid_axis, which="major", color="#EAEAEA", linewidth=0.4, linestyle="-")
    else:
        ax.grid(visible=False)


def add_panel_label(ax: plt.Axes, letter: str, *, x: float = -0.14, y: float = 1.05) -> None:
    """Add a clean lowercase bold Nature Methods panel letter."""
    ax.text(
        x,
        y,
        letter,
        transform=ax.transAxes,
        fontsize=11.0,
        fontweight="bold",
        color="#111111",
        ha="left",
        va="bottom",
    )


def fmt_delta(delta: int, unit: str) -> str:
    """Format a compact negative delta label (e.g. -451 cols, -33.1k rows)."""
    mag = abs(delta)
    sign = "\u2212" if delta < 0 else "+"
    if mag >= 10_000:
        return f"{sign}{mag / 1e3:.1f}k {unit}"
    if mag >= 2_000:
        return f"{sign}{mag / 1e3:.1f}k {unit}"
    return f"{sign}{mag:,} {unit}"


# ---------------------------------------------------------------------------
# Programmatic Artifact Extraction (100% live from committed repo files)
# ---------------------------------------------------------------------------
def parse_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter from a markdown file."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    return (yaml.safe_load(match.group(1)) or {}) if match else {}


def _extract_review_info(record_path: Path) -> tuple[bool, int, bool]:
    """Return (has_review, open_issue_count, is_recommended_no) via official review parser."""
    parsed = rv.read_review(record_path)
    if parsed is None:
        return False, 0, False
    open_cnt = sum(1 for issue in parsed.issues if not issue.closed)
    outcome_low = (parsed.outcome or "").lower()
    is_rec_no = "recommended `no`" in outcome_low or "recommended no" in outcome_low
    return True, open_cnt, is_rec_no


def _extract_readme_metrics(readme_path: Path) -> dict[str, Any]:
    """Extract cleaned Data Foundry v2 dataset dimensions and task fields from README YAML."""
    fm = parse_frontmatter(readme_path)
    return {
        "n_rows": int(fm["data"]["n_rows"]),
        "n_features": int(fm["data"]["n_features"]),
        "problem_type": str(fm["task"]["problem_type"]),
        "metric": str(fm["task"]["metric"]),
        "split_regime": str(fm["task"]["split_regime"]),
    }


def load_portfolio_dataframe() -> pd.DataFrame:
    """Assemble the complete 168-module DataFrame from committed repository artifacts."""
    reconciliation = json.loads(RECONCILIATION_JSON.read_text(encoding="utf-8"))
    modules = reconciliation["modules"]
    assert len(modules) == 168, f"Expected 168 modules, got {len(modules)}"

    rows: list[dict[str, Any]] = []
    for mod in modules:
        slug = str(mod["df_unique_name"])
        rec_path = RECORDS_DIR / f"{slug}.md"
        rec_fm = parse_frontmatter(rec_path)
        has_review, open_issues, is_rec_no = _extract_review_info(rec_path)

        biogaps_readme = BIOGAPS_DIR / slug / "README.md"
        if biogaps_readme.exists():
            disp = "built_rec_no" if is_rec_no else "built_ship"
            clean_meta = _extract_readme_metrics(biogaps_readme)
        elif mod["match_status"] == "EXISTS_IN_V0PT2":
            disp = "reused_v02"
            v2_readme = REPO_ROOT / Path(mod["existing_v2_path"]).parent / "README.md"
            clean_meta = _extract_readme_metrics(v2_readme)
        elif rec_fm.get("suggestion") == "No":
            disp = "rejected"
            clean_meta = {}
        else:
            disp = "parked"
            clean_meta = {}

        rows.append(
            {
                "biogaps_id": str(mod["biogaps_id"]),
                "slug": slug,
                "track_id": str(mod["track_id"]),
                "owner": str(mod["owner"]),
                "doc1_family_id": str(mod["doc1_family_id"]),
                "disposition": disp,
                "is_built": disp in ("built_ship", "built_rec_no"),
                "is_curated": disp in ("built_ship", "built_rec_no", "reused_v02"),
                "has_review": has_review,
                "open_review_issues": open_issues,
                "pre_n": int(mod["n_rows"]),
                "pre_p": int(mod["n_feature_cols"]),
                "n_rows": clean_meta.get("n_rows"),
                "n_features": clean_meta.get("n_features"),
                "problem_type": clean_meta.get("problem_type"),
                "metric": clean_meta.get("metric"),
                "split_regime": clean_meta.get("split_regime"),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Figure 1: Minimalist Log-Log N vs p Landscape (143 Curated Datasets)
# ---------------------------------------------------------------------------
def _plot_fig1_scatter(ax_main: plt.Axes, fig: plt.Figure, cur: pd.DataFrame) -> tuple[float, float, float, float]:
    """Plot clean log-log N vs p scatter with subtle reference lines and direct labels."""
    xmin, xmax = 22.0, 3.2e6
    ymin, ymax = 0.55, 2.2e6
    ax_main.set_xscale("log")
    ax_main.set_yscale("log")
    ax_main.set_xlim(xmin, xmax)
    ax_main.set_ylim(ymin, ymax)
    theme_classic(ax_main, grid_axis="both")

    # Subtle dotted p = N diagonal and dashed BIO-WIDE threshold (zero shaded fills)
    xs_line = np.logspace(np.log10(xmin), np.log10(xmax), 200)
    ax_main.plot(xs_line, xs_line, color="#B0B0B0", linestyle=":", linewidth=0.75, zorder=1)
    ax_main.axhline(20_000.0, color="#B0B0B0", linestyle="--", linewidth=0.75, zorder=1)

    fig.canvas.draw()
    pt_a = ax_main.transData.transform((100.0, 100.0))
    pt_b = ax_main.transData.transform((1000.0, 1000.0))
    diag_deg = float(np.degrees(np.arctan2(pt_b[1] - pt_a[1], pt_b[0] - pt_a[0])))

    ax_main.text(
        42.0,
        52.0,
        "$p = N$",
        rotation=diag_deg,
        rotation_mode="anchor",
        fontsize=7.3,
        color="#666666",
        ha="left",
        va="bottom",
        zorder=2,
    )
    ax_main.text(
        xmax * 0.88,
        24_500.0,
        "BIO-WIDE ($p = 20{,}000$)",
        fontsize=7.3,
        color="#666666",
        ha="right",
        va="bottom",
        zorder=2,
    )

    # Plot built datasets (filled muted hues) then upstream v0.2 (open hollow rings)
    built_cur = cur[cur["is_built"]]
    v02_cur = cur[~cur["is_built"]]

    for _, row in built_cur.iterrows():
        mk, sz = SPLIT_MARKER_MAP[row["split_regime"]]
        ax_main.scatter(
            [float(row["n_rows"])],
            [float(row["n_features"])],
            s=sz,
            marker=mk,
            color=FAMILY_COLORS[row["doc1_family_id"]],
            edgecolors="#FFFFFF",
            linewidths=0.35,
            alpha=0.86,
            zorder=4,
        )

    for _, row in v02_cur.iterrows():
        mk, sz = SPLIT_MARKER_MAP[row["split_regime"]]
        ax_main.scatter(
            [float(row["n_rows"])],
            [float(row["n_features"])],
            s=sz * 1.25,
            marker=mk,
            facecolors="none",
            edgecolors=FAMILY_COLORS[row["doc1_family_id"]],
            linewidths=1.2,
            zorder=5,
        )

    # 8 sparse, whisper-clean direct text labels (ZERO arrows, ZERO boxes)
    direct_labels: list[tuple[str, str, tuple[float, float], str, str]] = [
        ("cns_tumor_methylation_antwerp_epicv2", "Antwerp EPIC v2", (1.00, 1.32), "center", "bottom"),
        ("cns_tumor_methylation_classification", "Capper CNS 450K", (1.35, 0.96), "left", "center"),
        ("prince_2022_paad_icb_response", "Prince PAAD", (0.95, 1.65), "left", "bottom"),
        ("tcga_splicing_psi", "TCGA Splicing", (1.35, 1.10), "left", "center"),
        ("ctrp_v2_cell_line_drug_response", "CTRPv2", (1.35, 1.18), "left", "bottom"),
        ("nhis_2006_2015_mortality_lmf", "NHIS LMF", (1.00, 0.56), "center", "top"),
        ("sepsis_prediction", "PhysioNet Sepsis", (1.18, 1.65), "right", "bottom"),
        ("nci_aids_antiviral_screen", "NCI AIDS (SMILES)", (1.38, 1.00), "left", "center"),
    ]
    lookup = cur.set_index("slug")
    for slug, text_lbl, (mx, my), ha, va in direct_labels:
        row = lookup.loc[slug]
        x, y = float(row["n_rows"]), float(row["n_features"])
        ax_main.text(
            x * mx,
            y * my,
            text_lbl,
            fontsize=7.2,
            color="#333333",
            ha=ha,
            va=va,
            zorder=6,
        )

    ax_main.set_xlabel("Sample size, $N$")
    ax_main.set_ylabel("Features, $p$")
    return xmin, xmax, ymin, ymax


def _plot_fig1_marginals_and_legend(
    ax_top: plt.Axes,
    ax_right: plt.Axes,
    ax_leg: plt.Axes,
    cur: pd.DataFrame,
    bounds: tuple[float, float, float, float],
) -> None:
    """Plot slim unboxed marginal step-histograms and clean right-hand unboxed legend."""
    xmin, xmax, ymin, ymax = bounds

    # Top marginal step-histogram (log10 N)
    bins_x = np.logspace(np.log10(xmin), np.log10(xmax), 26)
    ax_top.hist(
        cur["n_rows"].to_numpy(dtype=float),
        bins=bins_x,
        histtype="stepfilled",
        facecolor="#D9D9D9",
        edgecolor="#555555",
        linewidth=0.75,
    )
    theme_classic(ax_top)
    ax_top.spines["left"].set_visible(False)
    ax_top.set_yticks([])
    ax_top.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
    ax_top.set_ylim(0, ax_top.get_ylim()[1] * 1.08)

    # Right marginal step-histogram (log10 p)
    bins_y = np.logspace(np.log10(ymin), np.log10(ymax), 26)
    ax_right.hist(
        cur["n_features"].to_numpy(dtype=float),
        bins=bins_y,
        orientation="horizontal",
        histtype="stepfilled",
        facecolor="#D9D9D9",
        edgecolor="#555555",
        linewidth=0.75,
    )
    theme_classic(ax_right)
    ax_right.spines["bottom"].set_visible(False)
    ax_right.set_xticks([])
    ax_right.tick_params(axis="y", which="both", left=False, labelleft=False)
    ax_right.set_xlim(0, ax_right.get_xlim()[1] * 1.08)

    # Compact unboxed legend to the right (ZERO cards, ZERO borders)
    ax_leg.axis("off")
    fam_counts = cur["doc1_family_id"].value_counts().to_dict()
    split_counts = cur["split_regime"].value_counts().to_dict()
    n_built = int(cur["is_built"].sum())
    n_v02 = len(cur) - n_built

    fam_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=5.2,
            markerfacecolor=col,
            markeredgecolor="none",
            label=f"{lbl} ({fam_counts.get(fid, 0)})",
        )
        for fid, lbl, col in FAMILY_SPEC
    ]
    split_handles = [
        Line2D(
            [0],
            [0],
            marker=mk,
            linestyle="none",
            markersize=5.2,
            markerfacecolor="#555555",
            markeredgecolor="none",
            label=f"{lbl} ({split_counts.get(skey, 0)})",
        )
        for skey, lbl, mk, _ in SPLIT_MARKERS
    ]
    source_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=5.2,
            markerfacecolor="#555555",
            markeredgecolor="none",
            label=f"Built ({n_built})",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=5.4,
            markerfacecolor="none",
            markeredgecolor="#555555",
            markeredgewidth=1.15,
            label=f"Upstream v0.2 ({n_v02})",
        ),
    ]

    leg_fam = ax_leg.legend(
        handles=fam_handles,
        title="Domain family",
        loc="upper left",
        bbox_to_anchor=(0.0, 0.96),
        frameon=False,
        fontsize=7.6,
        title_fontsize=8.0,
        handletextpad=0.5,
        labelspacing=0.45,
        alignment="left",
    )
    leg_fam.get_title().set_fontweight("bold")
    ax_leg.add_artist(leg_fam)

    leg_split = ax_leg.legend(
        handles=split_handles,
        title="Split regime",
        loc="upper left",
        bbox_to_anchor=(0.0, 0.56),
        frameon=False,
        fontsize=7.6,
        title_fontsize=8.0,
        handletextpad=0.5,
        labelspacing=0.45,
        alignment="left",
    )
    leg_split.get_title().set_fontweight("bold")
    ax_leg.add_artist(leg_split)

    leg_src = ax_leg.legend(
        handles=source_handles,
        title="Source",
        loc="upper left",
        bbox_to_anchor=(0.0, 0.28),
        frameon=False,
        fontsize=7.6,
        title_fontsize=8.0,
        handletextpad=0.5,
        labelspacing=0.45,
        alignment="left",
    )
    leg_src.get_title().set_fontweight("bold")


def make_fig1(df: pd.DataFrame) -> None:
    """Render Figure 1: Minimalist log-log N vs p landscape of all 143 curated v2 datasets."""
    configure_classic_rc()
    cur = df[df["is_curated"]].copy()
    assert len(cur) == 143, f"Expected 143 curated datasets, got {len(cur)}"

    fig = plt.figure(figsize=(8.8, 5.4), dpi=DPI, facecolor="#FFFFFF")
    gs = gridspec.GridSpec(
        nrows=2,
        ncols=3,
        width_ratios=[1.00, 0.14, 0.34],
        height_ratios=[0.16, 1.00],
        wspace=0.04,
        hspace=0.04,
        left=0.095,
        right=0.985,
        top=0.96,
        bottom=0.11,
    )
    ax_top = fig.add_subplot(gs[0, 0])
    ax_main = fig.add_subplot(gs[1, 0], sharex=ax_top)
    ax_right = fig.add_subplot(gs[1, 1], sharey=ax_main)
    ax_leg = fig.add_subplot(gs[:, 2])

    bounds = _plot_fig1_scatter(ax_main, fig, cur)
    _plot_fig1_marginals_and_legend(ax_top, ax_right, ax_leg, cur, bounds)

    fig.savefig(OUT_FIG1_PNG, dpi=DPI, facecolor="#FFFFFF")
    fig.savefig(OUT_FIG1_SVG, facecolor="#FFFFFF")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2: Portfolio Disposition Across 22 Tracks & Curated Summary (1x2)
# ---------------------------------------------------------------------------
def _plot_fig2_panel_a(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel a: 22 tracks ordered by Doc 1 family (F1-F5 + Distillation)."""
    theme_classic(ax, grid_axis="x")
    fam_rank = {f: i for i, f in enumerate([*FAMILY_ORDER, "DIST"])}

    track_rows: list[dict[str, Any]] = []
    for tid, grp in df.groupby("track_id"):
        tid_str = str(tid)
        fams = grp["doc1_family_id"].unique()
        fam_grp = "DIST" if tid_str == "DISTILLATION" or len(fams) > 1 else str(fams[0])
        counts = grp["disposition"].value_counts().to_dict()
        track_rows.append(
            {
                "track_id": tid_str,
                "fam_grp": fam_grp,
                "total": len(grp),
                **{k: counts.get(k, 0) for k, _, _ in DISP_SPEC},
            }
        )

    track_rows.sort(key=lambda r: (fam_rank[r["fam_grp"]], -r["total"], r["track_id"]))
    track_rows.reverse()  # top-to-bottom order on horizontal bar axis

    y_pos = np.arange(len(track_rows))
    left = np.zeros(len(track_rows), dtype=float)
    for key, label, col in DISP_SPEC:
        vals = np.array([r[key] for r in track_rows], dtype=float)
        ax.barh(
            y_pos,
            vals,
            left=left,
            height=0.68,
            color=col,
            edgecolor="#FFFFFF",
            linewidth=0.45,
            label=f"{label} ({int(vals.sum())})",
        )
        left += vals

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r["track_id"] for r in track_rows], fontsize=7.1)
    ax.set_xlim(0, max(left) + 3.2)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_xlabel("Modules (n = 168)")

    # Subtle family separators and right-margin group tags
    groups_idx: dict[str, list[int]] = {}
    for i, r in enumerate(track_rows):
        groups_idx.setdefault(r["fam_grp"], []).append(i)
        ax.text(r["total"] + 0.3, i, str(r["total"]), va="center", ha="left", fontsize=7.1, color="#444444")
        if i > 0 and r["fam_grp"] != track_rows[i - 1]["fam_grp"]:
            ax.axhline(i - 0.5, color="#D8D8D8", linewidth=0.55, linestyle="-")

    for fam_key, idxs in groups_idx.items():
        ymid = float(np.mean(idxs))
        ax.text(
            max(left) + 2.85,
            ymid,
            FAMILY_SHORT[fam_key],
            va="center",
            ha="right",
            fontsize=7.2,
            color="#666666",
            style="italic",
        )

    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.015),
        ncol=3,
        frameon=False,
        fontsize=7.2,
        columnspacing=0.9,
        handlelength=1.0,
        handletextpad=0.4,
    )
    add_panel_label(ax, "a", x=-0.36, y=1.11)


def _plot_fig2_panel_b(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel b: Clean 2-group horizontal bars for Split regimes & Problem types (n = 143)."""
    theme_classic(ax, grid_axis="x")
    cur = df[df["is_curated"]]
    n_cur = len(cur)

    # Bottom-to-top layout with generous vertical gap between the two groups
    items: list[tuple[float, str, int, str]] = [
        # Problem types (lower block)
        (0.0, "Multiclass", int((cur["problem_type"] == "multiclass_classification").sum()), "#7A5195"),
        (1.0, "Regression", int((cur["problem_type"] == "regression").sum()), "#7A5195"),
        (2.0, "Binary", int((cur["problem_type"] == "binary_classification").sum()), "#7A5195"),
        # Split regimes (upper block)
        (4.1, "Temporal", int((cur["split_regime"] == "temporal_non_iid").sum()), "#2B5C8F"),
        (5.1, "Grouped", int((cur["split_regime"] == "grouped_non_iid").sum()), "#2B5C8F"),
        (6.1, "IID", int((cur["split_regime"] == "iid").sum()), "#2B5C8F"),
    ]

    ys = [it[0] for it in items]
    labels = [it[1] for it in items]
    counts = [it[2] for it in items]
    colors = [it[3] for it in items]

    ax.barh(ys, counts, height=0.56, color=colors, alpha=0.88, edgecolor="none")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=8.0)
    ax.set_ylim(-0.65, 7.15)
    ax.set_xlim(0, max(counts) * 1.32)
    ax.set_xlabel(f"Curated v2 datasets (n = {n_cur})")

    for y, cnt in zip(ys, counts, strict=True):
        pct = 100.0 * cnt / n_cur
        ax.text(cnt + 2.0, y, f"{cnt} ({pct:.0f}%)", va="center", ha="left", fontsize=7.6, color="#333333")

    # Quiet minimalist section headers (zero boxes)
    ax.text(2.0, 6.72, "Split regime", fontsize=8.2, fontweight="bold", color="#222222", ha="left", va="bottom")
    ax.text(2.0, 2.62, "Problem type", fontsize=8.2, fontweight="bold", color="#222222", ha="left", va="bottom")
    ax.axhline(3.25, color="#E2E2E2", linewidth=0.55, linestyle="-")

    add_panel_label(ax, "b", x=-0.24, y=1.11)


def make_fig2(df: pd.DataFrame) -> None:
    """Render Figure 2: 2-panel portfolio disposition and curated task summary."""
    configure_classic_rc()
    fig = plt.figure(figsize=(10.2, 5.5), dpi=DPI, facecolor="#FFFFFF")
    gs = gridspec.GridSpec(
        1,
        2,
        width_ratios=[1.48, 0.92],
        wspace=0.34,
        left=0.20,
        right=0.975,
        top=0.84,
        bottom=0.10,
    )
    _plot_fig2_panel_a(fig.add_subplot(gs[0, 0]), df)
    _plot_fig2_panel_b(fig.add_subplot(gs[0, 1]), df)

    fig.savefig(OUT_FIG2_PNG, dpi=DPI, facecolor="#FFFFFF")
    fig.savefig(OUT_FIG2_SVG, facecolor="#FFFFFF")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3: Cleveland Dumbbell Sanitization Deltas & Open Review Items (1x2)
# ---------------------------------------------------------------------------
def _plot_fig3_panel_a(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel a: Classic Nature Cleveland dumbbell plot on log-scale x-axis."""
    theme_classic(ax, grid_axis="x")
    by_bid = df.set_index("biogaps_id")
    comp_built = df[(df["track_id"] == "COMPOUND_DESCRIPTORS") & (df["is_built"])]

    # Ordered top-to-bottom: 6 feature-sanitization sets, clean gap, 4 row-filtering sets
    feat_items: list[tuple[str, int, int, str]] = [
        ("COMPOUND (7 sets)", int(comp_built["pre_p"].iloc[0]), int(comp_built["n_features"].iloc[0]), "cols"),
        (
            "D1 CUPLR WGS",
            int(by_bid.loc["D1_CUPLR_WGS_ZENODO", "pre_p"]),
            int(by_bid.loc["D1_CUPLR_WGS_ZENODO", "n_features"]),
            "cols",
        ),
        (
            "D1 MET500",
            int(by_bid.loc["D1_MET500_MICH_2017", "pre_p"]),
            int(by_bid.loc["D1_MET500_MICH_2017", "n_features"]),
            "cols",
        ),
        (
            "NAMCS Ambulatory",
            int(by_bid.loc["EHR_CDC_NAMCS_AMB_CODES", "pre_p"]),
            int(by_bid.loc["EHR_CDC_NAMCS_AMB_CODES", "n_features"]),
            "cols",
        ),
        (
            "NHAMCS ED",
            int(by_bid.loc["EHR_CDC_NHAMCS_ED_CODES", "pre_p"]),
            int(by_bid.loc["EHR_CDC_NHAMCS_ED_CODES", "n_features"]),
            "cols",
        ),
        (
            "ClinVar Missense",
            int(by_bid.loc["SEQ_CLINVAR_MISSENSE_PATHOGENICITY", "pre_p"]),
            int(by_bid.loc["SEQ_CLINVAR_MISSENSE_PATHOGENICITY", "n_features"]),
            "cols",
        ),
    ]
    row_items: list[tuple[str, int, int, str]] = [
        (
            "NHIS LMF",
            int(by_bid.loc["CL3_NHIS_LMF_MORTALITY", "pre_n"]),
            int(by_bid.loc["CL3_NHIS_LMF_MORTALITY", "n_rows"]),
            "rows",
        ),
        (
            "NHANES LMF",
            int(by_bid.loc["CL3_NHANES_1999_2018_LMF", "pre_n"]),
            int(by_bid.loc["CL3_NHANES_1999_2018_LMF", "n_rows"]),
            "rows",
        ),
        (
            "TARGET Pediatric",
            int(by_bid.loc["MO1_TARGET_GDC_PEDIATRIC", "pre_n"]),
            int(by_bid.loc["MO1_TARGET_GDC_PEDIATRIC", "n_rows"]),
            "rows",
        ),
        (
            "NIELSENHB IBD",
            int(by_bid.loc["MICROBIOME_IBD_NIELSENHB_2014", "pre_n"]),
            int(by_bid.loc["MICROBIOME_IBD_NIELSENHB_2014", "n_rows"]),
            "rows",
        ),
    ]

    # Assign clean y-coordinates with a gap between feature and row blocks
    plotted: list[tuple[float, str, int, int, str]] = []
    y_cursor = 0.0
    for lbl, pre, post, unit in reversed(row_items):
        plotted.append((y_cursor, lbl, pre, post, unit))
        y_cursor += 1.0
    divider_y = y_cursor + 0.15
    y_cursor += 1.15
    for lbl, pre, post, unit in reversed(feat_items):
        plotted.append((y_cursor, lbl, pre, post, unit))
        y_cursor += 1.0

    ax.set_xscale("log")
    for y, _lbl, pre, post, unit in plotted:
        ax.plot([post, pre], [y, y], color="#BBBBBB", linewidth=1.35, zorder=2)
        ax.scatter([pre], [y], s=28, facecolors="#FFFFFF", edgecolors="#777777", linewidths=1.05, zorder=4)
        ax.scatter([post], [y], s=30, color="#2B5C8F", edgecolors="#2B5C8F", linewidths=0.5, zorder=5)
        if pre >= 100_000:
            ax.text(
                post * 0.70,
                y,
                fmt_delta(post - pre, unit),
                va="center",
                ha="right",
                fontsize=7.2,
                color="#444444",
            )
        else:
            ax.text(
                pre * 1.32,
                y,
                fmt_delta(post - pre, unit),
                va="center",
                ha="left",
                fontsize=7.2,
                color="#444444",
            )

    ax.axhline(divider_y, color="#E2E2E2", linewidth=0.55, linestyle="-")
    ax.text(
        0.85,
        y_cursor - 0.35,
        "Feature sanitization",
        fontsize=7.6,
        style="italic",
        color="#555555",
        ha="left",
        va="bottom",
    )
    ax.text(0.85, divider_y - 0.30, "Row filtering", fontsize=7.6, style="italic", color="#555555", ha="left", va="top")

    ax.set_yticks([p[0] for p in plotted])
    ax.set_yticklabels([p[1] for p in plotted], fontsize=7.7)
    ax.set_xlim(0.55, 1.4e6)
    ax.set_ylim(-0.7, y_cursor + 0.35)
    ax.set_xlabel("Count (log scale)")

    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=5.4,
            markerfacecolor="#FFFFFF",
            markeredgecolor="#777777",
            markeredgewidth=1.1,
            label="Pre-cleaning BioGAPs",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=5.4,
            markerfacecolor="#2B5C8F",
            markeredgecolor="#2B5C8F",
            label="Cleaned Data Foundry v2",
        ),
    ]
    ax.legend(
        handles=handles,
        loc="lower left",
        bbox_to_anchor=(0.0, 1.015),
        ncol=2,
        frameon=False,
        fontsize=7.4,
        columnspacing=1.2,
        handletextpad=0.4,
    )
    add_panel_label(ax, "a", x=-0.30, y=1.08)


def _plot_fig3_panel_b(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel b: Minimalist horizontal summary of 191 open ## Review items by domain batch."""
    theme_classic(ax, grid_axis="x")
    batches_rev = list(reversed(BATCH_SPEC))
    y_pos = np.arange(len(batches_rev))

    open_counts: list[int] = []
    labels: list[str] = []
    for owner, batch_lbl in batches_rev:
        sub = df[df["owner"] == owner]
        open_counts.append(int(sub["open_review_issues"].sum()))
        labels.append(f"{batch_lbl} ({len(sub)})")

    ax.hlines(y_pos, 0, open_counts, color="#B8C7D9", linewidth=1.8, zorder=2)
    ax.scatter(open_counts, y_pos, s=46, color="#2B5C8F", edgecolors="none", zorder=4)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=7.6)
    ax.set_ylim(-0.6, len(batches_rev) - 0.35)
    ax.set_xlim(0, max(open_counts) * 1.24)
    ax.set_xlabel(f"Open review items (total = {sum(open_counts)})")

    for yi, cnt in zip(y_pos, open_counts, strict=True):
        ax.text(cnt + 1.5, yi, str(cnt), va="center", ha="left", fontsize=7.8, color="#222222")

    add_panel_label(ax, "b", x=-0.42, y=1.08)


def make_fig3(df: pd.DataFrame) -> None:
    """Render Figure 3: 2-panel Cleveland sanitization dumbbell & open review summary."""
    configure_classic_rc()
    fig = plt.figure(figsize=(10.2, 4.5), dpi=DPI, facecolor="#FFFFFF")
    gs = gridspec.GridSpec(
        1,
        2,
        width_ratios=[1.25, 0.92],
        wspace=0.52,
        left=0.165,
        right=0.975,
        top=0.86,
        bottom=0.13,
    )
    _plot_fig3_panel_a(fig.add_subplot(gs[0, 0]), df)
    _plot_fig3_panel_b(fig.add_subplot(gs[0, 1]), df)

    fig.savefig(OUT_FIG3_PNG, dpi=DPI, facecolor="#FFFFFF")
    fig.savefig(OUT_FIG3_SVG, facecolor="#FFFFFF")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Verification & Entrypoint
# ---------------------------------------------------------------------------
def verify_outputs() -> None:
    """Verify all 6 output files (3 PNG + 3 SVG) exist and carry valid headers."""
    png_paths = (OUT_FIG1_PNG, OUT_FIG2_PNG, OUT_FIG3_PNG)
    svg_paths = (OUT_FIG1_SVG, OUT_FIG2_SVG, OUT_FIG3_SVG)

    for path in png_paths:
        assert path.exists(), f"Missing PNG output: {path}"
        size = path.stat().st_size
        assert size > 15_000, f"Unexpectedly small PNG ({size} B): {path}"
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {path}"
        print(f"  OK {path.name:36s} {size:>9,d} B")

    for path in svg_paths:
        assert path.exists(), f"Missing SVG output: {path}"
        size = path.stat().st_size
        assert size > 10_000, f"Unexpectedly small SVG ({size} B): {path}"
        assert "<svg" in path.read_text(encoding="utf-8")[:512], f"Invalid SVG header: {path}"
        print(f"  OK {path.name:36s} {size:>9,d} B")


def main() -> int:
    """Generate all three minimalist BioGAPs x Data Foundry v2 publication figures."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = load_portfolio_dataframe()
    cur = df[df["is_curated"]]
    built = df[df["is_built"]]
    print(
        f"Loaded {len(df)} BioGAPs modules: {len(built)} built, "
        f"{int((df['disposition'] == 'reused_v02').sum())} upstream v0.2, "
        f"{int((df['disposition'] == 'parked').sum())} parked, "
        f"{int((df['disposition'] == 'rejected').sum())} excluded "
        f"({len(cur)} curated, {int(df['open_review_issues'].sum())} open review items)."
    )

    make_fig1(df)
    make_fig2(df)
    make_fig3(df)
    verify_outputs()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
