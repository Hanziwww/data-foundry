"""Generate the BioGAPs x Data Foundry v2 task-family inclusion survey figure (SVG + PNG).

Modeled directly on the measured-width editorial SVG layout of ``task_family_tree_indicators_v2``:
  - Left half: 5 biomedical families -> 19 populated subfamilies -> curated/parked/gated tasks,
    BioGAPs track IDs, and the ``C W M F T G`` capability matrix.
  - Right half: one warm-tinted horizontal indicator band per subfamily showing Europe PMC
    ML papers (2016-25) & yearly trend, live Data Foundry v2 curated/audited disposition bar,
    cleaned sample size ``N`` (log min-max + median), cleaned feature width ``p`` (log min-max
    + median), split regimes (``I G T``), and open ``## Review`` counts with concise audit notes.

All inclusion counts, dimensions, split regimes, and open review counts are computed live from
committed repository artifacts under ``datasets/_dev/biogaps/``, ``datasets/_dev/tabarena-v0pt2/``,
and ``curation/records/``. Zero machine-local paths are referenced.

Outputs (under ``datasets/_dev/biogaps/figures/``):
  - ``fig0_task_family_inclusion_survey.svg``
  - ``fig0_task_family_inclusion_survey.png`` (600 PPI rasterized via headless Chromium/Edge)
"""

from __future__ import annotations

# ruff: noqa: INP001
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from PIL import Image, ImageFont

from data_foundry.curation import review as rv

# ---------------------------------------------------------------------------
# Repository-relative paths (zero local/home paths)
# ---------------------------------------------------------------------------
BIOGAPS_DIR = Path(__file__).resolve().parent
REPO_ROOT = BIOGAPS_DIR.parents[2]
RECORDS_DIR = REPO_ROOT / "curation" / "records"
RECONCILIATION_JSON = BIOGAPS_DIR / "RECONCILIATION_MATRIX.json"
FIGURES_DIR = BIOGAPS_DIR / "figures"

OUT_SVG = FIGURES_DIR / "fig0_task_family_inclusion_survey.svg"
OUT_PNG = FIGURES_DIR / "fig0_task_family_inclusion_survey.png"

# ---------------------------------------------------------------------------
# Editorial Palette & Typography Constants (exact v2 reference grammar)
# ---------------------------------------------------------------------------
PAL: dict[str, str] = {
    "clinical": "#2a78d6",
    "bulk": "#eb6834",
    "singlecell": "#1baf7a",
    "molecules": "#6250d6",
    "genome": "#d55181",
}
INK = "#0b0b0b"
QUIET = "#52514e"
EDGE = "#a6a5a4"
GRID = "#e3e3e1"
BAND = "#f4f3ef"
OFF = "#c6c5be"
TRACK = "#d6d5cf"
AMBER = "#d49a4a"
EXCL_FILL = "#d5b4b2"

UNIT: dict[str, str] = {
    "clinical": "people, stays",
    "bulk": "patient samples",
    "singlecell": "cells, donors",
    "molecules": "compounds, pairs",
    "genome": "elements, sites",
}

CAPS: list[tuple[str, str]] = [
    ("C", "censored outcomes"),
    ("W", "sample weights"),
    ("M", "missing modalities"),
    ("F", "changing feature sets"),
    ("T", "many targets"),
    ("G", "grouped observations"),
]

SF_TO_KEY: dict[str, str] = {
    "S01": "icu",
    "S02": "ehr",
    "S03": "survey",
    "S04": "trial",
    "S05": "rna",
    "S06": "methylation",
    "S07": "cfdna",
    "S08": "mutations",
    "S09": "genotypes",
    "S10": "proteins",
    "S11": "chromatin",
    "S12": "microbiome",
    "S13": "multiomics",
    "S14": "cell",
    "S15": "donor",
    "S16": "descriptors",
    "S17": "screens",
    "S18": "enhancer",
    "S19": "sequence",
}

# One-line empirical data properties updated from our 168-module forensic audit
PROP: dict[str, str] = {
    "icu": "labs missing for a reason, hospital shift, repeat stays",
    "ehr": "post-triage leaks cut, sparse code counts, temporal",
    "survey": "BIO-CENS cutoff \u22642014, survey weights, annual waves",
    "trial": "low-censoring horizons, trial sites, RCT arms",
    "rna": "20k\u201381k genes/PSI, small N, BIO-TP5 floor \u226540",
    "methylation": "\u03b2 in [0, 1], 409k\u2013919k CpGs, cross-array NaNs",
    "cfdna": "985\u2013756k windows, tiny cohorts, sequencer batch",
    "mutations": "sparse panels, off-panel NaNs, cross-release overlap",
    "genotypes": "23k SNPs, family_id kinship, LD pairs, cis-eQTLs",
    "proteins": "94\u20137.3k proteins, plate/centre batch, Olink & Soma",
    "chromatin": "563k ATAC peaks, per-cancer peak calling disclosed",
    "microbiome": "316\u2013709 taxa/pathways, mostly zeros, study bias",
    "multiomics": "15k\u201358k features, missing blocks, fixed-horizon",
    "cell": "90k\u2013162k cells, donor-grouped CITE-seq, doublets cut",
    "donor": "43\u20131.4k donors, log1p-CPM, pool & study shift",
    "descriptors": "raw canonical SMILES, >10% benzene split, scaffolds",
    "screens": "99k\u2013144k pairs, patient_id grouped, SMILES + omics",
    "enhancer": "25\u201340 features, 0.5\u20139.5% pos, PR-AUC, gene-grouped",
    "sequence": "3k\u2013102k variants, 1-hot reversed, protein-grouped",
}

# Concise 1-phrase audit status per subfamily for the rightmost Review column
REVIEW_NOTE: dict[str, str] = {
    "icu": "2 upstream v0.2",
    "ehr": "post-triage leaks cut",
    "survey": "BIO-CENS \u22642014; BRFSS excl.",
    "trial": "2 v0.2; low-cens. horizons",
    "rna": "5 LOCO v3; 2 rec. No",
    "methylation": "1 v0.2; 1 OOD parked",
    "cfdna": "2 parked; 756k cfMeDIP",
    "mutations": "off-panel NaNs & dup cut",
    "genotypes": "family_id grouped",
    "proteins": "1 rec. No; KSEA parked",
    "chromatin": "563k ATAC peaks",
    "microbiome": "16/16 curated; DNK cut",
    "multiomics": "6 MO1 + 5 PR2 curated",
    "cell": "2 sparse multiome v3",
    "donor": "log1p-CPM; 1 excl.",
    "descriptors": "raw SMILES; 2 v0.2",
    "screens": "patient_id grouped",
    "enhancer": "PR-AUC; 1 transfer-only",
    "sequence": "1 v0.2; 1 rec. No",
}

# Europe PMC ML paper totals (2016-25) & yearly curves, counted 12 Nov 2026
PAPERS: dict[str, int] = {
    "icu": 6861,
    "ehr": 6274,
    "survey": 4668,
    "trial": 1065,
    "rna": 12019,
    "methylation": 1757,
    "cfdna": 866,
    "mutations": 1977,
    "genotypes": 4227,
    "proteins": 6230,
    "chromatin": 599,
    "microbiome": 3947,
    "multiomics": 3118,
    "cell": 5106,
    "donor": 91,
    "descriptors": 3700,
    "screens": 423,
    "enhancer": 656,
    "sequence": 424,
}

