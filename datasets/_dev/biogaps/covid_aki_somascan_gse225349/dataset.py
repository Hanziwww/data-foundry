"""Curated dataset definition for `covid_aki_somascan_gse225349` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PR1_GSE225349_COVID_AKI_SOMASCAN"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "gsm_accession",
    "dataset_id",
    "platform",
    "specimen_type",
    "batch_id",
    "primary_target",
    "primary_target_name",
    "primary_target_label",
    "meta_baseline_day_offset",
)


class CovidAkiSomascanGse225349(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient hospitalized with SARS-CoV-2 infection develop COVID-19-associated acute kidney injury (AKI)?",
        use_case=(
            "An inpatient hospitalist or nephrologist managing a patient hospitalized with COVID-19 uses baseline "
            "plasma SomaScan v4 proteomics, age, and sex to stratify acute kidney injury risk and initiate early "
            "renal-protective monitoring."
        ),
        row="One unique hospitalized SARS-CoV-2-positive patient at baseline blood draw (Mount Sinai cohort, 489 patients).",
        predicted="Whether the hospitalized COVID-19 patient had COVID-AKI ('Yes': 184, 37.6%; 'No': 305, 62.4%).",
        known="Baseline plasma abundance of 4,694 SomaScan v4 aptamers plus patient age and sex.",
        split="Stratified random 3-fold CV (20 repeats) across the 489 unique hospitalized COVID-19 patients.",
        changes=(
            "Retargeted from BioGAPs default `covid_positive` (weak clinical utility vs RT-PCR) to the source paper's "
            "primary clinical endpoint `outcome_covid_aki` restricted to the 489 COVID-positive patients (removing the "
            "82 COVID-negative controls where only 3 had AKI), and dropped `meta_baseline_day_offset` (0..15d AKI vs 0..107d non-AKI)."
        ),
        fit="approximate",
        fit_reason=(
            "Matches Paranjpe et al. (2023)'s clinical focus on COVID-AKI; canonical concurrent filtration/tubular "
            "markers (Cystatin-C AUROC 0.507, NGAL 0.512, KIM-1 0.497) do not trivially separate the label, while "
            "fit remains approximate because exact draw-vs-AKI onset timestamps are not in GEO and hospitalized "
            "biobank recruitment enriches for severe cases (`Selection Bias`)."
        ),
    )

    unique_name = "covid_aki_somascan_gse225349"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225349",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2023",
            bibtex="""
                @article{paranjpe2023covidaki,
                  title={Proteomic characterization of acute kidney injury in patients hospitalized with SARS-CoV2 infection},
                  author={Paranjpe, Ishan and Jayaraman, Pushkala and Su, Chen-Yang and Zhou, Shan and Chen, Steven and Thompson, Ryan and Del Valle, Diane Marie and Kenigsberg, Ephraim and Zhao, Shan and Jaladanki, Suraj K and others},
                  journal={Communications Medicine},
                  volume={3},
                  pages={81},
                  year={2023},
                  doi={10.1038/s43856-023-00307-8}
                }
            """,
        ),
    )
    download_description = """
        Harmonized hospitalized COVID-19 SomaScan v4 plasma cohort from BioGAPs Tier A (`PR1_GSE225349_COVID_AKI_SOMASCAN`),
        derived from NCBI GEO accession `GSE225349` (Paranjpe et al. 2023, Communications Medicine).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_GSE225349_COVID_AKI_SOMASCAN` (571 raw rows -> 489 hospitalized COVID-19 patients x 4,697 columns).

        - Target & cohort remediation (`USE-1`, `SEL-7`): BioGAPs defaults to `covid_positive` (489 pos / 82 neg), which has weak clinical utility when RT-PCR is the rapid gold standard. Retargeting to the source paper's primary clinical endpoint `outcome_covid_aki` strictly within the 489 COVID-positive patients (184 AKI / 305 non-AKI, 37.6% positive) removes the COVID-status confounder (only 3/82 COVID-negative patients had AKI) and resolves the `SEL-7` concurrent-filtration concern empirically: baseline Cystatin-C (`CST3`, AUROC 0.507), NGAL (`LCN2`, 0.512), KIM-1 (`HAVCR1`, 0.497), and `TFF3` (0.469) are near chance, while regularized L2 logistic regression across all 4,694 aptamers achieves genuine predictive signal (3-fold AUROC 0.670 vs 0.472 shuffled).
        - Dropped leak/timing column: `meta_baseline_day_offset` (0 for >75% of patients, but ranges 0..15 in AKI vs 0..107 in non-AKI, `LEAK-10`), `primary_target` (constant 1 after COVID+ filter), and identifiers.
        - Proteomics integrity: 4,694 log-scale SomaScan v4 aptamers plus `clin_age` and `clin_sex`, 0.0% missing, zero global z-scoring (`frac_z_like=0.0`, median mean 10.39, std 0.50).
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        hospitalized COVID-19 patients were sampled at Mount Sinai during 2020 without per-patient calendar dates in
        GEO, so admission order is lost and temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        single hospital system discovery cohort (Mount Sinai) with one baseline sample per patient and no assay-plate
        column in GEO; external hospital validation stays untested.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 489 unique hospitalized COVID-19 patients (leaf `L-PLACE.random`).
        Each test fold holds 163 patients and 61-62 AKI cases.
    """

    target = "covid_aki"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Paranjpe et al. (2023) characterize COVID-AKI proteomic pathways without fixing a single clinical "
            "probability threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one baseline row per patient."
        # Restrict to hospitalized COVID-19 patients and target the source paper's COVID-AKI endpoint
        df = raw[raw["primary_target"] == 1].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        df["covid_aki"] = df.pop("outcome_covid_aki").map({0: "No", 1: "Yes"})
        assert df["covid_aki"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["clin_sex"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        ct = pd.crosstab(raw["primary_target_label"], raw["outcome_covid_aki"].map({0: "No_AKI", 1: "AKI"}))
        return [
            Decision(
                title="Retarget to `outcome_covid_aki` within hospitalized COVID-19 patients (N=489)",
                why=(
                    "BioGAPs default `covid_positive` has weak utility vs RT-PCR, and only 3/82 COVID-negative patients "
                    "had AKI. Restricting to COVID+ patients (184 AKI / 305 non-AKI) aligns with Paranjpe et al. (2023) "
                    "without trivial Cystatin-C/NGAL leakage (AUROC 0.47-0.51) and yields 0.670 L2 AUROC vs 0.472 shuffled."
                ),
                evidence=ct,
            ),
        ]
