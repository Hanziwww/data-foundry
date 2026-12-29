"""Curated dataset definition for `cfmedip_plasma_cancer_detection` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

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

BIOGAPS_ID = "ME2_GSE275598"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "patient_id",
    "collection_site",
    "sequencing_platform",
    "tissue_of_origin",
    "dataset_id",
    "assay",
)


class CfmedipPlasmaCancerDetection(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a pediatric patient's plasma cfMeDIP-seq methylation profile indicate a brain tumour?",
        use_case=(
            "A pediatric neuro-oncology team uses a blood-based cell-free methylated DNA immunoprecipitation "
            "sequencing (cfMeDIP-seq) liquid biopsy prior to surgery to distinguish pediatric central nervous system "
            "tumours from non-neoplastic lesions."
        ),
        row=(
            "One unique pediatric patient's plasma cfMeDIP-seq window profile (93 patients from Northwestern / Lurie "
            "Children's Hospital: 77 brain tumours and 16 non-neoplastic controls)."
        ),
        predicted="Whether the patient has a pediatric brain tumour (`Yes`) versus a non-neoplastic condition (`No`).",
        known="756,217 CPM-normalized plasma cfMeDIP-seq genomic-window methylation features from a single blood draw.",
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 93 unique patients (5-6 non-neoplastic "
            "controls per test fold; no draw dates ship)."
        ),
        changes=(
            "Dropped `sequencing_platform` (3.5x sequencer control-rate shift), `tissue_of_origin`, and patient/sample "
            "identifiers, preserved float32 across all 756,217 windows, and recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Compact single-hospital case series (77 tumours vs 16 non-neoplastic controls, 82.8% positive) with a "
            "known 3.5x control-prevalence shift across two Illumina sequencers (GPL24676 NovaSeq 6000: 8.8% ctrl "
            "vs GPL34284 NovaSeq X Plus: 30.6% ctrl) that may leave residual batch signal in the 756k windows."
        ),
    )

    unique_name = "cfmedip_plasma_cancer_detection"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE275598",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2024",
            bibtex="""
                @article{an2024methylation,
                  title={Methylation profiling of plasma cell-free DNA in pediatric brain tumor patients},
                  author={An, Shejuan and McCortney, Kathleen and Walshon, Jordain and Leonard, Kaethe and
                          Wray, Brittney and McCord, Matthew and DeCuypere, Michael and Horbinski, Craig},
                  journal={Acta Neuropathologica},
                  volume={148},
                  number={1},
                  pages={29},
                  year={2024},
                  doi={10.1007/s00401-024-02795-x}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        pediatric patients were enrolled over time at one hospital without per-sample collection dates in GEO
        GSE275598, and every row represents a distinct patient.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse275598.parquet`, 0.54 GiB, SHA-256 `86e24853ed08...`) derived from
        NCBI GEO GSE275598 (An et al. 2024, *Acta Neuropathologica*). Link zero-copy into
        `local-data-warehouse/cfmedip_plasma_cancer_detection/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE275598` (93 unique pediatric patients x 756,217 CPM-normalized cfMeDIP-seq
        genomic windows, float32, 0% missing values, 0 constant columns, values in `[1.0, 18.193]`).

        - Prediction point: blood is collected before surgery; the model predicts pediatric brain tumour presence
          (`cancer_status`) strictly from the 756,217 plasma cfMeDIP-seq windows.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (16 non-neoplastic pediatric controls) and `Yes` (77
          pediatric brain tumours across 13 histological subtypes; 82.8% positive). Binary tumour-vs-control is kept
          because subtype classes are too small for multiclass CV (TP-5, TP-8).
        - Features: all 756,217 float32 genomic-window features as published (0 all-NaN, 0 zero-variance, 0 non-finite;
          values shifted >= 1.0 as deposited in `GSE275598_cpm_normalized.csv.gz`). Width is preserved intact
          (CLEAN-22, BIO-WIDE).
        - Dropped: `sequencing_platform` (NovaSeq 6000 `GPL24676` vs NovaSeq X Plus `GPL34284`, LEAK-33), `sample_id`,
          `patient_id` (unique 93/93), `tissue_of_origin` (direct diagnosis, LEAK-10), `collection_site`, `dataset_id`,
          and `assay` (constants).
        - Potential leak, kept on purpose: non-neoplastic controls were disproportionately sequenced on NovaSeq X Plus
          (`GPL34284`: 25 tumours / 11 controls = 30.6% ctrl) versus NovaSeq 6000 (`GPL24676`: 52 tumours / 5 controls
          = 8.8% ctrl — a 3.5x shift, `Class-dependent Recording`, LEAK-14, LEAK-39, BIO-CC). Dropping
          `sequencing_platform` removes the explicit covariate, but platform-specific sequencing profiles inside the
          756,217 genomic windows cannot be removed without raw FASTQ/re-sequencing; surfaced explicitly in Review.
        - Cohort size: 16 minority controls yields 5-6 controls per test fold in 3-fold CV (clearing BIO-TP5 Tier 1
          floor N_min >= 15, though triggering `splits_test_minority_few` below 10/fold).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`): 93 unique patients from one hospital
        with no dates. Repeated 3-fold CV allocates 5-6 non-neoplastic controls per test fold, meeting BIO-TP5 Tier 1
        (N_min = 16 >= 15). Two Illumina platforms (`GPL24676`, `GPL34284`) are too few for grouped CV (SPLIT-33) and
        are confounded with control prevalence.
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "An et al. (2024) report held-out accuracy (0.83), precision, sensitivity, and specificity of GLMnet "
            "classifiers without naming one threshold-free ranking metric (MET-5, MET-8, BIO-MET); the binary fallback "
            "`roc_auc` evaluates discrimination cleanly under the 82.8% / 17.2% class imbalance."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "70,328,274 cells (93 x 756,218) exceed the 50,000,000 heavy-check budget (BIO-WIDE). Unique rows are "
            "verified via `patient_id.is_unique` (93 unique GEO samples), unique columns are distinct 300-bp genomic "
            "windows, and BIO-WIDE Stage A scanned 100% of columns for constants, NaNs, infinities, and target leakage."
        ),
        "dataset_pure_feature_value_skipped": (
            "70,328,274 cells exceed the 50,000,000 budget (BIO-WIDE); all 756,217 features are continuous float32 "
            "window abundances audited 100% without sampling by BIO-WIDE Stage A."
        ),
        "splits_test_minority_few": (
            "Pediatric brain tumour plasma cfMeDIP-seq cohort comprises 93 unique children with 16 non-neoplastic "
            "controls (5-6 minority controls per test fold across 20x3 stratified folds), clearing the BIO-TP5 Tier 1 "
            "biomedical floor (N_min >= 15) with real multi-family predictive signal verified against shuffled labels."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df["patient_id"].is_unique, "Expected one plasma sample per unique pediatric patient"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        df = decode(df, {"cancer_status": BINARY_MAP})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        plat_tbl = pd.crosstab(raw_df["sequencing_platform"], raw_df["cancer_status"], margins=True)
        return [
            Decision(
                title="Dropped sequencing_platform due to 3.5x control prevalence shift",
                why=(
                    "Controls are 30.6% of NovaSeq X Plus (`GPL34284`) samples vs 8.8% of NovaSeq 6000 (`GPL24676`) "
                    "samples (LEAK-14, LEAK-33). Binary `cancer_status` retains 16 controls (5-6/fold)."
                ),
                evidence=plat_tbl,
            ),
        ]
