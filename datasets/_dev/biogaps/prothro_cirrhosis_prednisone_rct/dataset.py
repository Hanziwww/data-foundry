"""Curated dataset definition for `prothro_cirrhosis_prednisone_rct` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL"

# Drop identifiers, constant landmark_years, survival/censoring cols, all 5 future post-landmark prothrombin targets,
# redundant binary treat_prednisone, and exact duplicate column visit_span_lm (equals last_visit_time_lm on 395/395).
DROP_COLS = [
    "patient_id",
    "cohort",
    "landmark_years",
    "os_time_from_lm",
    "os_event",
    "censoring_status_2yr_post_lm",
    "target_pro_next_post_lm",
    "target_pro_mean_post_lm",
    "target_pro_delta_post_lm",
    "target_pro_slope_post_lm",
    "target_pro_decline_ge10_post_lm",
    "treat_prednisone",
    "visit_span_lm",
]


class ProthroCirrhosisPrednisoneRct(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a cirrhosis patient surviving to 6 months in the CSL-1 prednisone trial die within the next "
            "2 years, judged from treatment arm and 6-month prothrombin trajectory?"
        ),
        use_case=(
            "At the 6-month landmark during liver cirrhosis follow-up, a hepatologist estimates 2-year mortality "
            "risk from treatment allocation and repeated prothrombin index measurements."
        ),
        row=(
            "One biopsy-proven cirrhosis patient from the Copenhagen Study Group (CSL-1, 1962-1974) surviving to "
            "0.5 years with known 2-year post-landmark survival status (350 of 395 survivors; 45 censored dropped)."
        ),
        predicted="All-cause death within 2 years after the 0.5-year landmark (102 of 350 patients, 29.1%).",
        known=(
            "Randomized treatment arm (prednisone vs placebo), number and timing of visits up to 0.5 years, and "
            "summary statistics of the 0-0.5 year prothrombin index trajectory."
        ),
        split=(
            "Random patients stratified by 2-year mortality, standing in for newly enrolled patients of the same "
            "trial because enrollment dates and hospital identifiers are omitted."
        ),
        changes=(
            "We drop 45 early-censored rows (11.4%), drop all five future post-landmark prothrombin targets, drop "
            "the exact duplicate column visit_span_lm, and drop redundant binary treat_prednisone."
        ),
        fit="approximate",
        fit_reason=(
            "All inputs precede the 0.5-year landmark, but 1962-1974 prednisone therapy is obsolete, predictors "
            "derive almost entirely from a single biomarker (prothrombin index), and 11.4% early-censored patients "
            "are dropped without IPCW."
        ),
    )

    unique_name = "prothro_cirrhosis_prednisone_rct"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://cran.r-project.org/package=JM",
            license="GPL-2/GPL-3 (CRAN JM package `prothro` dataset)",
            year="1993",
            bibtex=r"""
                @book{andersen1993statistical,
                  title={Statistical Models Based on Counting Processes},
                  author={Andersen, Per Kragh and Borgan, {\O}rnulf and Gill, Richard D and Keiding, Niels},
                  year={1993},
                  publisher={Springer},
                  doi={10.1007/978-1-4612-4348-9}
                }
                @article{christensen1985beneficial,
                  title={Beneficial effect of prednisone in a subgroup of patients with cirrhosis},
                  author={Christensen, Erik and Schlichting, Poul and Andersen, Per Kragh and Fauerholdt, Lis and Schou, Geert and Pedersen, B V and Juhl, E and Poulsen, H and Tygstrup, N},
                  journal={Gastroenterology},
                  volume={89},
                  number={5},
                  pages={1084--1091},
                  year={1985},
                  doi={10.1016/0016-5085(85)90328-2}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled across 1962-1974 in Copenhagen hospitals (CSL-1), but the public CRAN JM release omits
        enrollment dates and hospital identifiers, preventing temporal or site-grouped splits; a dated release would
        permit forward windows.
        """,
    )
    download_description = """
        Original open dataset shipped as `JM::prothro` on CRAN (https://cran.r-project.org/package=JM).
        For this BioGAPs curation, `cl2_prothro_cirrhosis_longitudinal.parquet`
        (SHA-256 97a872094462da75d721c39a9aa6e4c145f8154e3d7f63872e711d6b999a1e18) is linked zero-copy into
        local-data-warehouse/prothro_cirrhosis_prednisone_rct/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_prothro_cirrhosis_longitudinal.parquet` (395 landmark survivors x 27 columns), derived
        from CRAN `JM::prothro` (CSL-1 trial, Christensen et al. 1985; Andersen et al. 1993).

        - Fixed-horizon censoring hygiene: we predict `mort_2yr_post_lm` (death within 2 years after the 0.5-year
          landmark) and drop 45 early-censored rows (11.39%), leaving 350 complete cases (102 deaths, 29.1%).
        - Duplicate column bug fixed: `visit_span_lm` equals `last_visit_time_lm` identically on all 395 rows
          (baseline visit is at time 0) and is dropped.
        - Dropped: `patient_id`, `cohort`, constant `landmark_years` (0.5), `os_time_from_lm`, `os_event`,
          `censoring_status_2yr_post_lm`, all five future post-landmark targets (`target_pro_*_post_lm`), and
          redundant binary `treat_prednisone` (duplicates `treatment_arm`).
        - Note: all laboratory features summarize one single biomarker (prothrombin index), so single-feature
          strength is explicitly audited in task probes.
        - Codes decoded: `pro_lt60_any_lm` (No/Yes) and binary target `mort_2yr_post_lm` (No/Yes).
    """

    target = "mort_2yr_post_lm"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Andersen et al. (1993) and the JM package evaluate counting-process survival models without a fixed "
            "binary landmark metric; we use the binary classification fallback roc_auc."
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
                "pro_lt60_any_lm": {0.0: "No", 1.0: "Yes"},
                self.target: {0: "No", 1: "Yes"},
            },
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["treatment_arm", "pro_lt60_any_lm"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        dup_eq = int((raw["last_visit_time_lm"] == raw["visit_span_lm"]).sum())
        tbl = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int(raw[self.target].isna().sum()),
                    len(df),
                    dup_eq,
                ]
            },
            index=[
                "raw 0.5yr survivors",
                "dropped early-censored (<2yr post-lm)",
                "analytic cohort",
                "rows where visit_span_lm == last_visit_time_lm",
            ],
        )
        return [
            Decision(
                title="Early censoring (11.4%) and exact duplicate column visit_span_lm resolved",
                why="45 early-censored patients are dropped and visit_span_lm (100% identical to last_visit_time_lm) is removed.",
                evidence=tbl,
            )
        ]
