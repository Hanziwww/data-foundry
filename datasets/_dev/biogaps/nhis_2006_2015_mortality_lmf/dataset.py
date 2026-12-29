"""Curated dataset definition for `nhis_2006_2015_mortality_lmf` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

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
    set_missing,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "CL3_NHIS_LMF_MORTALITY"

DROP_COLS = [
    "subject_id",
    "publicid",
    "cohort",
    "era",
    "region",
    "strat_p",
    "psu_p",
    "wtfa_sa",
    "sa_wgt_new",
    "survey_weight_adjusted",
    "eligstat",
    "mortstat",
    "event_time",
    "event_indicator",
    "synthetic_followup_flag",
    "lmf_perturbation_disclosure",
    "censoring_status_5yr",
    "mort_10yr",
    "censoring_status_10yr",
]

BINARY_01_COLS = [
    "smoke_ever_100",
    "alc_life_12",
    "alc_1yr_12",
    "ever_worked",
    "cant_afford_rx",
    "cant_afford_mental",
    "cant_afford_dental",
    "cant_afford_glasses",
    "seen_mental_prof_12m",
    "seen_specialist_12m",
    "seen_general_doc_12m",
    "home_care_12m",
    "delay_phone_12m",
    "delay_appt_12m",
    "pneumonia_shot_ever",
    "vision_trouble",
]

DECODE_MAP = {
    "sex": {1.0: "Male", 2.0: "Female"},
    "marital_status": {
        1.0: "Married - spouse in household",
        2.0: "Married - spouse not in household",
        4.0: "Widowed",
        5.0: "Divorced",
        6.0: "Separated",
        7.0: "Never married",
        8.0: "Living with partner",
    },
    "race_omb": {
        1.0: "White only",
        2.0: "Black/African American only",
        3.0: "AIAN only",
        4.0: "Asian only",
        5.0: "Race group not releasable",
        6.0: "Multiple race",
    },
    "hispanic_subgroup": {
        0.0: "Multiple Hispanic",
        1.0: "Puerto Rican",
        2.0: "Mexican",
        3.0: "Mexican-American",
        4.0: "Cuban/Cuban American",
        5.0: "Dominican",
        6.0: "Central or South American",
        7.0: "Other Latin American",
        8.0: "Other Spanish",
        12.0: "Not Hispanic/Spanish origin",
    },
    "smoke_now": {1.0: "Every day", 2.0: "Some days", 3.0: "Not at all"},
    "smoke_status": {
        1.0: "Current every day smoker",
        2.0: "Current some day smoker",
        3.0: "Former smoker",
        4.0: "Never smoker",
        5.0: "Smoker, current status unknown",
    },
    "alc_status": {
        1.0: "Lifetime abstainer",
        2.0: "Former infrequent",
        3.0: "Former regular",
        4.0: "Former, unknown frequency",
        5.0: "Current infrequent",
        6.0: "Current light",
        7.0: "Current moderate",
        8.0: "Current heavier",
    },
    "doing_last_week": {
        1.0: "Working for pay",
        2.0: "With a job not at work",
        3.0: "Looking for work",
        4.0: "Working without pay at family business",
        5.0: "Not working and not looking",
    },
    "usual_care_place": {
        1.0: "Yes, one place",
        2.0: "No usual place",
        3.0: "More than one place",
    },
    **{c: {0.0: "No", 1.0: "Yes"} for c in BINARY_01_COLS},
    "mort_5yr": {0: "No", 1: "Yes"},
}

CATEGORICAL_COLS = [
    "region_name",
    "sex",
    "marital_status",
    "race_omb",
    "hispanic_subgroup",
    "smoke_now",
    "smoke_status",
    "alc_status",
    "doing_last_week",
    "usual_care_place",
    *BINARY_01_COLS,
]


class Nhis20062015MortalityLmf(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a surveyed US adult die within 5 years, judged from baseline health-interview demographics, "
            "behaviors, functional limitations, and healthcare access?"
        ),
        use_case=(
            "A population-health or primary-care risk-stratification program estimates 5-year all-cause mortality "
            "from an adult's baseline health interview without laboratory blood draws to target outreach and "
            "preventive care."
        ),
        row=(
            "One Sample Adult interviewed in CDC/NCHS NHIS waves 2006-2014 with complete 5-year National Death "
            "Index follow-up (257,318 adults; zero censoring; 2015 right-censored wave excluded)."
        ),
        predicted="All-cause mortality within 5 years of the NHIS interview (15,310 of 257,318 adults, 5.95%).",
        known=(
            "Interview year and quarter, census region, age, sex, marital status, race/ethnicity, height, weight, "
            "BMI, smoking, alcohol, physical activity, work status, care access, prior visits, and 12 functional "
            "limitation scores."
        ),
        split=(
            "Three annual forward temporal windows (2012, 2013, 2014), each trained on every earlier NHIS survey "
            "year (2006 onward)."
        ),
        changes=(
            "We exclude the right-censored 2015 wave (100% death rate among non-null rows), mask unknown sentinel "
            "code 9 in alcohol status and Hispanic subgroup, and drop survey weights, perturbation flags, and "
            "survival columns."
        ),
        fit="approximate",
        fit_reason=(
            "The interview baseline cleanly precedes future NDI-linked mortality with zero censoring in 2006-2014. "
            "Fit is approximate because NHIS is a national household interview survey and the NCHS public-use "
            "mortality linkage perturbs follow-up on a subset of decedents."
        ),
    )

    unique_name = "nhis_2006_2015_mortality_lmf"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.cdc.gov/nchs/data-linkage/mortality-public.htm",
            license=(
                "US federal government public-use data (public domain) subject to NCHS Data Use Agreement: "
                "statistical reporting and analysis only, no re-identification or linkage to identifiable data"
            ),
            year="2022",
            bibtex=r"""
                @misc{nchs2022nhislmf,
                  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
                  title={{Public-Use Linked Mortality Files (2006--2015 National Health Interview Survey linked to National Death Index through December 31, 2019)}},
                  year={2022},
                  howpublished={\url{https://www.cdc.gov/nchs/data-linkage/mortality-public.htm}}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="srvy_yr",
        splits=TemporalSplits(window=1, unit="unique", n_windows=3),
        horizon=1,
        horizon_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Three annual forward windows on NHIS survey year `srvy_yr` (2012, 2013, 2014), training on 59.7%, 72.9%,
        and 86.0% of the 257,318 uncensored adults with 2,068 to 2,363 deaths per test year. A fourth window (2011)
        would train on 47.1%, below the 50% floor. No 5-year outcome-delay gap is inserted because a 5-year gap
        leaves 2014 training on only 36.7% (2006-2009), below the 50% floor; every 2006-2014 participant has full
        5-year administrative follow-up through December 31, 2019.
    """
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Three annual test windows (2012, 2013, 2014) against nine splits for an IID table of 257,318 rows "
            "(SPLIT-33): only three of the nine complete uncensored survey years (2006-2014) fall above the 50% "
            "training-size floor."
        ),
        "task_time_on_few_unique": (
            "The uncensored NHIS 2006-2014 series spans nine distinct annual survey waves (`srvy_yr` 2006..2014)."
        ),
    }
    download_description = """
        Original CDC/NCHS NHIS Sample Adult Public-Use Files (2006-2015) and 2019 Public-Use Linked Mortality Files:
        https://www.cdc.gov/nchs/nhis/data-questionnaires-documentation.htm and
        https://www.cdc.gov/nchs/data-linkage/mortality-public.htm
        For this BioGAPs curation, `cl3_nhis_2006_2015_lmf_mortality.parquet`
        (SHA-256 501b89d5ea8c8f842bc00facb48fb8cf8171658160883a9006fcf420d1a3512d) is linked zero-copy into
        local-data-warehouse/nhis_2006_2015_mortality_lmf/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl3_nhis_2006_2015_lmf_mortality.parquet` (290,447 Sample Adults x 74 columns), joining CDC
        NHIS 2006-2015 Sample Adult interviews to the NCHS 2019 Public-Use Linked Mortality Files.

        - Administrative censoring cutoff (Step 0): under the Dec 31, 2019 NDI cutoff, survey years 2006-2014
          (257,318 adults) have 0.00% censoring (15,310 deaths = 5.95%), whereas 2015 (33,129 rows) has 31,278 `<NA>`
          and 1,851 deaths (0 survivors -> 100.0% death rate among non-null rows!). Filtering `srvy_yr <= 2014`
          first yields zero censored rows.
        - Sentinel cleanup: NHIS code `9.0` ("Unknown") on `alc_status` (995 rows) and `hispanic_subgroup` (1 row)
          is converted to missing via `set_missing`.
        - Dropped: IDs (`subject_id`, `publicid`), redundant/constant columns (`cohort`, `era`, `region`, `eligstat`,
          `synthetic_followup_flag`), survey weights/design (`strat_p`, `psu_p`, `wtfa_sa`, `sa_wgt_new`,
          `survey_weight_adjusted`), survival/secondary outcomes (`mortstat`, `event_time`, `event_indicator`,
          `censoring_status_5yr`, `mort_10yr`, `censoring_status_10yr`), and `lmf_perturbation_disclosure` (which
          deterministically proxies `mortstat`).
        - Owner perturbation disclosure: NCHS applies synthetic follow-up perturbation to a subset of decedents in
          the public-use LMF.
        - Functional limitation severity items (`fl_*`, 0..4) and ordered visit-count categories
          (`office_visits_cat_12m`, `er_visits_cat_12m`, 0..8) stay numeric; nominal demographics, behaviors, and
          binary indicators plus target `mort_5yr` are decoded to codebook labels.
    """

    target = "mort_5yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "NCHS publishes NHIS and the Public-Use Linked Mortality Files for surveillance without fixing a "
            "prediction metric; we use the binary classification fallback roc_auc, unweighted for individual "
            "mortality risk stratification."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        # Step 0: restrict to complete 5-year administrative follow-up (2006-2014; 0% censoring).
        df = raw.loc[raw["srvy_yr"] <= 2014].copy()
        df = drop_columns(df, DROP_COLS)
        df = set_missing(df, {"alc_status": [9.0], "hispanic_subgroup": [9.0]})
        df["srvy_yr"] = df["srvy_yr"].astype(int)
        df[self.target] = df[self.target].astype(int)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_yr = pd.crosstab(raw["srvy_yr"], raw["censoring_status_5yr"], margins=True)
        return [
            Decision(
                title="Administrative censoring by NHIS wave (2015 excluded -> 0.00% censoring in 2006-2014)",
                why=(
                    "Under the Dec 2019 NDI cutoff, 2015 has 31,278 censored rows and 1,851 deaths (0 survivors); "
                    "filtering srvy_yr <= 2014 yields 257,318 completely observed adults."
                ),
                evidence=by_yr,
            )
        ]
