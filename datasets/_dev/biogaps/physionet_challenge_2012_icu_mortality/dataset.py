"""Curated dataset definition for `physionet_challenge_2012_icu_mortality` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL1_CHALLENGE_2012"
GHOST_COLS = ["_count", "_last", "_max", "_mean", "_min"]
CONSTANT_COLS = [
    "cohort",
    "max_observation_hour",
    "mechvent_last",
    "mechvent_max",
    "mechvent_mean",
    "mechvent_min",
]
DROP_META_COLS = ["record_id", "source_set"]

CODE_LABELS = {
    "gender": {0.0: "Female", 1.0: "Male"},
    "icutype": {
        1.0: "Coronary Care Unit",
        2.0: "Cardiac Surgery Recovery Unit",
        3.0: "Medical ICU",
        4.0: "Surgical ICU",
    },
}


class PhysionetChallenge2012IcuMortality(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will an adult ICU patient die in hospital, judged from the first 24 hours of vital signs and labs?",
        use_case=(
            "At hour 24 of an intensive-care stay, an ICU clinician estimates patient-specific risk of in-hospital "
            "mortality from demographics, ICU type, and first-24-hour vital and laboratory summaries to prioritize "
            "escalation and family counseling."
        ),
        row=(
            "One adult initial ICU stay from the PhysioNet/Computing in Cardiology Challenge 2012 (MIMIC-II v2.6, "
            "Beth Israel Deaconess Medical Center), across sets A, B, and C (11,825 stays)."
        ),
        predicted="Whether the patient died before hospital discharge (1,705 of 11,825 stays, 14.4%).",
        known=(
            "Age, sex, height, ICU unit type, mechanical ventilation count, and count, last, min, max, and mean "
            "summaries of 36 vital signs and laboratory tests over the first 24 hours."
        ),
        split=(
            "Random stays stratified by mortality, standing in for later patients at the same hospital because "
            "calendar admission dates were stripped from the public release."
        ),
        changes=(
            "We start from the 24-hour BioGAPs summary table, drop five unnamed parser-artifact columns present only "
            "in set C, drop constant mechanical-ventilation summary columns, and blank physiologically impossible "
            "pH, temperature, height, weight, and zero-vital outliers."
        ),
        fit="approximate",
        fit_reason=(
            "Every feature is summarized strictly within the first 24 hours before discharge or death, matching an "
            "early-ICU landmark. The source challenge used a 48-hour window, calendar dates are unavailable, and "
            "MIMIC-II reflects 2001-2008 single-center ICU care."
        ),
    )

    unique_name = "physionet_challenge_2012_icu_mortality"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://physionet.org/content/challenge-2012/1.0.0/",
            license="ODC-BY 1.0 (Open Data Commons Attribution License v1.0)",
            year="2012",
            bibtex=r"""
                @inproceedings{silva2012predicting,
                  title={Predicting in-hospital mortality of {ICU} patients: The {PhysioNet/Computing} in {Cardiology} {Challenge} 2012},
                  author={Silva, Ikaro and Moody, George and Scott, Daniel J and Celi, Leo A and Mark, Roger G},
                  booktitle={Computing in Cardiology},
                  volume={39},
                  pages={245--248},
                  year={2012}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were admitted over time to one hospital (MIMIC-II, Beth Israel Deaconess Medical Center, 2001-2008),
        but the public Challenge 2012 release strips all calendar dates and divides stays randomly across sets A, B,
        and C, so no temporal windows can be constructed; a dated release would allow forward calendar splits.
        """,
    )
    download_description = """
        Original PhysioNet Challenge 2012 files (ODC-BY 1.0) are openly hosted at:
        https://physionet.org/content/challenge-2012/1.0.0/
        For this BioGAPs curation, the 24-hour landmark summary parquet `cl1_challenge_2012_24h.parquet`
        (SHA-256 7f8ca981f47476660cd26f69be340bc0bc90577287c677b22f3e74206133e003) is linked zero-copy into
        local-data-warehouse/physionet_challenge_2012_icu_mortality/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with the BioGAPs Tier-A 24-hour landmark table `cl1_challenge_2012_24h.parquet` (11,825 stays x 199
        columns), derived from PhysioNet/CinC Challenge 2012 sets A, B, and C (Silva et al. 2012; MIMIC-II v2.6).

        - Prediction point: hour 24 of the initial adult ICU stay. Post-stay outcome columns from the raw PhysioNet
          outcome files (SAPS-I, SOFA, length of stay, survival days) are already absent.
        - Parser-artifact columns dropped: five unnamed columns (`_count`, `_last`, `_max`, `_mean`, `_min`) are
          100% missing in sets A and B and 32.7% non-null only in set C, where `_mean` correlates r=0.9987 with
          `albumin_mean` (class/set recording artifact; dropped).
        - Constant and metadata columns dropped: `mechvent_last`, `mechvent_max`, `mechvent_mean`, and `mechvent_min`
          are constant 1.0 whenever non-missing (mechanical ventilation is recorded only when active; `mechvent_count`
          preserves ventilation status and frequency). Also dropped: `record_id`, `source_set`, `cohort`, and
          `max_observation_hour` (constant 24.0).
        - Recording outliers cleaned to missing: arterial pH outside [6.0, 8.0] (raw values up to 735 and down to 0),
          height outside [100, 230] cm (raw values 1.8 to 462), temperature below 25 C (111 stays down to 0 C),
          weight <= 0 kg (7 stays), and zero minimums on heart rate, MAP, SaO2, or arterial blood pressure.
        - High natural missingness (~32% of cells) reflects clinical ordering patterns (e.g., troponin, cholesterol,
          bilirubin not ordered for every stay) and is preserved without global imputation.
        - Codes decoded: `gender` (Female/Male) and `icutype` (four PhysioNet ICU care units); binary target
          `in_hospital_death` decoded to No/Yes.
    """

    target = "in_hospital_death"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The PhysioNet Challenge 2012 scored two separate events (Event 1 min(Se, +P) on hard labels without a "
            "fixed threshold and Event 2 Hosmer-Lemeshow calibration H). Because no single threshold-free "
            "discrimination-or-proper metric was fixed, we use the binary fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        df = drop_columns(df, [*GHOST_COLS, *CONSTANT_COLS, *DROP_META_COLS])

        # Clean physiologically impossible PhysioNet recording artifacts
        for col in [c for c in df.columns if c.startswith("ph_") and not c.endswith("_count")]:
            df[col] = df[col].mask((df[col] < 6.0) | (df[col] > 8.0))
        if "height" in df.columns:
            df["height"] = df["height"].mask((df["height"] < 100.0) | (df["height"] > 230.0))
        for col in [c for c in df.columns if c.startswith("temp_") and not c.endswith("_count")]:
            df[col] = df[col].mask((df[col] < 25.0) | (df[col] > 44.0))
        for col in [c for c in df.columns if c.startswith("weight_") and not c.endswith("_count")]:
            df[col] = df[col].mask(df[col] <= 0.0)
        for prefix in ("hr_", "map_", "sao2_", "sysabp_", "diasabp_", "nisysabp_", "nidiasabp_", "nimap_"):
            for col in [c for c in df.columns if c.startswith(prefix) and not c.endswith("_count")]:
                df[col] = df[col].mask(df[col] <= 0.0)

        # Decode gender, icutype, and binary target
        df = decode(df, {**CODE_LABELS, self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["gender", "icutype"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        ghost_presence = pd.DataFrame(
            {
                "set-a non-null": [int(raw.loc[raw["source_set"] == "set-a", c].notna().sum()) for c in GHOST_COLS],
                "set-b non-null": [int(raw.loc[raw["source_set"] == "set-b", c].notna().sum()) for c in GHOST_COLS],
                "set-c non-null": [int(raw.loc[raw["source_set"] == "set-c", c].notna().sum()) for c in GHOST_COLS],
            },
            index=GHOST_COLS,
        )
        return [
            Decision(
                title="Unnamed set-C ghost columns dropped",
                why=(
                    "Five unnamed columns (_count to _min) appear exclusively in set-c (32.7% non-null, r=0.9987 "
                    "with albumin_mean) and are 100% missing in set-a and set-b, representing an upstream parser bug."
                ),
                evidence=ghost_presence,
            )
        ]
