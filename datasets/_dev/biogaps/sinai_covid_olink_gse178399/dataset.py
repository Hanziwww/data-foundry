"""Curated dataset definition for `sinai_covid_olink_gse178399` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PR1_GSE178399_SINAI_COVID_OLINK"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "gsm_accession",
    "dataset_id",
    "platform",
    "specimen_type",
    "batch_id",
    "primary_target_name",
    "primary_target_label",
)


class SinaiCovidOlinkGse178399(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient hospitalized with COVID-19 die during hospitalization based on admission serum inflammatory proteins?",
        use_case=(
            "An admitting hospitalist uses a targeted 92-protein admission serum inflammatory panel (Olink Target 96) "
            "plus age and asthma history to stratify in-hospital mortality risk and prioritize early anti-inflammatory care."
        ),
        row="One unique hospitalized COVID-19 patient at Mount Sinai admission blood draw (288 patients, spring 2020).",
        predicted="Whether the patient died during hospitalization ('Yes': 48, 16.7%; 'No': 240, 83.3%).",
        known="Admission serum levels of 92 Olink Target 96 Inflammation proteins plus baseline age and asthma status.",
        split="Stratified random 3-fold CV (20 repeats) across unique patients; single-hospital transfer untested.",
        changes=(
            "Dropped specimen/GEO identifiers and constant metadata columns; recoded target to 'No'/'Yes'. Upstream "
            "GEO release z-scored the 92 proteins across the parent longitudinal cohort (cannot be undone; documented)."
        ),
        fit="direct",
        fit_reason=(
            "Prospective admission biobank cohort predicting future in-hospital mortality from admission serum proteins; "
            "qualified by upstream cohort-wide z-scoring of the 92 proteins in the GEO deposit and single-center design."
        ),
    )

    unique_name = "sinai_covid_olink_gse178399"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE178399",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2022",
            bibtex="""
                @article{chen2022macrophage,
                  title={A shift in lung macrophage composition is associated with COVID-19 severity and recovery},
                  author={Chen, Steven T and Park, Matthew D and Del Valle, Diane Marie and Buckup, Mark and Tabachnikova, Alexandra and Thompson, Ryan C and Simons, Nicole W and Mouskas, Konstantinos and Lee, Brian and Geanon, Daniel and others},
                  journal={Science Translational Medicine},
                  volume={14},
                  number={662},
                  pages={eabn5168},
                  year={2022},
                  doi={10.1126/scitranslmed.abn5168}
                }
            """,
        ),
    )
    download_description = """
        Harmonized Mount Sinai admission serum Olink Target 96 cohort from BioGAPs Tier A (`PR1_GSE178399_SINAI_COVID_OLINK`),
        derived from NCBI GEO accession `GSE178399` (Chen et al. 2022, Science Translational Medicine).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_GSE178399_SINAI_COVID_OLINK` (288 unique hospitalized patients at admission draw x 104 columns).

        - Features: 92 Olink Target 96 Inflammation proteins plus `clin_age` and `clin_asthma` (94 features total, 0.0% missing).
        - Potential leak, kept on purpose (`LEAK-30`, `PROV-13`): the source GEO series `GSE178399` releases only z-scored protein values computed across the broader longitudinal Mount Sinai biobank before baseline selection (across the 92 proteins on these 288 admission rows, means IQR is [-0.062, +0.067] with median -0.0077, and stds IQR is [0.925, 0.986] with median 0.954; `frac_z_like=12.0%`, `frac_zero_centered=33.7%`). Un-scaled raw NPX values are not deposited on GEO. This unsupervised global scaling carries no target information and only mild distribution leakage across splits; kept with explicit disclosure for curator verification against un-scaled sibling `filbin_2021_mgh_covid_olink`.
        - Size: 288 patients with 48 deaths (16 minority rows/test fold in 3-fold CV), clearing `TP-5` and `BIO-TP5` Tier 1 cleanly.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were admitted to Mount Sinai during April-June 2020 without per-patient calendar dates in GEO,
        so arrival order is lost and drift to later COVID-19 waves is untested.
        """,
    )
    group_basis = GroupBasis(
        """
        single-hospital cohort (Mount Sinai) with one admission sample per patient and no plate/batch key in GEO,
        so transfer to other hospitals or assay batches stays untested.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 288 unique admission patients (leaf `L-PLACE.random`). Each
        test fold holds 96 patients and 16 deaths.
    """

    target = "in_hospital_mortality"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Chen et al. (2022) analyze cytokine trajectories and mortality associations without fixing a single "
            "clinical probability threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one admission sample per patient."
        df = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns]).copy()
        df["clin_asthma"] = df["clin_asthma"].map({0.0: "No", 1.0: "Yes"})
        df["in_hospital_mortality"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["in_hospital_mortality"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["clin_asthma"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        pcols = [c for c in df.columns if c.startswith("prot_")]
        means = df[pcols].mean()
        stds = df[pcols].std()
        stats = pd.DataFrame(
            {
                "q25": [round(float(means.quantile(0.25)), 4), round(float(stds.quantile(0.25)), 4)],
                "median": [round(float(means.median()), 4), round(float(stds.median()), 4)],
                "q75": [round(float(means.quantile(0.75)), 4), round(float(stds.quantile(0.75)), 4)],
            },
            index=pd.Index(["protein_mean", "protein_std"], name="statistic"),
        )
        return [
            Decision(
                title="Document unavoidable upstream z-scoring of the 92 Olink proteins (`LEAK-30`)",
                why=(
                    "GEO `GSE178399` provides only pre-z-scored intensities across the parent longitudinal cohort; "
                    "un-scaled NPX is unavailable, so the weak unsupervised transform is kept with explicit disclosure."
                ),
                evidence=stats,
            ),
        ]
