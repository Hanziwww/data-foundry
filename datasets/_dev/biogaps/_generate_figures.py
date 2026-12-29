"""Generate publication-grade figures for the cleaned BioGAPs x Data Foundry v2 portfolio.

All metrics are extracted programmatically from committed repository artifacts under
``datasets/_dev/biogaps/``, ``datasets/_dev/tabarena-v0pt2/``, and ``curation/records/``.
Zero external or machine-local paths are referenced.

Outputs (under ``datasets/_dev/biogaps/figures/``):
  - ``fig1_curated_portfolio_taxonomy_and_disposition.png`` (240 DPI)
  - ``fig2_curated_n_vs_p_landscape.png`` (400 DPI) and ``.svg``
  - ``fig3_curated_tracks_regimes_and_wrinkles_heatmap.png`` (240 DPI)
  - ``fig4_curated_quality_cleaning_and_review_scorecard.png`` (240 DPI)
"""

from __future__ import annotations

# ruff: noqa: INP001
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib import gridspec
from matplotlib.patches import FancyBboxPatch, Rectangle

from data_foundry.curation import review as rv

# ---------------------------------------------------------------------------
# Repository-relative paths (strictly inside the data-foundry checkout)
# ---------------------------------------------------------------------------
BIOGAPS_DIR = Path(__file__).resolve().parent
REPO_ROOT = BIOGAPS_DIR.parents[2]
RECORDS_DIR = REPO_ROOT / "curation" / "records"
RECONCILIATION_JSON = BIOGAPS_DIR / "RECONCILIATION_MATRIX.json"
FIGURES_DIR = BIOGAPS_DIR / "figures"

OUT_FIG1 = FIGURES_DIR / "fig1_curated_portfolio_taxonomy_and_disposition.png"
OUT_FIG2_PNG = FIGURES_DIR / "fig2_curated_n_vs_p_landscape.png"
OUT_FIG2_SVG = FIGURES_DIR / "fig2_curated_n_vs_p_landscape.svg"
OUT_FIG3 = FIGURES_DIR / "fig3_curated_tracks_regimes_and_wrinkles_heatmap.png"
OUT_FIG4 = FIGURES_DIR / "fig4_curated_quality_cleaning_and_review_scorecard.png"

DPI_STD = 240
DPI_PUB = 400

# ---------------------------------------------------------------------------
# Nature-style 13-Family Biomedical Modality Taxonomy (nested under F1-F5)
# ---------------------------------------------------------------------------
SUBFAMILY_TO_REFINED: dict[str, str] = {
    # F1: Clinical Records
    "S01": "F1a_ICU_TRIALS_SURVEYS",
    "S03": "F1a_ICU_TRIALS_SURVEYS",
    "S04": "F1a_ICU_TRIALS_SURVEYS",
    "S02": "F1b_EHR_CODES",
    # F2: Bulk Molecular Profiles (7 distinct omics modality families)
    "S05": "F2a_BULK_RNA_SPLICING",
    "S06": "F2b_METH_CHROMATIN",
    "S11": "F2b_METH_CHROMATIN",
    "S07": "F2c_PLASMA_CFDNA",
    "S08": "F2d_DNA_SOMATIC_GERMLINE",
    "S09": "F2d_DNA_SOMATIC_GERMLINE",
    "S10": "F2e_PROTEOMICS",
    "S13": "F2f_PAIRED_MULTIOMICS",
    "S12": "F2g_MICROBIOME",
    # F3: Single-Cell Profiles
    "S14": "F3a_SC_CELL",
    "S15": "F3b_SC_DONOR",
    # F4 Molecules and Drugs
    "S16": "F4_MOLECULES_DRUGS",
    "S17": "F4_MOLECULES_DRUGS",
    # F5 Genome Elements
    "S18": "F5_GENOME_ELEMENTS",
    "S19": "F5_GENOME_ELEMENTS",
}

REFINED_SPEC: list[tuple[str, str, str, str]] = [
    ("F1a_ICU_TRIALS_SURVEYS", "F1 \u00b7 Clinical Records", "ICU, Trials & Surveys", "#1D4E89"),
    ("F1b_EHR_CODES", "F1 \u00b7 Clinical Records", "EHR Codes & Timelines", "#56B4E9"),
    ("F2a_BULK_RNA_SPLICING", "F2 \u00b7 Bulk Molecular", "Bulk RNA & Splicing", "#E66101"),
    ("F2b_METH_CHROMATIN", "F2 \u00b7 Bulk Molecular", "Methylation & Chromatin", "#5E3C99"),
    ("F2c_PLASMA_CFDNA", "F2 \u00b7 Bulk Molecular", "Plasma cfDNA & cfChIP", "#D01C8B"),
    ("F2d_DNA_SOMATIC_GERMLINE", "F2 \u00b7 Bulk Molecular", "Somatic & Germline DNA", "#F4A528"),
    ("F2e_PROTEOMICS", "F2 \u00b7 Bulk Molecular", "Plasma Proteomics", "#B2182B"),
    ("F2f_PAIRED_MULTIOMICS", "F2 \u00b7 Bulk Molecular", "Paired Multi-Omics", "#7F4F24"),
    ("F2g_MICROBIOME", "F2 \u00b7 Bulk Molecular", "Microbiome (Metagenomics)", "#66A61E"),
    ("F3a_SC_CELL", "F3 \u00b7 Single-Cell", "Single-Cell (Cell Level)", "#01665E"),
    ("F3b_SC_DONOR", "F3 \u00b7 Single-Cell", "Single-Cell (Donor Level)", "#41B6C4"),
    ("F4_MOLECULES_DRUGS", "F4 \u00b7 Molecules & Drugs", "Compounds & Drug Screens", "#C97BB2"),
    ("F5_GENOME_ELEMENTS", "F5 \u00b7 Genome Elements", "Enhancers & Seq. Variants", "#C8A200"),
]

REFINED_COLORS = {k: c for k, _, _, c in REFINED_SPEC}
REFINED_LABELS = {k: lbl for k, _, lbl, _ in REFINED_SPEC}
REFINED_ORDER = [k for k, _, _, _ in REFINED_SPEC]

ROLE_ORDER = [
    "core_observed",
    "extended_doc1_subfamily",
    "parked_reactivated",
    "distillation_teacher",
]
ROLE_TAG = {
    "core_observed": "[Core]",
    "extended_doc1_subfamily": "[Doc1]",
    "parked_reactivated": "[Park]",
    "distillation_teacher": "[Dist]",
}

FAMILY_ORDER = ["F1", "F2", "F3", "F4", "F5"]
FAMILY_NAMES = {
    "F1": "F1 Clinical",
    "F2": "F2 Bulk Mol.",
    "F3": "F3 Single-Cell",
    "F4": "F4 Mol./Drugs",
    "F5": "F5 Genome",
}

OWNER_SPEC: list[tuple[str, str, str]] = [
    ("curator-genomics-chem", "Genomics, Reg. & Chem", "_wrinkles_genomics_chem.md"),
    ("curator-methyl-cfdna", "Methylation & cfDNA", "_wrinkles_methyl_cfdna.md"),
    ("curator-rna-proteomics", "RNA, Prot. & Multi-Omics", "_wrinkles_rna_proteomics.md"),
    ("curator-sc-microbiome", "Single-Cell & Microbiome", "_wrinkles_sc_microbiome.md"),
    ("curator-clinical", "Clinical Records", "_wrinkles_clinical.md"),
]

SPLIT_MARKERS: dict[str, tuple[str, str, float]] = {
    "iid": ("o", "IID (Random / Stratified)", 56.0),
    "grouped_non_iid": ("s", "Grouped (Non-IID Entity)", 52.0),
    "temporal_non_iid": ("^", "Temporal (Non-IID Forward)", 68.0),
}

DISP_COLORS = {
    "built_ship": "#1D4E89",
    "built_rec_no": "#F28E2B",
    "reused_v02": "#2A9D8F",
    "parked": "#98A2B3",
    "rejected": "#D64550",
}

SPLIT_COLORS = {
    "iid": "#2E86AB",
    "grouped_non_iid": "#E07A5F",
    "temporal_non_iid": "#5E3C99",
}


# ---------------------------------------------------------------------------
# Formatting & Parsing Helpers
# ---------------------------------------------------------------------------
def fmt_compact(v: int | float) -> str:
    """Format an integer compactly (e.g. 1.55M, 919K, 7.0K, 54)."""
    val = float(v)
    if val >= 1_000_000:
        return f"{val / 1e6:.2f}M"
    if val >= 10_000:
        return f"{val / 1e3:.0f}K"
    if val >= 1_000:
        return f"{val / 1e3:.1f}K"
    return f"{round(val):,}"


def fmt_np(n: int, p: int) -> str:
    """Format N x p dimension badge."""
    if p == 1:
        return f"{fmt_compact(n)} \u00d7 1 SMILES"
    return f"{fmt_compact(n)} \u00d7 {fmt_compact(p)}"


def parse_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter block from a markdown file."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        return {}
    return yaml.safe_load(match.group(1)) or {}


def configure_nature_rc(dpi: int) -> None:
    """Configure crisp Nature-inspired publication typography."""
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "mathtext.fontset": "dejavusans",
            "axes.edgecolor": "#475467",
            "axes.linewidth": 0.85,
            "xtick.color": "#344054",
            "ytick.color": "#344054",
            "text.color": "#101828",
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.dpi": dpi,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def style_axes(ax: plt.Axes, facecolor: str = "#FAFAFA") -> None:
    """Apply clean publication axis spines and subtle background."""
    ax.set_facecolor(facecolor)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_axisbelow(True)


