"""Curated dataset definition for `amlcg_splicing_psi_gse146173` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "PARKED_SPLICING_AMLCG_GSE146173"
BINARY_MAP = {0: "No", 1: "Yes"}
SURVIVAL_AND_LEAK_DROP = (
    "sample_id",
    "patient_id",
    "dataset_id",
    "study",
    "os_days",
    "os_event",
    "efs_days",
    "efs_event",
    "rfs_days",
    "rfs_event",
    "os_24m_event",
    "censoring_status_os_12m",
    "censoring_status_os_24m",
)
CATEGORICAL_COLS = (
    "diagnosis",
    "sex",
    "eln2017",
    "mrc_risk",
    "splicing_factor_mutated",
    "srsf2_mut",
    "u2af1_mut",
    "sf3b1_mut",
    "npm1_mut",
    "tp53_mut",
)
MUTATION_FLAG_COLS = (
    "splicing_factor_mutated",
    "srsf2_mut",
    "u2af1_mut",
    "sf3b1_mut",
    "npm1_mut",
    "tp53_mut",
)


class AmlcgSplicingPsiGse146173(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will an acute myeloid leukemia patient die within 12 months based on baseline RNA splicing and clinical risk?",
        use_case=(
            "A hematology-oncology team uses baseline tumour RNA alternative-splicing percent-spliced-in (PSI) "
            "profiles alongside standard cytogenetic/molecular risk factors (ELN 2017, MRC, age, mutations) to "
            "estimate 12-month mortality risk and guide intensive induction or transplant decisions."
        ),
        row=(
            "One adult acute myeloid leukemia (AML) patient with known 12-month overall survival outcome (235 unique "
            "patients from German AMLCG-2008 and AMLCG-1999 trials after dropping 5 early-censored patients)."
        ),
        predicted="Whether the patient died within 12 months of trial entry (`Yes`) versus survived past 12 months (`No`).",
        known=(
            "Up to 80,984 LeafCutter RNA alternative-splicing PSI values (in [0, 1], with 13.5% natural junction "
            "missingness) plus 10 baseline clinical and somatic-mutation covariates (`age_years`, `sex`, `diagnosis`, "
            "`eln2017`, `mrc_risk`, and splicing/AML gene mutation indicators)."
        ),
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 235 unique patients (~28 deaths per test fold; "
            "no enrollment calendar dates ship in GEO)."
        ),
        changes=(
            "Projected native survival to fixed-horizon 12-month mortality (`os_12m_event`), dropped 5 early-censored "
            "patients (<NA>), stripped all follow-up/survival columns and the resistant-enriched `study` trial "
            "indicator, converted literal `'NA'` strings in `eln2017`/`mrc_risk` to missing, and dropped constant PSI "
            "junctions."
        ),
        fit="approximate",
        fit_reason=(
            "Projects native time-to-event survival to a fixed 12-month binary horizon (2.08% early censoring dropped "
            "under BIO-CENS) and pools unselected AMLCG-2008 patients (27.5% 12-month mortality) with 35 resistant-"
            "disease patients from AMLCG-1999 (85.7% 12-month mortality)."
        ),
    )

    unique_name = "amlcg_splicing_psi_gse146173"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE146173",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2020",
            bibtex="""
                @article{bamopoulos2020clinical,
                  title={Clinical presentation and differential splicing of SRSF2, U2AF1 and SF3B1 mutations in patients with acute myeloid leukemia},
                  author={Bamopoulos, Stefanos A and Batcha, Aarif M N and Jurinovic, Vindi and
                          Rothenberg-Thurley, Maja and Janke, Hanna and Ksienzyk, Bianka and
                          Philippou-Massier, Julia and Graf, Alexander and Krebs, Stefan and Blum, Helmut and others},
                  journal={Leukemia},
                  volume={34},
                  number={10},
                  pages={2621--2634},
                  year={2020},
                  doi={10.1038/s41375-020-0839-4}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were accrued across two German AMLCG trials without per-patient enrollment dates in GEO GSE146173;
        each row is a unique patient, and two trials (one specifically enriched for resistant disease) cannot form a
        valid grouped CV split.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`parked_splicing_amlcg_gse146173.parquet`, 72 MB, SHA-256
        `5cfbc972bf42...`) derived from NCBI GEO GSE146173 (Bamopoulos et al. 2020, *Leukemia*; open LeafCutter PSI
        cohort transparently substituting for dbGaP-controlled BeatAML). Link zero-copy into
        `local-data-warehouse/amlcg_splicing_psi_gse146173/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `PARKED_SPLICING_AMLCG_GSE146173` (240 adult AML patients x 80,984 LeafCutter
        RNA alternative-splicing PSI values in `[0, 1]` with 13.49% natural junction missingness, plus baseline
        clinical/mutation covariates and time-to-event survival endpoints).

        - Fixed-horizon survival projection (`BIO-CENS`, LEAK-23, CLEAN-15): Data Foundry v2 natively supports
          fixed-horizon binary outcomes; we target 12-month overall mortality (`os_12m_event`). Only 5 of 240 patients
          (2.08%) were censored prior to 12 months (`os_12m_event` NaN) and are dropped (never coded `No`), leaving
          analytic `n = 235` (85 deaths `Yes` [36.2%] vs 150 alive past 12 months `No`). Calendar enrollment dates are
          absent from GEO (so BIO-CENS Step 0 cannot be run separately, though 2.08% total censoring minimizes
          LEAK-24/SPLIT-9 distortion). Native time-to-event survival is documented in `_nonstandard_methyl_cfdna.md`.
        - Strict survival-leak removal (LEAK-10, LEAK-41): dropped ALL follow-up, censoring, and competing/longer-horizon
          outcome columns (`os_days`, `os_event`, `efs_days`, `efs_event`, `rfs_days`, `rfs_event`, `os_24m_event`,
          `censoring_status_os_12m`, `censoring_status_os_24m`), plus identifiers (`sample_id`, `patient_id`,
          `dataset_id`).
        - Critical trial-enrichment column dropped (LEAK-13, Selection Bias): GEO `overall_design` states the
          `AMLCG-1999` subset specifically enrolled resistant-disease patients — verified as 30/35 (85.7%) 12-month
          mortality in `AMLCG-1999` vs 55/200 (27.5%) in unselected `AMLCG-2008`. `study` is dropped so models cannot
          exploit outcome-based trial enrollment; pooling vs `AMLCG-2008`-only is surfaced explicitly in Review.
        - Baseline covariates cleaned: literal `'NA'` strings (8 rows each) in `eln2017` and `mrc_risk` are converted
          to proper missing `<NA>`; baseline mutation indicators (`splicing_factor_mutated`, `srsf2_mut`, `u2af1_mut`,
          `sf3b1_mut`, `npm1_mut`, `tp53_mut`), `age_years`, `sex`, and `diagnosis` are retained alongside all
          non-constant/non-all-NaN PSI features (CLEAN-2, CLEAN-5, CLEAN-22).
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`): 235 unique patients without calendar
        enrollment dates. Each test fold holds 28-29 deaths and 50 survivors. The two trial labels (`AMLCG-2008` n=200,
        `AMLCG-1999` n=35) are too few for grouped CV (SPLIT-33) and differ by resistant-disease selection criteria.
    """

    target = "os_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Bamopoulos et al. (2020) analyze overall and relapse-free survival via Kaplan-Meier and Cox regression "
            "without naming a fixed-horizon binary classification metric (MET-1, MET-8, BIO-MET, BIO-CENS); the binary "
            "fallback `roc_auc` evaluates 12-month mortality risk discrimination."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "2 adjacent LeafCutter intron pairs in 2-intron clusters (`cl6682` chr14 and `cl24565` chr4) share exact "
            "identical PSI vectors across n=235 patients; all non-constant splice junctions are preserved (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"]
        assert df["patient_id"].is_unique, "Expected one RNA-seq sample per unique AML patient"
        df = df[df["os_12m_event"].notna()].copy()
        assert len(df) == 235, f"Expected 235 uncensored 12m rows, got {len(df)}"
        df["os_12m_event"] = df["os_12m_event"].astype(int)
        df = df.drop(columns=[c for c in SURVIVAL_AND_LEAK_DROP if c in df.columns])
        for col in ("eln2017", "mrc_risk"):
            df[col] = df[col].replace("NA", pd.NA)
        # Normalize case in eln2017 / mrc_risk ("favorable" -> "Favorable")
        for col in ("eln2017", "mrc_risk"):
            df[col] = df[col].replace({"favorable": "Favorable"})
        # Decode binary somatic mutation yes/no flags to categorical No/Yes (CLEAN-14)
        for col in MUTATION_FLAG_COLS:
            df[col] = df[col].astype(int).map(BINARY_MAP)
        # Drop any all-NaN or constant numeric columns created after dropping 5 censored rows (CLEAN-5)
        num_cols = [c for c in df.columns if c not in (*CATEGORICAL_COLS, "os_12m_event")]
        arr = df[num_cols].to_numpy(dtype=np.float32, copy=False)
        with np.errstate(all="ignore"):
            cmin = np.nanmin(arr, axis=0)
            cmax = np.nanmax(arr, axis=0)
        all_nan = np.isnan(cmin)
        const = (~all_nan) & (cmin == cmax)
        drop_bad = [c for c, bad in zip(num_cols, all_nan | const, strict=True) if bad]
        if drop_bad:
            df = df.drop(columns=drop_bad)
        df = decode(df, {"os_12m_event": BINARY_MAP})
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=list(CATEGORICAL_COLS))

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        study_tbl = pd.crosstab(
            raw_df["study"],
            raw_df["os_12m_event"].fillna(-1).astype(int),
            margins=True,
        )
        cens_tbl = (
            raw_df["censoring_status_os_12m"].value_counts().rename_axis("censoring_status_os_12m").to_frame("rows")
        )
        return [
            Decision(
                title="Dropped 5 early-censored rows under BIO-CENS fixed-horizon projection",
                why=(
                    "Patients censored before 12 months (`os_12m_event` NaN, 2.08%) have unknown 12-month survival "
                    "status and must be dropped rather than coded alive (LEAK-23, CLEAN-15); all survival durations "
                    "and competing event indicators are removed (LEAK-10, LEAK-41)."
                ),
                evidence=cens_tbl,
            ),
            Decision(
                title="Dropped resistant-disease trial indicator `study`",
                why=(
                    "`AMLCG-1999` specifically enrolled resistant-disease patients (85.7% 12-month mortality vs 27.5% "
                    "in unselected `AMLCG-2008`); keeping `study` leaks trial-based outcome selection (LEAK-13)."
                ),
                evidence=study_tbl,
            ),
        ]
