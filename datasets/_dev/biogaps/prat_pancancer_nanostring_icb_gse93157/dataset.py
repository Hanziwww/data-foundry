"""Curated dataset definition for `prat_pancancer_nanostring_icb_gse93157` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "R1_GSE93157"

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
)


class PratPancancerNanostringIcbGse93157(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient with solid tumors (SKCM, LUAD, LUSC, HNSC) achieve an objective response to anti-PD-1 checkpoint blockade?",
        use_case=(
            "A medical oncologist deciding whether to initiate anti-PD-1 checkpoint blockade in solid tumors (SKCM, LUAD, LUSC, HNSC) uses pre-treatment tumor "
            "transcriptomic profiling to estimate objective clinical response probability before starting therapy."
        ),
        row="One unique patient with pre-treatment tumor expression profiling (65 patients, `timepoint='pre'`).",
        predicted="Objective RECIST clinical response ('Yes': 20, 30.8%; 'No': 45, 69.2%).",
        known="Pre-treatment tumor gene expression (NanoString nCounter PanCancer Immune log2 probe expression, harmonized HGNC symbols) plus cancer type.",
        split="Stratified random 3-fold CV (20 repeats; ~6.7 minority responders per test fold); single-trial release lacks hospital keys.",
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

    unique_name = "prat_pancancer_nanostring_icb_gse93157"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE93157",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2017",
            bibtex="""
@article{prat2017nanostring,
  title={Immune-related gene expression profiling after PD-1 blockade in non-small cell lung carcinoma, head and neck squamous cell carcinoma, and melanoma},
  author={Prat, Aleix and Navarro, Alejandro and Par{\'e}, Laia and Reguart, Noem{\'i} and Galv{\'a}n, Patricia and Pascual, Tom{\'a}s and Mart{\'i}nez, Antonio and Nuciforo, Paolo and Comerma, Laura and Alos, Lucia and others},
  journal={Cancer Research},
  volume={77},
  number={13},
  pages={3540--3550},
  year={2017},
  doi={10.1158/0008-5472.CAN-16-3556}
}
            """,
        ),
    )
    download_description = """
        Harmonized pre-treatment immunotherapy bulk expression table from BioGAPs Tier A (`R1_GSE93157`), linked zero-copy
        into `local-data-warehouse/prat_pancancer_nanostring_icb_gse93157/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from BioGAPs Tier-A `R1_GSE93157` (65 unique strictly pre-treatment `timepoint='pre'` patients).

        - Direct leak stripped (`LEAK-10`): dropped `recist_raw` (which encodes the RECIST categories defining `responder`) and constant metadata/identifiers.
        - Expression hygiene (`LEAK-30`, `CLEAN-5`): verified zero global z-scoring (`frac_z_like=0.0`) and no library-size confounding (`p > 0.11`). Drops 40 all-NaN NanoString probes (`CLEAN-5`, leaving 725 measured immune genes) and retains baseline `cancer_type` (`SKCM` 25, `LUAD` 22, `LUSC` 13, `HNSC` 5; response balanced p=0.799). Clears updated `BIO-TP5` Tier 1 (`N=65 >= 40, N_min=20 >= 15`, 6-7 responders/test fold).
        - Policy tier (`BIO-TP5` Tier 1): `N=65 >= 40` and `N_min=20 >= 15` (~6.7 minority cases/fold in 3-fold CV). Also participates in BioGAPs' pooled 16-cohort R1 RNA-seq LOCO benchmark (`N=1,210` over 17,367 shared HGNC genes).
        - Signal caveat (`TP-1`, `TP-2`, `TP-5`): official task probes flag `no_signal` and `unstable` (Linear beats dummy on only 30% of splits, full-matrix L2 AUROC 0.424-0.532, RF 0.457 across 4 pooled tumor types in N=65); recommended `No` (`Unpredictable`) standalone in the curation review.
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
        Stratified 3-fold CV repeated 20 times on the 65 unique pre-treatment patients (leaf `L-PLACE.random`). Each test fold holds ~21 patients and ~6.7 responders.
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
        "splits_test_minority_few": (
            "65 pre-treatment biopsy patients with 20 minority-class cases give ~6.7 minority rows per 3-fold test split, meeting the `BIO-TP5` Tier 1 floor (`N >= 40, N_min >= 15`, >= 5/fold) for prospective oncology RNA-seq cohorts where tissue acquisition intrinsically limits N."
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
        all_nan = np.isnan(arr).all(axis=0)
        drop_genes = [g for g, an in zip(gene_cols, all_nan, strict=False) if an]
        valid_idx = np.flatnonzero(~all_nan)
        if len(valid_idx):
            sub = arr[:, valid_idx]
            col_min = np.nanmin(sub, axis=0)
            col_max = np.nanmax(sub, axis=0)
            drop_genes.extend(gene_cols[i] for i, mn, mx in zip(valid_idx, col_min, col_max, strict=False) if mn == mx)
        if drop_genes:
            df = df.drop(columns=drop_genes)
        df["responder"] = df["responder"].map({0: "No", 1: "Yes"})
        assert df["responder"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["cancer_type"])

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
