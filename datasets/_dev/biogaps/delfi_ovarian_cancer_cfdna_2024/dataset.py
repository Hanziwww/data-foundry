"""Curated dataset definition for `delfi_ovarian_cancer_cfdna_2024` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME2_DELFI_OVARIAN_2024"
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


class DelfiOvarianCancerCfdna2024(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cell-free DNA fragmentome indicate ovarian cancer?",
        use_case=(
            "A gynecologic oncology clinic uses a plasma cell-free DNA (cfDNA) fragmentomics test (DELFI-Pro) to "
            "distinguish malignant ovarian cancer from benign adnexal masses and non-cancer controls prior to surgical "
            "referral or diagnostic intervention."
        ),
        row=(
            "One unique woman's plasma cfDNA fragmentomic profile (589 patients across European and US cohorts; one "
            "blood draw per patient)."
        ),
        predicted="Whether the patient has ovarian cancer (`Yes`) versus a benign adnexal mass or healthy control (`No`).",
        known=(
            "985 GC-corrected plasma cfDNA fragmentomic features measuring regional short-to-long fragment ratios, "
            "fragment-length summaries, and chromosomal-arm z-scores."
        ),
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 589 unique patients (no calendar draw dates "
            "are released, and only two continental regions exist)."
        ),
        changes=(
            "Dropped `sample_id`, `patient_id`, `collection_site`, `tissue_of_origin`, and `disease_state`, and "
            "recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Controls mix benign adnexal masses (252) and healthy women (203) at an enriched 22.8% cancer prevalence "
            "with a US-vs-Europe prevalence shift (35.7% vs 19.7%), and serum protein biomarkers (CA125, HE4) used in "
            "the full DELFI-Pro model are absent from this fragmentomics-only matrix."
        ),
    )

    unique_name = "delfi_ovarian_cancer_cfdna_2024"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GitHub",
            url="https://github.com/cancer-genomics/delfipro2024",
            license="Open Academic (cancer-genomics DELFI-Pro reproducibility repository, Medina et al. 2024)",
            year="2024",
            bibtex="""
                @article{medina2024early,
                  title={Early detection of ovarian cancer using cell-free DNA fragmentomes and protein biomarkers},
                  author={Medina, Jamie E and Annapragada, Akshaya V and Lof, Pien and Short, Sarah and
                          Bartolomucci, Alessia L and Mathios, Dimitrios and Koul, Shashikant and Niknafs, Noushin and
                          Noe, Michael and Foda, Zachariah H and others},
                  journal={Cancer Discovery},
                  volume={15},
                  number={1},
                  pages={105--118},
                  year={2024},
                  doi={10.1158/2159-8290.CD-24-0393}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        European and US gynecologic cohorts were enrolled over time, but no per-sample draw date ships in the
        harmonized feature table, every patient appears once, and two continental regions are too few for grouped CV.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_delfi_ovarian_2024.parquet`, 3.1 MB, SHA-256 `ac8043437c2b...`),
        assembled from the open Medina et al. (2024) DELFI-Pro GitHub workflow
        (`https://github.com/cancer-genomics/delfipro2024`). Link zero-copy into
        `local-data-warehouse/delfi_ovarian_cancer_cfdna_2024/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_DELFI_OVARIAN_2024` (589 unique patients x 985 harmonized GC-corrected DELFI
        fragmentomic features, 0% missing values).

        - Prediction point: plasma is collected prior to surgical resection or diagnostic workup; the model estimates
          malignant ovarian cancer presence (`cancer_status`) strictly from the 985 fragmentomic features.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (455 non-cancer: 252 benign adnexal mass + 203 healthy)
          and `Yes` (134 ovarian cancers: 55 HGSOC, 19 endometrioid, 17 mucinous, 13 clear-cell, 9 LGSOC, and rarer
          subtypes; 22.8% positive).
        - Features: all 985 numeric GC-corrected fragmentation-ratio and chromosomal-arm features (0 constant, 0 all-NaN,
          0 non-finite; univariate `row_sum` AUROC = 0.537).
        - Dropped: `sample_id`, `patient_id` (unique 589/589), `tissue_of_origin` and `disease_state` (direct diagnosis
          labels, LEAK-10), `collection_site` (region indicator with a prevalence shift: `US` 35.7% vs `Europe` 19.7%,
          LEAK-33), `dataset_id`, and `assay`.
        - Limitations: serum protein biomarkers CA125 and HE4 from the paper's multimodal DELFI-Pro model are omitted
          from the harmonized fragmentomics Parquet (USE-4, USE-6); mixed benign + healthy controls and enriched
          prevalence reflect case-control selection bias (BIO-CC).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`). Every row is a unique patient
        (589/589), no collection dates ship, and two continental regions (`Europe` n=477, `US` n=112) are too few for
        grouped CV (SPLIT-33); Europe-to-US transfer remains an auxiliary OOD check in BioGAPs.
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Medina et al. (2024) evaluate DELFI-Pro via ROC-AUC and sensitivity at >99% specificity across subtypes "
            "without naming one single custom ranking formula (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` "
            "directly aligns with the paper's primary discrimination metric."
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
                    "`disease_state` and `tissue_of_origin` encode diagnosis directly (LEAK-10), while "
                    "`collection_site` exhibits a regional prevalence shift (US 35.7% vs Europe 19.7% cancer, LEAK-33)."
                ),
                evidence=site_tbl,
            ),
        ]
