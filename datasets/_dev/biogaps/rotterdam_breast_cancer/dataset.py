"""Curated dataset definition for `rotterdam_breast_cancer` (data-foundry v2). Evidence: README.md."""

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
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "CL2_ROTTERDAM_BREAST_TRIAL"

DROP_COLS = [
    "patient_id",
    "cohort",
    "event_time",
    "event_indicator",
    "os_time",
    "os_event",
    "censoring_status_rfs_5yr",
    "os_5yr",
    "censoring_status_os_5yr",
]

ORDINAL_LEVELS = {
    "size_bin": ["<=20", "20-50", ">50"],
}


class RotterdamBreastCancer(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a primary breast cancer patient experience recurrence or death within 5 years of surgery, judged "
            "from baseline pathology, hormone receptors, and adjuvant therapy?"
        ),
        use_case=(
            "After primary breast cancer surgery, an oncologist estimates 5-year recurrence-free survival risk from "
            "tumor size, grade, lymph nodes, hormone receptors, age, and adjuvant regimen to guide surveillance and "
            "prognostic counseling."
        ),
        row=(
            "One primary breast cancer patient from the Rotterdam Tumor Bank (1978-1993) with known 5-year "
            "recurrence-free survival status (2,856 of 2,982 patients; 126 early-censored dropped)."
        ),
        predicted="Disease recurrence or death within 5 years of primary surgery (1,275 of 2,856 patients, 44.6%).",
        known=(
            "Age, menopausal status, surgery year, tumor size category, grade (2 or 3), positive lymph node count, "
            "estrogen and progesterone receptor levels, and hormonal or chemotherapy adjuvant indicators."
        ),
        split=(
            "Five annual forward windows on surgery year (1989-1993), each trained on all earlier surgery years, "
            "standing in for newly diagnosed surgical cohorts."
        ),
        changes=(
            "We project survival onto a fixed 5-year recurrence-free horizon by dropping 126 early-censored rows "
            "(4.2%) and drop all follow-up time and secondary overall-survival outcome columns."
        ),
        fit="approximate",
        fit_reason=(
            "The cohort is a classic prognostic benchmark with low 5-year censoring (4.2%), but treatment reflects "
            "1978-1993 practice, adjuvant therapy flags (hormon, chemo) are post-surgery decisions retained under a "
            "prognosis-under-regimen framing, and 126 censored rows are dropped without IPCW."
        ),
    )

    unique_name = "rotterdam_breast_cancer"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=survival",
            license="LGPL (>= 2) (CRAN survival package `rotterdam` dataset)",
            year="2013",
            bibtex=r"""
                @article{royston2013external,
                  title={External validation of a {Cox} prognostic model: principles and methods},
                  author={Royston, Patrick and Altman, Douglas G},
                  journal={BMC Medical Research Methodology},
                  volume={13},
                  pages={33},
                  year={2013},
                  doi={10.1186/1471-2288-13-33}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="surgery_year",
        splits=TemporalSplits(window=1, unit="unique", n_windows=5),
        horizon=1,
        horizon_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Five one-year forward windows on primary surgery year (1989 through 1993), training on 55.9% to 92.5% of the
        2,856 complete cases with 74 to 146 events per test year. No 5-year label-delay gap is inserted because a
        5-year gap drops 1989-1991 below the 50% training floor; every patient in 1978-1993 was followed through the
        same tumor-bank archive.
    """
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Five annual test windows (1989-1993) against nine splits for an IID table of 2,856 rows (SPLIT-33); "
            "adding 1988 would train on 42.3%, below the 50% floor."
        ),
    }
    download_description = """
        Original open dataset shipped as `survival::rotterdam` on CRAN (https://cran.r-project.org/package=survival).
        For this BioGAPs curation, `cl2_rotterdam_breast_trial.parquet`
        (SHA-256 9145a5da3206f4e4bcdf10b3ec59bd5d816904970c69a6a5e4a38a27a820a5c8) is linked zero-copy into
        local-data-warehouse/rotterdam_breast_cancer/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_rotterdam_breast_trial.parquet` (2,982 patients x 20 columns), derived from CRAN
        `survival::rotterdam` (Royston & Altman, BMC Med Res Methodol 2013).

        - Fixed-horizon censoring hygiene: we target 5-year recurrence-free survival (`rfs_5yr`, recurrence or death
          within 5 years) and drop 126 early-censored rows (4.23%), leaving 2,856 complete cases (1,275 events,
          44.6%). Note that CRAN `survival::rotterdam` documents 43 patients who died without recorded relapse after
          relapse censoring; `rfs_5yr` follows the BioGAPs harmonized recurrence/death definition.
        - Dropped: `patient_id`, `cohort`, `event_time`, `event_indicator`, `os_time`, `os_event`,
          `censoring_status_rfs_5yr`, `os_5yr`, and `censoring_status_os_5yr`.
        - Adjuvant treatment features (`hormon`, `chemo`): retained under a prognosis-under-assigned-regimen framing
          (surfaced in the record's review for curator confirmation vs pre-adjuvant framing).
        - Note: `grade` takes only values 2 and 3 in this cohort (kept numeric as a score without missing codes).
        - `surgery_year` (integer calendar year 1978-1993) is kept directly as the temporal axis (1 unique year per
          test window). `size_bin` is ordered (`<=20 < 20-50 < >50`); `meno`, `hormon`, `chemo`, and target
          `rfs_5yr` decoded to words.
    """

    target = "rfs_5yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Royston & Altman (2013) reported Harrell's C-index, Gonen-Heller K, and Royston-Sauerbrei D for Cox "
            "survival models without fixing a binary fixed-horizon metric; we use the binary fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw[raw[self.target].notna()].copy()
        df = drop_columns(df, DROP_COLS)
        df["surgery_year"] = df["surgery_year"].astype(int)
        df[self.target] = df[self.target].astype(int)
        df = decode(
            df,
            {
                "meno": {0.0: "Premenopausal", 1.0: "Postmenopausal"},
                "hormon": {0.0: "No", 1.0: "Yes"},
                "chemo": {0.0: "No", 1.0: "Yes"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(
            categorical=["meno", "hormon", "chemo"],
            ordinal=ORDINAL_LEVELS,
        )

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        tbl = pd.crosstab(raw["surgery_year"], raw["censoring_status_rfs_5yr"], margins=True)
        return [
            Decision(
                title="5-year RFS censoring distribution by surgery year (4.23% dropped)",
                why="Early censoring before 5 years affects 126 of 2,982 rows (4.23%); all dropped rather than coded No.",
                evidence=tbl,
            )
        ]
