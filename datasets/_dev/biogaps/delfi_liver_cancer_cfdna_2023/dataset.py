"""Curated dataset definition for `delfi_liver_cancer_cfdna_2023` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME2_DELFI_LIVER_2023"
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


class DelfiLiverCancerCfdna2023(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cell-free DNA fragmentome indicate hepatocellular carcinoma?",
        use_case=(
            "A hepatology surveillance clinic uses a blood-based cell-free DNA (cfDNA) fragmentomics assay (DELFI) "
            "to screen high-risk patients with cirrhosis or viral hepatitis (HBV/HCV) for hepatocellular carcinoma "
            "(HCC) and trigger diagnostic multiphase liver imaging."
        ),
        row=(
            "One unique patient's plasma cfDNA fragmentomic profile (433 patients across a US high-risk discovery "
            "cohort and a Hong Kong validation cohort; one blood draw per patient)."
        ),
        predicted="Whether the patient has hepatocellular carcinoma (`Yes`) versus non-cancer (`No`).",
        known=(
            "985 GC-corrected plasma cfDNA fragmentomic features measuring regional short-to-long fragment ratios, "
            "fragment-length summaries, and chromosomal-arm z-scores."
        ),
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 433 unique patients (no blood-draw dates are "
            "released, and only two geographic sites exist)."
        ),
        changes=(
            "Dropped `sample_id`, `patient_id`, `collection_site`, `tissue_of_origin`, and `disease_state`, and "
            "recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Controls are predominantly clinically relevant high-risk liver disease patients (88% HBV, HCV, or "
            "cirrhosis), but overall HCC prevalence (38.6%) is enriched above annual surveillance incidence, control "
            "etiologies differ between the US and Hong Kong sites, and serum AFP is absent from this fragmentomics matrix."
        ),
    )

    unique_name = "delfi_liver_cancer_cfdna_2023"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GitHub",
            url="https://github.com/cancer-genomics/reproduce_liver_final",
            license="Open Academic (cancer-genomics DELFI liver reproducibility repository, Foda et al. 2023)",
            year="2023",
            bibtex="""
                @article{foda2023detecting,
                  title={Detecting liver cancer using cell-free DNA fragmentomes},
                  author={Foda, Zachariah H and Annapragada, Akshaya V and Boyapati, Kavya and Bruhm, Daniel C and
                          Vulpescu, Nicholas A and Medina, Jamie E and Mathios, Dimitrios and Cristiano, Stephen and
                          Niknafs, Noushin and Luu, Harry T and others},
                  journal={Cancer Discovery},
                  volume={13},
                  number={3},
                  pages={616--631},
                  year={2023},
                  doi={10.1158/2159-8290.CD-22-0659}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled over time across US and Hong Kong hepatology cohorts, but no calendar blood-draw date
        is released per sample, each patient appears once, and two sites are too few for leave-one-site-out CV.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_delfi_liver_2023.parquet`, 2.3 MB, SHA-256 `26ca0d955ad5...`),
        assembled from the open Foda et al. (2023) DELFI liver GitHub workflow
        (`https://github.com/cancer-genomics/reproduce_liver_final`). Link zero-copy into
        `local-data-warehouse/delfi_liver_cancer_cfdna_2023/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_DELFI_LIVER_2023` (433 unique patients x 985 harmonized GC-corrected DELFI
        fragmentomic features, 0% missing values).

        - Prediction point: blood is drawn during HCC surveillance or workup; the model predicts hepatocellular
          carcinoma (`cancer_status`) strictly from the 985 cfDNA fragmentomic features.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (266 non-cancer: 92 HBV, 84 cirrhosis, 58 HCV, 32
          healthy) and `Yes` (167 HCC; 38.6% positive).
        - Features: all 985 numeric GC-corrected fragmentation-ratio and chromosomal-arm z-score features (0 constant,
          0 all-NaN, 0 non-finite). Note that the sum across z-scored features separates HCC (univariate `row_sum`
          AUROC = 0.729) due to genuine global chromosomal instability/aneuploidy rather than raw sequencing depth.
        - Dropped: `sample_id`, `patient_id` (unique per row, 433/433), `tissue_of_origin` and `disease_state` (direct
          target/control-subtype labels, LEAK-10), `collection_site` (study cohort indicator; while HCC prevalence is
          balanced across `US_HighRisk_Discovery` [36.1%] and `HongKong_Validation` [40.9%], control etiology differs
          sharply: US has 58 HCV / 0 healthy vs Hong Kong 0 HCV / 32 healthy, LEAK-33), `dataset_id`, and `assay`.
        - Limitations: clinical variables and serum alpha-fetoprotein (AFP) are omitted from the harmonized fragmentome
          Parquet (USE-4, USE-6); prevalence (38.6%) exceeds routine surveillance incidence (BIO-CC).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`). Every row is a distinct patient
        (433 unique `patient_id` values), no blood-draw dates are released, and two `collection_site` cohorts are too
        few for grouped CV (SPLIT-33); US-to-Hong-Kong transfer remains an auxiliary OOD check in BioGAPs.
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Foda et al. (2023) report ROC-AUC alongside sensitivity at fixed specificity operating points (e.g. 80% "
            "specificity) without committing to a single custom thresholded score (MET-5, MET-8, BIO-MET); the binary "
            "fallback `roc_auc` directly matches the paper's headline ROC-AUC evaluation."
        ),
    )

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
        site_tbl = pd.crosstab(raw_df["collection_site"], raw_df["disease_state"], margins=True)
        return [
            Decision(
                title="Dropped collection_site and disease_state metadata",
                why=(
                    "`disease_state` and `tissue_of_origin` directly encode diagnosis and control subgroup (LEAK-10), "
                    "while `collection_site` differs in control etiology (US: HCV/cirrhosis/HBV; Hong Kong: "
                    "HBV/cirrhosis/healthy) and is unavailable for a general new clinic (LEAK-33)."
                ),
                evidence=site_tbl,
            ),
        ]