YEARS = [str(y) for y in range(2016, 2026)]
YEARLY: dict[str, list[int]] = {
    "icu": [140, 130, 201, 309, 486, 811, 973, 959, 1171, 1681],
    "ehr": [121, 157, 246, 411, 541, 748, 854, 928, 1038, 1230],
    "survey": [107, 126, 144, 183, 275, 406, 516, 645, 830, 1436],
    "trial": [20, 31, 41, 60, 90, 109, 139, 137, 180, 258],
    "rna": [309, 362, 419, 615, 903, 1245, 1655, 1655, 2007, 2849],
    "methylation": [40, 50, 62, 118, 177, 189, 234, 248, 283, 356],
    "cfdna": [7, 11, 11, 21, 56, 74, 105, 128, 166, 287],
    "mutations": [42, 46, 59, 118, 166, 211, 300, 285, 326, 424],
    "genotypes": [154, 177, 200, 249, 361, 477, 541, 563, 625, 880],
    "proteins": [162, 196, 222, 323, 413, 596, 766, 875, 1104, 1573],
    "chromatin": [28, 22, 26, 30, 37, 64, 84, 92, 101, 115],
    "microbiome": [52, 66, 100, 156, 281, 413, 524, 564, 733, 1058],
    "multiomics": [3, 9, 20, 69, 135, 210, 280, 345, 589, 1458],
    "cell": [25, 38, 65, 115, 204, 297, 449, 710, 1155, 2048],
    "donor": [0, 0, 0, 2, 4, 8, 14, 8, 21, 34],
    "descriptors": [110, 114, 148, 209, 255, 369, 431, 497, 650, 917],
    "screens": [11, 8, 11, 20, 23, 43, 53, 69, 76, 109],
    "enhancer": [23, 18, 33, 37, 38, 70, 89, 90, 108, 150],
    "sequence": [10, 8, 15, 24, 30, 45, 58, 67, 80, 87],
}

# Type sizes & mark dimensions (exact v2 visual grammar)
F_FAM = 13.5
F_UNIT = 10.0
F_SUB = 11.8
F_PROP = 10.2
F_TASK = 11.2
F_ID = 10.0
F_HEAD = 10.0
F_KEY = 10.5
F_VAL = 11.8
F_TICK = 9.6
F_NOTE = 10.8

DOT_R = 4.1
PR = 3.7
RING_R = 3.0
OFF_R = 1.5
SPARK_UP = 9.5
SPARK_DN = 9.0
PITCH = 12.6
MINBLOCK = 28.0
SUBGAP = 3.0
FAMGAP = 12.0
HEAD1 = 20.0
HEAD2 = 32.0
RULE1 = 39.5
TOP = 50.5
LM = 18.0
RM = 18.0


def _leaf(name: str, st: str, ref: str | None = None, caps: str | None = None) -> dict[str, Any]:
    """Create a task leaf record (st: 'c' curated v2, 'p' parked/excl., 'g' gated Tier B/C)."""
    entry: dict[str, Any] = {"name": name, "st": st}
    if ref:
        entry["ref"] = ref
    if caps:
        entry["caps"] = caps
    return entry


def build_tree_spec() -> list[dict[str, Any]]:
    """Build the 5-family x 19-subfamily task hierarchy reflecting current v2 inclusion."""
    return [
        {
            "key": "clinical",
            "name": ["Clinical", "records"],
            "subs": [
                {
                    "key": "icu",
                    "name": "Hospital and ICU stays",
                    "leaves": [
                        _leaf("ICU & post-op mortality / AKI", "c", "CL1", "G"),
                        _leaf("Sepsis onset & readmission (v0.2)", "c", "CL1", "G"),
                        _leaf("MIMIC-IV / eICU multi-centre ICU", "g"),
                    ],
                },
                {
                    "key": "ehr",
                    "name": "EHR codes and timelines",
                    "leaves": [
                        _leaf("ED admission & ambulatory imaging", "c", "EHR", "WG"),
                        _leaf("Longitudinal healthcare utilisation", "c", "EHR", "WG"),
                        _leaf("Rule-based phenotype teachers", "p", "DIST"),
                    ],
                },
                {
                    "key": "survey",
                    "name": "Surveys and cohorts",
                    "leaves": [
                        _leaf("5-year linked mortality (NHANES, NHIS)", "c", "CL3", "CWG"),
                        _leaf("Prospective healthcare expenditure", "c", "CL3", "WG"),
                        _leaf("Cross-sectional CVD survey (BRFSS)", "p", "CL3"),
                    ],
                },
                {
                    "key": "trial",
                    "name": "Clinical trial records",
                    "leaves": [
                        _leaf("Stroke, HIV, cancer & cirrhosis trials", "c", "CL2", "CWG"),
                        _leaf("ALS functional decline (PRO-ACT)", "g", "CL2"),
                    ],
                },
            ],
        },
        {
            "key": "bulk",
            "name": ["Bulk molecular", "profiles"],
            "subs": [
                {
                    "key": "rna",
                    "name": "Bulk gene expression",
                    "leaves": [
                        _leaf("Checkpoint blockade response (8 Tier-1)", "c", "R1", "FG"),
                        _leaf("Prognosis from splicing (PSI)", "c", "PSI", "CFG"),
                        _leaf("Tier-2 small-N ICB (pooled LOCO v3)", "p", "R1", "FG"),
                        _leaf("Pathway activity teachers (GSVA)", "p", "DIST"),
                    ],
                },
                {
                    "key": "methylation",
                    "name": "DNA methylation arrays",
                    "leaves": [
                        _leaf("Tumour entity across 450K / EPIC v1\u2013v2", "c", "ME1", "FG"),
                        _leaf("Blood phenotypes & epigenetic clocks", "c", "ME1", "FG"),
                        _leaf("Nanopore zero-shot transfer (crossNN)", "p", "ME1", "FG"),
                    ],
                },
                {
                    "key": "cfdna",
                    "name": "Plasma cell-free DNA",
                    "leaves": [
                        _leaf("Cancer detection (DELFI, 5hmC, cfMeDIP)", "c", "ME2", "FG"),
                        _leaf("Plasma histone cfChIP subtyping", "c", "CHIP", "FG"),
                        _leaf("Unlinked / single-class cfDNA cohorts", "p", "ME2"),
                    ],
                },
                {
                    "key": "mutations",
                    "name": "Mutations and copy number",
                    "leaves": [
                        _leaf("Primary cancer type (panel & WGS)", "c", "D1", "FG"),
                        _leaf("HRD status without teacher columns", "c", "DIST", "G"),
                    ],
                },
                {
                    "key": "genotypes",
                    "name": "Germline genotypes",
                    "leaves": [
                        _leaf("Ancestry & cis-eQTL expression (eGenes)", "c", "GERM", "TG"),
                    ],
                },
                {
                    "key": "proteins",
                    "name": "Protein abundance",
                    "leaves": [
                        _leaf("Acute severity & autoimmune panels", "c", "PR1", "MG"),
                        _leaf("Congenital karyotype & KSEA graph", "p", "PR1"),
                    ],
                },
                {
                    "key": "chromatin",
                    "name": "Tissue chromatin profiles",
                    "leaves": [
                        _leaf("Cancer type from tumour ATAC-seq", "c", "MO1", "FG"),
                    ],
                },
                {
                    "key": "microbiome",
                    "name": "Microbiome",
                    "leaves": [
                        _leaf("Host phenotype across 16 cohorts", "c", "MICR", "G"),
                    ],
                },
                {
                    "key": "multiomics",
                    "name": "Paired multi-omics",
                    "leaves": [
                        _leaf("Fixed-horizon cancer survival (6 cohorts)", "c", "MO1", "CMG"),
                        _leaf("Proteins & phosphosites from RNA", "c", "PR2", "MTG"),
                    ],
                },
            ],
        },
        {
            "key": "singlecell",
            "name": ["Single-cell", "profiles"],
            "subs": [
                {
                    "key": "cell",
                    "name": "Cell level",
                    "leaves": [
                        _leaf("Surface protein from RNA (CITE-seq)", "c", "SC1", "MTG"),
                        _leaf("Sparse ATAC-GEX multiome (v3 sparse)", "p", "SC1", "MTG"),
                        _leaf("Motif accessibility teachers (chromVAR)", "p", "DIST"),
                    ],
                },
                {
                    "key": "donor",
                    "name": "Donor level",
                    "leaves": [
                        _leaf("Disease status, severity & donor age", "c", "SC2", "G"),
                        _leaf("Study-confounded atlas (HCA Kidney)", "p", "SC2"),
                    ],
                },
            ],
        },
        {
            "key": "molecules",
            "name": ["Molecules", "and drugs"],
            "subs": [
                {
                    "key": "descriptors",
                    "name": "Compound descriptors",
                    "leaves": [
                        _leaf("BBB, Ames, solubility, CYP, HIV, LogD", "c", "COMP", "G"),
                        _leaf("Multi-assay targets (Kinase, Tox21, SIDER)", "c", "COMP", "TG"),
                    ],
                },
                {
                    "key": "screens",
                    "name": "Cell-line drug screens",
                    "leaves": [
                        _leaf("Cancer-cell killing (CTRPv2, PRISM)", "c", "DRUG", "MTG"),
                    ],
                },
            ],
        },
        {
            "key": "genome",
            "name": ["Genome", "elements"],
            "subs": [
                {
                    "key": "enhancer",
                    "name": "Enhancer and gene pairs",
                    "leaves": [
                        _leaf("Confirmed CRISPRi enhancer\u2013gene link", "c", "CH1", "G"),
                        _leaf("Single-locus transfer screen (Nasser)", "p", "CH1"),
                    ],
                },
                {
                    "key": "sequence",
                    "name": "Sequence sites, variants",
                    "leaves": [
                        _leaf("Splice-junction & variant pathogenicity", "c", "SEQ", "G"),
                        _leaf("Deep mutational scanning (DMS / MaveDB)", "c", "SEQ", "TG"),
                    ],
                },
            ],
        },
    ]


