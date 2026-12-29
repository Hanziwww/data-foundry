"""Curated dataset definition for `aids_ddi_ddc_cd4_longitudinal_rct` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL2_AIDS_CD4_LONGITUDINAL"

# Drop identifiers, constant landmark_months, survival/censoring columns, 55.3%-censored 12m mortality target,
# future 12m CD4 targets, redundant binary duplicates of categorical columns, and the seven exact square-root
# duplicates of raw cd4_count_* columns (retaining raw cd4_count_* plus cd4_sqrt_max_6m and cd4_sqrt_mean_6m, which
# have no raw-count counterparts).
DROP_COLS = [
    "patient_id",
    "cohort",
    "landmark_months",
    "os_time_from_lm",
    "os_event",
    "mort_12m_post_lm",
    "censoring_status_12m_post_lm",
    "censoring_status_6m_post_lm",
    "target_cd4_sqrt_12m",
    "target_cd4_count_12m",
    "drug_ddi",
    "sex_female",
    "prev_aids",
    "azt_failure",
    "cd4_sqrt_0m",
    "cd4_sqrt_2m",
    "cd4_sqrt_6m",
    "cd4_sqrt_last_6m",
    "cd4_sqrt_nadir_6m",
    "cd4_sqrt_delta_6m",
    "cd4_sqrt_slope_per_mo_6m",
]


class AidsDdiDdcCd4LongitudinalRct(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an advanced-HIV patient surviving to month 6 of salvage nucleoside therapy die within the next "
            "6 months, judged from baseline status and 0-6 month CD4 trajectory?"
        ),
        use_case=(
            "At the 6-month follow-up landmark during salvage antiretroviral therapy, an HIV clinician estimates "
            "short-term 6-month mortality risk from baseline disease stage, assigned regimen, and longitudinal CD4 "
            "trajectory."
        ),
        row=(
            "One advanced-HIV patient from the CPCRA 002 ddI vs ddC trial (1990-1992) surviving to month 6 with "
            "known 6-month post-landmark survival status (402 of 403 landmark survivors; 1 censored dropped)."
        ),
        predicted="All-cause mortality within 6 months after the 6-month landmark (84 of 402 patients, 20.9%).",
        known=(
            "Assigned nucleoside regimen (ddI or ddC), sex, prior AIDS-defining opportunistic infection, AZT failure "
            "vs intolerance, visit count and timing up to month 6, and 0-6 month CD4 cell-count trajectory summaries."
        ),
        split=(
            "Random patients stratified by 6-month post-landmark mortality, standing in for newly enrolled patients "
            "of the same trial because enrollment dates and clinics are omitted."
        ),
        changes=(
            "We re-target from BioGAPs' 55.3%-censored 12-month post-landmark horizon to the 6-month post-landmark "
            "horizon (0.25% censoring, 402 patients), and drop redundant binary and square-root CD4 duplicates."
        ),
        fit="approximate",
        fit_reason=(
            "All predictors are observed by the 6-month landmark and censoring at 6 months post-landmark is 0.25%. "
            "Fit is approximate because 1990-1992 ddI/ddC nucleoside monotherapy is obsolete and the feature space "
            "centers primarily on one longitudinal biomarker (CD4)."
        ),
    )

    unique_name = "aids_ddi_ddc_cd4_longitudinal_rct"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=JM",
            license="GPL-2/GPL-3 (CRAN JM package `aids` dataset)",
            year="1996",
            bibtex=r"""
                @article{goldman1996comparison,
                  title={Response of {CD4} lymphocytes and clinical consequences of treatment using {ddI} or {ddC} in patients with advanced {HIV} infection},
                  author={Goldman, Anne I and Carlin, Bradley P and Crane, Lawrence R and Launer, Cynthia and Korvick, Joyce A and Deyton, Lawrence and Abrams, Donald I},
                  journal={Journal of Acquired Immune Deficiency Syndromes and Human Retrovirology},
                  volume={11},
                  number={5},
                  pages={473--482},
                  year={1996},
                  doi={10.1097/00042560-199604150-00004}
                }
                @article{abrams1994comparative,
                  title={A comparative trial of didanosine or zalcitabine after treatment with zidovudine in patients with human immunodeficiency virus infection},
                  author={Abrams, Donald I and Goldman, Anne I and Launer, Cynthia and Korvick, Joyce A and Neaton, James D and Crane, Lawrence R and Grodesky, Michael and Wakefield, Steven and Muth, Katherine and Kornegay, Sandra and others},
                  journal={New England Journal of Medicine},
                  volume={330},
                  number={10},
                  pages={657--662},
                  year={1994},
                  doi={10.1056/NEJM199403103301001}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled across 1990-1992 in CPCRA 002, but the public CRAN JM release omits enrollment dates
        and clinic identifiers, so neither temporal nor clinic-grouped splits can be built; a dated release would
        permit forward windows.
        """,
    )
    download_description = """
        Original open dataset shipped as `JM::aids` on CRAN (https://cran.r-project.org/package=JM).
        For this BioGAPs curation, `cl2_aids_cd4_longitudinal.parquet`
        (SHA-256 9d7392c3e954888e0b220265f2b3822214b6a152f0a8037f1f1ef8585d5da7e1) is linked zero-copy into
        local-data-warehouse/aids_ddi_ddc_cd4_longitudinal_rct/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_aids_cd4_longitudinal.parquet` (403 landmark survivors x 39 columns), the 6-month
        landmark table derived from CRAN `JM::aids` (CPCRA 002, Abrams et al. NEJM 1994; Goldman et al. 1996).

        - Horizon re-targeting to eliminate 55.3% censoring bias: BioGAPs' primary `mort_12m_post_lm` is missing
          for 223 of 403 patients (55.33%) because max post-landmark follow-up is 15.4 months, inflating complete-case
          mortality to 67.8% (122/180). We target `mort_6m_post_lm` instead: only 1 of 403 patients (0.25%) is
          censored before 6 months post-landmark and dropped, leaving 402 complete cases (84 deaths, 20.9%).
        - Dropped: `patient_id`, `cohort`, constant `landmark_months` (6.0), `os_time_from_lm`, `os_event`,
          `mort_12m_post_lm`, `censoring_status_*`, future 12-month CD4 targets (`target_cd4_sqrt_12m`,
          `target_cd4_count_12m`), redundant binary copies (`drug_ddi`, `sex_female`, `prev_aids`, `azt_failure`),
          and seven exact square-root copies (`cd4_sqrt_0m/2m/6m/last_6m/nadir_6m/delta_6m/slope_per_mo_6m`) while
          keeping `cd4_count_*` plus `cd4_sqrt_max_6m` and `cd4_sqrt_mean_6m` (which lack raw-count counterparts).
        - Target `mort_6m_post_lm` decoded to No/Yes.
    """

    target = "mort_6m_post_lm"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Abrams et al. (NEJM 1994), Goldman et al. (1996), and the JM package analyze survival and joint "
            "longitudinal models without a fixed binary landmark metric; we use the binary fallback roc_auc."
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
                "has_2m_visit": {0.0: "No", 1.0: "Yes"},
                "has_6m_visit": {0.0: "No", 1.0: "Yes"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(
            categorical=["treatment_arm", "gender", "prev_oi", "azt_status", "has_2m_visit", "has_6m_visit"]
        )

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        comp = pd.DataFrame(
            {
                "observed_n": [int(raw["mort_12m_post_lm"].notna().sum()), int(raw["mort_6m_post_lm"].notna().sum())],
                "censored_n": [int(raw["mort_12m_post_lm"].isna().sum()), int(raw["mort_6m_post_lm"].isna().sum())],
                "censored_pct": [
                    round(float(raw["mort_12m_post_lm"].isna().mean() * 100), 2),
                    round(float(raw["mort_6m_post_lm"].isna().mean() * 100), 2),
                ],
                "deaths_n": [int(raw["mort_12m_post_lm"].sum()), int(raw["mort_6m_post_lm"].sum())],
            },
            index=["12m post-landmark (BioGAPs primary)", "6m post-landmark (shipped)"],
        )
        return [
            Decision(
                title="Re-targeted from 12m (55.3% censored) to 6m post-landmark (0.25% censored)",
                why=(
                    "Maximum post-landmark follow-up is 15.4 months, causing 55.3% early censoring at 12 months; "
                    "re-targeting to 6 months post-landmark retains 402 of 403 patients with 84 deaths."
                ),
                evidence=comp,
            )
        ]
