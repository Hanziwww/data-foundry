"""Curated dataset definition for `lbcl_lymphomap_donor_pseudobulk` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "SC2_LBCL_LYMPHOMA_ATLAS"


def _rowwise_log1p_cpm(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], int]:
    """Drop zero-variance `pb_*` genes (CLEAN-5) and apply strictly per-donor log1p(CPM).

    Per-donor row-wise library-size normalization uses only each donor's own UMI sum (zero cross-donor
    statistics -> zero LEAK-30) and neutralizes cell-count / sequencing-depth confounding in raw UMI sums.
    """
    pb_cols = [c for c in df.columns if c.startswith("pb_")]
    mat = df[pb_cols].to_numpy(dtype=np.float32, copy=True)
    active = np.nanmin(mat, axis=0) != np.nanmax(mat, axis=0)
    keep_pb = [c for c, ok in zip(pb_cols, active, strict=True) if ok]
    n_dropped = len(pb_cols) - len(keep_pb)
    mat = mat[:, active]
    row_sums = mat.sum(axis=1, keepdims=True)
    row_sums = np.where(row_sums > 0, row_sums, 1.0)
    mat = np.log1p((mat / row_sums) * 1e6).astype(np.float32)
    other_cols = [c for c in df.columns if not c.startswith("pb_")]
    out = pd.concat(
        [df[other_cols].reset_index(drop=True), pd.DataFrame(mat, columns=keep_pb)],
        axis=1,
    )
    return out, keep_pb, n_dropped


class LbclLymphomapDonorPseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a large B-cell lymphoma (LBCL) biopsy belong to aggressive high-grade/other LBCL rather than standard DLBCL based on lymph-node snRNA-seq pseudobulk?",
        use_case=(
            "A hematopathologist or lymphoma translational team evaluates molecular subtyping models on lymph-node "
            "biopsies to distinguish aggressive high-grade / double-hit LBCL from standard diffuse large B-cell "
            "lymphoma (DLBCL) to inform escalated chemoimmunotherapy."
        ),
        row=(
            "One large B-cell lymphoma patient's lymph-node biopsy snRNA-seq pseudobulk profile (212 unique LBCL "
            "patients: 39 high-grade/other LBCL vs 173 DLBCL; 15 reactive lymph-node controls excluded)."
        ),
        predicted='Whether the lymphoma biopsy is aggressive high-grade/other LBCL ("Yes") vs standard DLBCL ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 18 "
            "lymph-node microenvironment cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Random stratified patient folds (20 repeats x 3-fold CV) because this retrospective biopsy atlas does "
            "not ship sample dates or hospital-site identifiers."
        ),
        changes=(
            "We target aggressive `high_grade_or_other_lbcl` vs `dlbcl` (n=212: 39/173, `libsize_auroc = 0.458`) "
            "instead of BioGAPs's `disease_binary` (which has only 15 reactive controls and severe raw-UMI library-size "
            "confounding `0.763`), strictly exclude the unsupervised TME cluster `lymphomap_archetype` (`SEL-4`), apply "
            "per-donor log1p(CPM) normalization, and drop all `shortcut_meta_*` and `n_cells_donor` columns."
        ),
        fit="approximate",
        fit_reason=(
            "Retrospective multi-subtype lymphoma biopsy atlas without hospital site keys or biopsy dates; clinical "
            "high-grade/double-hit classification also relies on FISH (MYC/BCL2/BCL6) and morphology."
        ),
    )

    unique_name = "lbcl_lymphomap_donor_pseudobulk"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1016/j.ccell.2025.06.002",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2025",
            bibtex="""
                @article{li2025lymphomap,
                  title={Large B cell lymphoma microenvironment archetype profiles},
                  author={Li, Xubin and Green, Michael R and others},
                  journal={Cancer Cell},
                  year={2025},
                  doi={10.1016/j.ccell.2025.06.002}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover LymphoMAP Atlas (via BioGAPs SC2_LBCL_LYMPHOMA_ATLAS)",
            url="https://datasets.cellxgene.cziscience.com/777cf301-2f1a-4429-9bb9-19173ba586d2.h5ad",
            license="CC BY 4.0",
            year="2025",
        ),
    )
    data_tags = ()
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        a lymphoma molecular subtyping classifier is deployed on future lymph-node biopsies, but biopsy dates and
        submitting hospital identifiers are not released in the public CELLxGENE asset, so temporal and site shift
        stay untested; a dated multi-center release would allow a forward or site-grouped split.
        """,
    )
    download_description = """
        CZ CELLxGENE Discover LymphoMAP donor-level pseudobulk curated as BioGAPs `SC2_LBCL_LYMPHOMA_ATLAS`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("lbcl_lymphomap_donor_pseudobulk", "SC2_LBCL_LYMPHOMA_ATLAS")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_LBCL_LYMPHOMA_ATLAS` (`227` donors x `35,208` columns).

        - Target reframing (resolving `libsize_auroc = 0.763`, tiny control count `n=15`, and `SEL-4`):
          (1) BioGAPs's default `disease_binary` contrasts 212 LBCL biopsies against only 15 reactive lymph-node
          controls (~5/test fold) with massive UMI library-size shift (`libsize_auroc = 0.763`, `n_cells_donor` 0.723),
          and routine H&E already separates lymphoma from reactive nodes; (2) `lymphomap_archetype` (`FMAC`/`LN`/`TEX`)
          is an unsupervised NMF/clustering TME label (`SEL-4` forbidden); (3) contrasting aggressive
          `high_grade_or_other_lbcl` (`39`) vs `dlbcl` (`173`, `n=212`) eliminates the library-size artifact
          (`libsize_auroc = 0.458`), clears `splits_test_minority_few` (`13` minority/test fold), and addresses a
          genuine clinical subtyping question.
        - Features: active `pb_ENSG*` transformed via per-donor row-wise `log1p(CPM)` + `18` `comp_*` proportions
          (`LEAK-27` note). Dropped: `lymphomap_archetype`, `disease_status`, `disease_binary`, `disease_severity`,
          `n_cells_donor`, `shortcut_meta_*`, IDs, and zero-variance genes.
    """

    target = "high_grade_lbcl"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Li et al. 2025 (Cancer Cell) defines TME archetypes rather than a supervised competition criterion; "
            "ROC AUC is the binary fallback."
        )
    )
    splits_comment = """
        Random stratified 20 x 3-fold CV (leaf `L-FORCED.random`): one biopsy per LBCL patient, with no biopsy date
        or center identifier shipped in the public CELLxGENE metadata.
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "39 ultra-rare Ensembl gene pairs share identical minimal UMI detection in the same 1-2 of 212 donors; all are distinct Ensembl genes retained under CLEAN-22."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.loc[raw["disease_severity"] != "healthy"].copy().reset_index(drop=True)
        df["high_grade_lbcl"] = np.where(df["disease_severity"] == "high_grade_or_other_lbcl", "Yes", "No")
        drop_cols = [
            c
            for c in df.columns
            if c.startswith("shortcut_meta_")
            or c
            in {
                "donor_id",
                "cohort",
                "n_cells_donor",
                "disease_status",
                "disease_binary",
                "disease_severity",
                "lymphomap_archetype",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        counts = raw["disease_severity"].value_counts().rename_axis("disease_severity").to_frame("donors")
        return [
            Decision(
                title="Reframed target to `high_grade_or_other_lbcl` vs `dlbcl` (n=212) and excluded unsupervised `lymphomap_archetype`",
                why=(
                    "Default `disease_binary` has only 15 reactive controls and severe UMI library-size shift "
                    "(AUROC 0.763), while `lymphomap_archetype` is an unsupervised TME cluster (`SEL-4`). Subtyping "
                    "aggressive high-grade LBCL (39) vs DLBCL (173) removes library-size confounding (AUROC 0.458) "
                    "and puts 13 minority cases in every 3-fold test split."
                ),
                evidence=counts,
            )
        ]