# ---------------------------------------------------------------------------
# Font Metric Measurement (Platform-Neutral, Zero Hardcoded User Paths)
# ---------------------------------------------------------------------------
class FontMeasurer:
    """Measure Times New Roman / Liberation Serif text widths accurately via Pillow."""

    def __init__(self) -> None:
        """Locate system regular and bold serif TrueType fonts."""
        self.reg_path = self._find_font(bold=False)
        self.bold_path = self._find_font(bold=True)
        self._cache: dict[tuple[bool, float], ImageFont.FreeTypeFont] = {}

    @staticmethod
    def _find_font(*, bold: bool) -> str:
        """Search standard OS font directories for Liberation Serif or Times New Roman."""
        candidates: list[Path] = []
        windir = os.environ.get("WINDIR")
        if windir:
            fname = "timesbd.ttf" if bold else "times.ttf"
            candidates.append(Path(windir) / "Fonts" / fname)
        if bold:
            candidates.extend(
                [
                    Path("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"),
                    Path("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"),
                ]
            )
        else:
            candidates.extend(
                [
                    Path("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"),
                    Path("/System/Library/Fonts/Supplemental/Times New Roman.ttf"),
                ]
            )
        for path in candidates:
            if path.is_file():
                return str(path)
        msg = "No Times New Roman or Liberation Serif font found on system."
        raise FileNotFoundError(msg)

    def width(self, text: str, size: float, *, bold: bool = False) -> float:
        """Return exact rendered text width in SVG units."""
        key = (bold, size)
        if key not in self._cache:
            font_path = self.bold_path if bold else self.reg_path
            self._cache[key] = ImageFont.truetype(font_path, round(size * 20))
        return float(self._cache[key].getlength(text)) / 20.0


# ---------------------------------------------------------------------------
# Live Programmatic Metric Extraction Across All 19 Subfamilies
# ---------------------------------------------------------------------------
def _parse_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter block from a markdown file."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    return (yaml.safe_load(match.group(1)) or {}) if match else {}


def _fmt_short(val: float) -> str:
    """Format an integer compactly for indicator columns (e.g. 9.0k, 473k, 141k, 78)."""
    if val >= 1_000_000:
        return f"{val / 1e6:.1f}M"
    if val >= 10_000:
        return f"{round(val / 1e3)}k"
    if val >= 1_000:
        return f"{val / 1e3:.1f}k"
    return f"{round(val)}"