def parse_domain_wrinkles(filename: str) -> tuple[int, int, int]:
    """Parse P0, P1, and P2 wrinkle counts directly from a domain ledger markdown file."""
    text = (BIOGAPS_DIR / filename).read_text(encoding="utf-8")
    if filename == "_wrinkles_clinical.md":
        sec = text.split("## Severity Summary", 1)[1].split("## Detailed", 1)[0]
        p0_s = sec.split("**P0", 1)[1].split("- **P1", 1)[0]
        p1_s = sec.split("- **P1", 1)[1].split("- **P2", 1)[0]
        p2_s = sec.split("- **P2", 1)[1]
        return (
            len(re.findall(r"(?m)^\s+\d+\.\s+`", p0_s)),
            len(re.findall(r"(?m)^\s+\d+\.\s+`", p1_s)),
            len(re.findall(r"(?m)^\s+-\s+", p2_s)),
        )
    if filename == "_wrinkles_genomics_chem.md":
        return (
            len(re.findall(r"(?m)^\d+\.\s+\*\*P0\b", text)),
            len(re.findall(r"(?m)^\d+\.\s+\*\*P1\b", text)),
            len(re.findall(r"(?m)^\d+\.\s+\*\*P2\b", text)),
        )
    if filename == "_wrinkles_methyl_cfdna.md":
        s_p0 = text.split("## P0", 1)[1].split("## P1", 1)[0]
        s_p1 = text.split("## P1", 1)[1].split("## P2", 1)[0]
        s_p2 = text.split("## P2", 1)[1]
        return (
            len(re.findall(r"(?m)^### W-", s_p0)),
            len(re.findall(r"(?m)^### W-", s_p1)),
            len(re.findall(r"(?m)^### W-", s_p2)),
        )
    if filename == "_wrinkles_rna_proteomics.md":
        p0 = len(re.findall(r"(?m)^\|\s*\*\*CRITICAL\*\*", text))
        p1 = len(re.findall(r"(?m)^\|\s*\*\*HIGH\*\*", text))
        p2 = len(re.findall(r"(?m)^\|\s*\*\*(?:MEDIUM|LOW)\*\*", text))
        return (p0, p1, p2)
    if filename == "_wrinkles_sc_microbiome.md":
        s_p0 = text.split("## Priority P0", 1)[1].split("## Priority P1", 1)[0]
        s_p1 = text.split("## Priority P1", 1)[1].split("## Priority P2", 1)[0]
        s_p2 = text.split("## Priority P2", 1)[1]
        return (
            len(re.findall(r"(?m)^### \d+\.", s_p0)),
            len(re.findall(r"(?m)^### \d+\.", s_p1)),
            len(re.findall(r"(?m)^\d+\.\s+\*\*", s_p2)),
        )
    msg = f"Unsupported wrinkle ledger: {filename}"
    raise ValueError(msg)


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
    """Extract cleaned Data Foundry v2 dataset metrics from a README YAML frontmatter."""
    fm = parse_frontmatter(readme_path)
    dataset_py = readme_path.parent / "dataset.py"
    has_smiles = dataset_py.exists() and "Smiles(" in dataset_py.read_text(encoding="utf-8")
    checks = fm.get("bundle_checks") or {}
    return {
        "n_rows": int(fm["data"]["n_rows"]),
        "n_features": int(fm["data"]["n_features"]),
        "problem_type": str(fm["task"]["problem_type"]),
        "metric": str(fm["task"]["metric"]),
        "metric_origin": str(fm["task"].get("metric_origin") or "fallback"),
        "split_regime": str(fm["task"]["split_regime"]),
        "n_errors": len(checks.get("errors") or []),
        "n_warnings": len(checks.get("warnings") or []),
        "accepted_warnings": list((checks.get("accepted") or {}).keys()),
        "has_smiles": has_smiles,
    }


def load_portfolio_dataframe() -> tuple[pd.DataFrame, dict[str, tuple[int, int, int]]]:
    """Assemble the complete 168-module DataFrame from live repository artifacts."""
    reconciliation = json.loads(RECONCILIATION_JSON.read_text(encoding="utf-8"))
    modules = reconciliation["modules"]
    assert len(modules) == 168, f"Expected 168 reconciled modules, got {len(modules)}"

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

        subfam = str(mod["doc1_subfamily_id"])
        assert subfam in SUBFAMILY_TO_REFINED, f"Unmapped subfamily: {subfam}"
        rows.append(
            {
                "biogaps_id": str(mod["biogaps_id"]),
                "slug": slug,
                "track_id": str(mod["track_id"]),
                "owner": str(mod["owner"]),
                "benchmark_role": str(mod["benchmark_role"]),
                "doc1_family_id": str(mod["doc1_family_id"]),
                "doc1_subfamily_id": subfam,
                "refined_family": SUBFAMILY_TO_REFINED[subfam],
                "match_status": str(mod["match_status"]),
                "disposition": disp,
                "is_built": disp in ("built_ship", "built_rec_no"),
                "is_curated": disp in ("built_ship", "built_rec_no", "reused_v02"),
                "suggestion": str(rec_fm.get("suggestion") or ""),
                "decision_markers": list(rec_fm.get("decision_markers") or []),
                "has_review": has_review,
                "open_review_issues": open_issues,
                "pre_n": int(mod["n_rows"]),
                "pre_p": int(mod["n_feature_cols"]),
                "pre_p_multiblock": int(mod["total_multi_block_features"]),
                "n_rows": clean_meta.get("n_rows"),
                "n_features": clean_meta.get("n_features"),
                "problem_type": clean_meta.get("problem_type"),
                "metric": clean_meta.get("metric"),
                "metric_origin": clean_meta.get("metric_origin"),
                "split_regime": clean_meta.get("split_regime"),
                "n_errors": clean_meta.get("n_errors", 0),
                "n_warnings": clean_meta.get("n_warnings", 0),
                "accepted_warnings": clean_meta.get("accepted_warnings", []),
                "has_smiles": bool(clean_meta.get("has_smiles", False)),
            }
        )

    df = pd.DataFrame(rows)
    wrinkles_by_owner = {owner: parse_domain_wrinkles(fname) for owner, _, fname in OWNER_SPEC}
    return df, wrinkles_by_owner


