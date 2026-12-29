"""Curated dataset definition for `ist3_acute_stroke_alteplase_trial` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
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

BIOGAPS_ID = "CL2_IST3_STROKE_RCT"

# Drop identifiers, secondary/survival outcomes, redundant binary treatment & regional coarsening
DROP_COLS = [
    "patient_id",
    "cohort",
    "death_7d",
    "ohs_alive_independent_6m",
    "dead_or_dependent_6m",
    "time_to_death",
    "event",
    "allocated_rtpa",
    "country_region",
]

ORDINAL_LEVELS = {
    "conscious_level": ["unconscious", "drowsy", "alert"],
}

CATEGORICAL_COLS = [
    "hospital_id",
    "country_code",
    "stroke_subtype",
    "treatment_arm",
    "trial_phase",
    "sex_female",
    "atrial_fib",
    "antiplatelet_pre",
    "visible_infarct_ct",
    "deficit_face",
    "deficit_arm",
    "deficit_leg",
    "deficit_dysphasia",
    "deficit_hemianopia",
    "deficit_visuospatial",
    "deficit_brainstem",
    "deficit_other",
    "pretrial_thrombolysis_exp",
    "live_alone_pre",
    "indep_adl_pre",
    "lift_arms_rand",
    "able_walk_rand",
    "aspirin_pre",
    "anticoag_pre",
    "hypertension_pre",
    "diabetes_pre",
    "stroke_pre",
    "baseline_scan_type",
    "baseline_scan_normal",
    "baseline_isch_change",
    "baseline_infarct_size",
    "baseline_hypodensity",
    "baseline_swelling",
    "baseline_hyperdense_artery",
    "baseline_atrophy",
    "baseline_whitematter",
    "baseline_old_lesion",
]


class Ist3AcuteStrokeAlteplaseTrial(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an acute ischaemic stroke patient die within six months of admission, judged from clinical exam, "
            "NIHSS, and baseline brain imaging at an unseen hospital?"
        ),
        use_case=(
            "Within six hours of acute ischaemic stroke onset, after clinical examination (NIHSS, GCS) and baseline "
            "CT/MRI imaging, a stroke physician estimates 6-month mortality risk for patients at hospitals outside "
            "the trial to guide thrombolysis discussion, triage, and family counseling."
        ),
        row=(
            "One of 3,024 patients with acute ischaemic stroke and uncertain thrombolysis indication randomized in "
            "the Third International Stroke Trial (IST-3, 2000-2011) across 156 hospitals; 11 patients with unknown "
            "6-month vital status are dropped."
        ),
        predicted="All-cause death within 6 months of randomization (815 of 3,024 patients, 27.0%).",
        known=(
            "Age, sex, onset-to-randomization delay, blood pressure, weight, glucose, NIHSS, GCS components, "
            "consciousness, Oxfordshire subtype, eight deficits, pre-stroke living/ADL independence, comorbidities, "
            "prior antithrombotics, baseline CT/MRI ASPECTS and lesion markers, country, timing, and trial arm."
        ),
        split=(
            "Whole hospitals are held out across 156 participating centers, so each test fold evaluates patients at "
            "hospitals unseen during training."
        ),
        changes=(
            "We drop the 11 patients with unknown 6-month vital status, drop secondary/survival outcome columns, "
            "redundant treatment and regional coarsenings, and keep hospital_id strictly as group metadata."
        ),
        fit="direct",
        fit_reason=(
            "All inputs come from baseline clinical examination and pre-treatment neuroimaging in the thrombolysis "
            "era, and 6-month mortality is objectively ascertained across all countries. Enrollment focused on "
            "patients with uncertain rt-PA indication."
        ),
    )

    unique_name = "ist3_acute_stroke_alteplase_trial"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.7488/ds/1350",
            license="Edinburgh DataShare IST-3 Data Use Agreement v2.1 (research attribution required; non-redistribution)",
            year="2016",
            bibtex=r"""
                @article{sandercock2016ist3data,
                  title={The {International Stroke Trial-3 (IST-3)} dataset: a unique resource for stroke researchers},
                  author={Sandercock, Peter and Wardlaw, Joanna and Lindley, Richard and Whiteley, William and Cohen, Geoff and others},
                  journal={Trials},
                  volume={17},
                  pages={375},
                  year={2016},
                  doi={10.1186/s13063-016-1468-0}
                }
                @article{ist32012benefits,
                  title={The benefits and harms of intravenous thrombolysis with recombinant tissue plasminogen activator within 6 h of acute ischaemic stroke (the third international stroke trial [{IST-3}]): a randomised controlled trial},
                  author={{IST-3 Collaborative Group}},
                  journal={The Lancet},
                  volume={379},
                  number={9834},
                  pages={2352--2363},
                  year={2012},
                  doi={10.1016/S0140-6736(12)60768-5}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        stroke prognosis models are deployed at hospitals outside the trial, so whole hospitals are held out across
        all 156 centers (1 to 217 patients per hospital), matching the split convention of
        `international_stroke_trial_outcome`. Randomization year (2000-2011) is retained as a baseline feature; not
        tested: later calendar periods within a hospital already in training.
        """,
    )
    download_description = """
        Original IST-3 trial dataset on Edinburgh DataShare (DOI 10.7488/ds/1350; requires accepting DUA v2.1):
        https://doi.org/10.7488/ds/1350
        For this BioGAPs curation, `cl2_ist3_stroke_rct.parquet`
        (SHA-256 972680f5807bbdf50718d6402620f9e53674dc14f903df6e0b748554958be5f4) is linked zero-copy into
        local-data-warehouse/ist3_acute_stroke_alteplase_trial/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl2_ist3_stroke_rct.parquet` (3,035 patients x 65 columns), the baseline randomization and
        neuroimaging extract of the Third International Stroke Trial (IST-3; Lancet 2012, Trials 2016).

        - Prediction point: baseline randomization within 6 hours of stroke onset, after clinical exam (NIHSS, GCS)
          and baseline CT/MRI imaging. BioGAPs already stripped post-randomization outcomes and prognostic model
          outputs (`konprob`, `pred_nihss`).
        - Missing target rows dropped: 11 of 3,035 patients (0.36%) have unknown 6-month vital status (`death_6m`
          missing) and are dropped, leaving 3,024 patients (815 deaths, 27.0%).
        - Objective endpoint: `death_6m` is chosen as the primary target because 6-month vital status is measured
          uniformly across all participating countries (avoiding the cross-country self-reported questionnaire shift
          observed on IST-1 functional outcomes).
        - Dropped: `patient_id`, `cohort`, secondary/survival endpoints (`death_7d`, `ohs_alive_independent_6m`,
          `dead_or_dependent_6m`, `time_to_death`, `event`), redundant binary `allocated_rtpa` (duplicates
          `treatment_arm`), and `country_region` (coarsens `country_code`).
        - `treatment_arm` (`rt-PA` vs `Placebo`) stays as known at randomization (matching `trial_aspirin` and
          `trial_heparin` in `international_stroke_trial_outcome`; surfaced for review).
        - `hospital_id` (156 centers) is group metadata only and never enters the model features.
        - `conscious_level` is ordered (`unconscious < drowsy < alert`); target `death_6m` decoded to No/Yes.
    """

    target = "death_6m"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The IST-3 trial report (Lancet 2012) and data paper (Trials 2016) compared randomized treatment arms "
            "and defined no prognostic model metric; we use the binary classification fallback roc_auc."
        )
    )
    grouping = Grouping(
        on="hospital_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a hospital that enrolled patients in IST-3 (156 centers across 12 countries, 1 to 217
            patients per hospital). A stroke prognosis model serves unseen hospitals with distinct case mix and
            imaging practices ("randomised across 156 hospitals in 12 countries", IST-3 Collaborative Group 2012),
            so whole hospitals are held out.
        """,
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw[raw[self.target].notna()].copy()
        df = drop_columns(df, DROP_COLS)
        df[self.target] = df[self.target].astype(int)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = [c for c in CATEGORICAL_COLS if c in df.columns]
        return FeatureTypes(categorical=cats, ordinal=ORDINAL_LEVELS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        summary = pd.DataFrame(
            {
                "rows": [len(raw), int(raw[self.target].isna().sum()), len(df)],
                "deaths": [int(raw[self.target].sum()), 0, int((df[self.target] == "Yes").sum())],
            },
            index=["raw IST-3 patients", "dropped (unknown 6m status)", "analytic cohort"],
        )
        return [
            Decision(
                title="Unknown 6-month vital status dropped (0.36%)",
                why="Eleven patients lack known 6-month survival status and are dropped, leaving 3,024 complete cases.",
                evidence=summary,
            )
        ]
