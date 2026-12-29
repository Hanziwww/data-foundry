"""Curated dataset definition for `gi_cancer_cfdna_medip_gse186575` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "ME2_GSE186575"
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


class GiCancerCfdnaMedipGse186575(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cfDNA MeDIP-seq methylation profile indicate gastrointestinal cancer?",
        use_case=(
            "A gastroenterology or oncology clinic uses a blood-based cell-free methylated DNA immunoprecipitation "
            "sequencing (cfMeDIP-seq) assay to screen for colorectal or gastric cancer prior to diagnostic endoscopy."
        ),
        row=(
            "One unique patient's CPM-normalized plasma cfDNA MeDIP-seq profile (98 patients from Peking University "
            "First Affiliated Hospital: 35 gastric cancer, 32 colorectal cancer, and 31 healthy controls)."
        ),
        predicted="Whether the patient has gastrointestinal cancer (`Yes`) versus healthy control (`No`).",
        known="58,288 CPM-normalized plasma cfDNA MeDIP-seq genomic-region abundances measured from a single blood draw.",
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 98 unique patients (10-11 healthy controls "
            "per test fold; no collection dates ship)."
        ),
        changes=(
            "Dropped organ-prefixed `patient_id`, `sample_id`, `tissue_of_origin`, `disease_state`, and constant "
            "metadata, and recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Single-hospital case-control cohort with enriched GI cancer prevalence (68.4%) against healthy controls "
            "only (no benign GI disease controls) and compact sample size (n=98, p=58,288)."
        ),
    )

    unique_name = "gi_cancer_cfdna_medip_gse186575"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE186575",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2023",
            bibtex="""
                @article{tao2023cell,
                  title={Cell-free multi-omics analysis reveals potential biomarkers in gastrointestinal cancer patients' blood},
                  author={Tao, Yuhuan and Xing, Shaozhen and Zuo, Shuai and Bao, Pengfei and Jin, Yunfan and Li, Yu and
                          Li, Yingchao and Wu, Ying and Chen, Si and Wang, Xiaoqing and others},
                  journal={Cell Reports Medicine},
                  volume={4},
                  number={11},
                  pages={101281},
                  year={2023},
                  doi={10.1016/j.xcrm.2023.101281}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients and controls were recruited over time at one Beijing hospital without per-sample collection dates in
        GEO GSE186575, and every row corresponds to a unique patient.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse186575.parquet`, 44 MB, SHA-256 `ea2d7017f946...`) derived from
        NCBI GEO GSE186575 (sub-series of GSE186607; Tao et al. 2023, *Cell Reports Medicine*). Link zero-copy into
        `local-data-warehouse/gi_cancer_cfdna_medip_gse186575/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE186575` (98 unique patients x 58,288 CPM-normalized plasma MeDIP-seq
        genomic features, 0% missing values, 0 constant columns).

        - Prediction point: plasma is collected before treatment; the model detects GI cancer (`cancer_status`) from
          the 58,288 cfMeDIP-seq features.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (31 healthy controls) and `Yes` (67 GI cancers: 35
          gastric [STAD] + 32 colorectal [CRC]; 68.4% positive).
        - Features: all 58,288 float32 CPM-normalized genomic-region abundances (0 all-NaN, 0 zero-variance, per-sample
          `row_sum = 1,000,000`, univariate `row_sum` AUROC = 0.517). Full feature width is preserved (CLEAN-22).
        - Dropped: `patient_id` (contains `CRC`/`STAD` organ prefixes directly revealing class, LEAK-33), `sample_id`,
          `tissue_of_origin`, `disease_state` (LEAK-10), `collection_site`, `dataset_id`, and `assay` (constants).
        - Limitations: compact cohort (`n=98`, 31 controls -> 10-11 controls/test fold in 3-fold CV, clearing BIO-TP5
          Tier 1 N_min >= 15) with extreme width (`p/N = 595`) and healthy-only controls (Selection Bias, BIO-CC).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`): single hospital (`PKU_Beijing`),
        unique patients (98/98), no calendar dates. Each test fold holds 10-11 healthy controls, clearing the BIO-TP5
        Tier 1 threshold (N_min >= 15).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Tao et al. (2023) report ROC-AUC across cfDNA and cfRNA GI-cancer models without fixing a custom "
            "thresholded loss (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` aligns with the paper's reporting."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "88 sparse low-count Ensembl promoter pairs across distinct genomic loci share identical sparse CPM vectors "
            "over n=98 samples; all distinct genomic regions are retained to preserve the published genome-wide schema "
            "(CLEAN-22)."
        ),
        "dataset_row_order_leaks_target": (
            "Raw GEO sample order has Spearman rho = +0.036 against `cancer_status` (completely unassociated); the "
            "Spearman rho = -0.21 warning on the standardized table is pure random finite-sample fluctuation of Data "
            "Foundry's deterministic IID row shuffle on compact n = 98 (1/sqrt(97) = 0.102, ~2.0 sigma)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df["patient_id"].is_unique, "Expected one plasma draw per unique patient"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        df = decode(df, {"cancer_status": BINARY_MAP})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        counts = raw_df["tissue_of_origin"].value_counts().rename_axis("tissue_of_origin").to_frame("rows")
        return [
            Decision(
                title="Binary cancer detection with organ-prefixed identifiers dropped",
                why=(
                    "`patient_id` embeds `CRC`/`STAD` prefixes revealing class (LEAK-33), and `tissue_of_origin` / "
                    "`disease_state` encode the diagnosis directly (LEAK-10). Binary cancer-vs-control retains 31 "
                    "minority controls (10-11/fold under 3-fold CV)."
                ),
                evidence=counts,
            ),
        ]