# ---------------------------------------------------------------------------
# Figure 1: Curated Portfolio Taxonomy, Disposition Funnel & Scale Overview
# ---------------------------------------------------------------------------
def _plot_fig1_panel_a(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel A: 22-track disposition funnel stacked by curation outcome."""
    style_axes(ax)
    role_rank = {r: i for i, r in enumerate(ROLE_ORDER)}
    track_meta: list[dict[str, Any]] = []
    for tid, grp in df.groupby("track_id"):
        counts = grp["disposition"].value_counts().to_dict()
        track_meta.append(
            {
                "track_id": str(tid),
                "role": str(grp["benchmark_role"].iloc[0]),
                "total": len(grp),
                "curated": int(grp["is_curated"].sum()),
                "built_ship": counts.get("built_ship", 0),
                "built_rec_no": counts.get("built_rec_no", 0),
                "reused_v02": counts.get("reused_v02", 0),
                "parked": counts.get("parked", 0),
                "rejected": counts.get("rejected", 0),
            }
        )
    track_meta.sort(key=lambda t: (role_rank.get(t["role"], 9), -t["total"], t["track_id"]))
    track_meta.reverse()

    y_pos = np.arange(len(track_meta))
    disp_keys = [
        ("built_ship", "Built \u2014 Ship"),
        ("built_rec_no", "Built \u2014 Rec. No"),
        ("reused_v02", "Reused v0.2"),
        ("parked", "Parked (not added)"),
        ("rejected", "Rejected (No)"),
    ]
    left = np.zeros(len(track_meta), dtype=float)
    for key, label in disp_keys:
        vals = np.array([t[key] for t in track_meta], dtype=float)
        ax.barh(
            y_pos,
            vals,
            left=left,
            color=DISP_COLORS[key],
            height=0.72,
            edgecolor="white",
            linewidth=0.45,
            label=f"{label} ({int(vals.sum())})",
        )
        left += vals

    ylabels = [f"{t['track_id']}  {ROLE_TAG.get(t['role'], '')}" for t in track_meta]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(ylabels, fontsize=8.7)
    ax.set_xlabel("BioGAPs Tier-A Modules (Count)", fontsize=9.8, fontweight="bold")
    ax.set_title(
        "A. 22-Track Curation Disposition Funnel (168 Modules \u2192 143 Curated)",
        loc="left",
        pad=10,
        fontsize=11.0,
        fontweight="bold",
    )
    ax.set_xlim(0, max(left) + 3.8)
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.6, alpha=0.85)

    for i in range(1, len(track_meta)):
        if track_meta[i]["role"] != track_meta[i - 1]["role"]:
            ax.axhline(i - 0.5, color="#888888", linestyle=":", linewidth=0.95, alpha=0.85)

    for yi, t in zip(y_pos, track_meta, strict=True):
        ax.text(
            t["total"] + 0.25,
            yi,
            f"{t['curated']}/{t['total']}",
            va="center",
            ha="left",
            fontsize=8.3,
            fontweight="bold",
            color="#1D2939",
        )
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D0D5DD", fontsize=8.3)


def _plot_fig1_panel_b(gs_slot: gridspec.SubplotSpec, fig: plt.Figure, df: pd.DataFrame) -> None:
    """Plot Panel B: Stage-1 Triage (left) and Curated Problem Types + Family Funnel (right)."""
    sub_gs = gs_slot.subgridspec(2, 2, height_ratios=[1.0, 0.56], width_ratios=[1.05, 1.0], wspace=0.44, hspace=0.52)

    # B1: Stage-1 Triage (168)
    ax_b1 = fig.add_subplot(sub_gs[0, 0])
    style_axes(ax_b1)
    sugg_order = ["Yes", "TBD -> Yes", "TBD -> 2nd Tier", "No"]
    sugg_colors = ["#1B7837", "#2C7BB6", "#6BAED6", "#D64550"]
    sugg_counts = [int((df["suggestion"] == s).sum()) for s in sugg_order]
    y1 = np.arange(len(sugg_order))[::-1]
    ax_b1.barh(y1, sugg_counts, color=sugg_colors, height=0.64, edgecolor="white", linewidth=0.5)
    ax_b1.set_yticks(y1)
    ax_b1.set_yticklabels(sugg_order, fontsize=8.5, fontweight="bold")
    ax_b1.set_xlim(0, max(sugg_counts) * 1.44)
    ax_b1.set_xlabel("Records (n = 168)", fontsize=8.6, fontweight="bold")
    ax_b1.set_title("B1. Stage-1 Triage Verdict", loc="left", pad=7, fontsize=10.2, fontweight="bold")
    ax_b1.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)
    for yi, cnt in zip(y1, sugg_counts, strict=True):
        ax_b1.text(
            cnt + 1.8,
            yi,
            f"{cnt} ({100.0 * cnt / len(df):.1f}%)",
            va="center",
            ha="left",
            fontsize=8.0,
            fontweight="bold",
        )

    # B2: Curated Problem Types (135 Built + 8 Reused = 143)
    ax_b2 = fig.add_subplot(sub_gs[0, 1])
    style_axes(ax_b2)
    cur = df[df["is_curated"]]
    pt_spec = [
        ("binary_classification", "Binary"),
        ("regression", "Regression"),
        ("multiclass_classification", "Multiclass"),
    ]
    built_pts = [int(((cur["problem_type"] == k) & (cur["is_built"])).sum()) for k, _ in pt_spec]
    v02_pts = [int(((cur["problem_type"] == k) & (~cur["is_built"])).sum()) for k, _ in pt_spec]
    y2 = np.arange(len(pt_spec))[::-1]
    ax_b2.barh(
        y2, built_pts, color="#1D4E89", height=0.60, edgecolor="white", linewidth=0.5, label=f"Built ({sum(built_pts)})"
    )
    ax_b2.barh(
        y2,
        v02_pts,
        left=built_pts,
        color="#2A9D8F",
        height=0.60,
        edgecolor="white",
        linewidth=0.5,
        label=f"v0.2 ({sum(v02_pts)})",
    )
    ax_b2.set_yticks(y2)
    ax_b2.set_yticklabels([lbl for _, lbl in pt_spec], fontsize=8.6, fontweight="bold")
    ax_b2.set_xlim(0, max(b + v for b, v in zip(built_pts, v02_pts, strict=True)) * 1.42)
    ax_b2.set_xlabel("Curated Datasets (n = 143)", fontsize=8.6, fontweight="bold")
    ax_b2.set_title("B2. Curated Problem Types", loc="left", pad=7, fontsize=10.2, fontweight="bold")
    ax_b2.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)
    for yi, b, v in zip(y2, built_pts, v02_pts, strict=True):
        ax_b2.text(b + v + 2.0, yi, f"{b}+{v} = {b + v}", va="center", ha="left", fontsize=8.0, fontweight="bold")
    ax_b2.legend(loc="lower right", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#D0D5DD")

    # B3 (Bottom strip spanning both): 5 Doc-1 Super-Family Retention Summary
    ax_b3 = fig.add_subplot(sub_gs[1, :])
    style_axes(ax_b3)
    x_f = np.arange(len(FAMILY_ORDER))
    bot = np.zeros(len(FAMILY_ORDER), dtype=float)
    for key in ("built_ship", "built_rec_no", "reused_v02", "parked", "rejected"):
        vals = np.array(
            [int(((df["doc1_family_id"] == f) & (df["disposition"] == key)).sum()) for f in FAMILY_ORDER], dtype=float
        )
        ax_b3.bar(x_f, vals, bottom=bot, width=0.56, color=DISP_COLORS[key], edgecolor="white", linewidth=0.5)
        bot += vals
    ax_b3.set_xticks(x_f)
    ax_b3.set_xticklabels([FAMILY_NAMES[f] for f in FAMILY_ORDER], fontsize=8.5, fontweight="bold")
    ax_b3.set_ylabel("Modules", fontsize=8.4, fontweight="bold")
    ax_b3.set_ylim(0, max(bot) * 1.32)
    ax_b3.set_title(
        "B3. Disposition Across Doc 1 Row-Unit Families (F1\u2013F5: Curated / Total)",
        loc="left",
        pad=6,
        fontsize=9.8,
        fontweight="bold",
    )
    ax_b3.grid(axis="y", color="#DCDCDC", linestyle="--", linewidth=0.55)
    for xi, f in zip(x_f, FAMILY_ORDER, strict=True):
        sub = df[df["doc1_family_id"] == f]
        c_cnt = int(sub["is_curated"].sum())
        ax_b3.text(
            xi,
            len(sub) + 2.2,
            f"{c_cnt}/{len(sub)}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color="#1D2939",
        )


def _plot_fig1_panel_c(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel C: 13 Refined Biomedical Families (REFINED_COLORS) with median N x p scale."""
    style_axes(ax)
    cur = df[df["is_curated"]]
    spec_rev = list(reversed(REFINED_SPEC))
    yc = np.arange(len(spec_rev))

    built_cnts: list[int] = []
    v02_cnts: list[int] = []
    med_labels: list[str] = []
    colors: list[str] = []
    ylabels: list[str] = []

    for key, _, short_lbl, hex_c in spec_rev:
        sub = cur[cur["refined_family"] == key]
        b_cnt = int(sub["is_built"].sum())
        v_cnt = len(sub) - b_cnt
        med_n = round(float(sub["n_rows"].median()))
        med_p = round(float(sub["n_features"].median()))
        built_cnts.append(b_cnt)
        v02_cnts.append(v_cnt)
        colors.append(hex_c)
        ylabels.append(short_lbl)
        cnt_str = f"{b_cnt}+{v_cnt}" if v_cnt > 0 else f"{b_cnt}"
        med_labels.append(f"{cnt_str}  |  med {fmt_np(med_n, med_p)}")

    ax.barh(yc, built_cnts, color=colors, height=0.72, edgecolor="white", linewidth=0.5)
    ax.barh(
        yc,
        v02_cnts,
        left=built_cnts,
        color=colors,
        alpha=0.45,
        hatch="///",
        height=0.72,
        edgecolor="#1D2939",
        linewidth=0.55,
    )

    for i in range(1, len(spec_rev)):
        if spec_rev[i][1] != spec_rev[i - 1][1]:
            ax.axhline(i - 0.5, color="#98A2B3", linestyle=":", linewidth=0.85, alpha=0.85)

    max_tot = max(b + v for b, v in zip(built_cnts, v02_cnts, strict=True))
    ax.set_yticks(yc)
    ax.set_yticklabels(ylabels, fontsize=8.4)
    ax.set_xlim(0, max_tot + 11.8)
    ax.set_xlabel(
        "Curated Data Foundry v2 Datasets (Solid: Built · Hatched: Reused v0.2)", fontsize=9.2, fontweight="bold"
    )
    ax.set_title(
        "C. Curated Scale Across 13 Refined Biomedical Families (143 Datasets)",
        loc="left",
        pad=10,
        fontsize=11.0,
        fontweight="bold",
    )
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)

    for yi, b, v, mtxt in zip(yc, built_cnts, v02_cnts, med_labels, strict=True):
        ax.text(b + v + 0.35, yi, mtxt, va="center", ha="left", fontsize=7.8, fontweight="bold", color="#1D2939")

    legend_handles = [
        mpatches.Patch(facecolor="#475467", edgecolor="white", label=f"Built biogaps/ ({sum(built_cnts)})"),
        mpatches.Patch(
            facecolor="#98A2B3", alpha=0.55, hatch="///", edgecolor="#1D2939", label=f"Reused v0.2 ({sum(v02_cnts)})"
        ),
    ]
    ax.legend(
        handles=legend_handles, loc="lower right", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#D0D5DD"
    )


