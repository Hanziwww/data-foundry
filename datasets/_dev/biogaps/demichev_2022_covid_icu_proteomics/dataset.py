"""Curated dataset definition for `demichev_2022_covid_icu_proteomics` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    NonFeature,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "PR1_DEMICHEV_2022_COVID_ICU_MS"

# Hospital-exclusive clinical covariates (100% NaN in Innsbruck, <1% NaN in Charite Berlin) + post-baseline outcomes
DROP_COLS = (
    "sample_id",
    "donor_id",
    "dataset_id",
    "platform",
    "specimen_type",
    "batch_id",
    "meta_country",
    "primary_target_name",
    "primary_target_label",
    "outcome_time_to_event_days",
    "outcome_event_observed",
    "outcome_mortality_28d_censored_safe",
    "clin_age",
    "clin_bmi",
    "meta_apache_score",
    "meta_sofa_score",
    "meta_charlson_score",
)


class Demichev2022CovidIcuProteomics(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a critically ill hospitalized COVID-19 patient die during hospitalization?",
        use_case=(
            "An intensivist managing hospitalized/ICU COVID-19 patients uses baseline untargeted DIA-MS plasma "
            "proteomics and WHO severity grade at blood draw to predict in-hospital mortality and guide ICU escalation."
        ),
        row="One unique hospitalized/ICU COVID-19 patient across Charite Berlin (n=110) and Innsbruck (n=38) (148 total).",
        predicted="Whether the patient died in hospital ('Yes': 24, 16.2%; 'No': 124, 83.8%).",
        known="Baseline DIA-MS plasma intensity of 318 proteins plus WHO clinical severity grade at blood draw.",
        split="Stratified random 3-fold CV (20 repeats; 8 deaths per test fold); only two hospitals exist, too few for group CV.",
        changes=(
            "Dropped 5 clinical columns 100% missing in Innsbruck (`clin_age`, `clin_bmi`, `meta_apache_score`, "
            "`meta_sofa_score`, `meta_charlson_score`), stripped post-baseline survival/outcome columns, kept `hospital` "
            "strictly as a provenance non-feature, and recoded target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Prospective multi-country ICU mortality cohort with baseline plasma DIA-MS assay and binary hospital "
            "mortality outcome; compact N=148 (8 deaths/fold) and 38.1% natural MS missingness (42.2% Berlin vs 26.0% "
            "Innsbruck) make generalization estimates higher-variance."
        ),
    )

    unique_name = "demichev_2022_covid_icu_proteomics"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1371/journal.pdig.0000007",
            license="CC BY 4.0",
            year="2022",
            bibtex="""
                @article{demichev2022proteomic,
                  title={A proteomic survival predictor for COVID-19 patients in intensive care},
                  author={Demichev, Vadim and Tober-Lau, Pinkus and Nazarenko, Tatiana and Lemke, Oliver and Kaur Aulakh, Simran and Whitwell, Harry J and R{\"o}hl, Annika and Freiwald, Anja and M{\"u}lleder, Michael and Sander, Leif Erik and others},
                  journal={PLOS Digital Health},
                  volume={1},
                  number={1},
                  pages={e0000007},
                  year={2022},
                  doi={10.1371/journal.pdig.0000007}
                }
            """,
        ),
    )
    download_description = """
        Harmonized ICU DIA-MS plasma proteomics table from BioGAPs Tier A (`PR1_DEMICHEV_2022_COVID_ICU_MS`),
        published in Demichev et al. (2022, PLOS Digital Health, S1_Data.zip; PRIDE `PXD029009`, CC BY 4.0).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_DEMICHEV_2022_COVID_ICU_MS` (148 unique ICU/hospitalized patients x 338 columns).

        - Critical hospital-exclusive clinical missingness (`LEAK-13`): `Innsbruck_Austria` (n=38, 5 deaths) is 100% NaN for `clin_age`, `clin_bmi`, `meta_apache_score`, `meta_sofa_score`, and `meta_charlson_score`, whereas `Charite_Berlin` (n=110, 19 deaths) is 0%-0.9% NaN for age/BMI/Charlson. All five columns are dropped so no model exploits hospital recording missingness as a site proxy; `meta_who_grade_at_draw` is 0% NaN in both sites and is retained.
        - Dropped post-baseline outcomes: `outcome_time_to_event_days`, `outcome_event_observed` (r=1.0), and `outcome_mortality_28d_censored_safe` (r=0.836) (`LEAK-10`, `LEAK-41`).
        - Proteomics missingness & scaling: 318 DIA-MS proteins with 38.05% natural un-imputed MS missingness (`42.22%` Charite Berlin vs `25.99%` Innsbruck, balanced across outcome `37.7%` No vs `39.7%` Yes), preserved un-imputed (`CLEAN-22`). Verified zero global z-scoring (`frac_z_like=0.0`, median intensity 8.07, std 0.61).
        - Provenance column `hospital` (`Charite_Berlin` / `Innsbruck_Austria`) is retained strictly as a `NonFeature` for cross-hospital external validation audits.
    """
    non_features = (
        NonFeature(
            "hospital",
            "provenance",
            "recruiting hospital (`Charite_Berlin` n=110 vs `Innsbruck_Austria` n=38); mortality balanced (chi2 p=0.735)",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were enrolled during the 2020 COVID-19 waves with no per-patient admission date in the public release,
        so temporal ordering is lost and temporal drift across viral variants/treatments stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        only two recruiting hospitals exist (`Charite_Berlin` n=110, 19 deaths; `Innsbruck_Austria` n=38, 5 deaths),
        which fails the enough-groups check for repeated CV folds; random stratified 3-fold CV is primary while
        Charite->Innsbruck external transfer stays available via the `hospital` provenance non-feature.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 148 unique patients (leaf `L-PLACE.random`). Each test fold
        holds 49-50 patients and 8 deaths (clearing `BIO-TP5` Tier 1 `N_min=24 >= 15`). Only two hospitals exist,
        preventing repeated group CV; cross-hospital transfer (Berlin->Innsbruck) is verified alongside IID CV.
    """

    target = "in_hospital_mortality"
    problem_type = "binary_classification"
    metric = Metric.source(
        "roc_auc",
        original="AUROC",
        reference=(
            "Demichev et al. 2022 (PLOS Digital Health, DOI 10.1371/journal.pdig.0000007, Results): external "
            "validation survival predictor performance is reported by ROC AUC."
        ),
    )
    accepted_check_warnings = {
        "splits_test_minority_few": (
            "148 critically ill ICU patients with 24 deaths give 8 minority rows per 3-fold test split (above the "
            "`BIO-TP5` Tier 1 floor of 5/fold and 3x `parkinsons`' 2-3/fold); prospective multi-country ICU mass-spec "
            "cohorts intrinsically have compact N, and multi-family models beat shuffled labels cleanly."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one baseline row per patient."
        df = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns]).copy()
        df = df.rename(columns={"meta_hospital": "hospital"})
        df["in_hospital_mortality"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["in_hospital_mortality"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["hospital"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        miss_by_hosp = raw.groupby("meta_hospital")[
            [
                "clin_age",
                "clin_bmi",
                "meta_apache_score",
                "meta_sofa_score",
                "meta_charlson_score",
                "meta_who_grade_at_draw",
            ]
        ].apply(lambda g: g.isna().mean().round(3))
        return [
            Decision(
                title="Drop 5 clinical columns 100% missing in Innsbruck (`LEAK-13`)",
                why=(
                    "Age, BMI, APACHE, SOFA, and Charlson are 100% NaN in Innsbruck (n=38) vs 0%-0.9% NaN in Berlin "
                    "for age/BMI/Charlson; dropping them leaves only `meta_who_grade_at_draw` (0% NaN in both sites) "
                    "and the 318 DIA-MS plasma proteins."
                ),
                evidence=miss_by_hosp,
            ),
        ]
