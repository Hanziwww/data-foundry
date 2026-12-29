"""Curated dataset definition for `cfchip_sclc_subtyping` (data-foundry v2). Evidence: README.md."""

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
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "PARKED_CFCHIP_ZENODO_13766909"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "assay",
    "cancer_group",
    "histology",
    "sclc_state",
    "study_cohort",
    "timepoint",
    "sex",
    "age_at_diagnosis",
)


class CfchipSclcSubtyping(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma H3K4me3 cell-free nucleosome promoter profile indicate cancer?",
        use_case=(
            "A thoracic oncology clinic uses plasma H3K4me3 cell-free chromatin immunoprecipitation sequencing "
            "(cfChIP-seq) of gene promoters as a liquid biopsy to detect small-cell lung cancer (SCLC), "
            "neuroendocrine carcinomas, and other solid tumours when tissue biopsy is impractical."
        ),
        row=(
            "One plasma H3K4me3 cfChIP-seq promoter profile (441 plasma draws from 226 unique donors across SCLC, "
            "NEC, CRC, NSCLC, and healthy controls from Fialkoff et al. / Nir Friedman Lab)."
        ),
        predicted="Whether the plasma donor has cancer (`Yes`) versus healthy control (`No`).",
        known="25,002 non-constant normalized H3K4me3 promoter coverage features across the human genome.",
        split=(
            "Grouped by `patient_id` (226 unique donors across 20 repeats of 3 folds), keeping all serial draws from "
            "the same patient strictly together (~11 healthy donors per test fold)."
        ),
        changes=(
            "Grouped by `patient_id`, dropped leaky cohort-confounded metadata (`sex`, `age_at_diagnosis`, "
            "`study_cohort`, `timepoint`), dropped diagnosis columns and 73 zero-variance promoters, and recoded "
            "`cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Multi-cohort case-control design (88.9% cancer rows across 193 cancer donors vs 33 healthy donors) that "
            "includes 123 on-treatment or post-treatment serial cancer draws alongside untreated controls; binary "
            "cancer detection is targeted because matched SCLC transcription-factor subtype labels cover too few donors."
        ),
    )

    unique_name = "cfchip_sclc_subtyping"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://zenodo.org/records/13766909",
            license="CC BY 4.0 (Zenodo 13766909; JCI 2026 Supplemental Table 1)",
            year="2024",
            bibtex="""
                @article{fialkoff2026plasma,
                  title={Plasma nucleosome profiling reports on tumor burden and molecular subtypes in small cell lung cancer},
                  author={Fialkoff, Gavriel and Takahashi, Nobuyuki and Sharkia, Israa and Sadeh, Ronen and
                          Fialkoff, Shaked and Thomas, Anish and Friedman, Nir and others},
                  journal={Journal of Clinical Investigation},
                  volume={136},
                  number={19},
                  pages={e202151},
                  year={2026},
                  doi={10.1172/JCI202151}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedGroupedFromTemporal",
        """
        clinical trial patients were sampled longitudinally across multiple treatment visits without calendar dates in
        Zenodo 13766909; grouping on `patient_id` keeps every patient's serial draws inside one fold.
        """,
    )
    split_leaf = "L-FORCED.groups"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`parked_cfchip_zenodo_13766909.parquet`, 47 MB, SHA-256 `b8deccf9ecaa...`)
        joining Zenodo 13766909 (`GeneCounts.gz`) with per-sample clinical labels from Fialkoff et al. (2026, *JCI*)
        Supplemental Table 1. Link zero-copy into `local-data-warehouse/cfchip_sclc_subtyping/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `PARKED_CFCHIP_ZENODO_13766909` (441 plasma H3K4me3 cfChIP-seq profiles from 226
        unique donors x 25,075 normalized promoter features, 0% feature missingness).

        - Prediction point: plasma H3K4me3 promoter coverage is assayed by cfChIP-seq; the model predicts cancer
          presence (`cancer_status`).
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (49 draws from 33 healthy donors) and `Yes` (392 draws
          from 193 cancer donors: 93 SCLC, 46 NEC, 40 CRC, 14 NSCLC; 88.9% positive).
        - Features: 25,002 non-constant float32 normalized promoter features after dropping 73 zero-variance promoters
          (CLEAN-5, CLEAN-22).
        - Critical leakage columns dropped (LEAK-10, LEAK-13, LEAK-39):
          1. `sex`: `'unknown'` on 156/441 rows matches `study_cohort == 'external_control_or_non_sclc'` (100% of all
             49 healthy controls + 93 CRC + 14 NSCLC), while `F` (125) and `M` (160) are 100% cancer — a 1:1
             missingness-class leak! Dropped.
          2. `age_at_diagnosis`: 100% null (441/441 NaN). Dropped.
          3. `study_cohort` and `timepoint`: `external_control_or_non_sclc` and `baseline_or_single` hold 100% of
             controls, while `Post-treatment` (60), `Disease-progression` (39), `Best-response` (13),
             `Ongoing-response` (11), `Natural-History` (46), and `Pre-treatment` (116) are 100% cancer. Dropped.
          4. `cancer_group`, `histology`, `sclc_state` (direct diagnosis targets), `sample_id`, `dataset_id`, `assay`.
        - Grouping: repeat serial draws per patient (441 rows / 226 donors; every donor has one consistent
          `cancer_status`, `labels="per_group"`) -> grouped strictly on `patient_id` (LEAK-17, SPLIT-24).
        - Open review caveat: 123 cancer rows were drawn on- or post-treatment (`Post-treatment`, `Disease-progression`,
          `Best-response`, `Ongoing-response`) against untreated healthy controls (`USE-3`, `SEL-7`, `BIO-CC`); surfaced
          explicitly in Review alongside a baseline/pre-treatment-only option.
    """
    splits_comment = """
        Grouped by `patient_id` (226 unique donors: 193 cancer, 33 healthy across 20 repeats x 3 folds, leaf
        `L-FORCED.groups`) so serial plasma draws from one individual never leak across train and test (LEAK-17,
        SPLIT-24). Each test fold holds 11 healthy control donors, clearing BIO-TP5 Tier 1 (N_min >= 15).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Fialkoff et al. (2026) present ROC curves for liquid-biopsy cancer/subtype detection without defining a "
            "custom thresholded training loss (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` aligns directly "
            "with ROC evaluation."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_group",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one unique donor (`patient_id`, 226 individuals across 441 serial plasma draws). Every "
            "donor has a fixed cancer status (`labels='per_group'`)."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "167 overlapping or read-through RefSeq promoter pairs in Zenodo `GeneCounts.gz` (e.g., `prom_MINOS1` / "
            "`prom_MINOS1_NBL1`, `prom_FPGT` / `prom_FPGT_TNNI3K`) share identical promoter coverage across all 441 "
            "plasma samples because their transcripts originate from the same transcription start site; full non-constant "
            "promoter names from the published release are preserved intact (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df.groupby("patient_id")["cancer_status"].nunique().eq(1).all(), "Inconsistent label within donor"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c not in ("cancer_status", "patient_id")]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_const = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if not keep]
        assert len(drop_const) == 73, f"Expected 73 zero-variance promoters, found {len(drop_const)}"
        df = df.drop(columns=drop_const)
        df = decode(df, {"cancer_status": BINARY_MAP})
        df["patient_id"] = df["patient_id"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        sex_tbl = pd.crosstab(raw_df["sex"], raw_df["cancer_status"], margins=True)
        tp_tbl = pd.crosstab(raw_df["timepoint"], raw_df["cancer_status"], margins=True)
        return [
            Decision(
                title="Dropped sex (1:1 missingness leak) and 100%-null age_at_diagnosis",
                why=(
                    "All 49 healthy controls have `sex == 'unknown'`, whereas `F` (125) and `M` (160) are 100% cancer "
                    "(LEAK-13, LEAK-39); `age_at_diagnosis` is null on all 441 rows."
                ),
                evidence=sex_tbl,
            ),
            Decision(
                title="Dropped timepoint/study_cohort and grouped serial draws by patient_id",
                why=(
                    "All 49 controls sit in `baseline_or_single`, while on-/post-treatment visits are 100% cancer "
                    "(LEAK-13); grouping on `patient_id` (226 donors) prevents longitudinal leakage (LEAK-17)."
                ),
                evidence=tp_tbl,
            ),
        ]
