"""Curated dataset definition for `flchain_mortality` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL2_FLCHAIN_LONGITUDINAL"

# Drop identifiers, survival/censoring columns, 10-year secondary target, and flc_grp (global decile of kappa + lambda,
# LEAK-30 transductive feature computed across all 7,874 rows).
DROP_COLS = [
    "patient_id",
    "cohort",
    "event_time",
    "event_indicator",
    "flc_grp",
    "censoring_status_5yr",
    "mort_10yr",
    "censoring_status_10yr",
]

TEST_CUTOFFS = ("2000-01-01", "1998-01-01", "1997-01-01")


class FlchainMortality(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an Olmsted County adult aged 50 or older die within 5 years of a blood draw, judged from serum "
            "free light chains, creatinine, MGUS status, age, and sex?"
        ),
        use_case=(
            "During outpatient laboratory screening of an older adult, a physician estimates 5-year all-cause "
            "mortality risk from age, sex, serum creatinine, monoclonal gammopathy status, and serum kappa/lambda "
            "free light chains."
        ),
        row=(
            "One Olmsted County, Minnesota resident aged >=50 sampled between 1995 and 2003 in the Mayo Clinic "
            "free-light-chain study with known 5-year vital status (7,679 of 7,874 subjects; 195 censored dropped)."
        ),
        predicted="All-cause mortality within 5 years of the baseline blood draw (935 of 7,679 subjects, 12.2%).",
        known=(
            "Age, sex, calendar year of blood draw, serum kappa and lambda free light chains, serum creatinine, and "
            "diagnosed monoclonal gammopathy of undetermined significance (MGUS)."
        ),
        split=(
            "Three forward multi-year temporal windows on draw year (1997, 1998-1999, 2000-2003), each trained on "
            "every earlier sample year, standing in for later-sampled residents."
        ),
        changes=(
            "We drop 195 early-censored subjects (<5 years follow-up), drop flc_grp (a global decile of kappa plus "
            "lambda computed over all rows), and drop follow-up time and secondary 10-year outcomes."
        ),
        fit="approximate",
        fit_reason=(
            "The cohort is a real population sample with objective 5-year mortality, but the original study evaluated "
            "prognostic biomarkers rather than a clinical decision rule and advised against routine FLC screening; "
            "2.5% early-censored subjects are dropped without IPCW."
        ),
    )

    unique_name = "flchain_mortality"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=survival",
            license="LGPL (>= 2) (CRAN survival package `flchain` dataset)",
            year="2012",
            bibtex=r"""
                @article{dispenzieri2012use,
                  title={Use of nonclonal serum immunoglobulin free light chains to predict overall survival in the general population},
                  author={Dispenzieri, Angela and Katzmann, Jerry A and Kyle, Robert A and Larson, Dirk R and Therneau, Terry M and Colby, Colin L and Clark, Raynell J and Mead, Graham P and Kumar, Shaji and Melton, L Joseph and Rajkumar, S Vincent},
                  journal={Mayo Clinic Proceedings},
                  volume={87},
                  number={6},
                  pages={517--523},
                  year={2012},
                  doi={10.1016/j.mayocp.2012.03.009}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="sample_year_date",
        splits=TemporalSplits(window=None, unit="years", cutoffs=TEST_CUTOFFS),
        horizon=3,
        horizon_unit="years",
    )
    splits_comment = """
        Three unequal forward windows (1997, 1998-1999, 2000-2003; newest pooled window spans 3 years from
        2000-01-01 to 2003-01-01) on blood-draw year, training on 61%, 79%, and 91% of rows with 69 to 170 deaths
        per test window. Because 61% of baseline draws occurred in 1995-1996 and 2002 alone has only 1 death,
        multi-year pooling avoids tiny single-year test windows while keeping all training sides above 50%. No
        5-year gap is inserted because a 5-year gap leaves fewer than half of samples available for training; every
        5-year outcome was complete by June 2009.
    """
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Three temporal windows against the nine splits an IID table of 7,679 rows gets (SPLIT-33): 61% of "
            "subjects were drawn in 1995-1996 and 2002 holds only 1 death, so three pooled windows (1997, "
            "1998-1999, 2000-2003) are the finest clean forward evaluation above the 50% train floor."
        ),
        "task_time_on_few_unique": (
            "The source records only the calendar year of the blood draw (nine distinct years 1995-2003)."
        ),
    }
    download_description = """
        Original open dataset shipped as `survival::flchain` on CRAN (https://cran.r-project.org/package=survival).
        For this BioGAPs curation, `cl2_flchain_longitudinal.parquet`
        (SHA-256 bc3033d0c4154f111036675b90e4471fd14189d8667d4781f90f7a8f2885aa5d) is linked zero-copy into
        local-data-warehouse/flchain_mortality/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_flchain_longitudinal.parquet` (7,874 subjects x 16 columns), derived from CRAN
        `survival::flchain` (Dispenzieri et al., Mayo Clin Proc 2012), which already omits post-death `chapter`.

        - Fixed-horizon censoring hygiene: we target 5-year mortality (`mort_5yr`) and drop the 195 early-censored
          subjects (2.48%), leaving 7,679 complete cases (935 deaths, 12.2%). Follow-up ended in June 2009, so
          every 1995-2003 draw had >5.5 years of potential administrative follow-up.
        - Transductive column dropped (`LEAK-30`): `flc_grp` (1..10) is an exact global decile of `kappa + lambda_flc`
          computed over all 7,874 subjects and is dropped.
        - Dropped: `patient_id`, `cohort`, `event_time`, `event_indicator`, `censoring_status_5yr`, `mort_10yr`,
          and `censoring_status_10yr`.
        - Anomaly: three subjects have `event_time == 0` (all died on the blood-draw day); kept as recorded.
        - Temporal drift note (Probe 13): 5-year mortality drops in 2002-2003 (2.2% on n=45 in 2002; 5.0% on n=202
          in 2003 vs 12.2%-12.7% in 1995-1996) because Mayo Clinic enrolled older Olmsted County residents in
          1995-1996 (mean age 65.3-65.5) and newly-turning-50 residents in later years (mean age 57.8 in 2003), not
          from administrative censoring (follow-up ended June 2009, >5.5 years after 2003).
        - `sample_yr` is converted to `sample_year_date` (`YYYY-01-01`) as the temporal axis and dropped as a
          duplicate integer column. `sex` decoded to Female/Male; `mgus` decoded to No/Yes; target `mort_5yr`
          decoded to No/Yes.
    """

    target = "mort_5yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Dispenzieri et al. (Mayo Clin Proc 2012) reported Cox hazard ratios and Kaplan-Meier curves without a "
            "fixed binary classification metric; we use the binary fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw[raw[self.target].notna()].copy()
        df["sample_year_date"] = df["sample_yr"].astype(int).astype(str) + "-01-01"
        df = drop_columns(df, [*DROP_COLS, "sample_yr"])
        df[self.target] = df[self.target].astype(int)
        df = decode(
            df,
            {
                "sex": {"F": "Female", "M": "Male"},
                "mgus": {0.0: "No", 1.0: "Yes"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(
            categorical=["sex", "mgus"],
            datetime={"sample_year_date": "%Y-%m-%d"},
        )

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_yr = pd.crosstab(raw["sample_yr"], raw["censoring_status_5yr"], margins=True)
        return [
            Decision(
                title="5-year mortality status by sample year (2.48% early censored dropped)",
                why=(
                    "Every 1995-2003 cohort has >5.5 years administrative follow-up to 2009; 195 lost-to-follow-up "
                    "rows are dropped and flc_grp (global decile) is removed."
                ),
                evidence=by_yr,
            )
        ]