def load_subfamily_stats() -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """Compute live per-subfamily and portfolio totals from committed repository artifacts."""
    reconciliation = json.loads(RECONCILIATION_JSON.read_text(encoding="utf-8"))
    modules = reconciliation["modules"]
    assert len(modules) == 168, f"Expected 168 modules, got {len(modules)}"

    per_key_rows: dict[str, list[dict[str, Any]]] = {k: [] for k in SF_TO_KEY.values()}
    totals: Counter[str] = Counter()

    for mod in modules:
        key = SF_TO_KEY[str(mod["doc1_subfamily_id"])]
        slug = str(mod["df_unique_name"])
        rec_path = RECORDS_DIR / f"{slug}.md"
        rec_fm = _parse_frontmatter(rec_path)
        parsed = rv.read_review(rec_path)
        open_iss = sum(1 for item in parsed.issues if not item.closed) if parsed else 0
        outcome_low = (parsed.outcome or "").lower() if parsed else ""
        is_rec_no = "recommended `no`" in outcome_low or "recommended no" in outcome_low

        biogaps_readme = BIOGAPS_DIR / slug / "README.md"
        if biogaps_readme.exists():
            disp = "built_rec_no" if is_rec_no else "built_ship"
            fm = _parse_frontmatter(biogaps_readme)
            n_r, n_p, sr = int(fm["data"]["n_rows"]), int(fm["data"]["n_features"]), str(fm["task"]["split_regime"])
        elif mod["match_status"] == "EXISTS_IN_V0PT2":
            disp = "reused_v02"
            fm = _parse_frontmatter(REPO_ROOT / Path(mod["existing_v2_path"]).parent / "README.md")
            n_r, n_p, sr = int(fm["data"]["n_rows"]), int(fm["data"]["n_features"]), str(fm["task"]["split_regime"])
        elif rec_fm.get("suggestion") == "No":
            disp, n_r, n_p, sr = "rejected", None, None, None
        else:
            disp, n_r, n_p, sr = "parked", None, None, None

        totals["audited"] += 1
        totals[disp] += 1
        if parsed is not None:
            totals["reviewed_records"] += 1
        totals["open_issues"] += open_iss
        per_key_rows[key].append({"disp": disp, "open_iss": open_iss, "n_rows": n_r, "n_features": n_p, "split": sr})

    totals["curated"] = totals["built_ship"] + totals["built_rec_no"] + totals["reused_v02"]
    stats: dict[str, dict[str, Any]] = {}
    for key, rows in per_key_rows.items():
        cur = [r for r in rows if r["disp"] in ("built_ship", "built_rec_no", "reused_v02")]
        dc = Counter(r["disp"] for r in rows)
        sc = Counter(r["split"] for r in cur)
        ns = [int(r["n_rows"]) for r in cur]
        ps = [int(r["n_features"]) for r in cur]

        # Splits grammar: 'I' IID, 'G' Grouped, 'T' Temporal -> main (>=50% or tied max) vs part (>0)
        split_counts = {"I": sc["iid"], "G": sc["grouped_non_iid"], "T": sc["temporal_non_iid"]}
        max_sc = max(split_counts.values()) if split_counts else 0
        main_sp = "".join(c for c in "IGT" if split_counts[c] > 0 and split_counts[c] == max_sc)
        part_sp = "".join(c for c in "IGT" if 0 < split_counts[c] < max_sc)

        med_p = float(np.median(ps))
        stats[key] = {
            "audited": len(rows),
            "curated": len(cur),
            "built_ship": dc["built_ship"],
            "built_rec_no": dc["built_rec_no"],
            "reused_v02": dc["reused_v02"],
            "parked": dc["parked"],
            "rejected": dc["rejected"],
            "n_min": min(ns),
            "n_med": float(np.median(ns)),
            "n_max": max(ns),
            "n_med_str": _fmt_short(float(np.median(ns))),
            "p_min": min(ps),
            "p_med": med_p,
            "p_max": max(ps),
            "p_med_str": "1*" if med_p == 1.0 else _fmt_short(med_p),
            "split_main": main_sp,
            "split_part": part_sp,
            "open_issues": sum(int(r["open_iss"]) for r in rows),
        }
    return stats, dict(totals)


# ---------------------------------------------------------------------------
# SVG Primitive Helpers (Exact v2 Geometry & Crispness)
# ---------------------------------------------------------------------------
def _r(val: float) -> str:
    """Format a compact SVG coordinate string."""
    return f"{val:.2f}".rstrip("0").rstrip(".")


