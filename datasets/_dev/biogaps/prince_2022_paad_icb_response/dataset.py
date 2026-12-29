"""Curated dataset definition for `prince_2022_paad_icb_response` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "R1_PRINCE_2022_PAAD"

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


class Prince2022PaadIcbResponse(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient with metastatic pancreatic adenocarcinoma (PAAD) achieve an objective response to first-line chemo-immunotherapy (PRINCE Phase 2)?",
        use_case=(
            "A medical oncologist deciding whether to initiate first-line chemo-immunotherapy (PRINCE Phase 2) in metastatic pancreatic adenocarcinoma (PAAD) uses pre-treatment tumor "
            "transcriptomic profiling to estimate objective clinical response probability before starting therapy."
        ),
        row="One unique patient with pre-treatment tumor expression profiling (40 patients, `timepoint='pre'`).",
        predicted="Objective RECIST clinical response ('Yes': 18, 45.0%; 'No': 22, 55.0%).",
        known="Pre-treatment tumor gene expression (log2(TPM) gene expression, harmonized HGNC symbols).",
        split="Stratified random 3-fold CV (20 repeats; ~6.0 minority responders per test fold); single-trial release lacks hospital keys.",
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

    unique_name = "prince_2022_paad_icb_response"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41591-022-01829-9",
            license="cBioPortal iAtlas Open Access (no explicit license stated in cBioPortal tarball)",
            year="2022",
            bibtex="""
@article{padron2022prince,
  title={Sotigalimab and/or nivolumab with chemotherapy in first-line metastatic pancreatic cancer: clinical and immunologic analyses from the randomized phase 2 PRINCE trial},
  author={Padr{\'o}n, Lacey J and Maurer, Deena M and O'Hara, Mark H and O'Reilly, Eileen M and Wolff, Robert A and Wainberg, Zev A and Ko, Andrew H and Fisher, George and Rahma, Osama and Lyman, Jaclyn P and others},
  journal={Nature Medicine},
  volume={28},
  number={6},
  pages={1167--1177},
  year={2022},
  doi={10.1038/s41591-022-01829-9}
}
            """,
        ),
    )
    download_description = """
        Harmonized pre-treatment immunotherapy bulk expression table from BioGAPs Tier A (`R1_PRINCE_2022_PAAD`), linked zero-copy
        into `local-data-warehouse/prince_2022_paad_icb_response/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from BioGAPs Tier-A `R1_PRINCE_2022_PAAD` (40 unique strictly pre-treatment `timepoint='pre'` patients).

        - Direct leak stripped (`LEAK-10`): dropped `recist_raw` (which encodes the RECIST categories defining `responder`) and constant metadata/identifiers.
        - Expression hygiene (`LEAK-30`, `CLEAN-5`): verified zero global z-scoring (`frac_z_like=0.0`) and no library-size confounding (`p > 0.11`). Drops 18,935 zero-variance genes (`CLEAN-5`, leaving 40,433 active `log2_tpm` genes). Sits right at updated `BIO-TP5` Tier 1 floor (`N=40 >= 40, N_min=18 >= 15`, 6 responders/test fold); multi-arm chemo-immunotherapy regimen indicator not shipped in BioGAPs parquet.
        - Policy tier (`BIO-TP5` Tier 1): `N=40 >= 40` and `N_min=18 >= 15` (~6.0 minority cases/fold in 3-fold CV). Also participates in BioGAPs' pooled 16-cohort R1 RNA-seq LOCO benchmark (`N=1,210` over 17,367 shared HGNC genes).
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
        Stratified 3-fold CV repeated 20 times on the 40 unique pre-treatment patients (leaf `L-PLACE.random`). Each test fold holds ~13 patients and ~6.0 responders.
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
            "40 pre-treatment biopsy patients with 18 minority-class cases give ~6.0 minority rows per 3-fold test split, meeting the `BIO-TP5` Tier 1 floor (`N >= 40, N_min >= 15`, >= 5/fold) for prospective oncology RNA-seq cohorts where tissue acquisition intrinsically limits N."
        ),
        "dataset_duplicate_columns": (
            "537 sparse rare-gene tie groups (3,830 coincident columns across 40,433 active log2(TPM) genes, mostly distinct rare genes non-zero in the same single tumor across N=40); preserved as distinct biological genes under `CLEAN-22`."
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
