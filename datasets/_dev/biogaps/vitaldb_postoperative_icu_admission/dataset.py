"""Curated dataset definition for `vitaldb_postoperative_icu_admission` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CL1_VITALDB_OPEN"

DROP_COLS = ["case_id", "subject_id", "cohort", "death_inhosp", "postop_aki", "preop_lab_ast_count"]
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
]


class VitaldbPostoperativeIcuAdmission(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a non-cardiac surgical patient require postoperative ICU admission, judged pre-operatively?",
        use_case=(
            "Before surgery, an anesthesiologist and perioperative bed manager estimate whether a scheduled "
            "non-cardiac surgical patient will require postoperative ICU admission to reserve ICU beds and plan "
            "postoperative monitoring."
        ),
        row=(
            "One unique adult non-cardiac surgical patient at Seoul National University Hospital in VitalDB "
            "(August 2016 to June 2017; 6,090 unique patients deduplicated from 6,388 cases)."
        ),
        predicted="Whether the patient was admitted to an ICU postoperatively (1,100 of 6,090 patients, 18.1%).",
        known=(
            "Demographics, BMI, ASA physical status, emergency flag, surgical department, planned operation type, "
            "approach, position, anesthesia type, pre-operative comorbidities, ECG, pulmonary function, and "
            "pre-operative lab summaries strictly at or before surgery start."
        ),
        split=(
            "Random patients stratified by ICU admission, standing in for later surgical patients at the same "
            "hospital because calendar surgery dates are omitted from VitalDB."
        ),
        changes=(
            "We start from the BioGAPs strictly pre-operative deduplicated cohort (one case per subject, all "
            "intra-operative features excluded) and drop secondary outcomes (in-hospital death, postoperative AKI) "
            "and identifiers."
        ),
        fit="approximate",
        fit_reason=(
            "All predictors are strictly pre-operative, matching pre-surgical ICU bed allocation. Fit is approximate "
            "because routine protocolized ICU admissions (e.g., 50.5% in major resections, 40.7% in transplants, "
            "0.2% in breast surgery) are mixed with unplanned ICU transfers."
        ),
    )

    unique_name = "vitaldb_postoperative_icu_admission"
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
        releases only relative within-case time offsets in seconds and omits calendar dates (`case_id` has rank
        correlation 0.001 with ICU admission), so temporal splits cannot be built; a dated release would allow
        forward calendar windows.
        """,
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "Routine breast surgery (`optype == 'Breast'`, 434 rows) has a 0.2% ICU admission rate (1 of 434) "
            "because breast procedures are short-stay operations rarely requiring ICU recovery; this reflects real "
            "surgical risk heterogeneity rather than leakage and is documented in `fit_reason`."
        ),
    }
    download_description = """
        Original VitalDB v1.0.0 release (Lee et al., Scientific Data 2022; PhysioNet DOI 10.13026/czw8-9p62):
        https://physionet.org/content/vitaldb/1.0.0/
        For this BioGAPs curation, `cl1_vitaldb_open.parquet`
        (SHA-256 b88d873475c83c5ef47747460b1097d7e0c6b36818345dc48b11639b91b8617c) is linked zero-copy into
        local-data-warehouse/vitaldb_postoperative_icu_admission/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl1_vitaldb_open.parquet` (6,090 unique surgical patients x 116 columns), the strictly
        pre-operative (`dt <= 0`) BioGAPs extract of VitalDB v1.0.0 (Lee et al., Scientific Data 2022).

        - Prediction point: pre-operative planning before incision (`dt <= 0`). All intra-operative totals (blood
          loss, fluids, transfusions, drugs) are excluded so the model predicts ICU need pre-operatively.
        - Deduplication: BioGAPs retains one case per unique `subject_id` (6,090 of 6,388 cases), eliminating
          cross-split repeat-patient leakage.
        - Dropped: `case_id`, `subject_id`, `cohort`, secondary outcomes `death_inhosp` (44 deaths) and
          `postop_aki`, and exact duplicate lab-count column `preop_lab_ast_count` (identical to
          `preop_lab_alt_count` across all 6,090 patients because AST and ALT are ordered as one liver panel).
        - Anomaly: five cases carry `asa == 6.0` (brain-dead organ donor status in ASA classification), none of whom
          died in hospital; kept as recorded in VitalDB (`asa` kept numeric as a clinical score without missing-code
          ambiguity).
        - Note: `icu_admission` varies strongly by planned `optype` (Major resection 50.5%, Transplantation 40.7%,
          Breast 0.2%), mixing planned protocol ICU stays with unplanned transfers (approximate fit).
        - Target `icu_admission` decoded to No/Yes.
    """

    target = "icu_admission"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Lee et al. (Scientific Data 2022) published VitalDB as a multi-purpose perioperative resource without a "
            "fixed prediction task or metric; we use the binary classification fallback roc_auc."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = drop_columns(raw.copy(), DROP_COLS)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = [c for c in CATEGORICAL_COLS if c in df.columns]
        return FeatureTypes(categorical=cats)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_op = (
            raw.groupby("optype", dropna=False)[self.target]
            .agg(cases="count", icu_rate="mean")
            .reset_index()
            .sort_values(["icu_rate", "optype"], ascending=[False, True], kind="stable")
            .set_index("optype")
            .round(4)
        )
        return [
            Decision(
                title="ICU admission rate by planned operation type",
                why=(
                    "Planned protocol ICU admissions vary sharply by operation type (50.5% for major resection vs "
                    "0.2% for breast surgery), explaining the approximate fit rating."
                ),
                evidence=by_op,
            )
        ]
