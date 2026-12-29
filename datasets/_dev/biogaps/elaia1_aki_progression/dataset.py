"""Curated dataset definition for `elaia1_aki_progression` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupedSplits,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "CL1_ELAIA1_MULTICENTER_AKI"

# Drop identifiers, secondary component outcomes, redundant numeric hospital code, and hospital-level exact coarsenings
# (hospital_type & hospital_setting are exact deterministic functions of hospital_id under leave-one-hospital-out).
DROP_COLS = [
    "patient_id",
    "cohort",
    "hospital",
    "hospital_type",
    "hospital_setting",
    "aki_progression_14d",
    "dialysis_14d",
    "death_14d",
]

BINARY_FLAGS = [
    "alert",
    "admit_medical",
    "icu",
    "ward",
    "emergency_room",
    "age_over_90",
    "race",
    "ethnicity",
    "bnp_flag",
    "chf",
    "ckd_icd",
    "copd",
    "diabetes",
    "hypertension",
    "liver_disease",
    "malignancy",
    "acearbreninpre24",
    "aminopre24",
    "nsaidpre24",
    "ppi_pre24",
    "vanco_pre24",
    "contrast_pre24",
    "diuretic_pre24",
    "pressors_pre24",
    "urine_micro_pre24",
    "urinalysis_pre24",
]


class Elaia1AkiProgression(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an adult inpatient with newly detected acute kidney injury progress to a higher stage, require "
            "dialysis, or die within 14 days at an unseen hospital?"
        ),
        use_case=(
            "At the moment an EHR algorithm detects KDIGO acute kidney injury, a hospitalist or nephrology consult "
            "service estimates 14-day risk of AKI progression, dialysis, or death to guide escalation, nephrotoxin "
            "review, and monitoring."
        ),
        row=(
            "One adult inpatient with KDIGO creatinine-defined acute kidney injury enrolled across six US hospitals "
            "in the Yale Health System ELAIA-1 randomized alert trial (2018-2020; 6,030 patients)."
        ),
        predicted=(
            "Composite of progression to a higher KDIGO AKI stage, dialysis initiation, or death within 14 days of "
            "AKI detection (1,275 of 6,030 patients, 21.1%)."
        ),
        known=(
            "Demographics, admission setting, baseline and detection creatinine, eGFR, blood counts, electrolytes, "
            "vital signs, comorbidities, nephrotoxic medications in the prior 24 hours, SOFA score, and randomized "
            "alert assignment."
        ),
        split=(
            "Leave-one-hospital-out across the six participating hospitals, so each test fold evaluates external "
            "generalization to a hospital unseen during training."
        ),
        changes=(
            "We drop the three component outcome indicators, the redundant numeric hospital code, and hospital-level "
            "setting/teaching coarsenings that map deterministically to the held-out hospital identifier."
        ),
        fit="direct",
        fit_reason=(
            "All predictors are recorded at or before EHR AKI detection and the 14-day composite endpoint matches "
            "the trial's primary clinical outcome. Half of patients received a randomized EHR alert whose effect "
            "varied across non-teaching hospitals."
        ),
    )

    unique_name = "elaia1_aki_progression"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.5061/dryad.4f4qrfj95",
            license="CC0 1.0 Universal",
            year="2020",
            bibtex=r"""
                @article{wilson2021electronic,
                  title={Electronic health record alerts for acute kidney injury: multicenter, randomized clinical trial},
                  author={Wilson, F Perry and Martin, Melissa and Yamamoto, Yu and Partridge, Caitlin and Moreira, Erica and Arora, Tanima and Biswas, Aditya and Feldman, Harold and Garg, Amit X and Greenberg, Jason H and others},
                  journal={BMJ},
                  volume={372},
                  pages={m4786},
                  year={2021},
                  doi={10.1136/bmj.m4786}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        models are evaluated on unseen hospitals using leave-one-hospital-out across the six Yale Health System
        hospitals (four teaching, two non-teaching, 211 to 2,515 patients per hospital). Not tested: later calendar
        periods within a hospital already present in training.
        """,
    )
    download_description = """
        Original Dryad CC0 release (Wilson et al., BMJ 2021; NCT02753751):
        https://doi.org/10.5061/dryad.4f4qrfj95 (`ELAIA-1_deidentified_data_10-6-2020.csv`).
        For this BioGAPs curation, `cl1_elaia1_multicenter_aki.parquet`
        (SHA-256 f86f23d5a513ba9b4f85a6a65a62067aa07855644cf1f58511ff0e49b171ba34) is linked zero-copy into
        local-data-warehouse/elaia1_aki_progression/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl1_elaia1_multicenter_aki.parquet` (6,030 patients x 58 columns), the baseline extract of
        the ELAIA-1 trial (Dryad 10.5061/dryad.4f4qrfj95, Wilson et al. BMJ 2021), which already strips all 42
        post-randomization care-practice and `time_to` outcome columns.

        - Prediction point: moment of EHR KDIGO AKI detection and randomization.
        - Dropped: `patient_id`, `cohort`, redundant numeric `hospital`, the three component secondary targets
          (`aki_progression_14d`, `dialysis_14d`, `death_14d`), and `hospital_type` / `hospital_setting` (exact
          deterministic coarsenings of the 6-level `hospital_id` grouping key: Hospitals 1-3 Urban_Teaching,
          Hospital 4 Suburban_Teaching, Hospitals 5-6 Suburban_NonTeaching).
        - Randomized alert arm (`alert`): kept as known at randomization (overall RR 1.02; in non-teaching Hospitals
          5 and 6 alert raised 14-day composite rate from 18.0%/12.0% to 25.7%/20.4% — surfaced for curator review).
        - HIPAA Safe Harbor age censoring: `age` is missing exclusively for the 507 patients with `age_over_90 == 1`,
          which stays explicit via `age_over_90`.
        - Negative timing values: `admit_to_rand_hours` (min -10.1 h) and `aki_to_rand` (min -33.2 h) reflect valid
          pre-admission ED or outpatient creatinine tests prior to formal inpatient admission; kept as recorded.
        - Codes decoded: `sex` (0/1), binary clinical indicators, and binary target
          `aki_progression_dialysis_death_14d` (No/Yes).
    """

    target = "aki_progression_dialysis_death_14d"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Wilson et al. (BMJ 2021) reported relative risks between alert and usual-care arms and defined no "
            "predictive evaluation metric; we use the binary classification fallback roc_auc."
        )
    )
    grouping = Grouping(
        on="hospital_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is one of the six Yale Health System hospitals (four teaching, two non-teaching; 211 to 2,515
            patients each). An AKI risk model deployed across new hospitals faces substantial cross-site variation in
            case mix and alert response ("Six diverse hospitals (four teaching and two non-teaching)", Wilson et al.
            BMJ 2021), so whole hospitals are held out via leave-one-group-out.
        """,
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-hospital-out across the six participating hospitals (six folds, one repeat), evaluating external
        deployment to an unseen hospital. `hospital_id` is group metadata only and never enters the model features.
    """
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Six participating hospitals in ELAIA-1 are each a full clinical deployment; leave-one-hospital-out tests "
            "every single hospital with 211 to 2,515 patients and 34 to 630 events per fold, verified by group probe."
        ),
        "groups_largest_share_high": (
            "Hospital_1 (the flagship academic medical center) accounts for 2,515 of 6,030 patients (41.7%); this is "
            "the genuine hospital-size distribution of the multicenter trial and cannot be artificially balanced."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = drop_columns(raw.copy(), DROP_COLS)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = ["hospital_id", "sex", *[c for c in BINARY_FLAGS if c in df.columns]]
        return FeatureTypes(categorical=cats)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        hosp_tbl = (
            raw.groupby(["hospital_id", "hospital_type", "alert"], dropna=False)[self.target]
            .agg(patients="count", event_rate="mean")
            .round(4)
        )
        return [
            Decision(
                title="Hospital-level coarsenings dropped and alert heterogeneity documented",
                why=(
                    "hospital_type and hospital_setting map deterministically to hospital_id across all 6 hospitals "
                    "and are dropped under leave-one-hospital-out; randomized alert heterogeneity across non-teaching "
                    "Hospitals 5 and 6 is preserved for review."
                ),
                evidence=hosp_tbl,
            )
        ]
