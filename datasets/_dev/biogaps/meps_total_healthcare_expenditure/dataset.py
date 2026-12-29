"""Curated dataset definition for `meps_total_healthcare_expenditure` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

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

BIOGAPS_ID = "CL3_MEPS_LONGITUDINAL"

DROP_COLS = [
    "subject_id",
    "cohort",
    "panel",
    "panel_label",
    "baseline_year",
    "outcome_year",
    "era",
    "region",
    # Survey weights and variance-estimation design (MET-16, LEAK-41)
    "varstr",
    "varpsu",
    "perwt_y1",
    "perwt_y2",
    "survey_weight_adjusted",
    # Round-3 items interviewed in early Year 2 (LEAK-10, HC-252 Sec. C 2.1.1 note 2)
    "empst53_y1",
    "rthlth53_y1",
    "mnhlth53_y1",
    "phyexe53_y1",
    # Secondary Year-2 targets (keep target_log1p_totexp_y2)
    "target_totexp_y2",
    "target_total_visits_y2",
    "target_high_utilizer_y2",
    "target_any_hospital_or_er_y2",
]

YES_NO_12_COLS = [
    "unins_y1",
    "prvev_y1",
    "mcdev_y1",
    "mcrev_y1",
    "iadlhp31_y1",
    "adlhlp31_y1",
    "wlklim31_y1",
    "actlim31_y1",
    "soclim31_y1",
    "coglim31_y1",
]

EMPST_MAP = {
    1.0: "Employed at interview date",
    2.0: "Job to return to",
    3.0: "Employed during reference period",
    4.0: "Not employed",
}

DECODE_MAP = {
    "sex": {1.0: "Male", 2.0: "Female"},
    "racethx": {
        1.0: "Hispanic",
        2.0: "Non-Hispanic White only",
        3.0: "Non-Hispanic Black only",
        4.0: "Non-Hispanic Asian only",
        5.0: "Non-Hispanic Other/Multiple",
    },
    "hispanx": {1.0: "Hispanic", 2.0: "Not Hispanic"},
    "marry_y1": {
        1.0: "Married",
        2.0: "Widowed",
        3.0: "Divorced",
        4.0: "Separated",
        5.0: "Never married",
    },
    "hideg": {
        1.0: "No degree",
        2.0: "GED",
        3.0: "High school diploma",
        4.0: "Bachelor's degree",
        5.0: "Master's degree",
        6.0: "Doctorate degree",
        7.0: "Other degree",
    },
    "povcat_y1": {
        1.0: "Poor/negative",
        2.0: "Near poor",
        3.0: "Low income",
        4.0: "Middle income",
        5.0: "High income",
    },
    "inscov_y1": {
        1.0: "Any private",
        2.0: "Public only",
        3.0: "Uninsured",
    },
    "empst31_y1": EMPST_MAP,
    "empst42_y1": EMPST_MAP,
    **{c: {1.0: "Yes", 2.0: "No"} for c in YES_NO_12_COLS},
}

CATEGORICAL_COLS = [
    "region_name",
    "sex",
    "racethx",
    "hispanx",
    "marry_y1",
    "hideg",
    "povcat_y1",
    "inscov_y1",
    "empst31_y1",
    "empst42_y1",
    *YES_NO_12_COLS,
]


class MepsTotalHealthcareExpenditure(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "How much total healthcare expenditure will a US adult incur next year, judged from Year-1 demographics, "
            "insurance, health status, and prior healthcare utilization?"
        ),
        use_case=(
            "At year-end, a health plan, care-management team, or health-policy analyst predicts next year's total "
            "person-level healthcare spending from base-year demographics, health status, and utilization for "
            "prospective risk adjustment and outreach (CMS-HCC paradigm, Pope et al. 2004)."
        ),
        row=(
            "One adult followed across two consecutive years in AHRQ MEPS Longitudinal Panels 23, 24, and 26 "
            "(2018-2019, 2019-2020, 2021-2022; 23,330 persons in 13,653 households)."
        ),
        predicted=(
            "Log1p-transformed Year-2 total healthcare expenditure in US dollars (14.6% exact zeros; raw spending "
            "median $1,969, p90 $21,125, max $1,338,276)."
        ),
        known=(
            "Region, age, sex, race/ethnicity, marital status, education, family size and income, insurance "
            "coverage, Round 1-2 employment and self-rated health, functional limitations, and Year-1 spending and visits."
        ),
        split=(
            "Households held out whole across 13,653 dwelling units (`household_id`), standing in for unseen "
            "households because three non-contiguous panels cannot form three temporal windows."
        ),
        changes=(
            "We strip all four Round-3 items interviewed in early Year 2 (empst53_y1, rthlth53_y1, mnhlth53_y1, "
            "phyexe53_y1), survey weights, and secondary Year-2 targets, and extract household_id for grouped splits."
        ),
        fit="approximate",
        fit_reason=(
            "All retained inputs strictly precede Year 2 and follow prospective risk-adjustment framing. Fit is "
            "approximate for payers because MEPS includes self-rated health, education, and household income items "
            "not present in administrative claims."
        ),
    )

    unique_name = "meps_total_healthcare_expenditure"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp",
            license=(
                "US federal government public-use data (public domain) subject to AHRQ MEPS Data Use Agreement: "
                "statistical reporting and analysis only, no re-identification"
            ),
            year="2021",
            bibtex=r"""
                @misc{ahrq2021mepslongp2326,
                  author={{Agency for Healthcare Research and Quality (AHRQ)}},
                  title={{Medical Expenditure Panel Survey (MEPS) Household Component Longitudinal Data Files, Panels 23, 24, and 26 (2018--2022)}},
                  year={2021},
                  howpublished={\url{https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp}}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.groups"
    grouping = Grouping(
        on="household_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One MEPS dwelling unit (`DUID`, 13,653 households across 23,330 persons): one respondent reports "
            "healthcare use and household income for all family members (AHRQ MEPS HC-252 Sec. B 1.0), so "
            "households are held out whole for prospective risk adjustment on unseen households."
        ),
    )
    splits_comment = """
        One household respondent reports healthcare utilization and income for all members of a MEPS dwelling unit
        (`DUID`, 13,653 households across 23,330 persons; 82.9% of multi-person households share identical
        `faminc_y1`), so households are held out whole across train and test.
    """
    time_basis = TimeBasis(
        "ForcedGroupedFromTemporal",
        """
        observations come from three non-contiguous MEPS panels (baseline years 2018, 2019, and 2021; Panel 25
        omitted in this extract), which cannot sustain three forward temporal test windows above the 50% training
        floor, so splits group strictly by MEPS dwelling unit (`household_id`).
        """,
    )
    download_description = """
        Original AHRQ MEPS Household Component Longitudinal Files (Panels 23, 24, 26):
        https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp
        For this BioGAPs curation, `cl3_meps_longitudinal_panels.parquet`
        (SHA-256 06a52901fabf263880b52a0a37090997fa281830d5fb4586fdeadb1171ecca50) is linked zero-copy into
        local-data-warehouse/meps_total_healthcare_expenditure/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl3_meps_longitudinal_panels.parquet` (23,330 adults x 63 columns), derived from AHRQ MEPS
        Longitudinal Panels 23 (2018-2019), 24 (2019-2020), and 26 (2021-2022).

        - Target alignment: we ship `target_log1p_totexp_y2` (`log1p` of Year-2 total healthcare expenditure in US
          dollars; 3,410 exact zeros = 14.62%, raw quantiles $0 / $309 / $1,969 / $21,125 / $92,190 / $1,338,276),
          aligning with the existing `meps_total_healthcare_expenditure` prospective spending regression design and
          scoring RMSLE on the original dollar scale via `target_transform="log1p"`.
        - Round-3 timing leak removed (`LEAK-10`): MEPS Round 3 (`*53_y1`) is interviewed in early Year 2 (HC-252
          Sec. C 2.1.1 note 2). All four Round-3 columns (`empst53_y1`, `rthlth53_y1`, `mnhlth53_y1`, `phyexe53_y1`)
          are dropped; only Rounds 1-2 (`*31_y1`, `*42_y1`) and full-Year-1 utilization/expenditures are retained.
        - Household grouping (`SPLIT-24`): MEPS dwelling unit `household_id` is recovered as `subject_id[:-3]`
          (13,653 unique households across 23,330 persons; verified 82.9% of multi-person households share identical
          `faminc_y1`).
        - Dropped: post-outcome `perwt_y2`, baseline `perwt_y1`, `survey_weight_adjusted`, `varstr`, `varpsu`,
          secondary Year-2 outcomes (`target_totexp_y2`, `target_total_visits_y2`, `target_high_utilizer_y2`,
          `target_any_hospital_or_er_y2`), IDs, and panel/year identifiers (`panel`, `baseline_year`, `outcome_year`,
          `era`, `region`).
        - Note: 13-16 rows carry negative `faminc_y1`/`ttlp_y1`/`povlev_y1`, which are valid negative business/farm
          income values in MEPS and are kept as recorded.
        - Ordered self-rated health scales (`rthlth31_y1`, `rthlth42_y1`, `mnhlth31_y1`, `mnhlth42_y1`,
          `adgenh42_y1`, 1=Excellent..5=Poor) stay numeric; nominal demographics, employment, insurance, and
          functional-limitation indicators are decoded to AHRQ codebook labels.
    """

    target = "target_log1p_totexp_y2"
    problem_type = "regression"
    metric = Metric.from_context(
        "rmsle",
        target_transform="log1p",
        reason=(
            "AHRQ publishes MEPS without a fixed benchmark metric. Annual healthcare expenditures are non-negative "
            "with 14.6% exact zeros (no care used) and a heavy upper tail spanning six orders of magnitude ($0 to "
            "$1.34M), so relative-scale error (RMSLE, equivalent to RMSE on the shipped log1p target) avoids letting "
            "a handful of million-dollar outliers dominate evaluation; scored unweighted for person-level risk."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        df["household_id"] = df["subject_id"].astype("string").str[:-3].astype("string")
        df = drop_columns(df, DROP_COLS)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        hh = raw["subject_id"].astype(str).str[:-3]
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    int(hh.nunique()),
                    round(len(raw) / hh.nunique(), 3),
                    int((raw["target_totexp_y2"] == 0).sum()),
                    round(float((raw["target_totexp_y2"] == 0).mean()), 4),
                    round(float(raw["target_totexp_y2"].median()), 2),
                    round(float(raw["target_totexp_y2"].quantile(0.90)), 2),
                    round(float(raw["target_totexp_y2"].max()), 2),
                ]
            },
            index=[
                "n_persons",
                "n_households_duid",
                "mean_persons_per_household",
                "n_zero_spending_y2",
                "frac_zero_spending_y2",
                "median_totexp_y2_usd",
                "p90_totexp_y2_usd",
                "max_totexp_y2_usd",
            ],
        )
        return [
            Decision(
                title="Household clustering (DUID) and zero-inflated Year-2 expenditure distribution",
                why=(
                    "14.6% exact zeros and six-decade right tail motivate log1p target + RMSLE; 13,653 MEPS "
                    "households are recovered from subject_id[:-3] for household-grouped evaluation."
                ),
                evidence=summary,
            )
        ]
