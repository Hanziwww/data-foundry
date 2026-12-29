"""Curated dataset definition for `nhamcs_ed_hospitalization` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    Temporal,
    TemporalSplits,
    decode,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "EHR_CDC_NHAMCS_ED_CODES"

STATIC_DROP_COLS = [
    "encounter_id",
    "era",
    "region",
    "hosp_id",
    "psu_block",
    "cstratm",
    "cpsum",
    "patwt",
    "survey_weight_adjusted",
    "admitted_icu",
    # Post-triage workup / diagnosis / chart-abstracted chronic-condition blocks (LEAK-10)
    "injury_flag",
    "tot_chronic_conditions",
    "n_ed_diagnoses",
    "n_ed_meds_given",
    "n_ed_rx_classes_given",
]

DECODE_MAP = {
    "sex": {1.0: "Female", 2.0: "Male"},
    "race_eth": {
        1.0: "Non-Hispanic White",
        2.0: "Non-Hispanic Black",
        3.0: "Hispanic",
        4.0: "Non-Hispanic Other",
    },
    "residence_type": {
        1.0: "Private residence",
        2.0: "Nursing home",
        3.0: "Homeless/shelter",
        4.0: "Other",
    },
    "arrival_by_ems": {0.0: "No", 1.0: "Yes"},
    "seen_ed_72h": {0.0: "No", 1.0: "Yes"},
    "triage_immediacy": {
        0.0: "No triage (triage-capable ED)",
        1.0: "Immediate",
        2.0: "Emergent",
        3.0: "Urgent",
        4.0: "Semi-urgent",
        5.0: "Nonurgent",
        7.0: "ED without nursing triage",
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
    "admitted_hosp_or_icu": {0: "No", 1: "Yes"},
}

CATEGORICAL_COLS = [
    "region_name",
    "sex",
    "race_eth",
    "residence_type",
    "arrival_by_ems",
    "triage_immediacy",
    "seen_ed_72h",
    "pay_type",
]


class NhamcsEdHospitalization(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an emergency department patient require hospital or ICU admission, judged at triage from vitals, "
            "triage acuity, demographics, and chief-complaint reason-for-visit codes?"
        ),
        use_case=(
            "At emergency department triage, a nurse or bed-management team estimates the probability that an "
            "arriving patient will be admitted to an inpatient ward or ICU to initiate early bed planning and "
            "refine triage acuity (Raita et al., Crit Care 2019)."
        ),
        row=(
            "One US emergency department visit sampled in CDC/NCHS NHAMCS across 2018-2022 (86,833 visits across "
            "sampled hospitals)."
        ),
        predicted="Hospital inpatient or ICU admission following the emergency visit (10,584 of 86,833 visits, 12.2%).",
        known=(
            "Survey year, visit month, region, age, sex, race/ethnicity, residence, EMS arrival, prior 72h ED visit, "
            "payer, triage immediacy, initial vital signs, pain scale, and 220 Reason-for-Visit chief-complaint codes."
        ),
        split=(
            "Three annual forward temporal windows (2020, 2021, 2022), each trained on all earlier survey years "
            "(2018 onward), matching NHAMCS's yearly sampling round."
        ),
        changes=(
            "We strip all post-triage blocks (319 ED ICD-10 diagnoses, 117 ED medications, injury flag, 12 "
            "chart-abstracted chronic boxes), decode triage immediacy as categorical, and mask impossible vital outliers."
        ),
        fit="direct",
        fit_reason=(
            "All retained inputs are collected at ED triage and directly predict subsequent inpatient/ICU admission, "
            "matching Raita et al. (2019); triage immediacy is retained as the nurse's baseline assessment."
        ),
    )

    unique_name = "nhamcs_ed_hospitalization"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHAMCS/",
            license=(
                "US federal government public-use data (public domain) subject to NCHS Data Use Agreement: "
                "statistical reporting and analysis only, no re-identification or linkage to identifiable data"
            ),
            year="2024",
            bibtex=r"""
                @misc{nchs2024nhamcsed,
                  author={{Centers for Disease Control and Prevention, National Center for Health Statistics}},
                  title={{National Hospital Ambulatory Medical Care Survey: Emergency Department Public Use Data Files, 2018--2022}},
                  year={2024},
                  howpublished={\url{https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHAMCS/}}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.exception"
    temporal = Temporal(
        on="survey_year",
        splits=TemporalSplits(window=1, unit="unique", n_windows=3),
        horizon=1,
        horizon_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Three annual forward windows on NHAMCS survey year (2020, 2021, 2022), training on 45.8%, 62.9%, and 81.6%
        of the 86,833 visits with 1,952 to 2,121 hospitalizations per test year. Each window is one full annual
        NHAMCS sampling round (hospitals are re-indexed each year). The 2020 window trains on 45.8% (under the 50%
        floor by 4.2 percentage points) as a documented curator exception matching sibling
        `nhamcs_ed_death_after_triage` (which uses 49.996% and 39.5% training fractions to evaluate across pre- and
        post-pandemic years) so three annual windows cover the 2020-2022 pandemic shift.
    """
    accepted_check_warnings = {
        "splits_train_under_half": (
            "The 2020 test window trains on 45.8% of rows (39,767 of 86,833, 2018-2019) while 2021 and 2022 train "
            "on 62.9% and 81.6%; accepted so three full annual NHAMCS sampling rounds are evaluated across the "
            "2020-2022 pandemic shift, following sibling `nhamcs_ed_death_after_triage` (flagged in review for "
            "curator sign-off)."
        ),
        "splits_dimensions_off_protocol": (
            "Three annual test windows (2020, 2021, 2022) against nine splits for an IID table of 86,833 rows "
            "(SPLIT-33): the 2018-2022 NHAMCS extract contains five annual sampling rounds."
        ),
        "task_time_on_few_unique": (
            "NHAMCS releases visits in annual survey rounds (`survey_year` 2018-2022, five distinct years)."
        ),
    }
    download_description = """
        Original CDC/NCHS NHAMCS Emergency Department Public-Use Files (2018-2022):
        https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHAMCS/
        For this BioGAPs curation, `ehr_cdc_nhamcs_ed_2018_2022.parquet`
        (SHA-256 c64ffc5eacf4368d4cce2ef5a9ae3a475f5c546f1939d8c2758de99805b5d7ab) is linked zero-copy into
        local-data-warehouse/nhamcs_ed_hospitalization/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `ehr_cdc_nhamcs_ed_2018_2022.parquet` (86,833 ED visits x 703 columns), derived from CDC/NCHS
        NHAMCS ED public-use files for 2018-2022.

        - Strict triage-time boundary (`LEAK-10`): three post-triage feature blocks present in the raw parquet are
          stripped completely:
          (1) ED-administered medications: all 117 `rx_ed_mcat_*`, `n_ed_meds_given`, `n_ed_rx_classes_given`;
          (2) final ED diagnoses: all 319 `icd10_*`, `n_ed_diagnoses`, and diagnosis-derived `injury_flag`;
          (3) chart-abstracted chronic conditions: all 12 `hx_*` boxes and `tot_chronic_conditions`, following the
              exact precedent of sibling `nhamcs_ed_death_after_triage` (Census field reps abstract these from the
              full medical record after discharge; within triage level 3, zero-`hx` rate is 25.0% in admitted vs
              52.4% in discharged visits).
        - Non-numeric coding repair: `triage_immediacy` mixes ordinal urgency levels 1..5 with `0.0` ("no triage"
          in a triage-capable ED, 2,568 rows) and `7.0` ("ED without nursing triage", 3,907 rows); decoded to a
          7-level categorical column rather than treated as numeric.
        - Vital sign outlier cleanup (matching `nhamcs_ed_death_after_triage`): 5 temperatures above 107.0 F (up to
          109.9 F) and 117 respiratory rates above 90/min (up to 120/min, SpO2 entered in respiratory rate field)
          are masked to missing.
        - Dropped: secondary outcome `admitted_icu`, survey weights/design (`patwt`, `survey_weight_adjusted`,
          `cstratm`, `cpsum`), identifiers (`encounter_id`, `hosp_id`, `psu_block`), and redundant `era`, `region`.
        - Target `admitted_hosp_or_icu` decoded to No/Yes.
    """

    target = "admitted_hosp_or_icu"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Raita et al. (Crit Care 2019) evaluated NHAMCS triage models using ROC AUC alongside decision-curve "
            "net benefit (multiple criteria); we use the binary classification fallback roc_auc, unweighted."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        post_triage = [c for c in raw.columns if c.startswith(("rx_ed_mcat_", "icd10_", "hx_"))]
        df = drop_columns(raw.copy(), [*STATIC_DROP_COLS, *post_triage])
        # Mask impossible vital outliers matching nhamcs_ed_death_after_triage.
        df["temp_f"] = df["temp_f"].mask(df["temp_f"] > 107.0)
        df["resp_rate"] = df["resp_rate"].mask(df["resp_rate"] > 90.0)
        df["survey_year"] = df["survey_year"].astype(int)
        df[self.target] = df[self.target].astype(int)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        admit_by_triage = (
            raw.groupby("triage_immediacy", dropna=False)[self.target].agg(visits="count", admit_rate="mean").round(4)
        )
        return [
            Decision(
                title="Admission rate across raw triage_immediacy codes (non-ordinal 0 and 7 decoded)",
                why=(
                    "Codes 0 (no triage, 8.7% admit) and 7 (ED without nursing triage, 10.3% admit) sit outside the "
                    "1-to-5 urgency ladder (35.6% down to 1.6%), so triage_immediacy must be categorical."
                ),
                evidence=admit_by_triage,
            )
        ]
