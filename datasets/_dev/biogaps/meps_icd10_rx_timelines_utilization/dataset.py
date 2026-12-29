"""Curated dataset definition for `meps_icd10_rx_timelines_utilization` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "EHR_MEPS_ICD10_RX_TIMELINES"

DROP_COLS = [
    "subject_id",
    "panel",
    "panel_label",
    "outcome_year",
    "region",
    "varstr",
    "varpsu",
    "longwt",
    "survey_weight_adjusted",
    # Secondary Year-2 targets
    "y2_high_utilization_top10",
    "y2_log1p_totexp",
    "y2_total_visits",
    # Round-3 average timing leak (LEAK-10: exact 3-round mean including Round 3 interviewed in early Year 2)
    "rthlth_y1",
    "mnhlth_y1",
]

BINARY_01_COLS = [
    "iadl_lim_y1",
    "adl_lim_y1",
    "walk_lim_y1",
    "act_lim_y1",
    "soc_lim_y1",
    "cog_lim_y1",
    "y1_any_er_or_ip",
    "y1_polypharmacy_ge5",
]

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
    **{c: {0.0: "No", 1.0: "Yes"} for c in BINARY_01_COLS},
    "y2_any_inpatient_or_er": {0: "No", 1: "Yes"},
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
    *BINARY_01_COLS,
]


class MepsIcd10RxTimelinesUtilization(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an insured or uninsured US adult have an emergency department visit or inpatient hospitalization "
            "next year, judged from Year-1 ICD-10 diagnoses, medications, and visit timelines?"
        ),
        use_case=(
            "At the end of a coverage year, a health plan or care-management team identifies enrollees at high "
            "risk of emergency or inpatient acute care in the coming year for proactive outreach (prospective "
            "CMS-HCC risk-stratification paradigm, Pope et al. 2004)."
        ),
        row=(
            "One adult followed for two consecutive years in AHRQ MEPS Longitudinal Panels 23-27 (baseline years "
            "2018-2022 -> outcome years 2019-2023; 34,573 persons in 20,602 households)."
        ),
        predicted="Any Year-2 emergency department visit or inpatient hospital discharge (6,169 of 34,573 adults, 17.8%).",
        known=(
            "Baseline demographics, insurance, functional limitations, Year-1 spending and encounter counts, "
            "quarterly/inter-visit timeline summaries, 328 3-character ICD-10-CM codes, and 90 Multum Rx classes."
        ),
        split=(
            "Three annual forward panels (baseline years 2020, 2021, 2022), each trained on all earlier panels "
            "(zero household overlap across MEPS panels)."
        ),
        changes=(
            "We drop rthlth_y1 and mnhlth_y1 (3-round averages containing early Year-2 Round 3 interviews), "
            "secondary Year-2 targets, survey weights, and identifiers."
        ),
        fit="approximate",
        fit_reason=(
            "Year-1 diagnoses, medications, and encounter timelines cleanly precede Year-2 acute utilization. Fit is "
            "approximate because MEPS includes self-reported education, income, and functional limitation survey "
            "items absent from pure administrative claims."
        ),
    )

    unique_name = "meps_icd10_rx_timelines_utilization"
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
                @misc{ahrq2021mepslong,
                  author={{Agency for Healthcare Research and Quality (AHRQ)}},
                  title={{Medical Expenditure Panel Survey (MEPS) Household Component Longitudinal Data Files, Panels 23--27 (2018--2023)}},
                  year={2021},
                  howpublished={\url{https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp}}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="baseline_year",
        splits=TemporalSplits(window=1, unit="unique", n_windows=3),
        horizon=1,
        horizon_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Three annual forward windows on panel baseline year (2020, 2021, 2022 -> predicting 2021, 2022, 2023 acute
        care), training on 52.0%, 65.7%, and 81.2% of the 34,573 adults with 860 to 1,148 positive outcomes per
        test panel. Direct audit of MEPS household keys (`DUID`) confirms 0 of 20,602 households span more than one
        panel, so temporal splits have zero cross-split household leakage. No 1-year outcome-maturity gap is
        inserted because a 1-year gap drops the 2020 window's training share to 30.2% (below the 50% floor),
        leaving only two test windows; surfaced in review alongside the COVID-19 disruption in Panels 24-25.
    """
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Three annual panel test windows (2020, 2021, 2022) against nine splits for an IID table of 34,573 "
            "rows (SPLIT-33): Panels 23-27 span five consecutive baseline years, of which three fall above the 50% "
            "training-size floor."
        ),
        "task_time_on_few_unique": (
            "MEPS longitudinal panels are released annually (`baseline_year` 2018-2022, five distinct baseline years)."
        ),
    }
    download_description = """
        Original AHRQ MEPS Household Component Longitudinal, Medical Conditions, Prescribed Medicines, and Event
        Files for Panels 23-27 (2018-2023): https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp
        For this BioGAPs curation, `ehr_meps_icd10_rx_timelines.parquet`
        (SHA-256 36a5a942c00ca9a357839bfda9a3035ae528782efef410af2b179900db379862) is linked zero-copy into
        local-data-warehouse/meps_icd10_rx_timelines_utilization/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `ehr_meps_icd10_rx_timelines.parquet` (34,573 adults x 484 columns), linking AHRQ MEPS
        Longitudinal Panels 23-27 (2018-2023) with Year-1 3-character ICD-10-CM diagnosis codes (328), Multum Rx
        therapeutic class counts (90), and irregular encounter timeline statistics.

        - Round-3 timing leak removed (`LEAK-10`): direct join against `CL3_MEPS_LONGITUDINAL` verified that
          `rthlth_y1` and `mnhlth_y1` are exact 3-round means including Round 3 (`*53_y1`), which MEPS interviews in
          early Year 2 (HC-252 Sec. C 2.1.1 note 2). Both columns are dropped. In contrast, `y1_visits_r1..r3` were
          verified strictly calendar Year-1 (`y1_visits_r1 + r2 + r3 == y1_visits_q1 + q2 + q3 + q4 ==
          y1_total_encounters` on 100.0% of rows) and are retained.
        - Household integrity across panels: zero of 20,602 households (`DUID`) appear in more than one panel, so
          temporal panel splits preserve strict household separation across train and test.
        - Dropped: IDs (`subject_id`, `panel`, `panel_label`, `outcome_year`), redundant `region` (keep
          `region_name`), survey weights/design (`longwt`, `survey_weight_adjusted`, `varstr`, `varpsu`), and
          secondary Year-2 targets (`y2_high_utilization_top10`, `y2_log1p_totexp`, `y2_total_visits`).
        - Note: Panels 24 (2019->2020) and 25 (2020->2021) span the COVID-19 utilization drop; kept because real
          deployed risk-stratification models face year-to-year utilization shifts.
        - Low-cardinality coded columns and target `y2_any_inpatient_or_er` are decoded to AHRQ codebook labels.
    """

    target = "y2_any_inpatient_or_er"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "AHRQ publishes MEPS for national health-services analysis without fixing a binary utilization metric; "
            "we use the binary classification fallback roc_auc, unweighted for individual outreach ranking."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = drop_columns(raw.copy(), DROP_COLS)
        df["baseline_year"] = df["baseline_year"].astype(int)
        df[self.target] = df[self.target].astype(int)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_panel = (
            raw.groupby("baseline_year", dropna=False)[self.target]
            .agg(persons="count", y2_er_or_ip_rate="mean")
            .round(4)
        )
        return [
            Decision(
                title="Year-2 ED/inpatient utilization rate across MEPS baseline panels 2018-2022",
                why=(
                    "Baseline years 2020-2022 form three annual forward test panels (52.0%, 65.7%, 81.2% training "
                    "shares) with zero cross-panel household overlap; note the 2020 pandemic dip (Panel 24 outcome)."
                ),
                evidence=by_panel,
            )
        ]