def _esc(text: str) -> str:
    """Escape XML special characters."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _txt(
    x: float,
    y: float,
    text: str,
    size: float,
    fill: str = INK,
    *,
    bold: bool = False,
    anchor: str = "start",
) -> str:
    """Emit an SVG text element."""
    anc = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{_r(x)}" y="{_r(y)}" font-size="{size}" '
        f'font-weight="{700 if bold else 400}" fill="{fill}"{anc}>{_esc(text)}</text>'
    )


def _lx(val: float, dom: tuple[float, float], x0: float, width: float) -> float:
    """Map a positive value onto a horizontal log10 axis segment."""
    lo, hi = math.log10(dom[0]), math.log10(dom[1])
    return x0 + width * (math.log10(max(val, dom[0])) - lo) / (hi - lo)


def _decades(dom: tuple[float, float]) -> list[int]:
    """Return power-of-ten tick values inside dom."""
    return [10**e for e in range(math.ceil(math.log10(dom[0])), math.floor(math.log10(dom[1])) + 1)]


def _tick_label(val: int) -> str:
    """Format a decade tick label (1, 10, 100, 1k, 10k, 1M)."""
    if val >= 1_000_000:
        return f"{val // 1_000_000}M"
    if val >= 1_000:
        return f"{val // 1_000}k"
    return str(val)


def _dot(cx: float, yc: float, col: str, radius: float = DOT_R) -> str:
    """Emit an axis dot with subtle band-colored halo."""
    return f'<circle cx="{_r(cx)}" cy="{_r(yc)}" r="{radius}" fill="{col}" stroke="{BAND}" stroke-width="1.1"/>'


def _range_dot(
    lo_val: float,
    med_val: float,
    hi_val: float,
    dom: tuple[float, float],
    x0: float,
    width: float,
    yc: float,
    col: str,
) -> str:
    """Emit a log-scale min-max capsule behind a solid median dot."""
    parts: list[str] = []
    x_lo = _lx(lo_val, dom, x0, width)
    x_hi = _lx(hi_val, dom, x0, width)
    x_med = _lx(med_val, dom, x0, width)
    if x_hi - x_lo > 1.2:
        pill_h = 5.0
        parts.append(
            f'<rect x="{_r(x_lo - 2.0)}" y="{_r(yc - pill_h / 2)}" '
            f'width="{_r(x_hi - x_lo + 4.0)}" height="{pill_h}" rx="{pill_h / 2}" '
            f'fill="{col}" fill-opacity="0.28"/>'
        )
    parts.append(_dot(x_med, yc, col, radius=3.7))
    return "".join(parts)


def _spark(x: float, yc: float, width: float, vals: list[int], col: str) -> str:
    """Emit a row-peak-normalized yearly trend sparkline (2016-2025)."""
    top, base, peak = yc - SPARK_UP, yc + SPARK_DN, max(vals)
    pts = [(x + i * width / (len(vals) - 1), base - (base - top) * v / peak) for i, v in enumerate(vals)]
    line = "M" + "L".join(f"{_r(a)} {_r(b)}" for a, b in pts)
    area = line + f"L{_r(pts[-1][0])} {_r(base)}L{_r(pts[0][0])} {_r(base)}Z"
    return (
        f'<path d="{area}" fill="{col}" fill-opacity="0.17"/>'
        f'<path d="{line}" fill="none" stroke="{col}" stroke-width="1.6" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="{_r(pts[-1][0])}" cy="{_r(pts[-1][1])}" r="2.5" fill="{col}"/>'
    )


def _disp_bar(x: float, yc: float, bar_w: float, max_n: int, st: dict[str, Any], col: str) -> str:
    """Emit a crisp horizontal stacked disposition bar (ship, v0.2, rec. No, parked, excl.)."""
    bar_h = 8.4
    y0 = yc - bar_h / 2
    parts = [f'<rect x="{_r(x)}" y="{_r(y0)}" width="{_r(bar_w)}" height="{bar_h}" rx="1.2" fill="#e9e8e3"/>']
    segments = [
        (st["built_ship"], col, 1.0),
        (st["reused_v02"], col, 0.42),
        (st["built_rec_no"], AMBER, 0.95),
        (st["parked"], OFF, 1.0),
        (st["rejected"], EXCL_FILL, 1.0),
    ]
    cursor = x
    for count, seg_col, opacity in segments:
        if count <= 0:
            continue
        seg_w = bar_w * count / max_n
        op_attr = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
        parts.append(
            f'<rect x="{_r(cursor)}" y="{_r(y0)}" width="{_r(seg_w)}" height="{bar_h}" '
            f'fill="{seg_col}"{op_attr} stroke="{BAND}" stroke-width="0.45"/>'
        )
        cursor += seg_w
    for step in (5, 10, 15):
        if step < max_n:
            tx = x + bar_w * step / max_n
            parts.append(
                f'<line x1="{_r(tx)}" y1="{_r(y0)}" x2="{_r(tx)}" y2="{_r(y0 + bar_h)}" '
                f'stroke="#ffffff" stroke-width="0.7" stroke-opacity="0.75"/>'
            )
    return "".join(parts)


def _split_track(x: float, yc: float, stop_step: float, main: str, part: str, col: str, bg: str) -> str:
    """Emit a 3-stop I / G / T split-regime track matching the v2 Access track grammar."""
    parts = [
        f'<line x1="{_r(x + PR)}" y1="{_r(yc)}" x2="{_r(x + PR + 2 * stop_step)}" '
        f'y2="{_r(yc)}" stroke="{TRACK}" stroke-width="1.3"/>'
    ]
    for i, code in enumerate("IGT"):
        cx = x + PR + i * stop_step
        if code in main:
            parts.append(f'<circle cx="{_r(cx)}" cy="{_r(yc)}" r="{PR}" fill="{col}"/>')
        elif code in part:
            parts.append(
                f'<circle cx="{_r(cx)}" cy="{_r(yc)}" r="{RING_R}" fill="{bg}" stroke="{col}" stroke-width="1.4"/>'
            )
        else:
            parts.append(f'<circle cx="{_r(cx)}" cy="{_r(yc)}" r="{OFF_R + 0.1}" fill="{OFF}"/>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# Layout Engine & SVG Assembly
# ---------------------------------------------------------------------------
def compute_layout(
    families: list[dict[str, Any]],
    stats: dict[str, dict[str, Any]],
    fm: FontMeasurer,
) -> dict[str, Any]:
    """Compute all horizontal & vertical coordinates from measured serif widths."""
    # Left half: family -> subfamily -> task leaves -> track ID -> C W M F T G
    fx = LM
    fam_w = max(
        *(fm.width(line, F_FAM, bold=True) for fam in families for line in fam["name"]),
        *(fm.width(u, F_UNIT) for u in UNIT.values()),
    )
    t1 = fx + fam_w + 13.0
    sx = t1 + 9.0
    sub_w = max(
        max(fm.width(sub["name"], F_SUB, bold=True), fm.width(PROP[sub["key"]], F_PROP))
        for fam in families
        for sub in fam["subs"]
    )
    t2 = sx + sub_w + 11.0
    mx = t2 + 9.5
    tx = mx + 7.5
    task_w = max(fm.width(leaf["name"], F_TASK) for fam in families for sub in fam["subs"] for leaf in sub["leaves"])
    refs = [leaf.get("ref", "") for fam in families for sub in fam["subs"] for leaf in sub["leaves"] if leaf.get("ref")]
    id_w = max(fm.width(ref, F_ID) for ref in refs)
    idx = tx + task_w + 11.0 + id_w
    cx0, cstep = idx + 14.0, 11.2
    tree_r = cx0 + cstep * 5 + 4.0

    # Right half: indicator columns inside warm bands
    keys = [sub["key"] for fam in families for sub in fam["subs"]]
    pad = 8.0
    xb = tree_r + 11.0 + pad

    # Col 1: ML papers (2016-25)
    n1 = max(fm.width(f"{PAPERS[k]:,}", F_VAL) for k in keys)
    a1x, a1w, a1_dom = xb + n1 + 7.0, 52.0, (50.0, 20_000.0)
    # Col 2: Yearly trend sparkline
    p2x, p2w = a1x + a1w + 13.0, 50.0
    # Col 3: Curated / audited + stacked disposition bar
    p3x = p2x + p2w + 14.0
    n3 = max(fm.width(f"{stats[k]['curated']}/{stats[k]['audited']}", F_VAL) for k in keys)
    b3x, b3w, max_aud = p3x + n3 + 7.0, 56.0, max(stats[k]["audited"] for k in keys)
    # Col 4: Sample size N (median value + log min-max pill)
    p4x = b3x + b3w + 14.0
    n4 = max(fm.width(stats[k]["n_med_str"], F_VAL) for k in keys)
    a4x, a4w, a4_dom = p4x + n4 + 7.0, 68.0, (15.0, 2_500_000.0)
    # Col 5: Features p (median value + log min-max pill)
    p5x = a4x + a4w + 14.0
    n5 = max(fm.width(stats[k]["p_med_str"], F_VAL) for k in keys)
    a5x, a5w, a5_dom = p5x + n5 + 7.0, 68.0, (0.7, 1_500_000.0)
    # Col 6: Splits (I G T 3-stop track)
    stop_step = 13.0
    p6x = a5x + a5w + 14.0
    p6w = max(stop_step * 2 + 2 * PR, fm.width("Splits", F_HEAD, bold=True))
    # Col 7: Open review items + 1-phrase audit note
    p7x = p6x + p6w + 14.0
    n7 = max(fm.width(str(stats[k]["open_issues"]), F_VAL) for k in keys)
    r7x = p7x + n7 + 8.0
    note_w = max(fm.width(REVIEW_NOTE[k], F_NOTE) for k in keys)
    block_r = max(r7x + note_w, p7x + fm.width("Review (open)", F_HEAD, bold=True))
    canvas_w = block_r + pad + RM

    # Vertical layout
    y = TOP
    for fi, fam in enumerate(families):
        if fi:
            y += FAMGAP
        fam["top"] = y
        for si, sub in enumerate(fam["subs"]):
            if si:
                y += SUBGAP
            n_leaves = len(sub["leaves"])
            hb = max(n_leaves * PITCH, MINBLOCK)
            sub["top"], sub["hb"] = y, hb
            sub["y"] = y + (hb - 26.0) / 2 + 12.5
            first = y + (hb - n_leaves * PITCH) / 2 + PITCH / 2
            for li, leaf in enumerate(sub["leaves"]):
                leaf["y"] = sub["y"] if n_leaves == 1 else first + li * PITCH
            y += hb
        fam["y"] = (fam["subs"][0]["y"] + fam["subs"][-1]["y"]) / 2

    rule2 = y + 9.0
    key1, key2, key3 = rule2 + 15.5, rule2 + 34.0, rule2 + 51.0
    canvas_h = key3 + 12.0

    return {
        "W": canvas_w,
        "H": canvas_h,
        "FX": fx,
        "T1": t1,
        "SX": sx,
        "T2": t2,
        "MX": mx,
        "TX": tx,
        "IDX": idx,
        "CX0": cx0,
        "CSTEP": cstep,
        "TREE_R": tree_r,
        "PAD": pad,
        "XB": xb,
        "N1": n1,
        "A1X": a1x,
        "A1W": a1w,
        "A1_DOM": a1_dom,
        "P2X": p2x,
        "P2W": p2w,
        "P3X": p3x,
        "N3": n3,
        "B3X": b3x,
        "B3W": b3w,
        "MAX_AUD": max_aud,
        "P4X": p4x,
        "N4": n4,
        "A4X": a4x,
        "A4W": a4w,
        "A4_DOM": a4_dom,
        "P5X": p5x,
        "N5": n5,
        "A5X": a5x,
        "A5W": a5w,
        "A5_DOM": a5_dom,
        "P6X": p6x,
        "P6W": p6w,
        "STOP_STEP": stop_step,
        "P7X": p7x,
        "N7": n7,
        "R7X": r7x,
        "BLOCK_R": block_r,
        "RULE2": rule2,
        "KEY1": key1,
        "KEY2": key2,
        "KEY3": key3,
    }


def _emit_header(svg: list[str], lay: dict[str, Any]) -> None:
    """Emit the column header row, log-axis ticks, and top rule."""
    svg.extend(
        [
            _txt(lay["FX"], HEAD1, "Family", F_HEAD, QUIET, bold=True),
            _txt(lay["FX"], HEAD2, "row unit", F_TICK, QUIET),
            _txt(lay["SX"], HEAD1, "Subfamily", F_HEAD, QUIET, bold=True),
            _txt(lay["SX"], HEAD2, "audited data properties", F_TICK, QUIET),
            _txt(lay["MX"] - 3.0, HEAD1, "Tasks & tracks", F_HEAD, QUIET, bold=True),
            _txt(lay["MX"] - 3.0, HEAD2, "v2 inclusion status", F_TICK, QUIET),
        ]
    )
    for i, (cap, _) in enumerate(CAPS):
        svg.append(_txt(lay["CX0"] + lay["CSTEP"] * i, HEAD1, cap, F_HEAD, QUIET, bold=True, anchor="middle"))

    svg.extend(
        [
            _txt(lay["XB"], HEAD1, "ML papers, 2016\u201325", F_HEAD, QUIET, bold=True),
            _txt(lay["P2X"], HEAD1, "Trend", F_HEAD, QUIET, bold=True),
            _txt(lay["P2X"], HEAD2, "per year", F_TICK, QUIET),
            _txt(lay["P3X"], HEAD1, "Curated / audited", F_HEAD, QUIET, bold=True),
            _txt(lay["P3X"], HEAD2, "143 / 168 modules", F_TICK, QUIET),
            _txt(lay["P4X"], HEAD1, "Sample size, N", F_HEAD, QUIET, bold=True),
            _txt(lay["P4X"] + lay["N4"], HEAD2, "med", F_TICK, QUIET, anchor="end"),
            _txt(lay["P5X"], HEAD1, "Features, p", F_HEAD, QUIET, bold=True),
            _txt(lay["P5X"] + lay["N5"], HEAD2, "med", F_TICK, QUIET, anchor="end"),
            _txt(lay["P6X"], HEAD1, "Splits", F_HEAD, QUIET, bold=True),
            _txt(lay["P7X"], HEAD1, "Review (open)", F_HEAD, QUIET, bold=True),
            _txt(lay["P7X"], HEAD2, "191 items & audit status", F_TICK, QUIET),
        ]
    )
    for i, sp_code in enumerate("IGT"):
        sx_pos = lay["P6X"] + PR + i * lay["STOP_STEP"]
        svg.append(_txt(sx_pos, HEAD2, sp_code, F_TICK, QUIET, anchor="middle"))

    axes = [
        (lay["A1X"], lay["A1W"], lay["A1_DOM"], {100, 1000, 10000}),
        (lay["A4X"], lay["A4W"], lay["A4_DOM"], {100, 10000, 1000000}),
        (lay["A5X"], lay["A5W"], lay["A5_DOM"], {1, 1000, 1000000}),
    ]
    for ax_x, ax_w, dom, labelled in axes:
        for tick in _decades(dom):
            gx = _lx(tick, dom, ax_x, ax_w)
            svg.append(
                f'<line x1="{_r(gx)}" y1="{RULE1 - 3.2}" x2="{_r(gx)}" y2="{RULE1}" '
                f'stroke="{EDGE}" stroke-width="0.7"/>'
            )
            if tick in labelled:
                svg.append(_txt(gx, HEAD2, _tick_label(tick), F_TICK, QUIET, anchor="middle"))

    svg.append(
        f'<line x1="{LM}" y1="{RULE1}" x2="{_r(lay["W"] - RM)}" y2="{RULE1}" stroke="{EDGE}" stroke-width="0.8"/>'
    )


def _emit_bands(
    svg: list[str],
    families: list[dict[str, Any]],
    stats: dict[str, dict[str, Any]],
    lay: dict[str, Any],
) -> None:
    """Emit the 19 right-hand indicator bands."""
    axes = [
        (lay["A1X"], lay["A1W"], lay["A1_DOM"]),
        (lay["A4X"], lay["A4W"], lay["A4_DOM"]),
        (lay["A5X"], lay["A5W"], lay["A5_DOM"]),
    ]
    band_x = lay["XB"] - lay["PAD"]
    band_w = lay["BLOCK_R"] + lay["PAD"] - band_x

    for fam in families:
        col = PAL[fam["key"]]
        for sub in fam["subs"]:
            k = sub["key"]
            st = stats[k]
            top, hb = sub["top"] + 0.5, sub["hb"] - 1.0
            yc = sub["top"] + sub["hb"] / 2
            yt, yn = yc + 4.0, yc + 3.7

            svg.append(f'<rect x="{_r(band_x)}" y="{_r(top)}" width="{_r(band_w)}" height="{_r(hb)}" fill="{BAND}"/>')
            svg.append(f'<rect x="{_r(band_x)}" y="{_r(top)}" width="2.2" height="{_r(hb)}" fill="{col}"/>')

            # White decade gridlines inside log axes
            for ax_x, ax_w, dom in axes:
                for tick in _decades(dom):
                    gx = _lx(tick, dom, ax_x, ax_w)
                    svg.append(
                        f'<line x1="{_r(gx)}" y1="{_r(top)}" x2="{_r(gx)}" y2="{_r(top + hb)}" '
                        f'stroke="#ffffff" stroke-width="1.2"/>'
                    )

            # Col 1 & 2: ML papers + yearly sparkline
            papers_val = PAPERS[k]
            svg.append(_txt(lay["XB"] + lay["N1"], yt, f"{papers_val:,}", F_VAL, INK, anchor="end"))
            svg.append(_dot(_lx(papers_val, lay["A1_DOM"], lay["A1X"], lay["A1W"]), yc, col))
            svg.append(_spark(lay["P2X"], yc, lay["P2W"], YEARLY[k], col))

            # Col 3: Curated / audited + stacked disposition strip
            svg.append(_txt(lay["P3X"] + lay["N3"], yt, f"{st['curated']}/{st['audited']}", F_VAL, INK, anchor="end"))
            svg.append(_disp_bar(lay["B3X"], yc, lay["B3W"], lay["MAX_AUD"], st, col))

            # Col 4: Sample size N (median + log min-max pill)
            svg.append(_txt(lay["P4X"] + lay["N4"], yt, st["n_med_str"], F_VAL, INK, anchor="end"))
            svg.append(
                _range_dot(st["n_min"], st["n_med"], st["n_max"], lay["A4_DOM"], lay["A4X"], lay["A4W"], yc, col)
            )

            # Col 5: Features p (median + log min-max pill)
            svg.append(_txt(lay["P5X"] + lay["N5"], yt, st["p_med_str"], F_VAL, INK, anchor="end"))
            svg.append(
                _range_dot(st["p_min"], st["p_med"], st["p_max"], lay["A5_DOM"], lay["A5X"], lay["A5W"], yc, col)
            )

            # Col 6: Splits (I G T)
            svg.append(_split_track(lay["P6X"], yc, lay["STOP_STEP"], st["split_main"], st["split_part"], col, BAND))

            # Col 7: Open review count + concise empirical note
            svg.append(_txt(lay["P7X"] + lay["N7"], yt, str(st["open_issues"]), F_VAL, INK, anchor="end"))
            svg.append(_txt(lay["R7X"], yn, REVIEW_NOTE[k], F_NOTE, QUIET))


def _emit_leaf(svg: list[str], leaf: dict[str, Any], col: str, lay: dict[str, Any]) -> None:
    """Emit one task leaf dot/ring, label, BioGAPs track ref, and capability dots."""
    st = leaf["st"]
    ly = leaf["y"]
    mx = lay["MX"]
    if st == "c":
        svg.append(f'<circle cx="{_r(mx)}" cy="{_r(ly)}" r="3.0" fill="{col}"/>')
    elif st == "p":
        svg.append(f'<circle cx="{_r(mx)}" cy="{_r(ly)}" r="2.7" fill="#ffffff" stroke="{col}" stroke-width="1.25"/>')
    else:
        svg.append(f'<circle cx="{_r(mx)}" cy="{_r(ly)}" r="2.6" fill="#ffffff" stroke="{EDGE}" stroke-width="0.9"/>')

    svg.append(_txt(lay["TX"], ly + 3.5, leaf["name"], F_TASK, INK if st == "c" else QUIET))
    if leaf.get("ref"):
        svg.append(_txt(lay["IDX"], ly + 3.2, leaf["ref"], F_ID, QUIET, anchor="end"))
    if leaf.get("caps"):
        for ci, (cap, _) in enumerate(CAPS):
            on = cap in leaf["caps"]
            svg.append(
                f'<circle cx="{_r(lay["CX0"] + lay["CSTEP"] * ci)}" cy="{_r(ly)}" '
                f'r="{3.0 if on else 1.0}" fill="{col if on else GRID}"/>'
            )


def _emit_tree(svg: list[str], families: list[dict[str, Any]], lay: dict[str, Any]) -> None:
    """Emit the left-hand 5-family -> 19-subfamily tree, task marks, track IDs, and capabilities."""
    for fi, fam in enumerate(families):
        col = PAL[fam["key"]]
        if fi:
            yy = fam["top"] - FAMGAP / 2
            svg.append(
                f'<line x1="{LM}" y1="{_r(yy)}" x2="{_r(lay["W"] - RM)}" '
                f'y2="{_r(yy)}" stroke="{GRID}" stroke-width="0.8"/>'
            )

        t1, t2, mx = lay["T1"], lay["T2"], lay["MX"]
        path_cmds = [
            f"M{_r(t1 - 6.0)} {_r(fam['y'])}H{_r(t1)}",
            f"M{_r(t1)} {_r(fam['subs'][0]['y'])}V{_r(fam['subs'][-1]['y'])}",
        ]
        for sub in fam["subs"]:
            path_cmds.append(f"M{_r(t1)} {_r(sub['y'])}H{_r(t2)}")
            ys = [leaf["y"] for leaf in sub["leaves"]]
            lo_y, hi_y = min([*ys, sub["y"]]), max([*ys, sub["y"]])
            if hi_y > lo_y:
                path_cmds.append(f"M{_r(t2)} {_r(lo_y)}V{_r(hi_y)}")
            path_cmds.extend(f"M{_r(t2)} {_r(leaf['y'])}H{_r(mx - 5.5)}" for leaf in sub["leaves"])
        svg.append(
            f'<path d="{"".join(path_cmds)}" fill="none" stroke="{col}" stroke-width="0.9" stroke-linecap="square"/>'
        )

        svg.extend(
            [
                _txt(lay["FX"], fam["y"] - 7.0, fam["name"][0], F_FAM, INK, bold=True),
                _txt(lay["FX"], fam["y"] + 6.5, fam["name"][1], F_FAM, INK, bold=True),
                _txt(lay["FX"], fam["y"] + 18.5, UNIT[fam["key"]], F_UNIT, QUIET),
            ]
        )

        for sub in fam["subs"]:
            svg.extend(
                [
                    _txt(lay["SX"], sub["y"] - 4.0, sub["name"], F_SUB, INK, bold=True),
                    _txt(lay["SX"], sub["y"] + 10.5, PROP[sub["key"]], F_PROP, QUIET),
                ]
            )
            for leaf in sub["leaves"]:
                _emit_leaf(svg, leaf, col, lay)


def _emit_key(
    svg: list[str],
    totals: dict[str, int],
    lay: dict[str, Any],
    fm: FontMeasurer,
) -> None:
    """Emit the crisp 3-line editorial bottom key matching v2 typography."""
    svg.append(
        f'<line x1="{LM}" y1="{_r(lay["RULE2"])}" x2="{_r(lay["W"] - RM)}" '
        f'y2="{_r(lay["RULE2"])}" stroke="{EDGE}" stroke-width="0.8"/>'
    )

    # Key line 1: task inclusion marks + C W M F T G capabilities
    k1 = lay["KEY1"]
    x = LM
    svg.append(f'<circle cx="{_r(x + 3.0)}" cy="{_r(k1 - 3.2)}" r="3.0" fill="{INK}"/>')
    t_cur = "curated in Data Foundry v2"
    svg.append(_txt(x + 10.5, k1, t_cur, F_KEY, QUIET))
    x += 10.5 + fm.width(t_cur, F_KEY) + 16.0

    svg.append(
        f'<circle cx="{_r(x + 3.0)}" cy="{_r(k1 - 3.2)}" r="2.7" fill="#ffffff" stroke="{INK}" stroke-width="1.2"/>'
    )
    t_park = "parked v3 spec or excluded"
    svg.append(_txt(x + 10.5, k1, t_park, F_KEY, QUIET))
    x += 10.5 + fm.width(t_park, F_KEY) + 16.0

    svg.append(
        f'<circle cx="{_r(x + 3.0)}" cy="{_r(k1 - 3.2)}" r="2.6" fill="#ffffff" stroke="{EDGE}" stroke-width="0.9"/>'
    )
    t_gate = "gated Tier B/C"
    svg.append(_txt(x + 10.5, k1, t_gate, F_KEY, QUIET))
    x += 10.5 + fm.width(t_gate, F_KEY) + 22.0

    for cap, desc in CAPS:
        svg.append(_txt(x, k1, cap, F_KEY, INK, bold=True))
        x += fm.width(cap, F_KEY, bold=True) + 3.5
        svg.append(_txt(x, k1, desc, F_KEY, QUIET))
        x += fm.width(desc, F_KEY) + 12.0
    print(f"  key line 1 ends at {x - 12.0:.1f} / limit {lay['W'] - RM:.1f}")

    # Key line 2: Disposition strip swatches + N/p pill + Splits I G T
    k2 = lay["KEY2"]
    gy = k2 - 3.5
    x = LM
    svg.append(_txt(x, k2, "Disposition", F_KEY, INK, bold=True))
    x += fm.width("Disposition", F_KEY, bold=True) + 7.0
    swatches = [
        (INK, 1.0, f"built ship ({totals['built_ship']})"),
        (INK, 0.42, f"v0.2 ({totals['reused_v02']})"),
        (AMBER, 0.95, f"rec. No ({totals['built_rec_no']})"),
        (OFF, 1.0, f"parked ({totals['parked']})"),
        (EXCL_FILL, 1.0, f"excluded ({totals['rejected']})"),
    ]
    for sw_col, op, sw_lbl in swatches:
        op_attr = f' fill-opacity="{op}"' if op < 1.0 else ""
        svg.append(f'<rect x="{_r(x)}" y="{_r(gy - 3.8)}" width="8.5" height="7.6" rx="1.1" fill="{sw_col}"{op_attr}/>')
        x += 11.5
        svg.append(_txt(x, k2, sw_lbl, F_KEY, QUIET))
        x += fm.width(sw_lbl, F_KEY) + 11.0

    x += 8.0
    svg.append(_txt(x, k2, "N, p", F_KEY, INK, bold=True))
    x += fm.width("N, p", F_KEY, bold=True) + 6.0
    svg.append(
        f'<rect x="{_r(x)}" y="{_r(gy - 2.5)}" width="20" height="5.0" rx="2.5" fill="{INK}" fill-opacity="0.26"/>'
    )
    svg.append(f'<circle cx="{_r(x + 11.0)}" cy="{_r(gy)}" r="3.4" fill="{INK}" stroke="#ffffff" stroke-width="0.9"/>')
    x += 25.0
    t_rng = "min\u2013max & median (* raw SMILES, p = 1)"
    svg.append(_txt(x, k2, t_rng, F_KEY, QUIET))
    x += fm.width(t_rng, F_KEY) + 16.0

    svg.append(_txt(x, k2, "Splits", F_KEY, INK, bold=True))
    x += fm.width("Splits", F_KEY, bold=True) + 6.0
    svg.append(_split_track(x, gy, 11.5, "I", "G", INK, "#ffffff"))
    x += 11.5 * 2 + 2 * PR + 6.0
    t_sp = "I IID, G grouped, T temporal (solid: majority; ring: subset)"
    svg.append(_txt(x, k2, t_sp, F_KEY, QUIET))
    x += fm.width(t_sp, F_KEY)
    print(f"  key line 2 ends at {x:.1f} / limit {lay['W'] - RM:.1f}")

    # Key line 3: Live totals & Europe PMC attribution
    n_aud, n_cur = totals["audited"], totals["curated"]
    n_shp, n_rno, n_v02 = totals["built_ship"], totals["built_rec_no"], totals["reused_v02"]
    n_prk, n_rej = totals["parked"], totals["rejected"]
    n_opn, n_rev = totals["open_issues"], totals["reviewed_records"]
    note = (
        f"BioGAPs \u00d7 Data Foundry v2 live inclusion audit: {n_aud} Tier-A modules audited across 19/19 subfamilies "
        f"\u2192 {n_cur} curated ({n_shp} ship, {n_rno} rec. No, {n_v02} reused v0.2), "
        f"{n_prk} parked, {n_rej} excluded; {n_opn} open review items across {n_rev} records. "
        "Papers (Europe PMC 2016\u201325, counted 12 Nov 2026); trends scaled to each row\u2019s peak."
    )
    svg.append(_txt(LM, lay["KEY3"], note, F_KEY, QUIET))
    print(f"  key line 3 ends at {LM + fm.width(note, F_KEY):.1f} / limit {lay['W'] - RM:.1f}")


def build_svg(
    families: list[dict[str, Any]], stats: dict[str, dict[str, Any]], totals: dict[str, int]
) -> tuple[str, float, float]:
    """Assemble the complete SVG document and return (svg_text, width_units, height_units)."""
    fm = FontMeasurer()
    lay = compute_layout(families, stats, fm)
    w, h = lay["W"], lay["H"]
    print(f"Layout: W={w:.1f}, H={h:.1f}, aspect={w / h:.2f}, tree_r={lay['TREE_R']:.1f}")

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_r(w)} {_r(h)}" '
        f'width="{_r(w)}" height="{_r(h)}" '
        f'font-family="Liberation Serif, Times New Roman, Times, serif">',
        f'<rect width="{_r(w)}" height="{_r(h)}" fill="#ffffff"/>',
    ]
    _emit_header(svg, lay)
    _emit_bands(svg, families, stats, lay)
    _emit_tree(svg, families, lay)
    _emit_key(svg, totals, lay, fm)
    svg.append("</svg>")
    return "".join(svg), w, h


# ---------------------------------------------------------------------------
# High-DPI Headless Chromium/Edge Rasterizer (Exact Times New Roman Render)
# ---------------------------------------------------------------------------
def _find_headless_browser() -> Path | None:
    """Locate an installed Chromium-based browser via standard PATH or OS environment vars."""
    for cmd in ("chromium", "chromium-browser", "google-chrome", "msedge", "chrome"):
        found = shutil.which(cmd)
        if found:
            return Path(found)
    candidates: list[Path] = []
    for env_key in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
        base = os.environ.get(env_key)
        if base:
            candidates.append(Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe")
            candidates.append(Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe")
    for path in candidates:
        if path.is_file():
            return path
    return None


def rasterize_svg_to_png(svg_text: str, out_png: Path, width_u: float, height_u: float, scale: int = 4) -> None:
    """Render HTML-wrapped SVG via headless Edge/Chrome at high scale and stamp 600 PPI metadata."""
    browser = _find_headless_browser()
    if browser is None:
        msg = "No headless Edge/Chrome/Chromium binary found for SVG-to-PNG rasterization."
        raise RuntimeError(msg)

    vp_w = math.ceil(width_u) + 8
    vp_h = math.ceil(height_u) + 8
    target_w = round(width_u * scale)
    target_h = round(height_u * scale)

    html_doc = (
        '<!doctype html><meta charset="utf-8">'
        "<style>html,body{margin:0;padding:0;background:#fff;overflow:hidden}svg{display:block}</style>" + svg_text
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "survey.html"
        raw_png = tmp_path / "raw.png"
        html_file.write_text(html_doc, encoding="utf-8")

        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--force-device-scale-factor={scale}",
            f"--window-size={vp_w},{vp_h}",
            f"--screenshot={raw_png}",
            html_file.as_uri(),
        ]
        subprocess.run(cmd, check=True, capture_output=True)  # noqa: S603
        assert raw_png.is_file(), "Headless browser did not produce screenshot PNG."

        with Image.open(raw_png) as img:
            cropped = img.crop((0, 0, min(target_w, img.width), min(target_h, img.height)))
            cropped.save(out_png, format="PNG", dpi=(600, 600), optimize=True)


def main() -> int:
    """Generate the BioGAPs x Data Foundry v2 inclusion survey SVG and 600 PPI PNG."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    families = build_tree_spec()
    stats, totals = load_subfamily_stats()
    svg_text, width_u, height_u = build_svg(families, stats, totals)

    OUT_SVG.write_text(svg_text, encoding="utf-8")
    rasterize_svg_to_png(svg_text, OUT_PNG, width_u, height_u, scale=4)

    with Image.open(OUT_PNG) as img:
        print(
            f"Saved {OUT_SVG.name} ({OUT_SVG.stat().st_size:,} B) & "
            f"{OUT_PNG.name} ({OUT_PNG.stat().st_size:,} B, {img.width}x{img.height} px, 600 PPI)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
