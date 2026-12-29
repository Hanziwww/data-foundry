"""Curated dataset definition for `gastric_cancer_cfdna_5hmc_gse246110` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "ME2_GSE246110"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "patient_id",
    "collection_site",
    "tissue_of_origin",
    "disease_state",
    "dataset_id",
    "assay",
)


class GastricCancerCfdna5hmcGse246110(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cfDNA 5-hydroxymethylcytosine profile indicate gastric cancer?",
        use_case=(
            "A gastroenterology clinic uses a minimally invasive plasma cell-free DNA 5-hydroxymethylcytosine "
            "(5hmC-Seal) blood assay to distinguish gastric cancer from benign gastric disease prior to invasive "
            "endoscopy and biopsy."
        ),
        row=(
            "One unique patient's CPM-normalized genome-wide plasma cfDNA 5hmC gene-body profile (100 patients from "
            "a matched case-control study at the First Hospital of Jilin University)."
        ),
        predicted="Whether the patient has gastric cancer (`Yes`) versus benign gastric disease or healthy control (`No`).",
        known="17,607 non-constant CPM-normalized gene-body 5hmC abundances measured from a single plasma draw.",
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 100 unique patients (~17 cases and ~17 "
            "controls per test fold; no collection dates ship)."
        ),
        changes=(
            "Dropped 1,493 zero-variance gene columns, removed diagnosis and sample identifiers, and recoded "
            "`cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Controls are clinically realistic (48/50 benign gastric disease + 2 healthy), but the 1:1 matched "
            "case-control design enriches cancer prevalence to 50% and the single-hospital sample size is compact "
            "(n=100, p=17,607)."
        ),
    )

    unique_name = "gastric_cancer_cfdna_5hmc_gse246110"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246110",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2024",
            bibtex="""
                @article{fu2024genome,
                  title={Genome-wide 5-hydroxymethylcytosines in circulating cell-free DNA as noninvasive diagnostic markers for gastric cancer},
                  author={Fu, Yingli and Jiang, Jing and Wu, Yanhua and Cao, Donghui and Jia, Zhifang and others},
                  journal={Gastric Cancer},
                  volume={27},
                  number={4},
                  pages={735--746},
                  year={2024},
                  doi={10.1007/s10120-024-01493-7}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were recruited in a single-hospital matched case-control study without per-sample collection dates in
        GEO GSE246110, and each row is a distinct individual.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse246110.parquet`, 13 MB, SHA-256 `69d46b5cb00f...`) derived from
        NCBI GEO GSE246110 (Fu et al. 2024, *Gastric Cancer*). Link zero-copy into
        `local-data-warehouse/gastric_cancer_cfdna_5hmc_gse246110/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE246110` (100 unique patients x 19,100 CPM-normalized gene-body 5hmC
        features, 0% missing values).

        - Prediction point: blood is collected prior to definitive endoscopy/surgery; the model predicts gastric cancer
          (`cancer_status`) from genome-wide plasma 5hmC gene profiles.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (50 controls: 48 benign gastric disease + 2 healthy) and
          `Yes` (50 gastric cancer; 50.0% positive).
        - Features: 17,607 non-constant float32 CPM-normalized gene-body 5hmC abundances after dropping 1,493 constant
          (zero-variance) columns (CLEAN-5). Every sample sums to 1,000,000 CPM (univariate `row_sum` AUROC = 0.524,
          confirming no library-depth confounding). Width is preserved intact (CLEAN-22).
        - Dropped: `sample_id`, `patient_id` (unique 100/100), `tissue_of_origin`, `disease_state` (target-revealing
          metadata, LEAK-10), `collection_site`, `dataset_id`, `assay` (constants), and 1,493 zero-variance genes.
        - Limitations: compact cohort size (`n=100`, `p/N=176`) produces higher split variance despite 50 minority
          controls (~17/test fold in 3-fold CV, clearing BIO-TP5 Tier 1); 1:1 matched case-control design creates
          selection bias relative to general screening prevalence (BIO-CC).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`): one plasma sample per patient across
        one hospital without calendar dates. Repeated 3-fold CV yields 16-17 minority controls per test fold, clearing
        the BIO-TP5 Tier 1 floor (N_min >= 15).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Fu et al. (2024) evaluate their 5hmC diagnostic model using ROC-AUC alongside sensitivity and specificity "
            "(MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` directly matches the paper's primary ranking metric."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "17 sparse low-count gene pairs across distinct human genes (e.g., `PYCR2` and `HIST1H2AM`) happen to share "
            "identical sparse CPM vectors across n=100 samples; all non-constant genes are retained to preserve the "
            "full published genome-wide 5hmC locus schema (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df["patient_id"].is_unique, "Expected one plasma draw per unique patient"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c != "cancer_status"]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_const = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if not keep]
        assert len(drop_const) == 1493, f"Expected 1493 zero-variance cols, found {len(drop_const)}"
        df = df.drop(columns=drop_const)
        df = decode(df, {"cancer_status": BINARY_MAP})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        counts = raw_df["disease_state"].value_counts().rename_axis("disease_state").to_frame("rows")
        summary = pd.DataFrame(
            {"count": [len(raw_df), 19100, 1493, len(df.columns) - 1]},
            index=pd.Index(
                ["patients (unique)", "raw gene features", "zero-variance features dropped", "retained features"],
                name="item",
            ),
        )
        return [
            Decision(
                title="Dropped 1,493 constant zero-variance gene columns",
                why="Unexpressed/zero-count 5hmC loci carry zero variance across all 100 patients (CLEAN-5).",
                evidence=summary,
            ),
            Decision(
                title="Preserved matched benign gastric disease controls",
                why=(
                    "48 of 50 controls have benign gastric disease rather than purely healthy volunteers, directly "
                    "matching clinical differential diagnosis (BIO-CC)."
                ),
                evidence=counts,
            ),
        ]
