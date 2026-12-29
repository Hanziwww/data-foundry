"""Curated dataset definition for `beataml_ohsu_survival_multiomics` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    set_missing,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "MO1_BEATAML_OHSU"

DROP_COLS = (
    "patient_id",
    "sample_id",
    "cohort",  # Waves1+2 vs Waves3+4 confounded with censoring attrition (9.7% vs 29.0% NA, p=3.33e-08)
    "tss",  # exact string copy of center_id (BEATAML_CENTER_<k>)
    "non_aml_mdsmpn_specific_dx_at_acquisition",  # constant False
    "type",  # constant AML
    "OS",
    "OS.time",
    "os_36m_event",
    "censoring_status_os_12m",
    "censoring_status_os_36m",
    "modality_present_rna",
    "modality_present_mut",
)

CAT_COLS = (
    "center_id",
    "cebpa_biallelic",
    "is_denovo",
    "is_transformed",
    "specific_dx_at_acquisition_mdsmpn",
    "eln2017",
    "cancer_type_detailed",
    "specimen_type",
    "fab_blast_morphology",
    "flt3_itd",
    "npm1",
    "cancer_type",
    "oncotree_code",
    "somatic_status",
    "sex",
    "race",
    "ethnicity",
    "prior_malignancy_non_myeloid",
    "prior_malignancy_type",
    "prior_malignancy_radiation_tx",
    "prior_mds",
    "prior_mds_more_than_two_mths",
    "prior_mds_mpn",
    "prior_mds_mpn_more_than_two_mths",
    "prior_mpn",
    "prior_mpn_more_than_two_months",
    "dx_at_inclusion",
    "specific_dx_at_inclusion",
)

STR_COLS = (
    "karyotype",
    "other_cytogenetics",
    "surface_antigens_immunohistochemical_stains",
    "runx1",
    "asxl1",
    "tp53",
    "variant_summary",
)


class BeatamlOhsuSurvivalMultiomics(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a newly profiled acute myeloid leukemia (AML) patient die within 12 months of baseline specimen acquisition?",
        use_case=(
            "A hematologist-oncologist at an academic leukemia center uses baseline bone-marrow/blood RNA-seq "
            "(22,837 genes) alongside routine clinical, cytogenetic, and diagnostic panel findings to estimate "
            "12-month mortality risk and plan induction intensity or early transplant referral."
        ),
        row="One unique BeatAML 2.0 patient with complete 12-month survival status across 8 clinical centers (451 of 541 patients).",
        predicted="Whether the patient died within 12 months ('Yes': 215, 47.7%; 'No': 236, 52.3%).",
        known="Baseline bulk RNA-seq abundance of 22,837 genes plus 37 baseline clinical, cytogenetic, and targeted-gene variables.",
        split="Grouped 3-fold CV (20 repeats) holding out whole recruiting clinical centers (`center_id`, 8 centers).",
        changes=(
            "Dropped 90 patients with `<NA>` 12-month survival (71 early-censored + 19 missing endpoint; `BIO-CENS`), "
            "dropped wave indicator `cohort` (confounded with censoring), stripped all survival time/status/modality-flag "
            "columns and constant columns, converted `'unknown'`/`'UNKNOWN'`/`'Declined'` to missing, and recoded target to 'No'/'Yes'."
        ),
        fit="approximate",
        fit_reason=(
            "Fixed-horizon 12-month binary projection drops 16.6% of rows (71 early-censored + 19 missing), with higher "
            "censoring attrition in Waves 3-4 (29.0% NA) than Waves 1-2 (9.7% NA); native time-to-event survival modeling "
            "and the secondary sparse mutation block are documented separately."
        ),
    )

    unique_name = "beataml_ohsu_survival_multiomics"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://datahub.assets.cbioportal.org/aml_ohsu_2022.tar.gz",
            license="ODbL 1.0 (cBioPortal aml_ohsu_2022; attribution notices verified)",
            year="2022",
            bibtex="""
                @article{bottomly2022beataml,
                  title={Integrative analysis of drug response and clinical outcome in acute myeloid leukemia},
                  author={Bottomly, Daniel and Long, Nicola and Schultz, Anna Reister and Kurtz, Stephen E and Tognon, Cristina E and Johnson, Kara and Abel, Melissa and Agarwal, Anupriya and Avaylon, S and Benton, Erik and others},
                  journal={Cancer Cell},
                  volume={40},
                  number={8},
                  pages={850--864},
                  year={2022},
                  doi={10.1016/j.ccell.2022.07.002}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BeatAML 2.0 primary Clinical + RNA-seq table from BioGAPs Tier A (`MO1_BEATAML_OHSU`), derived from
        cBioPortal `aml_ohsu_2022` (Bottomly et al. 2022, Cancer Cell, ODbL). Linked zero-copy via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_BEATAML_OHSU` primary table `mo1_beataml.parquet` (541 patients x 22,889 cols -> 451 labeled patients x 22,874 active cols incl. target and `center_id`).

        - Censoring hygiene (`BIO-CENS`, `CLEAN-15`): dropped 90 rows with `<NA>` `os_12m_event` (71 early-censored + 19 missing endpoint = 16.64% attrition -> N=451: 215 Yes / 236 No). `Waves3+4` has higher censoring attrition (29.0% NA, 55.2% mortality) than `Waves1+2` (9.7% NA, 43.7% mortality, chi2 p=3.33e-08), so `cohort` is dropped from `X` to prevent wave-censoring shortcuts (`LEAK-24`).
        - Stripped leaks and constants (`LEAK-10`, `LEAK-41`, `CLEAN-5`): dropped `OS`, `OS.time`, `os_36m_event`, `censoring_status_os_12m`, `censoring_status_os_36m`, `modality_present_rna`, `modality_present_mut`, `tss` (copy of `center_id`), constant `non_aml_mdsmpn_specific_dx_at_acquisition` and `type`, and IDs.
        - Age note: retains the full BeatAML 2.0 cohort including 15 pediatric patients (`age_at_diagnosis < 18`, two at 0.0 yr) despite BioGAPs calling this an 'adult AML' cohort.
        - Zero global z-scoring (`frac_z_like=0.0`, log2 CPM/RPKM median mean 4.78); secondary sparse somatic mutation block (`mo1_beataml_mut.parquet`, 508 x 3,294) documented separately under `BIO-MULTI`.
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment predicts 12-month survival at unseen leukemia centers; per-patient calendar dates are not
        released, so temporal drift across enrollment waves stays untested while cross-center transfer is tested.
        """,
    )
    grouping = Grouping(
        on="center_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one BeatAML 2.0 clinical recruiting center (`center_id` 1..8, 8 centers holding 6 to 246 "
            "labeled patients each). Holding out whole centers evaluates transfer to unseen leukemia hospitals."
        ),
    )
    splits_comment = """
        Stratified grouped 3-fold CV (20 repeats) holding out whole recruiting centers (`center_id`, 8 centers; leaf
        `L-PLACE.groups`). Center 1 holds 246/451 labeled patients (54.5%), reflected in `groups_largest_share_high`.
    """

    target = "os_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Bottomly et al. (2022) report continuous Cox/Kaplan-Meier survival rather than a fixed-threshold binary "
            "12-month classifier (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Eight BeatAML 2.0 clinical centers are every recruiting hospital in the consortium; each 3-fold test split "
            "holds 2-3 complete hospitals (`L-PLACE.groups`)."
        ),
        "groups_largest_share_high": (
            "Center 1 (lead consortium hospital) contributes 246/451 (54.5%) of labeled patients; holding whole "
            "hospitals out faithfully reflects the consortium's real multi-center imbalance."
        ),
        "splits_test_minority_few": (
            "Overall cohort has 215 deaths / 236 survivors across 8 hospitals, with 8 of 60 grouped test folds holding "
            "only the smallest hospitals (e.g. `center_7` n=6); keeping hospitals intact prevents the 57.6% vs 33.9% "
            "same-hospital feature clustering shortcut."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one row per patient."
        df = raw[raw["os_12m_event"].notna()].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        # Convert literal missing-value strings to NA (CLEAN-3)
        miss_map = {
            col: ["unknown", "UNKNOWN", "Declined", "DECLINED"]
            for col in ("is_denovo", "is_transformed", "race", "ethnicity", "specific_dx_at_inclusion")
            if col in df.columns
        }
        if miss_map:
            df = set_missing(df, miss_map)
        df["center_id"] = "center_" + df["center_id"].astype(int).astype(str)
        df["specific_dx_at_acquisition_mdsmpn"] = df["specific_dx_at_acquisition_mdsmpn"].map(
            {False: "No", True: "Yes"}
        )
        # Drop any zero-variance RNA genes after censoring filter (CLEAN-5)
        rna_cols = [c for c in df.columns if c.startswith("rna_")]
        arr = df[rna_cols].to_numpy(dtype=np.float32, copy=False)
        with np.errstate(all="ignore"):
            drop_rna = [
                c
                for c, mn, mx, an in zip(
                    rna_cols, np.nanmin(arr, axis=0), np.nanmax(arr, axis=0), np.isnan(arr).all(axis=0), strict=False
                )
                if an or mn == mx
            ]
        if drop_rna:
            df = df.drop(columns=drop_rna)
        df["os_12m_event"] = df["os_12m_event"].astype(int).map({0: "No", 1: "Yes"})
        assert df["os_12m_event"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        cats = [c for c in CAT_COLS if c in df.columns]
        strs = [c for c in STR_COLS if c in df.columns]
        return FeatureTypes(categorical=cats, string=strs)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        cens_tbl = raw["censoring_status_os_12m"].value_counts().to_frame("patients")
        return [
            Decision(
                title="Drop 90 early-censored / missing-endpoint patients (`BIO-CENS`) and `cohort` wave flag",
                why=(
                    "71 patients were censored before 12m and 19 lacked OS endpoints (16.6% attrition), with Waves3+4 "
                    "showing 29.0% NA vs 9.7% in Waves1+2 (p=3.33e-08). Dropping `<NA>` targets and `cohort` prevents "
                    "early-censored coding bias and wave-censoring shortcuts."
                ),
                evidence=cens_tbl,
            ),
        ]
