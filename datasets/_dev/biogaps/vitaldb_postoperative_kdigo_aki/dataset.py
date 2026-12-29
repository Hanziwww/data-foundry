"""Curated dataset definition for `vitaldb_postoperative_kdigo_aki` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL1_VITALDB_POSTOP_KDIGO_AKI"

# Drop identifiers, secondary KDIGO stage targets, ultra-sparse lmasize (99.88% NaN, only 5 non-null rows), and
# five exact duplicate lab summary columns (identical to their paired panel columns across all 4,045 rows).
DROP_COLS = [
    "case_id",
    "subject_id",
    "cohort",
    "kdigo_aki_stage",
    "kdigo_aki_stage2_3",
    "lmasize",
    "preop_lab_ast_count",
    "preop_lab_ptsec_count",
    "intraop_lab_be_max",
    "intraop_lab_be_min",
    "intraop_lab_sao2_count",
]

CATEGORICAL_COLS = [
    "sex",
    "department",
    "optype",
    "approach",
    "position",
    "ane_type",
    "preop_ecg",
    "preop_pft",
    "emop",
    "preop_htn",
    "preop_dm",
    "cormack",
    "airway",
    "dltubesize",
    "iv1",
    "iv2",
    "aline1",
    "aline2",
    "cline1",
    "cline2",
]


class VitaldbPostoperativeKdigoAki(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will a non-cardiac surgical patient develop postoperative KDIGO acute kidney injury within 7 days, "
            "judged at the end of surgery?"
        ),
        use_case=(
            "At the end of non-cardiac surgery, an anesthesiologist or surgical intensivist flags patients at high "
            "risk of postoperative KDIGO acute kidney injury to initiate nephroprotective bundles, fluid "
            "optimization, nephrotoxin avoidance, and early creatinine monitoring."
        ),
        row=(
            "One unique adult non-cardiac surgical patient at Seoul National University Hospital in VitalDB with "
            "both pre-operative and postoperative creatinine measurements (4,045 unique patients)."
        ),
        predicted=(
            "Postoperative KDIGO acute kidney injury (creatinine rise >=0.3 mg/dL within 48 hours or >=1.5x "
            "baseline within 7 days; 292 of 4,045 patients, 7.2%)."
        ),
        known=(
            "Demographics, ASA physical status, operation and anesthesia details, airway and vascular lines, "
            "pre-operative comorbidities and laboratory panels, and intra-operative blood loss, fluids, "
            "transfusions, vasopressors, and non-renal intra-operative labs."
        ),
        split=(
            "Random patients stratified by AKI outcome, standing in for later surgical patients at the same "
            "hospital because VitalDB omits calendar dates."
        ),
        changes=(
            "We drop secondary KDIGO stage targets, identifiers, and 99.9%-missing LMA size, and set two severe "
            "intra-operative RBC unit-coding outliers (400 and 800 mL entered instead of units) to missing."
        ),
        fit="approximate",
        fit_reason=(
            "All predictors are known at the end of surgery and intra-operative renal labs (creatinine, BUN, eGFR) "
            "are excluded. Fit is approximate because eligibility requires a postoperative creatinine measurement, "
            "excluding low-risk surgeries without post-op lab testing."
        ),
    )

    unique_name = "vitaldb_postoperative_kdigo_aki"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://physionet.org/content/vitaldb/1.0.0/",
            license="CC BY 4.0 (PhysioNet v1.0.0; vitaldb.net also references CC BY-NC-SA 4.0)",
            year="2022",
            bibtex=r"""
                @article{lee2022vitaldb,
                  title={VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients},
                  author={Lee, Hyung-Chul and Park, Yoonsang and Yoon, Soo Bin and Yang, Seong Mi and Park, Dongnyeok and Jung, Chul-Woo},
                  journal={Scientific Data},
                  volume={9},
                  number={1},
                  pages={279},
                  year={2022},
                  doi={10.1038/s41597-022-01411-5}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        surgeries occurred at Seoul National University Hospital between August 2016 and June 2017, but VitalDB
        releases only within-case relative seconds and omits calendar dates (`case_id` has rank correlation -0.021
        with AKI), so temporal windows cannot be built; a dated release would enable forward calendar splits.
        """,
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "Thoracic double-lumen tube size `dltubesize == 'Left-32'` (155 rows, 3.8% of cohort) has 0 AKI events "
            "(vs 7.2% overall) because 32Fr left double-lumen tubes are used predominantly in smaller-stature, lower-risk "
            "thoracic resections; this reflects natural clinical case mix rather than leakage."
        ),
    }
    download_description = """
        Original VitalDB v1.0.0 release (Lee et al., Scientific Data 2022; PhysioNet DOI 10.13026/czw8-9p62):
        https://physionet.org/content/vitaldb/1.0.0/
        For this BioGAPs curation, `cl1_vitaldb_postop_kdigo_aki.parquet`
        (SHA-256 dd58f3bc9bb6be76f43922c60ef592e3a16a64c24d3679aa95ef9036b6174208) is linked zero-copy into
        local-data-warehouse/vitaldb_postoperative_kdigo_aki/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl1_vitaldb_postop_kdigo_aki.parquet` (4,045 unique patients x 206 columns), the
        end-of-surgery BioGAPs extract of VitalDB v1.0.0 (Lee et al., Scientific Data 2022).

        - Prediction point: end of surgery. Intra-operative creatinine, BUN, and eGFR are already excluded from the
          BioGAPs table so the target KDIGO creatinine rise cannot be read directly from intra-op renal labs.
        - Distinct sibling task: shares 4,045 subjects with `vitaldb_postoperative_icu_admission` (6,090 subjects),
          but models a different clinical endpoint (postoperative KDIGO AKI vs ICU admission) at a later decision
          point (end of surgery with intra-operative features vs strictly pre-operative).
        - Deduplication: one case per unique `subject_id` (4,045 patients).
        - Dropped: `case_id`, `subject_id`, `cohort`, secondary KDIGO severity columns (`kdigo_aki_stage`,
          `kdigo_aki_stage2_3`), `lmasize` (99.88% missing, only 5 non-null rows), and five exact duplicate lab
          columns (`preop_lab_ast_count` == `preop_lab_alt_count`, `preop_lab_ptsec_count` == `preop_lab_ptinr_count`,
          `intraop_lab_be_max`/`intraop_lab_be_min` == `intraop_lab_be_last`, `intraop_lab_sao2_count` ==
          `intraop_lab_hco3_count`).
        - Unit-coding error repaired: two cases recorded `intraop_rbc` in milliliters instead of units
          (`case_id 3665`: 800 with EBL 400 mL; `case_id 5505`: 400 with EBL 350 mL; 99th percentile is 8 units).
          Values above 100 units are set to missing.
        - Note: `baseline_cr` equals `preop_cr` on 93.3% of rows (differs when an earlier baseline lab precedes the
          immediate pre-op lab); both are kept as legitimate pre-operative measurements.
        - Target `kdigo_aki_any` decoded to No/Yes.
    """

    target = "kdigo_aki_any"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Lee et al. (Scientific Data 2022) published VitalDB without a fixed KDIGO AKI prediction metric; we "
            "use the binary classification fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = drop_columns(raw.copy(), DROP_COLS)
        if "intraop_rbc" in df.columns:
            df["intraop_rbc"] = df["intraop_rbc"].mask(df["intraop_rbc"] > 100.0)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = [c for c in CATEGORICAL_COLS if c in df.columns]
        return FeatureTypes(categorical=cats)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        rbc_outliers = raw.loc[
            raw["intraop_rbc"] > 100.0, ["case_id", "intraop_rbc", "intraop_ebl", self.target]
        ].copy()
        return [
            Decision(
                title="Intra-operative RBC unit-coding outliers set to missing",
                why=(
                    "Two cases entered mL (400 and 800) instead of RBC units (p99 is 8 units) despite modest "
                    "estimated blood loss (350-400 mL); both are masked to NaN."
                ),
                evidence=rbc_outliers,
            )
        ]
