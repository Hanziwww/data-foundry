"""Curated dataset definition for `braun_2020_rcc_nivolumab_response` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "R1_BRAUN_2020_RCC"

DROP_COLS = (
    "patient_id",
    "sample_id",
    "recist_raw",
    "cohort_id",
    "therapy_class",
    "platform",
    "strand_protocol",
    "expression_unit",
    "timepoint",
    "cancer_type",
)


class Braun2020RccNivolumabResponse(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient with advanced clear-cell renal cell carcinoma (ccRCC) achieve an objective response to anti-PD-1 nivolumab (CheckMate 009/010/025)?",
        use_case=(
            "A medical oncologist deciding whether to initiate anti-PD-1 nivolumab (CheckMate 009/010/025) in advanced clear-cell renal cell carcinoma (ccRCC) uses pre-treatment tumor "
            "transcriptomic profiling to estimate objective clinical response probability before starting therapy."
        ),
        row="One unique patient with pre-treatment tumor expression profiling (172 patients, `timepoint='pre'`).",
        predicted="Objective RECIST clinical response ('Yes': 39, 22.7%; 'No': 133, 77.3%).",
        known="Pre-treatment tumor gene expression (upper-quartile log2-normalized gene expression, harmonized HGNC symbols).",
        split="Stratified random 3-fold CV (20 repeats; ~13.0 minority responders per test fold); single-trial release lacks hospital keys.",
        changes=(
            "Dropped direct target leak `recist_raw` (`CR/PR/SD/PD`), constant cohort metadata/IDs, and any all-NaN or "
            "zero-variance gene columns (`CLEAN-5`); recoded binary target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Strictly pre-treatment tumor biopsies predicting future RECIST immunotherapy response (`USE-1`), with zero "
            "global z-scoring and zero library-size confounding; single-cohort trial population makes external-trial "
            "generalization approximate unless evaluated in pooled multi-cohort LOCO."
        ),
    )

    unique_name = "braun_2020_rcc_nivolumab_response"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41591-020-0839-y",
            license="CC BY 4.0 (Nature Medicine ESM Table S2)",
            year="2020",
            bibtex="""
@article{braun2020rcc,
  title={Interplay of somatic alterations and immune infiltration modulates response to PD-1 blockade in advanced clear cell renal cell carcinoma},
  author={Braun, David A and Hou, Yue and Bakouny, Ziad and Ficial, Miriam and Sant' Angelo, Miriam and Forman, Juliet and Ross-Macdonald, Petra and Berger, Ashton C and Jegede, Opeyemi A and Elagina, Liudmila and others},
  journal={Nature Medicine},
  volume={26},
  number={6},
  pages={909--918},
  year={2020},
  doi={10.1038/s41591-020-0839-y}
}
            """,
        ),
    )
    download_description = """
        Harmonized pre-treatment immunotherapy bulk expression table from BioGAPs Tier A (`R1_BRAUN_2020_RCC`), linked zero-copy
        into `local-data-warehouse/braun_2020_rcc_nivolumab_response/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from BioGAPs Tier-A `R1_BRAUN_2020_RCC` (172 unique strictly pre-treatment `timepoint='pre'` patients).

        - Direct leak stripped (`LEAK-10`): dropped `recist_raw` (which encodes the RECIST categories defining `responder`) and constant metadata/identifiers.
        - Expression hygiene (`LEAK-30`, `CLEAN-5`): verified zero global z-scoring (`frac_z_like=0.0`) and no library-size confounding (`p > 0.11`). 43,790 HGNC genes (`upper_quartile_log2_norm`, zero global z-scoring `frac_z_like=0.0`, median mean 28.52); individual CheckMate trial IDs are not separated in the harmonized BioGAPs parquet.
        - Policy tier (`BIO-TP5` Tier 1): `N=172 >= 40` and `N_min=39 >= 15` (~13.0 minority cases/fold in 3-fold CV). Also participates in BioGAPs' pooled 16-cohort R1 RNA-seq LOCO benchmark (`N=1,210` over 17,367 shared HGNC genes).
        - Signal caveat (`TP-1`, `TP-2`): bulk pre-treatment RNA-seq probes score near chance standalone (full-matrix L2 AUROC 0.456-0.466, top-2k LightGBM 0.478, top-500 RF 0.521 +/- 0.094), matching Braun et al. (2020)'s ccRCC biology; recommended `No` (`Unpredictable`) standalone (reserve for pooled R1 LOCO) in the curation review.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled sequentially into the clinical oncology cohort without per-patient calendar dates in the
        public release, so enrollment order is lost and temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical deployment predicts response for patients treated at unseen hospitals or trials, but this single-cohort
        release carries no hospital/center key; cross-trial transfer is evaluated via BioGAPs' pooled 16-cohort R1 LOCO design.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 172 unique pre-treatment patients (leaf `L-PLACE.random`). Each test fold holds ~57 patients and ~13.0 responders.
    """

    target = "responder"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The clinical trial study evaluates RECIST objective response and biomarker associations without fixing a "
            "single clinical decision threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "403 sparse rare-gene tie groups (692 coincident columns across 43,790 upper-quartile log2 genes, where distinct low-expression genes share discrete zero-count normalization baselines across N=172); preserved as distinct biological genes under `CLEAN-22`."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one pre-treatment row per patient."
        assert (raw["timepoint"] == "pre").all(), "Expected strictly pre-treatment biopsies."
        df = raw.copy()
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        gene_cols = [c for c in df.columns if c.startswith("gene_")]
        # Drop all-NaN and zero-variance gene columns cleanly (CLEAN-5)
        arr = df[gene_cols].to_numpy(dtype=np.float32, copy=False)
        with np.errstate(all="ignore"):
            col_min = np.nanmin(arr, axis=0)
            col_max = np.nanmax(arr, axis=0)
            all_nan = np.isnan(arr).all(axis=0)
        drop_genes = [g for g, mn, mx, an in zip(gene_cols, col_min, col_max, all_nan, strict=False) if an or mn == mx]
        if drop_genes:
            df = df.drop(columns=drop_genes)
        df["responder"] = df["responder"].map({0: "No", 1: "Yes"})
        assert df["responder"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_genes = sum(1 for c in raw.columns if c.startswith("gene_"))
        kept_genes = sum(1 for c in df.columns if c.startswith("gene_"))
        tbl = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int((df["responder"] == "Yes").sum()),
                    int((df["responder"] == "No").sum()),
                    raw_genes,
                    raw_genes - kept_genes,
                    kept_genes,
                ]
            },
            index=pd.Index(
                [
                    "patients",
                    "responders_yes",
                    "non_responders_no",
                    "raw_genes",
                    "dropped_const_or_allnan_genes",
                    "kept_genes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Strip `recist_raw` and drop all-NaN / zero-variance gene columns (`LEAK-10`, `CLEAN-5`)",
                why=(
                    "Removed direct target encoding `recist_raw`, metadata identifiers, and uninformative constant or "
                    "all-NaN genes while preserving all informative biological features (`CLEAN-22`)."
                ),
                evidence=tbl,
            ),
        ]
