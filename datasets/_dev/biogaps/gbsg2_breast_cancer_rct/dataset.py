"""Curated dataset definition for `gbsg2_breast_cancer_rct` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL2_GBSG2_TRIAL"
TWO_YEARS_DAYS = 2.0 * 365.25

# Drop identifiers, survival/censoring columns, BioGAPs' heavily censored 5-year column (40.8% NaN), and redundant size_bin
DROP_COLS = [
    "patient_id",
    "cohort",
    "event_time",
    "event_indicator",
    "rfs_5yr",
    "censoring_status_rfs_5yr",
    "size_bin",
]


class Gbsg2BreastCancerRct(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a node-positive primary breast cancer patient relapse or die within 2 years of surgery, judged "
            "from pathology, hormone receptors, and hormonal therapy?"
        ),
        use_case=(
            "After primary surgery for node-positive breast cancer, an oncologist estimates 2-year recurrence risk "
            "from tumor size, grade, lymph nodes, hormone receptors, and hormonal therapy to guide adjuvant follow-up."
        ),
        row=(
            "One node-positive primary breast cancer patient from the German Breast Cancer Study Group 2 trial "
            "(1984-1989) with known 2-year recurrence-free survival status (623 of 686 patients; 63 censored dropped)."
        ),
        predicted="Breast cancer recurrence or death within 2 years of surgery (165 of 623 patients, 26.5%).",
        known=(
            "Age, menopausal status, continuous tumor size in millimeters, histologic grade, positive lymph node "
            "count, estrogen and progesterone receptor levels, and randomized hormonal therapy indicator."
        ),
        split=(
            "Random patients stratified by 2-year outcome, standing in for newly enrolled German trial patients "
            "because recruitment dates and center identifiers are omitted."
        ),
        changes=(
            "We construct a 2-year recurrence-free horizon (9.2% censoring, 623 patients) instead of the 5-year "
            "horizon (40.8% censoring, 406 patients), drop early-censored rows, and drop redundant size_bin."
        ),
        fit="approximate",
        fit_reason=(
            "All predictors are baseline trial covariates and the 2-year horizon keeps censoring below 10%. Fit is "
            "approximate because 1984-1989 CMF/tamoxifen therapy is outdated, hormonal therapy is an allocated "
            "treatment, and 9.2% censored patients are dropped without IPCW."
        ),
    )

    unique_name = "gbsg2_breast_cancer_rct"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=survival",
            license="LGPL (>= 2) (CRAN survival::gbsg / TH.data::GBSG2)",
            year="1994",
            bibtex=r"""
                @article{schumacher1994randomized,
                  title={Randomized 2 x 2 trial evaluating hormonal treatment and the duration of chemotherapy in node-positive breast cancer patients. {German Breast Cancer Study Group}},
                  author={Schumacher, M and Bastert, G and Bojar, H and H{\"u}bner, K and Olschewski, M and Sauerbrei, W and Schmoor, C and Beyerle, C and Neumann, R L and Rauschecker, H F},
                  journal={Journal of Clinical Oncology},
                  volume={12},
                  number={10},
                  pages={2086--2093},
                  year={1994},
                  doi={10.1200/JCO.1994.12.10.2086}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled across 1984-1989 in German clinics, but the public GBSG2 release omits recruitment
        dates and hospital identifiers, so neither temporal windows nor center-grouped splits can be constructed; a
        dated release would allow forward windows.
        """,
    )
    download_description = """
        Original open dataset shipped as `survival::gbsg` on CRAN (https://cran.r-project.org/package=survival).
        For this BioGAPs curation, `cl2_gbsg2_trial.parquet`
        (SHA-256 7742c2a3a58c3db96678958a1cc775a4e9663c78d1c881cf35ec9c18a2132e3) is linked zero-copy into
        local-data-warehouse/gbsg2_breast_cancer_rct/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_gbsg2_trial.parquet` (686 patients x 15 columns), derived from CRAN `survival::gbsg`
        (Schumacher et al., JCO 1994; external validation partner of `rotterdam_breast_cancer`).

        - Horizon selection to avoid severe censoring distortion: BioGAPs' precomputed 5-year horizon (`rfs_5yr`)
          suffers 40.82% early censoring (280 of 686 patients), shrinking N to 406 and inflating the complete-case
          failure rate to 70.2% vs ~49% Kaplan-Meier. Using `event_time` and `event_indicator` directly, we define
          2-year recurrence-free survival (`rfs_2yr`, event by day 730.5): only 63 of 686 patients (9.18%) are
          censored before 2 years and dropped, leaving 623 complete cases (165 events, 26.5%). Surfaced in the
          record's review against the 5-year BioGAPs default.
        - Dropped: `patient_id`, `cohort`, `event_time`, `event_indicator`, `rfs_5yr`, `censoring_status_rfs_5yr`,
          and `size_bin` (exact coarsening of continuous `tumor_size_mm`).
        - Codes decoded: `meno` (Premenopausal/Postmenopausal), `hormon` (No/Yes), and binary target `rfs_2yr`
          (No/Yes). `grade` (1, 2, 3) stays numeric as an integer clinical grade score.
    """

    target = "rfs_2yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Schumacher et al. (JCO 1994) and Royston & Altman (2013) evaluated Cox survival models without a fixed "
            "binary horizon metric; we use the binary classification fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        event_2yr = (df["event_indicator"] == 1) & (df["event_time"] <= TWO_YEARS_DAYS)
        survived_2yr = df["event_time"] >= TWO_YEARS_DAYS
        observed = event_2yr | survived_2yr
        df = df.loc[observed].copy()
        df[self.target] = event_2yr.loc[observed].astype(int)
        df = drop_columns(df, DROP_COLS)
        df = decode(
            df,
            {
                "meno": {0.0: "Premenopausal", 1.0: "Postmenopausal"},
                "hormon": {0.0: "No", 1.0: "Yes"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["meno", "hormon"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        rows = []
        for yr in (2, 3, 4, 5):
            h = yr * 365.25
            ev = (raw["event_indicator"] == 1) & (raw["event_time"] <= h)
            obs = ev | (raw["event_time"] >= h)
            rows.append(
                {
                    "horizon_years": yr,
                    "observed_n": int(obs.sum()),
                    "early_censored_n": int((~obs).sum()),
                    "early_censored_pct": round(float((~obs).mean() * 100), 1),
                    "events_n": int(ev.sum()),
                    "complete_case_event_pct": round(float(ev.sum() / obs.sum() * 100), 1),
                }
            )
        return [
            Decision(
                title="2-year RFS chosen over 5-year RFS to avoid 40.8% censoring attrition",
                why=(
                    "At 5 years, 40.8% of GBSG2 patients are censored early and complete-case failure jumps to 70.2%; "
                    "a 2-year horizon keeps censoring at 9.2% (623 complete cases, 165 events)."
                ),
                evidence=pd.DataFrame(rows).set_index("horizon_years"),
            )
        ]
