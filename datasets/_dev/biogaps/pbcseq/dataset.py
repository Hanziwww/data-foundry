"""Curated dataset definition for `pbcseq` (data-foundry v2). Evidence: README.md."""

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
    TimeBasis,
    decode,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "CL2_PBCSEQ_TRIAL"

# Drop identifiers, constant landmark_days, survival/censoring columns, redundant numeric trt, and competing-risk
# censored mort_5yr_post_landmark (using composite_5yr_post_landmark death-or-transplant to match Mayo PBC precedent).
DROP_COLS = [
    "patient_id",
    "cohort",
    "landmark_days",
    "event_time",
    "event_indicator",
    "event_indicator_composite",
    "trt",
    "mort_5yr_post_landmark",
    "censoring_status_5yr",
    "censoring_status_composite_5yr",
]


class Pbcseq(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a primary biliary cirrhosis patient surviving to year 1 die or receive a liver transplant within "
            "the next 5 years, judged from 1-year longitudinal lab trajectories?"
        ),
        use_case=(
            "At the 1-year follow-up landmark of primary biliary cirrhosis management, a hepatologist uses baseline "
            "and 1-year longitudinal clinical and laboratory trajectories to update 5-year transplant-free survival "
            "risk for liver transplant timing."
        ),
        row=(
            "One Mayo Clinic PBC trial patient (1974-1986) surviving past day 365 with known 5-year post-landmark "
            "death-or-transplant status (262 of 290 landmark survivors; 28 early-censored dropped)."
        ),
        predicted=("Death or liver transplant within 5 years after the 1-year landmark (96 of 262 patients, 36.6%)."),
        known=(
            "Age, sex, trial arm (D-penicillamine vs placebo), 1-year visit count and last visit day, baseline "
            "copper/triglycerides, and baseline/last/min/max/delta 1-year trajectories of 12 clinical signs and labs."
        ),
        split=(
            "Random patients stratified by 5-year post-landmark outcome, standing in for newly referred Mayo PBC "
            "patients because registration dates are omitted from CRAN pbcseq."
        ),
        changes=(
            "We target 5-year post-landmark death-or-transplant (9.7% censoring vs 16.6% when transplants are "
            "censored as missing), drop 28 early-censored patients, and drop redundant numeric trt and landmark_days."
        ),
        fit="approximate",
        fit_reason=(
            "Longitudinal 1-year trajectories match dynamic clinical risk updating (Murtaugh et al. 1994), and "
            "death-or-transplant aligns with shipped cirrhosis_patient_survival_prediction. Fit is approximate due "
            "to the 1974-1986 pre-UDCA era, 9.7% censoring dropped without IPCW, and cohort overlap with baseline PBC."
        ),
    )

    unique_name = "pbcseq"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=survival",
            license="LGPL (>= 2) (CRAN survival package `pbcseq` dataset)",
            year="1991",
            bibtex=r"""
                @article{murtaugh1994primary,
                  title={Primary biliary cirrhosis: prediction of short-term survival based on repeated patient visits},
                  author={Murtaugh, Paul A and Dickson, E Rolland and Van Dam, Gooitzen M and Malinchoc, Michael and Grambsch, Patricia M and Langworthy, Alice L and Gips, Chris H},
                  journal={Hepatology},
                  volume={20},
                  number={1},
                  pages={126--134},
                  year={1994},
                  doi={10.1002/hep.1840200120}
                }
                @book{fleming1991counting,
                  title={Counting Processes and Survival Analysis},
                  author={Fleming, Thomas R and Harrington, David P},
                  year={1991},
                  publisher={John Wiley \& Sons}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were referred to the Mayo Clinic across 1974-1986, but CRAN pbcseq omits exact calendar registration
        dates and ships only 262 uncensored 1-year landmark survivors; a dated larger longitudinal PBC cohort would
        allow forward temporal windows.
        """,
    )
    download_description = """
        Original open dataset shipped as `survival::pbcseq` on CRAN (https://cran.r-project.org/package=survival).
        For this BioGAPs curation, `cl2_pbcseq_trial.parquet`
        (SHA-256 76be3126b170ccdf58ccaa250275dc64ef114515e7f3a18d7186a0c4a3539840) is linked zero-copy into
        local-data-warehouse/pbcseq/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_pbcseq_trial.parquet` (290 1-year landmark survivors x 78 columns), derived from CRAN
        `survival::pbcseq` (Fleming & Harrington 1991; Murtaugh et al., Hepatology 1994).

        - Competing-risk endpoint alignment (`composite_5yr_post_landmark`): BioGAPs' `mort_5yr_post_landmark` treats
          20 liver-transplant patients as early-censored missing (48 of 290 = 16.55% NaN, leaving N=242). Following
          the Mayo PBC transplant-free survival convention established on `cirrhosis_patient_survival_prediction`,
          we target `composite_5yr_post_landmark` (death or liver transplant within 5 years post-landmark): only 28
          of 290 patients (9.66%) are censored early and dropped, leaving 262 complete cases (96 events, 36.6%).
        - Relationship to `cirrhosis_patient_survival_prediction`: shares trial patients with the baseline PBC
          dataset already shipped in TabArena v0.2, but adds 1-year repeated-visit clinical/lab trajectories
          (`last`, `min`, `max`, `delta`) at a day-365 landmark (surfaced in the record's review because the
          upstream record carries a human `Duplicate` marker).
        - Dropped: `patient_id`, `cohort`, constant `landmark_days` (365.0), `event_time`, `event_indicator`,
          `event_indicator_composite`, redundant `trt` (duplicates `treatment_arm`), `mort_5yr_post_landmark`, and
          `censoring_status_*`.
        - Codes decoded: `sex` (Female/Male) and binary target `composite_5yr_post_landmark` (No/Yes).
    """

    target = "composite_5yr_post_landmark"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Murtaugh et al. (Hepatology 1994) evaluated Cox time-dependent survival models without a fixed binary "
            "landmark metric; we use the binary classification fallback roc_auc, matching "
            "cirrhosis_patient_survival_prediction."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw[raw[self.target].notna()].copy()
        df = drop_columns(df, DROP_COLS)
        df[self.target] = df[self.target].astype(int)
        df = decode(
            df,
            {
                "sex": {"f": "Female", "m": "Male"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["treatment_arm", "sex"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        comp = pd.DataFrame(
            {
                "observed_n": [
                    int(raw["mort_5yr_post_landmark"].notna().sum()),
                    int(raw["composite_5yr_post_landmark"].notna().sum()),
                ],
                "censored_n": [
                    int(raw["mort_5yr_post_landmark"].isna().sum()),
                    int(raw["composite_5yr_post_landmark"].isna().sum()),
                ],
                "censored_pct": [
                    round(float(raw["mort_5yr_post_landmark"].isna().mean() * 100), 2),
                    round(float(raw["composite_5yr_post_landmark"].isna().mean() * 100), 2),
                ],
                "events_n": [
                    int(raw["mort_5yr_post_landmark"].sum()),
                    int(raw["composite_5yr_post_landmark"].sum()),
                ],
            },
            index=["death only (transplants censored)", "death or transplant (shipped)"],
        )
        return [
            Decision(
                title="Composite death-or-transplant endpoint aligns with Mayo PBC precedent and cuts censoring to 9.7%",
                why="Counting 20 liver transplants as events instead of censored missing aligns with GLOBE/Mayo PBC practice.",
                evidence=comp,
            )
        ]
