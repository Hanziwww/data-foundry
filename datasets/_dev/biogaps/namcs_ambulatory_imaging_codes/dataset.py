"""Curated dataset definition for `namcs_ambulatory_imaging_codes` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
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

BIOGAPS_ID = "EHR_CDC_NAMCS_AMB_CODES"

STATIC_DROP_COLS = [
    "encounter_id",
    "survey_year",
    "era",
    "speccat",
    "psu_block",
    "cstratm",
    "cpsum",
    "patwt",
    "survey_weight_adjusted",
    # Secondary same-visit order targets & post-assessment billing/abstracted blocks (LEAK-10)
    "any_blood_lab_ordered",
    "specialist_referral_out",
    "n_amb_diagnoses",
    "tot_chronic_conditions",
]

DECODE_MAP = {
    "sex": {1.0: "Female", 2.0: "Male"},
    "race_eth": {
        1.0: "Non-Hispanic White",
        2.0: "Non-Hispanic Black",
        3.0: "Hispanic",
        4.0: "Non-Hispanic Other",
    },
    "tobacco_use": {1.0: "Not current", 2.0: "Current"},
    "major_visit_reason": {
        1.0: "New problem (<3 months)",
        2.0: "Chronic problem, routine",
        3.0: "Chronic problem, flare-up",
        4.0: "Pre-surgery",
        5.0: "Post-surgery",
        6.0: "Preventive care",
    },
    "pay_type": {
        1.0: "Private insurance",
        2.0: "Medicare",
        3.0: "Medicaid/CHIP",
        4.0: "Workers compensation",
        5.0: "Self-pay",
        6.0: "No charge/charity",
        7.0: "Other",
    },
    "established_patient": {0.0: "No", 1.0: "Yes"},
    "referred_for_this_visit": {0.0: "No", 1.0: "Yes"},
    "any_diagnostic_imaging": {0: "No", 1: "Yes"},
}

CATEGORICAL_COLS = [
    "specialty_group",
    "sex",
    "race_eth",
    "tobacco_use",
    "major_visit_reason",
    "pay_type",
    "established_patient",
    "referred_for_this_visit",
]


class NamcsAmbulatoryImagingCodes(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an outpatient office visit result in a diagnostic imaging order, judged at check-in from chief "
            "complaints, continued medications, vitals, and clinic specialty?"
        ),
        use_case=(
            "At outpatient clinic check-in, an operations or radiology scheduling team estimates whether an "
            "ambulatory visit will require diagnostic imaging (X-ray, CT, MRI, ultrasound) for same-day slot "
            "allocation and pre-authorization workflow."
        ),
        row=(
            "One US office-based physician visit sampled in CDC/NCHS NAMCS across 2016, 2018, and 2019 (31,368 "
            "visits across 1,571 physicians; 2017 was not publicly released)."
        ),
        predicted="Whether any diagnostic imaging study was ordered during the visit (4,229 of 31,368 visits, 13.5%).",
        known=(
            "Clinic specialty group, visit month, demographics, payer, prior-12m visits, referral/established status, "
            "vitals/BMI, tobacco use, major visit reason, 238 Reason-for-Visit codes, and 173 prior continued Rx classes."
        ),
        split=(
            "Physicians held out whole across 1,571 sampled practices, so every test visit comes from a physician "
            "absent from training."
        ),
        changes=(
            "We strip all 386 end-of-visit ICD-10 billing diagnoses, diagnosis count, chart-abstracted chronic "
            "conditions, concurrent lab/referral orders, survey weights, and redundant identifiers."
        ),
        fit="approximate",
        fit_reason=(
            "Retained inputs are available at check-in (continued medications only, new prescriptions already "
            "excluded). Fit is approximate because the target is a physician's ordering decision rather than an "
            "independent patient outcome."
        ),
    )

    unique_name = "namcs_ambulatory_imaging_codes"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/",
            license=(
                "US federal government public-use data (public domain) subject to NCHS Data Use Agreement: "
                "statistical reporting and analysis only, no re-identification or linkage to identifiable data"
            ),
            year="2020",
            bibtex=r"""
                @misc{nchs2020namcs,
                  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
                  title={{National Ambulatory Medical Care Survey (NAMCS) Public Use Data Files, 2016, 2018, and 2019}},
                  year={2020},
                  howpublished={\url{https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/}}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.groups"
    grouping = Grouping(
        on="physician_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One sampled office-based physician in CDC/NCHS NAMCS (1,571 practices across 31,368 visits): imaging "
            "ordering habits cluster within clinicians, so physicians are held out whole to evaluate outpatient "
            "radiology scheduling on unseen practices."
        ),
    )
    splits_comment = """
        1,571 sampled physicians each contribute a cluster of visits with clinician-specific imaging ordering
        habits, and three non-contiguous years (2016, 2018, 2019) cannot form three forward temporal windows above
        the 50% training floor; holding physicians out whole tests generalization to unseen practices.
    """
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        visits are grouped by sampled physician (`physician_id`, 1,571 practices across 2016, 2018, and 2019;
        2017 was withheld by NCHS), so three non-contiguous years cannot sustain three temporal test windows above
        50% train, and grouping tests generalization to unseen physicians.
        """,
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "Chief-complaint code `rfv_1830 == 1.0` (NCHS Reason-for-Visit skin/acne/rash symptom code 1830, "
            "345 visits) has 99.7% `any_diagnostic_imaging == No` (1 of 345 ordered imaging vs 13.5% overall) "
            "because routine dermatologic/skin visits are assessed visually and rarely require radiology; natural "
            "clinical signal recorded at check-in, not leakage."
        ),
    }
    download_description = """
        Original CDC/NCHS NAMCS Public-Use Office-Based Physician Visit Files (2016, 2018, 2019):
        https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/
        For this BioGAPs curation, `ehr_cdc_namcs_amb_2016_2019.parquet`
        (SHA-256 db44deec61a230e48a172e7b701e274c432c390aa15b9147dc043175e73ea35a) is linked zero-copy into
        local-data-warehouse/namcs_ambulatory_imaging_codes/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `ehr_cdc_namcs_amb_2016_2019.parquet` (31,368 ambulatory visits x 832 columns), derived from
        CDC/NCHS NAMCS public-use files for 2016, 2018, and 2019 (2017 was never released publicly).

        - Strict check-in timing boundary (`LEAK-10`): we strip all 386 same-visit `icd10_*` billing diagnoses and
          `n_amb_diagnoses` (assigned at the end of the encounter and often confirmed by or paired with the imaging
          order), `tot_chronic_conditions` (chart-abstracted post-visit), and concurrent same-visit order targets
          `any_blood_lab_ordered` and `specialist_referral_out`. The 173 `rx_cont_mcat_*` features represent prior
          continued medications only (new visit prescriptions were already excluded in BioGAPs).
        - Dropped: redundant `speccat` (exact 1:1 map of `specialty_group`), `psu_block` (exact 1:1 map of
          `physician_id`), survey weights/design (`patwt`, `survey_weight_adjusted`, `cstratm`, `cpsum`),
          `encounter_id`, `era`, and `survey_year` (non-generalizable survey wave year under `UnseenGroup`).
        - Grouping: `physician_id` (1,571 physicians) is held out whole as a non-feature group key.
        - Low-cardinality coded columns and target `any_diagnostic_imaging` are decoded to NCHS codebook labels.
    """

    target = "any_diagnostic_imaging"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "NCHS publishes NAMCS for national healthcare surveillance without fixing a prediction metric; we use "
            "the binary classification fallback roc_auc, unweighted for individual visit prediction."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        icd_cols = [c for c in raw.columns if c.startswith("icd10_")]
        df = drop_columns(raw.copy(), [*STATIC_DROP_COLS, *icd_cols])
        df["physician_id"] = df["physician_id"].astype("string")
        df[self.target] = df[self.target].astype(int)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_spec = (
            raw.groupby("specialty_group", dropna=False)[self.target].agg(visits="count", imaging_rate="mean").round(4)
        )
        return [
            Decision(
                title="Diagnostic imaging order rate by specialty group after stripping 386 ICD-10 columns",
                why=(
                    "Stripping 386 end-of-visit billing diagnoses and concurrent orders leaves 431 check-in "
                    "features (RFV codes, continued medications, vitals, specialty) across 1,571 physicians."
                ),
                evidence=by_spec,
            )
        ]