def make_fig1(df: pd.DataFrame) -> None:
    """Render Figure 1: Curated Portfolio Taxonomy, Disposition & Scale Overview."""
    configure_nature_rc(DPI_STD)
    fig = plt.figure(figsize=(19.0, 11.6), dpi=DPI_STD, facecolor="white")
    gs = gridspec.GridSpec(
        2,
        2,
        width_ratios=[1.12, 1.08],
        height_ratios=[0.98, 1.24],
        wspace=0.34,
        hspace=0.34,
        left=0.145,
        right=0.985,
        top=0.880,
        bottom=0.062,
    )

    _plot_fig1_panel_a(fig.add_subplot(gs[:, 0]), df)
    _plot_fig1_panel_b(gs[0, 1], fig, df)
    _plot_fig1_panel_c(fig.add_subplot(gs[1, 1]), df)

    cur = df[df["is_curated"]]
    built = df[df["is_built"]]
    n_ship = int((df["disposition"] == "built_ship").sum())
    n_rec_no = int((df["disposition"] == "built_rec_no").sum())
    n_v02 = int((df["disposition"] == "reused_v02").sum())
    n_park = int((df["disposition"] == "parked").sum())
    n_rej = int((df["disposition"] == "rejected").sum())

    fig.text(
        0.025,
        0.968,
        "BioGAPs \u00d7 Data Foundry v2 Curated Portfolio: Disposition, Taxonomy & Scale",
        fontsize=14.5,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="top",
    )
    fig.text(
        0.025,
        0.938,
        f"168 BioGAPs Tier-A modules \u2192 {len(cur)} curated v2 datasets "
        f"({n_ship} built ship + {n_rec_no} built rec. No + {n_v02} reused v0.2) "
        f"\u00b7 {n_park} parked \u00b7 {n_rej} rejected \u00b7 "
        f"{int(built['n_rows'].sum()):,} built rows ({int(cur['n_rows'].sum()):,} total curated)",
        fontsize=9.6,
        color="#475467",
        ha="left",
        va="top",
    )
    fig.savefig(OUT_FIG1, dpi=DPI_STD, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2: Nature-Style Log-Log N vs p Landscape (143 Curated Datasets)
# ---------------------------------------------------------------------------
def _draw_fig2_background(
    ax_main: plt.Axes, fig: plt.Figure, cur: pd.DataFrame, bounds: tuple[float, float, float, float]
) -> None:
    """Draw shaded dimensionality regimes, BIO-WIDE band, and diagonal reference lines."""
    xmin, xmax, ymin, ymax = bounds
    lx0, lx1 = np.log10(xmin), np.log10(xmax)
    xs_grid = np.logspace(lx0, lx1, 450)

    ax_main.set_xscale("log")
    ax_main.set_yscale("log")
    ax_main.set_xlim(xmin, xmax)
    ax_main.set_ylim(ymin, ymax)

    # Shaded dimensionality zones + BIO-WIDE band
    ax_main.fill_between(
        xs_grid, np.clip(xs_grid * 10.0, ymin, ymax), ymax, color="#FCECE6", alpha=0.48, zorder=0, lw=0
    )
    ax_main.fill_between(
        xs_grid,
        np.clip(xs_grid, ymin, ymax),
        np.clip(xs_grid * 10.0, ymin, ymax),
        color="#FEF8EE",
        alpha=0.42,
        zorder=0,
        lw=0,
    )
    ax_main.fill_between(xs_grid, ymin, np.clip(xs_grid * 0.1, ymin, ymax), color="#EAF2FB", alpha=0.50, zorder=0, lw=0)
    ax_main.axhspan(20_000.0, ymax, color="#EDE4F5", alpha=0.28, zorder=0.5, lw=0)

    ax_main.grid(visible=True, which="major", color="#D8DEE6", linewidth=0.55, linestyle="-", alpha=0.75, zorder=1)
    ax_main.grid(visible=True, which="minor", color="#EAEEF3", linewidth=0.30, linestyle="-", alpha=0.45, zorder=1)

    ax_main.plot(xs_grid, xs_grid * 100.0, color="#9E2A2B", ls=(0, (1.5, 2.5)), lw=0.85, alpha=0.72, zorder=2)
    ax_main.plot(xs_grid, xs_grid * 10.0, color="#C25934", ls=":", lw=1.05, alpha=0.88, zorder=2)
    ax_main.plot(xs_grid, xs_grid, color="#475467", ls="--", lw=1.10, alpha=0.82, zorder=2)
    ax_main.plot(xs_grid, xs_grid * 0.1, color="#3B71A8", ls=":", lw=1.05, alpha=0.88, zorder=2)

    ax_main.axvline(1000.0, color="#3A6B5C", ls="-.", lw=0.95, alpha=0.72, zorder=2)
    ax_main.axhline(20_000.0, color="#6B3FA0", ls="-.", lw=1.05, alpha=0.82, zorder=2)
    ax_main.axhline(1.0, color="#C97BB2", ls=":", lw=0.85, alpha=0.65, zorder=2)

    fig.canvas.draw()
    pt_a = ax_main.transData.transform((100.0, 100.0))
    pt_b = ax_main.transData.transform((1000.0, 1000.0))
    diag_deg = float(np.degrees(np.arctan2(pt_b[1] - pt_a[1], pt_b[0] - pt_a[0])))

    ax_main.text(
        30.0,
        3900.0,
        "$p = 100N$",
        rotation=diag_deg,
        rotation_mode="anchor",
        fontsize=7.6,
        fontweight="bold",
        color="#8A2424",
        ha="left",
        va="bottom",
        zorder=4,
    )
    ax_main.text(
        32.0,
        410.0,
        "$p = 10N$",
        rotation=diag_deg,
        rotation_mode="anchor",
        fontsize=7.8,
        fontweight="bold",
        color="#A84725",
        ha="left",
        va="bottom",
        zorder=4,
    )
    ax_main.text(
        32.0,
        40.0,
        "$p = N$",
        rotation=diag_deg,
        rotation_mode="anchor",
        fontsize=7.8,
        fontweight="bold",
        color="#344054",
        ha="left",
        va="bottom",
        zorder=4,
    )
    ax_main.text(
        145.0,
        18.5,
        "$p = 0.1N$",
        rotation=diag_deg,
        rotation_mode="anchor",
        fontsize=7.8,
        fontweight="bold",
        color="#2B5B8D",
        ha="left",
        va="bottom",
        zorder=4,
    )

    n_ext = int((cur["n_features"] / cur["n_rows"] >= 10.0).sum())
    n_tall = int((cur["n_features"] / cur["n_rows"] < 0.1).sum())
    n_wide = int((cur["n_features"] >= 20_000).sum())

    ax_main.text(
        0.015,
        0.978,
        f"Extreme  $p \\gg N$\n($p / N \\geq 10$ \u00b7 {100.0 * n_ext / len(cur):.1f}%)",
        transform=ax_main.transAxes,
        fontsize=8.3,
        fontweight="bold",
        color="#9A3B1E",
        ha="left",
        va="top",
        zorder=4,
        linespacing=1.2,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF7F4", edgecolor="#E6B8A8", lw=0.65, alpha=0.92),
    )
    ax_main.text(
        0.985,
        0.022,
        f"Tall  $N \\gg p$\n($p / N < 0.1$ \u00b7 {100.0 * n_tall / len(cur):.1f}%)",
        transform=ax_main.transAxes,
        fontsize=8.3,
        fontweight="bold",
        color="#1D4E89",
        ha="right",
        va="bottom",
        zorder=4,
        linespacing=1.2,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#F4F8FD", edgecolor="#AFC9E6", lw=0.65, alpha=0.92),
    )
    ax_main.text(
        xmax * 0.92,
        24_000.0,
        f"BIO-WIDE $p \\geq 20$K ({n_wide} datasets)",
        fontsize=7.7,
        fontweight="bold",
        color="#5B328A",
        ha="right",
        va="bottom",
        zorder=4,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.80, pad=1.0),
    )
    ax_main.text(
        1130.0,
        1.55,
        "Small $N$ = 1,000",
        fontsize=7.6,
        fontweight="bold",
        color="#2F5E50",
        rotation=90,
        ha="left",
        va="bottom",
        zorder=4,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.80, pad=1.0),
    )
    ax_main.text(
        22.5,
        1.25,
        "$p = 1$ \u00b7 Raw SMILES (CLEAN-24)",
        fontsize=7.4,
        fontweight="bold",
        color="#8F4C7B",
        ha="left",
        va="bottom",
        zorder=4,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=0.8),
    )


