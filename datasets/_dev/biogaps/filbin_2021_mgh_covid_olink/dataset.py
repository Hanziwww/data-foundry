"""Curated dataset definition for `filbin_2021_mgh_covid_olink` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "PR1_FILBIN_2021_MGH_OLINK"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "dataset_id",
    "platform",
    "specimen_type",
    "batch_id",
    "primary_target_name",
    "primary_target_label",
    "outcome_severe_28d",
    "outcome_acuity_max",
    "outcome_covid_positive",
    "clin_age_group_65plus",
)

CLIN_BINARY_COLS = (
    "clin_heart_disease",
    "clin_lung_disease",
    "clin_kidney_disease",
    "clin_diabetes",
    "clin_hypertension",
    "clin_immunocompromised",
    "clin_resp_symptoms",
    "clin_fever_symptoms",
    "clin_gi_symptoms",
)

CLIN_BAND_COLS = (
    "clin_age_cat",
    "clin_bmi_cat",
    "clin_neutrophil_d0_cat",
    "clin_lymphocyte_d0_cat",
    "clin_monocyte_d0_cat",
    "clin_creatinine_d0_cat",
    "clin_crp_d0_cat",
    "clin_ddimer_d0_cat",
    "clin_ldh_d0_cat",
)

CLIN_CAT_COLS = (*CLIN_BINARY_COLS, *CLIN_BAND_COLS)


class Filbin2021MghCovidOlink(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient presenting to the emergency department with acute respiratory distress die within 28 days?",
        use_case=(
            "An emergency physician or admitting hospitalist at Day-0 presentation evaluates 28-day mortality risk "
            "from baseline plasma Olink Explore 1536 proteomics and admission clinical labs to prioritize ICU triage "
            "and early immunomodulatory therapy."
        ),
        row="One unique patient presenting to Massachusetts General Hospital ED on Day 0 (383 adults, March-April 2020).",
        predicted="Whether the patient died within 28 days of ED presentation ('Yes': 49, 12.8%; 'No': 334, 87.2%).",
        known=(
            "Day-0 plasma NPX abundance of 1,429 Olink Explore 1536 proteins plus 18 admission clinical variables "
            "(age band, BMI band, 6 comorbidities, 3 presenting symptoms, and 7 Day-0 hematology/chemistry lab bands)."
        ),
        split="Stratified random 3-fold CV (20 repeats) across unique patients; transfer to other hospitals is untested.",
        changes=(
            "Dropped post-baseline 28-day outcome proxies (`outcome_severe_28d`, `outcome_acuity_max`), PCR result "
            "(`outcome_covid_positive`, turnaround after Day-0 draw), redundant `clin_age_group_65plus`, and identifiers; "
            "decoded the 18 admission clinical flags/bands as categorical features and recoded binary target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Prospective Day-0 emergency department cohort with baseline blood draw and fixed 28-day mortality endpoint; "
            "all 1,447 retained features (1,429 Olink proteins + 18 clinical covariates) are measurable at ED admission. "
            "Single-hospital pandemic recruitment leaves cross-hospital and non-pandemic transfer untested."
        ),
    )

    unique_name = "filbin_2021_mgh_covid_olink"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://data.mendeley.com/datasets/nf853r8xsj/2",
            license="CC BY 4.0",
            year="2021",
            bibtex="""
                @article{filbin2021longitudinal,
                  title={Longitudinal proteomic analysis of severe COVID-19 reveals survival-associated signatures, tissue-specific cell death, and cell-cell interactions},
                  author={Filbin, Michael R and Mehta, Arnav and Schneider, Alexis M and Kays, Kyle R and Guess, Jamey R and Gentili, Matteo and Fenyves, Bence G and Charland, Nicole C and Gonye, Anna L K and Gushterova, Irena and others},
                  journal={Cell Reports Medicine},
                  volume={2},
                  number={5},
                  pages={100287},
                  year={2021},
                  doi={10.1016/j.xcrm.2021.100287}
                }
            """,
        ),
    )
    download_description = """
        Harmonized Day-0 plasma Olink Explore 1536 table from BioGAPs Tier A (`PR1_FILBIN_2021_MGH_OLINK`),
        originally published by Filbin et al. (2021, Cell Reports Medicine) on Mendeley Data
        (`https://data.mendeley.com/datasets/nf853r8xsj/2`, CC BY 4.0). Linked zero-copy into
        `local-data-warehouse/filbin_2021_mgh_covid_olink/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from the BioGAPs Tier-A parquet for `PR1_FILBIN_2021_MGH_OLINK` (383 unique Day-0 ED patients x 1,460 columns).

        - Prediction point: Day-0 emergency department presentation for acute respiratory distress (305 later confirmed SARS-CoV-2 positive and 78 SARS-CoV-2 negative symptomatic controls; mortality balanced p=0.346).
        - Dropped leak and metadata columns: `outcome_severe_28d` (post-baseline severity, Spearman r=0.528, p=6.7e-29), `outcome_acuity_max` (post-baseline 28d max acuity, r=-0.610, p=1.95e-40), `outcome_covid_positive` (RT-PCR turnaround after Day-0 draw in spring 2020), `clin_age_group_65plus` (exact binary coarsening of `clin_age_cat`), and study/specimen identifiers (`LEAK-10`).
        - Proteomics integrity: 1,429 Olink Explore 1536 NPX features, 0.0% missing in proteins, 0.8%-6.8% natural missingness in Day-0 clinical lab categories preserved un-imputed (`CLEAN-22`). Verified zero global z-scoring (`frac_z_like=0.0`, median NPX mean 2.66, std 0.79).
        - Size: 383 patients with 49 deaths (~16.3 minority rows per test fold in 3-fold CV), clearing `TP-5` and `BIO-TP5` Tier 1 cleanly.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled consecutively at Massachusetts General Hospital ED during March-April 2020, but the
        public de-identified release omits calendar admission dates, so enrollment order is lost; forced IID over
        patients leaves temporal drift to later pandemic waves untested.
        """,
    )
    group_basis = GroupBasis(
        """
        the clinical deployment meets patients at other emergency departments, but the dataset comes from one hospital
        (MGH) with one Day-0 row per patient and no multi-center or plate key, so cross-hospital generalization cannot
        be held out.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 383 unique Day-0 patients (leaf `L-PLACE.random`). Each test
        fold holds ~128 patients and ~16 deaths, avoiding `splits_test_minority_few`.
    """

    target = "mortality_28d"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Filbin et al. (2021) evaluate proteomic survival signatures and exploratory classifiers without fixing a "
            "single clinical decision threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one Day-0 row per unique patient."
        df = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns]).copy()
        for col in CLIN_BINARY_COLS:
            df[col] = df[col].map({0.0: "No", 1.0: "Yes"})
        for col in CLIN_BAND_COLS:
            df[col] = df[col].map(lambda v: f"band_{int(v)}" if pd.notna(v) else pd.NA)
        df["mortality_28d"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["mortality_28d"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=list(CLIN_CAT_COLS))

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        summary = pd.DataFrame(
            {
                "count": [len(raw), len(df), int((df[self.target] == "Yes").sum()), len(df.columns) - 1],
            },
            index=pd.Index(["raw_rows", "curated_rows", "deaths_28d", "feature_cols"], name="metric"),
        )
        return [
            Decision(
                title="Drop post-baseline outcomes and RT-PCR label at Day-0 ED triage",
                why=(
                    "Stripped `outcome_severe_28d` (r=0.528), `outcome_acuity_max` (r=-0.610), `outcome_covid_positive`, "
                    "and redundant `clin_age_group_65plus` so only Day-0 triage inputs remain."
                ),
                evidence=summary,
            ),
        ]
