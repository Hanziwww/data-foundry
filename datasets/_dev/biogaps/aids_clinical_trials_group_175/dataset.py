"""Curated dataset definition for `aids_clinical_trials_group_175` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL2_ACTG175_HIV_RCT"

# Drop identifiers, survival/censoring columns, post-baseline secondary targets, constant zprior, and redundant encodings
DROP_COLS = [
    "patient_id",
    "cohort",
    "event_time",
    "event_indicator",
    "censoring_status_2yr",
    "target_cd4_change_20w",
    "target_cd8_change_20w",
    "zprior",
    "trt",
    "treat",
    "str2",
]

CODE_LABELS = {
    "gender": {0.0: "Female", 1.0: "Male"},
    "race": {0.0: "White", 1.0: "Non-White"},
    "strat": {
        1.0: "Antiretroviral naive",
        2.0: "1-52 weeks prior ART",
        3.0: ">52 weeks prior ART",
    },
    "symptom": {0.0: "Asymptomatic", 1.0: "Symptomatic"},
}

ORDINAL_LEVELS = {
    "strat": ["Antiretroviral naive", "1-52 weeks prior ART", ">52 weeks prior ART"],
}

BINARY_FLAGS = ["hemo", "homo", "drugs", "oprior", "z30"]


class AidsClinicalTrialsGroup175(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an HIV-infected adult randomized to 1990s nucleoside therapy experience CD4 decline, AIDS "
            "progression, or death within 2 years?"
        ),
        use_case=(
            "At trial enrollment, an HIV clinician estimates 2-year risk of clinical disease progression under an "
            "assigned antiretroviral regimen from baseline CD4/CD8 counts, Karnofsky score, symptoms, and prior "
            "therapy history."
        ),
        row=(
            "One HIV-infected adult with baseline CD4 200-500/mm^3 enrolled in ACTG 175 (1991-1992) with known "
            "2-year outcome status (1,939 of 2,139 patients; 200 early-censored patients dropped)."
        ),
        predicted=(
            "Composite clinical endpoint of >=50% CD4 decline, AIDS-defining event, or death within 2 years "
            "(349 of 1,939 patients, 18.0%)."
        ),
        known=(
            "Assigned nucleoside regimen, age, weight, sex, race, Karnofsky score, baseline CD4 and CD8 counts, "
            "symptomatic status, prior antiretroviral history, and clinical risk indicators."
        ),
        split=(
            "Random patients stratified by 2-year outcome, standing in for newly enrolled patients of the same "
            "trial because enrollment dates and clinical sites are omitted."
        ),
        changes=(
            "We project the survival endpoint onto a fixed 2-year horizon by dropping the 200 patients censored "
            "before 2 years, drop post-baseline 20-week CD4/CD8 targets, drop constant zprior, and remove "
            "redundant arm and stratum encodings."
        ),
        fit="approximate",
        fit_reason=(
            "All predictors are strictly baseline measurements and the fixed 2-year horizon removes follow-up-time "
            "censoring bias. Fit is approximate because 1990s zidovudine/ddI/ddC monotherapy and dual therapy are "
            "clinically obsolete and 9.4% early-censored rows are dropped without IPCW weighting."
        ),
    )

    unique_name = "aids_clinical_trials_group_175"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=speff2trial",
            license="GPL-2/GPL-3 (CRAN speff2trial; UCI 890 copy CC BY 4.0)",
            year="1996",
            bibtex=r"""
                @article{hammer1996trial,
                  title={A trial comparing nucleoside monotherapy with combination therapy in {HIV}-infected adults with {CD4} cell counts from 200 to 500 per cubic millimeter},
                  author={Hammer, Scott M and Katzenstein, David A and Hughes, Michael D and Gundacker, Holly and Schooley, Robert T and Haubrich, Richard H and Henry, W Keith and Lederman, Michael M and Phair, John P and Niu, Manette and others},
                  journal={New England Journal of Medicine},
                  volume={335},
                  number={15},
                  pages={1081--1090},
                  year={1996},
                  doi={10.1056/NEJM199610103351501}
                }
            """,
        ),
        Source(
            role="copy",
            platform="UCI",
            name="UCI 890 (AIDS Clinical Trials Group Study 175)",
            url="https://doi.org/10.24432/C5ZG8F",
            license="CC BY 4.0",
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled across 1991-1992 in ACTG 175, but the public release omits enrollment dates and trial
        site identifiers, so neither temporal nor site-grouped splits can be constructed; a dated release would
        permit forward calendar windows.
        """,
    )
    download_description = """
        Original patient-level table from CRAN `speff2trial` (`ACTG175`) and UCI 890 (DOI 10.24432/C5ZG8F).
        For this BioGAPs curation, `cl2_actg175_hiv_rct.parquet`
        (SHA-256 f494b6f3775830d059988d3a92762c987236a3052b02557bd524a3fd87eb111a) is linked zero-copy into
        local-data-warehouse/aids_clinical_trials_group_175/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_actg175_hiv_rct.parquet` (2,139 patients x 28 columns), derived from ACTG 175 (Hammer
        et al., NEJM 1996; CRAN `speff2trial` / UCI 890).

        - Fixed-horizon censoring hygiene: we predict `event_2yr` (progression or death within 730 days) and drop
          the 200 patients (9.35%) censored event-free before 2 years (unknown outcome, never coded as negative),
          leaving 1,939 complete cases (349 events, 18.0%).
        - Post-baseline leakage removed: BioGAPs already stripped `offtrt`, `cd420`, and `cd820`; we also drop
          `event_time`, `event_indicator`, `censoring_status_2yr`, `target_cd4_change_20w`, and
          `target_cd8_change_20w`.
        - Constant and redundant columns dropped: `zprior` is constant 1.0 across all 2,139 rows; `trt` and `treat`
          duplicate `treatment_arm`; `str2` coarsens `strat`; `patient_id` and `cohort` are identifiers.
        - Codes decoded: `gender`, `race`, `symptom`, `strat` (ordered by prior ART duration), and binary target
          `event_2yr` (No/Yes).
        - Outdated therapy note: 1990s nucleoside monotherapy/dual therapy is obsolete in modern combination ART.
    """

    target = "event_2yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Hammer et al. (NEJM 1996) compared treatment arms by survival analysis and UCI 890 declares no "
            "predictive evaluation metric; we use the binary classification fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw[raw[self.target].notna()].copy()
        df = drop_columns(df, DROP_COLS)
        df[self.target] = df[self.target].astype(int)
        df = decode(df, {**CODE_LABELS, self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = ["treatment_arm", "gender", "race", "symptom", *BINARY_FLAGS]
        return FeatureTypes(categorical=cats, ordinal=ORDINAL_LEVELS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        tbl = raw["censoring_status_2yr"].value_counts().rename("patients").to_frame()
        return [
            Decision(
                title="2-year fixed-horizon projection drops 200 early-censored rows (9.35%)",
                why=(
                    "Patients censored before day 730 have unknown 2-year progression status and are dropped rather "
                    "than mislabelled as event-free."
                ),
                evidence=tbl,
            )
        ]