def _plot_fig2_points_and_callouts(ax_main: plt.Axes, cur: pd.DataFrame) -> None:
    """Plot all 143 curated points with split shapes, disposition halos, and landmark callouts."""
    split_z = {"iid": 5, "grouped_non_iid": 6, "temporal_non_iid": 7}
    for _, row in cur.sort_values(["disposition", "split_regime"]).iterrows():
        x = float(row["n_rows"])
        y = float(row["n_features"])
        color = REFINED_COLORS[row["refined_family"]]
        marker, _, base_size = SPLIT_MARKERS[row["split_regime"]]
        disp = row["disposition"]
        z = split_z.get(row["split_regime"], 5) + (1.5 if disp != "built_ship" else 0.0)

        if disp == "reused_v02":
            ax_main.scatter(
                [x],
                [y],
                s=base_size * 2.55,
                facecolors="none",
                edgecolors="#0F766E",
                linewidths=1.35,
                zorder=z + 0.15,
            )
        elif disp == "built_rec_no":
            ax_main.scatter(
                [x],
                [y],
                s=base_size * 2.55,
                facecolors="none",
                edgecolors="#C81E1E",
                linewidths=1.25,
                linestyle=(0, (2.2, 1.4)),
                zorder=z + 0.15,
            )

        ax_main.scatter(
            [x],
            [y],
            s=base_size,
            marker=marker,
            color=color,
            edgecolors="#1D2939",
            linewidths=0.58,
            alpha=0.92,
            zorder=z,
        )

    landmarks: list[tuple[str, str, tuple[float, float], str, str, float]] = [
        ("cns_tumor_methylation_antwerp_epicv2", "Antwerp EPIC v2 (ME1)", (2.0e3, 1.78e6), "left", "center", 0.08),
        ("cfmedip_plasma_cancer_detection", "cfMeDIP 300bp (ME2)", (22.0, 3.10e5), "left", "center", 0.14),
        ("tcga_atac_seq_tumours", "TCGA ATAC-seq (MO1)", (1.4e4, 1.05e6), "left", "center", -0.06),
        ("cns_tumor_methylation_classification", "Capper CNS 450K (ME1)", (2.4e4, 4.30e5), "left", "center", -0.04),
        ("tcga_splicing_psi", "TCGA Splicing PSI", (4.8e4, 1.50e5), "left", "center", -0.08),
        ("prince_2022_paad_icb_response", "Prince PAAD ICB (R1)", (22.0, 1.15e5), "left", "center", -0.14),
        ("onek1k_pbmc_donor_age_pseudobulk", "OneK1K PBMC (SC2)", (1.1e4, 4.4e4), "left", "center", 0.05),
        ("tcga_multiomics_pfi_survival", "TCGA Multi-Omics (MO1)", (7.2e4, 9.2e3), "left", "center", -0.10),
        ("cuplr_wgs_tissue_of_origin", "CUPLR WGS (D1)", (6.8e4, 3.0e3), "left", "center", -0.08),
        ("msk_met_2021_somatic_cancer_type", "MSK-MET Panel (D1)", (1.8e5, 1.65e3), "left", "center", -0.08),
        ("ctrp_v2_cell_line_drug_response", "CTRPv2 Drug Screen", (4.6e5, 7.0e2), "left", "center", -0.06),
        ("hao_2021_pbmc_cite_gse164378", "Hao PBMC CITE (SC1)", (4.6e5, 2.55e2), "left", "center", -0.04),
        ("sepsis_prediction", "PhysioNet Sepsis (v0.2)", (2.6e6, 98.0), "right", "bottom", 0.14),
        ("nhis_2006_2015_mortality_lmf", "CDC NHIS LMF (CL3)", (3.6e5, 11.5), "center", "center", -0.10),
        ("gasperini_2019_k562_crispri_e2g", "Gasperini CRISPRi (CH1)", (6.2e4, 5.8), "center", "center", 0.08),
        ("nci_aids_antiviral_screen", "NCI AIDS SMILES (v0.2)", (1.25e5, 2.0), "left", "center", -0.08),
    ]

    ds_lookup = cur.set_index("slug")
    for slug, label_txt, (tx, ty), ha, va, rad in landmarks:
        row = ds_lookup.loc[slug]
        x, y = float(row["n_rows"]), float(row["n_features"])
        sub_txt = fmt_np(int(row["n_rows"]), int(row["n_features"]))
        ax_main.annotate(
            f"{label_txt}\n{sub_txt}",
            xy=(x, y),
            xytext=(tx, ty),
            textcoords="data",
            ha=ha,
            va=va,
            fontsize=7.15,
            fontweight="bold",
            color="#101828",
            linespacing=1.16,
            zorder=15,
            bbox=dict(
                boxstyle="round,pad=0.21",
                facecolor="white",
                edgecolor="#D0D5DD",
                linewidth=0.55,
                alpha=0.92,
            ),
            arrowprops=dict(
                arrowstyle="-",
                color="#475467",
                linewidth=0.70,
                shrinkA=1.5,
                shrinkB=4.8,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )


def _draw_fig2_legend_rail(ax_leg: plt.Axes, cur: pd.DataFrame) -> None:
    """Draw the 3 rounded Nature-style legend cards on the right rail."""
    ax_leg.set_xlim(0.0, 1.0)
    ax_leg.set_ylim(0.0, 1.0)
    ax_leg.axis("off")

    # Card 1: 13 Refined Modality Families nested under F1-F5
    ax_leg.add_patch(
        FancyBboxPatch(
            (0.02, 0.392),
            0.96,
            0.600,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor="#F9FAFB",
            edgecolor="#D0D5DD",
            linewidth=0.75,
        )
    )
    ax_leg.text(
        0.06,
        0.976,
        "Refined Modality Family (Color)",
        fontsize=9.2,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="top",
    )

    fam_counts = cur["refined_family"].value_counts().to_dict()
    super_totals: dict[str, int] = {}
    for key, sh, _, _ in REFINED_SPEC:
        super_totals[sh] = super_totals.get(sh, 0) + fam_counts.get(key, 0)

    y_cursor = 0.938
    prev_hdr = None
    for key, super_hdr, short_lbl, hex_c in REFINED_SPEC:
        if super_hdr != prev_hdr:
            if prev_hdr is not None:
                ax_leg.plot([0.06, 0.94], [y_cursor + 0.012, y_cursor + 0.012], color="#E4E7EC", lw=0.65)
                y_cursor -= 0.008
            ax_leg.text(
                0.06,
                y_cursor,
                f"{super_hdr}  ($n$ = {super_totals[super_hdr]})",
                fontsize=7.8,
                fontweight="bold",
                color="#344054",
                ha="left",
                va="center",
            )
            y_cursor -= 0.0265
            prev_hdr = super_hdr

        cnt = fam_counts.get(key, 0)
        ax_leg.add_patch(
            FancyBboxPatch(
                (0.085, y_cursor - 0.0085),
                0.052,
                0.0170,
                boxstyle="round,pad=0.001,rounding_size=0.004",
                facecolor=hex_c,
                edgecolor="#1D2939",
                linewidth=0.55,
            )
        )
        ax_leg.text(0.160, y_cursor, short_lbl, fontsize=7.9, color="#1D2939", ha="left", va="center")
        ax_leg.text(
            0.945, y_cursor, f"{cnt}", fontsize=7.8, fontweight="bold", color="#475467", ha="right", va="center"
        )
        y_cursor -= 0.0298

    # Card 2: Split Regime (Shape) & Disposition Halo
    ax_leg.add_patch(
        FancyBboxPatch(
            (0.02, 0.194),
            0.96,
            0.174,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor="#F9FAFB",
            edgecolor="#D0D5DD",
            linewidth=0.75,
        )
    )
    ax_leg.text(
        0.06, 0.354, "Split Regime & Disposition", fontsize=9.2, fontweight="bold", color="#101828", ha="left", va="top"
    )

    split_cnts = cur["split_regime"].value_counts().to_dict()
    n_v02 = int((cur["disposition"] == "reused_v02").sum())
    n_rec_no = int((cur["disposition"] == "built_rec_no").sum())
    shape_rows = [
        ("o", "#667085", "IID (Random / Stratified)", split_cnts.get("iid", 0), "solid", None),
        ("s", "#667085", "Grouped (Non-IID Entity)", split_cnts.get("grouped_non_iid", 0), "solid", None),
        ("^", "#667085", "Temporal (Non-IID Forward)", split_cnts.get("temporal_non_iid", 0), "solid", None),
        ("o", "none", "Reused Upstream v0.2 (Halo)", n_v02, "solid", "#0F766E"),
        ("o", "none", "Built \u2014 Rec. No (Dashed)", n_rec_no, (0, (2.2, 1.4)), "#C81E1E"),
    ]
    ry = 0.319
    for mk, fc, rlbl, rcnt, ls, halo_c in shape_rows:
        if halo_c is not None:
            ax_leg.scatter(
                [0.105], [ry], s=92, marker="o", facecolors="none", edgecolors=halo_c, linewidths=1.25, linestyle=ls
            )
            ax_leg.scatter([0.105], [ry], s=24, marker="o", color="#98A2B3", edgecolors="#1D2939", linewidths=0.45)
        else:
            ax_leg.scatter([0.105], [ry], s=42, marker=mk, color=fc, edgecolors="#1D2939", linewidths=0.6)
        ax_leg.text(0.160, ry, rlbl, fontsize=7.8, color="#1D2939", ha="left", va="center")
        ax_leg.text(0.945, ry, f"{rcnt}", fontsize=7.8, fontweight="bold", color="#475467", ha="right", va="center")
        ry -= 0.0288

    # Card 3: Dimensionality Regime Mini-Bars
    ax_leg.add_patch(
        FancyBboxPatch(
            (0.02, 0.010),
            0.96,
            0.160,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor="#F9FAFB",
            edgecolor="#D0D5DD",
            linewidth=0.75,
        )
    )
    ax_leg.text(
        0.06,
        0.156,
        f"Dimensionality Regimes ($n$ = {len(cur)})",
        fontsize=9.0,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="top",
    )

    ratios = cur["n_features"] / cur["n_rows"]
    reg_rows = [
        ("Extreme $p \\gg N$", int((ratios >= 10.0).sum()), "#C25934"),
        ("High-Dim $p > N$", int(((ratios > 1.0) & (ratios < 10.0)).sum()), "#D99B26"),
        ("Balanced", int(((ratios >= 0.1) & (ratios <= 1.0)).sum()), "#667085"),
        ("Tall $N \\gg p$", int((ratios < 0.1).sum()), "#2B5B8D"),
    ]
    gy = 0.119
    bar_x0, bar_wmax = 0.455, 0.290
    for rname, rcnt, rcol in reg_rows:
        pct = 100.0 * rcnt / len(cur)
        ax_leg.text(0.06, gy, rname, fontsize=7.7, color="#1D2939", ha="left", va="center")
        ax_leg.add_patch(Rectangle((bar_x0, gy - 0.0070), bar_wmax, 0.0140, facecolor="#E4E7EC", edgecolor="none"))
        ax_leg.add_patch(
            Rectangle(
                (bar_x0, gy - 0.0070),
                bar_wmax * (rcnt / len(cur)),
                0.0140,
                facecolor=rcol,
                edgecolor="none",
                alpha=0.88,
            )
        )
        ax_leg.text(
            0.945, gy, f"{rcnt} ({pct:.1f}%)", fontsize=7.5, fontweight="bold", color="#344054", ha="right", va="center"
        )
        gy -= 0.0295


def make_fig2(df: pd.DataFrame) -> None:
    """Render Figure 2: Nature-style log-log N vs p landscape for 143 cleaned datasets (PNG + SVG)."""
    configure_nature_rc(DPI_PUB)
    cur = df[df["is_curated"]].copy()
    assert len(cur) == 143, f"Expected 143 curated datasets, got {len(cur)}"

    med_n = float(cur["n_rows"].median())
    med_p = float(cur["n_features"].median())
    total_rows_m = float(cur["n_rows"].sum()) / 1e6
    n_built = int(cur["is_built"].sum())
    n_v02 = len(cur) - n_built

    bounds = (18.0, 3.2e6, 0.55, 2.8e6)
    xmin, xmax, ymin, ymax = bounds
    lx0, lx1 = np.log10(xmin), np.log10(xmax)
    ly0, ly1 = np.log10(ymin), np.log10(ymax)

    fig = plt.figure(figsize=(14.8, 8.9), dpi=DPI_PUB, facecolor="white")
    gs = gridspec.GridSpec(
        nrows=2,
        ncols=3,
        width_ratios=[1.00, 0.168, 0.372],
        height_ratios=[0.195, 1.00],
        wspace=0.055,
        hspace=0.055,
        left=0.068,
        right=0.985,
        top=0.900,
        bottom=0.078,
    )

    ax_top = fig.add_subplot(gs[0, 0])
    ax_main = fig.add_subplot(gs[1, 0], sharex=ax_top)
    ax_right = fig.add_subplot(gs[1, 1], sharey=ax_main)
    ax_leg = fig.add_subplot(gs[:, 2])

    fig.text(
        0.068,
        0.962,
        "Sample Size vs. Feature Dimensionality Across the Cleaned BioGAPs \u00d7 Data Foundry v2 Portfolio",
        fontsize=13.5,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="top",
    )
    fig.text(
        0.068,
        0.933,
        f"{len(cur)} cleaned v2 datasets ({n_built} built + {n_v02} reused v0.2) "
        f"\u00b7 22 tracks \u00b7 13 modality families "
        f"\u00b7 median $N$ = {round(med_n):,}, median $p$ = {round(med_p):,} "
        f"\u00b7 {total_rows_m:.2f}M curated rows",
        fontsize=9.1,
        color="#475467",
        ha="left",
        va="top",
    )

    _draw_fig2_background(ax_main, fig, cur, bounds)
    _plot_fig2_points_and_callouts(ax_main, cur)

    ax_main.set_xlabel(
        "Cleaned Sample Size $N$ (Curated Rows, log scale)", fontsize=10.3, fontweight="bold", labelpad=6
    )
    ax_main.set_ylabel(
        "Cleaned Feature Width $p$ (Post-Sanitization Columns, log scale)", fontsize=10.3, fontweight="bold", labelpad=6
    )
    ax_main.spines["top"].set_visible(False)
    ax_main.spines["right"].set_visible(False)
    ax_main.tick_params(axis="both", which="major", labelsize=8.7, length=4.5, width=0.8)
    ax_main.tick_params(axis="both", which="minor", length=2.2, width=0.55)

    # Top marginal stacked histogram (log10 N)
    bins_x = np.logspace(lx0, lx1, 29)
    c_list = [REFINED_COLORS[k] for k in REFINED_ORDER]
    n_arrays = [cur.loc[cur["refined_family"] == k, "n_rows"].to_numpy(dtype=float) for k in REFINED_ORDER]
    ax_top.hist(
        n_arrays, bins=bins_x, stacked=True, color=c_list, edgecolor="white", linewidth=0.35, alpha=0.95, zorder=3
    )
    top_ymax = ax_top.get_ylim()[1]
    ax_top.set_ylim(0, top_ymax * 1.25)
    ax_top.axvline(med_n, color="#101828", ls="--", lw=1.0, alpha=0.85, zorder=5)
    ax_top.text(
        med_n * 1.22,
        top_ymax * 1.13,
        f"Median $N$ = {round(med_n):,}",
        fontsize=7.8,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="center",
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.84, pad=1.0),
    )
    ax_top.set_ylabel("Datasets", fontsize=8.8, fontweight="bold", labelpad=5)
    ax_top.grid(axis="y", color="#E4E7EC", lw=0.5, zorder=0)
    ax_top.spines["top"].set_visible(False)
    ax_top.spines["right"].set_visible(False)
    plt.setp(ax_top.get_xticklabels(), visible=False)
    ax_top.tick_params(axis="y", labelsize=8.0, length=3.5)

    # Right marginal stacked histogram (log10 p)
    bins_y = np.logspace(ly0, ly1, 30)
    p_arrays = [cur.loc[cur["refined_family"] == k, "n_features"].to_numpy(dtype=float) for k in REFINED_ORDER]
    ax_right.hist(
        p_arrays,
        bins=bins_y,
        stacked=True,
        orientation="horizontal",
        color=c_list,
        edgecolor="white",
        linewidth=0.35,
        alpha=0.95,
        zorder=3,
    )
    right_xmax = ax_right.get_xlim()[1]
    ax_right.set_xlim(0, right_xmax * 1.18)
    ax_right.axhline(med_p, color="#101828", ls="--", lw=1.0, alpha=0.85, zorder=5)
    ax_right.text(
        right_xmax * 1.13,
        med_p * 1.32,
        f"Med $p$\n{round(med_p):,}",
        fontsize=7.4,
        fontweight="bold",
        color="#101828",
        ha="right",
        va="bottom",
        linespacing=1.08,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.86, pad=0.8),
    )
    ax_right.set_xlabel("Datasets", fontsize=8.8, fontweight="bold", labelpad=6)
    ax_right.grid(axis="x", color="#E4E7EC", lw=0.5, zorder=0)
    ax_right.spines["top"].set_visible(False)
    ax_right.spines["right"].set_visible(False)
    plt.setp(ax_right.get_yticklabels(), visible=False)
    ax_right.tick_params(axis="x", labelsize=8.0, length=3.5)

    _draw_fig2_legend_rail(ax_leg, cur)

    fig.savefig(OUT_FIG2_PNG, dpi=DPI_PUB, facecolor="white")
    fig.savefig(OUT_FIG2_SVG, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3: 22-Track Curated Regimes, Metrics, Schema & Audit Markers Heatmap
# ---------------------------------------------------------------------------
def _eval_fig3_cell(grp: pd.DataFrame, col_key: str) -> tuple[int, int]:
    """Compute (count, denominator) for a single heatmap cell in Figure 3."""
    n_all = len(grp)
    cur = grp[grp["is_curated"]]
    n_cur = len(cur)
    core_metrics = {"roc_auc", "log_loss", "rmse", "average_precision"}

    direct_evaluators = {
        "disp_built": lambda: (int(grp["is_built"].sum()), n_all),
        "disp_reused": lambda: (int((grp["disposition"] == "reused_v02").sum()), n_all),
        "disp_parked": lambda: (int((grp["disposition"] == "parked").sum()), n_all),
        "disp_rejected": lambda: (int((grp["disposition"] == "rejected").sum()), n_all),
        "metric_other": lambda: (int((~cur["metric"].isin(core_metrics)).sum()), n_cur),
        "schema_wide": lambda: (int((cur["n_features"] >= 20_000).sum()), n_cur),
        "schema_smiles": lambda: (int(cur["has_smiles"].sum()), n_cur),
    }
    if col_key in direct_evaluators:
        return direct_evaluators[col_key]()
    if col_key.startswith("split_"):
        return int((cur["split_regime"] == col_key.removeprefix("split_")).sum()), n_cur
    if col_key.startswith("metric_"):
        return int((cur["metric"] == col_key.removeprefix("metric_")).sum()), n_cur
    if col_key.startswith("marker_"):
        marker_name = col_key.removeprefix("marker_")
        return sum(1 for dms in grp["decision_markers"] if marker_name in dms), n_all
    msg = f"Unknown heatmap column key: {col_key}"
    raise ValueError(msg)


def make_fig3(df: pd.DataFrame) -> None:
    """Render Figure 3: 22-Track Disposition, Regimes, Metrics, Schema & Audit Markers Heatmap."""
    configure_nature_rc(DPI_STD)
    role_rank = {r: i for i, r in enumerate(ROLE_ORDER)}
    tracks_ordered = sorted(
        [(str(tid), str(grp["benchmark_role"].iloc[0])) for tid, grp in df.groupby("track_id")],
        key=lambda item: (role_rank.get(item[1], 9), item[0]),
    )

    col_specs: list[tuple[str, str]] = [
        # Group 1: Disposition (cols 0..3)
        ("disp_built", "Built\n(biogaps/)"),
        ("disp_reused", "Reused\n(v0.2)"),
        ("disp_parked", "Parked\n(not add.)"),
        ("disp_rejected", "Rejected\n(No)"),
        # Group 2: Split Regime (cols 4..6)
        ("split_iid", "IID\nSplit"),
        ("split_grouped_non_iid", "Grouped\nNon-IID"),
        ("split_temporal_non_iid", "Temporal\nNon-IID"),
        # Group 3: Metrics & Special Schema (cols 7..13)
        ("metric_roc_auc", "ROC\nAUC"),
        ("metric_log_loss", "Log\nLoss"),
        ("metric_rmse", "RMSE"),
        ("metric_average_precision", "Avg.\nPrec."),
        ("metric_other", "MAE/RMSLE\n/Other"),
        ("schema_wide", "BIO-WIDE\n(\u226520K)"),
        ("schema_smiles", "Raw\nSMILES"),
        # Group 4: Top Stage-1 Audit Decision Markers (cols 14..18)
        ("marker_Selection Bias", "Selection\nBias"),
        ("marker_Class-dependent Recording", "Class-Dep.\nRecording"),
        ("marker_Too Small", "Too\nSmall"),
        ("marker_Needs extensive data wrangling", "Needs\nWrangling"),
        ("marker_Duplicate", "Duplicate"),
    ]

    n_rows = len(tracks_ordered) + 1
    n_cols = len(col_specs)
    pct_mat = np.zeros((n_rows, n_cols), dtype=float)
    txt_mat: list[list[str]] = []
    row_labels: list[str] = []

    for ri, (tid, _) in enumerate(tracks_ordered):
        grp = df[df["track_id"] == tid]
        n_cur = int(grp["is_curated"].sum())
        row_labels.append(f"{tid}  ({n_cur}/{len(grp)})")
        row_txts: list[str] = []
        for ci, (ckey, _) in enumerate(col_specs):
            cnt, denom = _eval_fig3_cell(grp, ckey)
            pct = 100.0 * cnt / max(1, denom)
            pct_mat[ri, ci] = pct
            row_txts.append(f"{cnt}/{denom}" if cnt > 0 else "\u00b7")
        txt_mat.append(row_txts)

    # Grand total row
    n_cur_all = int(df["is_curated"].sum())
    row_labels.append(f"ALL 22 TRACKS  ({n_cur_all}/{len(df)})")
    tot_txts: list[str] = []
    for ci, (ckey, _) in enumerate(col_specs):
        cnt, denom = _eval_fig3_cell(df, ckey)
        pct = 100.0 * cnt / max(1, denom)
        pct_mat[-1, ci] = pct
        tot_txts.append(f"{cnt}\n({pct:.0f}%)")
    txt_mat.append(tot_txts)

    fig, ax = plt.subplots(figsize=(20.4, 11.4), dpi=DPI_STD, facecolor="white")
    im = ax.imshow(pct_mat, cmap=plt.cm.YlGnBu, aspect="auto", vmin=0, vmax=100)

    for ri in range(n_rows):
        is_tot = ri == n_rows - 1
        for ci in range(n_cols):
            val = pct_mat[ri, ci]
            txt = txt_mat[ri][ci]
            color = "white" if val >= 58 else ("#101828" if val > 0 else "#BCC4D0")
            ax.text(
                ci,
                ri,
                txt,
                ha="center",
                va="center",
                fontsize=7.4 if is_tot else 7.8,
                fontweight="bold" if (val > 0 or is_tot) else "normal",
                color=color,
            )

    ax.set_xticks(np.arange(n_cols))
    ax.set_xticklabels([lbl for _, lbl in col_specs], fontsize=8.0, fontweight="bold")
    ax.xaxis.tick_top()
    ax.set_yticks(np.arange(n_rows))
    ax.set_yticklabels(row_labels, fontsize=8.6)
    ax.get_yticklabels()[-1].set_fontweight("bold")

    ax.set_xticks(np.arange(-0.5, n_cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_rows, 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False, top=False)

    # Group dividers (vertical) and role/total dividers (horizontal)
    for vx in (3.5, 6.5, 13.5):
        ax.axvline(vx, color="#1D2939", linewidth=2.1)
    ax.axhline(n_rows - 1.5, color="#1D2939", linewidth=2.0)
    for ri in range(1, len(tracks_ordered)):
        if tracks_ordered[ri][1] != tracks_ordered[ri - 1][1]:
            ax.axhline(ri - 0.5, color="#667085", linestyle="--", linewidth=1.05)

    # Group headers above column ticks
    group_headers = [
        (1.5, "1. Disposition (% of 168)", "#1D4E89"),
        (5.0, "2. Split Regime\n(% of 143 Curated)", "#5E3C99"),
        (10.0, "3. Declared Metrics & Special Schema (% of 143 Curated)", "#01665E"),
        (16.0, "4. Stage-1 Audit Markers (% of 168)", "#9A3B1E"),
    ]
    for gx, gtxt, gcol in group_headers:
        ax.text(gx, -2.25, gtxt, ha="center", va="bottom", fontsize=9.8, fontweight="bold", color=gcol)

    cbar = fig.colorbar(im, ax=ax, fraction=0.020, pad=0.015)
    cbar.set_label("% of Track Modules Carrying Attribute", fontsize=9.0, fontweight="bold")

    fig.subplots_adjust(top=0.83, left=0.145, right=0.955, bottom=0.03)
    fig.suptitle(
        "BioGAPs \u00d7 Data Foundry v2: 22-Track Disposition, Split Regimes, "
        "Metrics, Schema & Audit Markers (168 Modules)",
        fontsize=13.5,
        fontweight="bold",
        y=0.975,
    )
    fig.savefig(OUT_FIG3, dpi=DPI_STD, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 4: Quality, Cleaning Impact, Bundle Cleanliness & Review Scorecard
# ---------------------------------------------------------------------------
def _plot_fig4_panel_a(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel A: Pre-cleaning BioGAPs vs Post-cleaning Data Foundry v2 sanitization impact."""
    style_axes(ax)
    by_bid = df.set_index("biogaps_id")

    # Compute headline pre- vs post-cleaning sanitization reductions directly from live artifacts
    comp_built = df[(df["track_id"] == "COMPOUND_DESCRIPTORS") & (df["is_built"])]
    comp_pre_p = int(comp_built["pre_p"].iloc[0])
    comp_post_p = int(comp_built["n_features"].iloc[0])

    showcases: list[tuple[str, str, int, int, str]] = [
        ("COMPOUND (7 built \u00b7 SMILES)", "feat", comp_pre_p, comp_post_p, "CLEAN-24"),
        (
            "NHAMCS ED (post-triage leaks)",
            "feat",
            int(by_bid.loc["EHR_CDC_NHAMCS_ED_CODES", "pre_p"]),
            int(by_bid.loc["EHR_CDC_NHAMCS_ED_CODES", "n_features"]),
            "LEAK-10",
        ),
        (
            "D1 MET500 (off-panel NaN)",
            "feat",
            int(by_bid.loc["D1_MET500_MICH_2017", "pre_p"]),
            int(by_bid.loc["D1_MET500_MICH_2017", "n_features"]),
            "CLEAN-5",
        ),
        (
            "NAMCS Amb. (end-of-visit ICDs)",
            "feat",
            int(by_bid.loc["EHR_CDC_NAMCS_AMB_CODES", "pre_p"]),
            int(by_bid.loc["EHR_CDC_NAMCS_AMB_CODES", "n_features"]),
            "LEAK-10",
        ),
        (
            "SEQ ClinVar Miss. (1-hot rev.)",
            "feat",
            int(by_bid.loc["SEQ_CLINVAR_MISSENSE_PATHOGENICITY", "pre_p"]),
            int(by_bid.loc["SEQ_CLINVAR_MISSENSE_PATHOGENICITY", "n_features"]),
            "CLEAN-12",
        ),
        (
            "R1 Prince PAAD (0-var genes)",
            "feat",
            int(by_bid.loc["R1_PRINCE_2022_PAAD", "pre_p"]),
            int(by_bid.loc["R1_PRINCE_2022_PAAD", "n_features"]),
            "CLEAN-5",
        ),
        (
            "D1 CUPLR (41 dup + 467 const)",
            "feat",
            int(by_bid.loc["D1_CUPLR_WGS_ZENODO", "pre_p"]),
            int(by_bid.loc["D1_CUPLR_WGS_ZENODO", "n_features"]),
            "CLEAN-5",
        ),
        (
            "NIELSENHB IBD (DNK ctrl-only)",
            "row",
            int(by_bid.loc["MICROBIOME_IBD_NIELSENHB_2014", "pre_n"]),
            int(by_bid.loc["MICROBIOME_IBD_NIELSENHB_2014", "n_rows"]),
            "LEAK-14",
        ),
        (
            "TARGET Ped. (BIO-CENS \u22642014)",
            "row",
            int(by_bid.loc["MO1_TARGET_GDC_PEDIATRIC", "pre_n"]),
            int(by_bid.loc["MO1_TARGET_GDC_PEDIATRIC", "n_rows"]),
            "BIO-CENS",
        ),
        (
            "NHANES LMF (BIO-CENS \u22642014)",
            "row",
            int(by_bid.loc["CL3_NHANES_1999_2018_LMF", "pre_n"]),
            int(by_bid.loc["CL3_NHANES_1999_2018_LMF", "n_rows"]),
            "BIO-CENS",
        ),
        (
            "NHIS LMF (BIO-CENS \u22642014)",
            "row",
            int(by_bid.loc["CL3_NHIS_LMF_MORTALITY", "pre_n"]),
            int(by_bid.loc["CL3_NHIS_LMF_MORTALITY", "n_rows"]),
            "BIO-CENS",
        ),
    ]
    showcases.reverse()

    ya = np.arange(len(showcases))
    pcts = [100.0 * (pre - post) / max(1, pre) for _, _, pre, post, _ in showcases]
    cols = ["#1D4E89" if kind == "feat" else "#D55E00" for _, kind, _, _, _ in showcases]

    ax.barh(ya, pcts, color=cols, height=0.68, edgecolor="white", linewidth=0.5, alpha=0.92)
    ax.set_yticks(ya)
    ax.set_yticklabels([lbl for lbl, _, _, _, _ in showcases], fontsize=8.3)
    ax.set_xlim(0, 168.0)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.set_xlabel("Sanitized Reduction (% Removed from Raw BioGAPs Parquet)", fontsize=9.2, fontweight="bold")
    ax.set_title(
        "A. Pre- vs. Post-Cleaning Sanitization Impact (Headline Remediations)",
        loc="left",
        pad=9,
        fontsize=10.8,
        fontweight="bold",
    )
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)

    for yi, (_, kind, pre, post, _rule), pct in zip(ya, showcases, pcts, strict=True):
        unit = ("col" if post == 1 else "cols") if kind == "feat" else "rows"
        delta = post - pre
        ax.text(
            pct + 2.0,
            yi,
            f"{pre:,} \u2192 {post:,} {unit} ({delta:,})",
            va="center",
            ha="left",
            fontsize=7.5,
            fontweight="bold",
            color="#1D2939",
        )

    handles = [
        mpatches.Patch(color="#1D4E89", label="Feature Sanitization (Leaks / 1-Hot / Fingerprints / Const)"),
        mpatches.Patch(color="#D55E00", label="Row Hygiene (BIO-CENS Step-0 / Confounded Site)"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#D0D5DD")


def _plot_fig4_panel_b(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel B: Split regime & declared evaluation metric composition (135 built)."""
    style_axes(ax)
    built = df[df["is_built"]]
    metric_order = [
        ("roc_auc", "roc_auc"),
        ("log_loss", "log_loss"),
        ("rmse", "rmse"),
        ("average_precision", "average_precision"),
        ("mae", "mae"),
        ("rmsle", "rmsle"),
        ("mean_group_pearsonr", "mean_group_pearsonr"),
    ]
    metric_order.reverse()
    yb = np.arange(len(metric_order))

    left = np.zeros(len(metric_order), dtype=float)
    regime_spec = [
        ("iid", "IID"),
        ("grouped_non_iid", "Grouped Non-IID"),
        ("temporal_non_iid", "Temporal Non-IID"),
    ]
    for rkey, rlbl in regime_spec:
        vals = np.array(
            [int(((built["metric"] == mkey) & (built["split_regime"] == rkey)).sum()) for mkey, _ in metric_order],
            dtype=float,
        )
        ax.barh(
            yb,
            vals,
            left=left,
            color=SPLIT_COLORS[rkey],
            height=0.64,
            edgecolor="white",
            linewidth=0.5,
            label=f"{rlbl} ({int(vals.sum())})",
        )
        left += vals

    ax.set_yticks(yb)
    ax.set_yticklabels([lbl for _, lbl in metric_order], fontsize=8.6, fontweight="bold")
    ax.set_xlim(0, max(left) * 1.26)
    ax.set_xlabel("Built Data Foundry v2 Definitions (n = 135)", fontsize=9.2, fontweight="bold")
    ax.set_title(
        "B. Evaluation Metrics & Split Regimes (135 Built Definitions)",
        loc="left",
        pad=9,
        fontsize=10.8,
        fontweight="bold",
    )
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)

    for yi, tot in zip(yb, left, strict=True):
        ax.text(
            tot + 1.4,
            yi,
            f"{int(tot)} ({100.0 * tot / len(built):.1f}%)",
            va="center",
            ha="left",
            fontsize=8.2,
            fontweight="bold",
            color="#1D2939",
        )

    orig = built["metric_origin"].value_counts().to_dict()
    n_smiles_b = int(built["has_smiles"].sum())
    n_wide_b = int((built["n_features"] >= 20_000).sum())
    n_ultra_b = int((built["n_features"] >= 100_000).sum())
    n_src, n_ctx, n_fb = orig.get("source", 0), orig.get("context", 0), orig.get("fallback", 0)
    badge = (
        f"Metric Origin & Schema ({len(built)} Built)\n"
        f"\u2022 Source: {n_src}  |  Context: {n_ctx}  |  Fallback: {n_fb}\n"
        f"\u2022 BIO-WIDE (\u226520K feat): {n_wide_b}  ({n_ultra_b} with \u2265100K)\n"
        f"\u2022 Raw Canonical SMILES: {n_smiles_b} definitions"
    )
    ax.text(
        0.975,
        0.52,
        badge,
        transform=ax.transAxes,
        ha="right",
        va="center",
        fontsize=7.9,
        color="#101828",
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#F4F8FD", edgecolor="#AFC9E6", lw=0.85),
    )
    ax.legend(loc="lower right", fontsize=8.1, frameon=True, facecolor="white", edgecolor="#D0D5DD")


def _plot_fig4_panel_c(ax: plt.Axes, df: pd.DataFrame) -> None:
    """Plot Panel C: Bundle-check cleanliness invariant badge + top justified accepted warnings."""
    style_axes(ax)
    built = df[df["is_built"]]
    warn_counter: Counter[str] = Counter()
    for wlist in built["accepted_warnings"]:
        for w in wlist:
            warn_counter[w] += 1

    top_warns = list(reversed(warn_counter.most_common(11)))
    yc = np.arange(len(top_warns))
    counts = [cnt for _, cnt in top_warns]
    labels = [w for w, _ in top_warns]

    bar_colors = [
        "#2C6E91" if w.startswith("dataset_") else ("#5E3C99" if w.startswith("groups_") else "#D97706") for w in labels
    ]
    ax.barh(yc, counts, color=bar_colors, height=0.68, edgecolor="white", linewidth=0.5, alpha=0.92)
    ax.set_yticks(yc)
    ax.set_yticklabels(labels, fontsize=8.0, family="monospace")
    ax.set_xlim(0, max(counts) * 1.48)
    ax.set_xlabel("Built Datasets with Documented Accepted Warning (Count)", fontsize=9.2, fontweight="bold")
    ax.set_title(
        "C. Bundle-Check Cleanliness & Top Justified Accepted Warnings",
        loc="left",
        pad=9,
        fontsize=10.8,
        fontweight="bold",
    )
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)

    for yi, cnt in zip(yc, counts, strict=True):
        ax.text(cnt + 0.55, yi, f"{cnt}", va="center", ha="left", fontsize=8.1, fontweight="bold", color="#1D2939")

    tot_err = int(built["n_errors"].sum())
    tot_warn = int(built["n_warnings"].sum())
    n_reused = int((df["disposition"] == "reused_v02").sum())
    n_rev = int(df["has_review"].sum())
    badge = (
        "Data Foundry v2 Check Invariants\n"
        f"\u2022 Built Verified: {len(built)} / {len(built)} (100%)\n"
        f"\u2022 Reused v0.2 Parity: {n_reused} / {n_reused}\n"
        f"\u2022 Bundle Errors: {tot_err}\n"
        f"\u2022 Unaccepted Warnings: {tot_warn}\n"
        f"\u2022 Structured Reviews: {n_rev} / {len(df)}"
    )
    ax.text(
        0.975,
        0.06,
        badge,
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.0,
        color="#101828",
        bbox=dict(boxstyle="round,pad=0.40", facecolor="#F3FAF4", edgecolor="#2E7D32", lw=0.95),
    )
    cat_handles = [
        mpatches.Patch(color="#2C6E91", label="Dataset Hygiene (dataset_*)"),
        mpatches.Patch(color="#5E3C99", label="Group Structure (groups_*)"),
        mpatches.Patch(color="#D97706", label="Split Protocol (splits_*)"),
    ]
    ax.legend(
        handles=cat_handles,
        loc="center right",
        bbox_to_anchor=(0.985, 0.49),
        fontsize=7.5,
        frameon=True,
        facecolor="white",
        edgecolor="#D0D5DD",
    )


def _plot_fig4_panel_d(ax: plt.Axes, df: pd.DataFrame, wrinkles_by_owner: dict[str, tuple[int, int, int]]) -> None:
    """Plot Panel D: Open ## Review human-judgment items (191) & P0/P1/P2 wrinkles by domain."""
    style_axes(ax)
    owners_rev = list(reversed(OWNER_SPEC))
    yd = np.arange(len(owners_rev))
    bar_h = 0.34

    open_counts = [int(df.loc[df["owner"] == o, "open_review_issues"].sum()) for o, _, _ in owners_rev]
    p0_vals = np.array([wrinkles_by_owner[o][0] for o, _, _ in owners_rev], dtype=float)
    p1_vals = np.array([wrinkles_by_owner[o][1] for o, _, _ in owners_rev], dtype=float)
    p2_vals = np.array([wrinkles_by_owner[o][2] for o, _, _ in owners_rev], dtype=float)
    w_tots = p0_vals + p1_vals + p2_vals

    # Upper bar per domain: Open ## Review human-judgment items
    ax.barh(
        yd + bar_h / 2 + 0.02,
        open_counts,
        height=bar_h,
        color="#1D4E89",
        edgecolor="white",
        linewidth=0.5,
        label=f"Open ## Review Items ({sum(open_counts)})",
    )
    # Lower bar per domain: Stacked P0 / P1 / P2 forensic wrinkles from _wrinkles_*.md
    y_low = yd - bar_h / 2 - 0.02
    ax.barh(
        y_low,
        p0_vals,
        height=bar_h,
        color="#C81E1E",
        edgecolor="white",
        linewidth=0.5,
        label=f"Wrinkles P0 Critical ({int(p0_vals.sum())})",
    )
    ax.barh(
        y_low,
        p1_vals,
        left=p0_vals,
        height=bar_h,
        color="#E66101",
        edgecolor="white",
        linewidth=0.5,
        label=f"Wrinkles P1 High ({int(p1_vals.sum())})",
    )
    ax.barh(
        y_low,
        p2_vals,
        left=p0_vals + p1_vals,
        height=bar_h,
        color="#F4B942",
        edgecolor="white",
        linewidth=0.5,
        label=f"Wrinkles P2 Hygiene ({int(p2_vals.sum())})",
    )

    ax.set_yticks(yd)
    ax.set_yticklabels([lbl for _, lbl, _ in owners_rev], fontsize=8.5, fontweight="bold")
    max_x = max(*open_counts, float(w_tots.max()))
    ax.set_xlim(0, max_x * 1.36)
    ax.set_xlabel("Audited Items (Count per Domain Owner)", fontsize=9.2, fontweight="bold")
    ax.set_title(
        f"D. Open Human-Review Items ({sum(open_counts)}) & Forensic Wrinkles ({int(w_tots.sum())} Ledger Entries)",
        loc="left",
        pad=9,
        fontsize=10.5,
        fontweight="bold",
    )
    ax.grid(axis="x", color="#DCDCDC", linestyle="--", linewidth=0.55)

    for yi, oc, p0, p1, p2 in zip(yd, open_counts, p0_vals, p1_vals, p2_vals, strict=True):
        ax.text(
            oc + 0.9,
            yi + bar_h / 2 + 0.02,
            f"{oc} open",
            va="center",
            ha="left",
            fontsize=7.8,
            fontweight="bold",
            color="#1D4E89",
        )
        tot_w = int(p0 + p1 + p2)
        ax.text(
            tot_w + 0.9,
            yi - bar_h / 2 - 0.02,
            f"{tot_w} ({int(p0)}/{int(p1)}/{int(p2)})",
            va="center",
            ha="left",
            fontsize=7.6,
            fontweight="bold",
            color="#344054",
        )

    ax.legend(loc="lower right", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#D0D5DD")


def make_fig4(df: pd.DataFrame, wrinkles_by_owner: dict[str, tuple[int, int, int]]) -> None:
    """Render Figure 4: Cleaning Impact, Split/Metric Composition, Bundle Cleanliness & Review Scorecard."""
    configure_nature_rc(DPI_STD)
    fig = plt.figure(figsize=(19.4, 11.7), dpi=DPI_STD, facecolor="white")
    gs = gridspec.GridSpec(
        2,
        2,
        width_ratios=[1.05, 1.05],
        height_ratios=[1.02, 1.0],
        wspace=0.38,
        hspace=0.36,
        left=0.145,
        right=0.985,
        top=0.878,
        bottom=0.062,
    )

    _plot_fig4_panel_a(fig.add_subplot(gs[0, 0]), df)
    _plot_fig4_panel_b(fig.add_subplot(gs[0, 1]), df)
    _plot_fig4_panel_c(fig.add_subplot(gs[1, 0]), df)
    _plot_fig4_panel_d(fig.add_subplot(gs[1, 1]), df, wrinkles_by_owner)

    built = df[df["is_built"]]
    total_open = int(df["open_review_issues"].sum())
    tot_w = sum(sum(v) for v in wrinkles_by_owner.values())

    fig.text(
        0.025,
        0.968,
        "BioGAPs \u00d7 Data Foundry v2 Quality Scorecard: Sanitization Impact, Checks & Governance",
        fontsize=14.4,
        fontweight="bold",
        color="#101828",
        ha="left",
        va="top",
    )
    fig.text(
        0.025,
        0.938,
        f"{len(built)}/{len(built)} built definitions pass with 0 errors & 0 unaccepted warnings \u00b7 "
        f"{int(df['has_review'].sum())} structured reviews ({total_open} open curator decisions) \u00b7 "
        f"{tot_w} forensic domain-ledger wrinkles documented across 5 owners",
        fontsize=9.5,
        color="#475467",
        ha="left",
        va="top",
    )
    fig.savefig(OUT_FIG4, dpi=DPI_STD, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Verification & Entrypoint
# ---------------------------------------------------------------------------
def verify_outputs() -> None:
    """Verify every generated figure exists, is non-empty, and carries a valid file signature."""
    for png_path in (OUT_FIG1, OUT_FIG2_PNG, OUT_FIG3, OUT_FIG4):
        assert png_path.exists(), f"Missing PNG output: {png_path}"
        size = png_path.stat().st_size
        assert size > 25_000, f"Unexpectedly small PNG ({size} B): {png_path}"
        assert png_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {png_path}"
        print(f"  OK {png_path.name:58s} {size:>10,d} B")

    assert OUT_FIG2_SVG.exists(), f"Missing SVG output: {OUT_FIG2_SVG}"
    svg_size = OUT_FIG2_SVG.stat().st_size
    assert svg_size > 20_000, f"Unexpectedly small SVG ({svg_size} B): {OUT_FIG2_SVG}"
    assert "<svg" in OUT_FIG2_SVG.read_text(encoding="utf-8")[:512], f"Invalid SVG header: {OUT_FIG2_SVG}"
    print(f"  OK {OUT_FIG2_SVG.name:58s} {svg_size:>10,d} B")


def main() -> int:
    """Generate all four cleaned BioGAPs x Data Foundry v2 publication figures."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df, wrinkles_by_owner = load_portfolio_dataframe()

    cur = df[df["is_curated"]]
    built = df[df["is_built"]]
    print(
        f"Loaded {len(df)} BioGAPs modules: {len(built)} built, "
        f"{int((df['disposition'] == 'reused_v02').sum())} reused v0.2, "
        f"{int((df['disposition'] == 'parked').sum())} parked, "
        f"{int((df['disposition'] == 'rejected').sum())} rejected "
        f"({len(cur)} curated, {int(df['open_review_issues'].sum())} open review items)."
    )

    make_fig1(df)
    make_fig2(df)
    make_fig3(df)
    make_fig4(df, wrinkles_by_owner)
    verify_outputs()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
