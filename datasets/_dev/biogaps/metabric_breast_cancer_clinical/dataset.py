"""Curated dataset definition for `metabric_breast_cancer_clinical` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupedSplits,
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

BIOGAPS_ID = "MO1_METABRIC_CBIOPORTAL"

DROP_COLS = (
    "patient_id",
    "sample_id",
    "cohort",  # exact numeric copy of tss (`METABRIC_COHORT_1..5`, LEAK-33)
    "sex",  # constant Female
    "cancer_type",  # constant Breast Cancer
    "sample_type",  # constant Primary
    "type",  # constant BRCA
    # Expression-derived clustering labels collinear with shipped 20,384 gene matrix (SEL-4 / redundancy)
    "intclust",
    "claudin_subtype",
    "threegene",
    # Survival times / other endpoints / censoring flags (LEAK-10, LEAK-41)
    "OS",
    "OS.time",
    "RFS",
    "RFS.time",
    "PFI",
    "PFI.time",
    "censoring_status_12m",
    "os_12m_event",
)

CAT_COLS = (
    "site",
    "cellularity",
    "er_ihc",
    "her2_snp6",
    "inferred_menopausal_state",
    "laterality",
    "histological_subtype",
    "cancer_type_detailed",
    "er_status",
    "her2_status",
    "oncotree_code",
    "pr_status",
)


class MetabricBreastCancerClinical(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a primary breast cancer patient experience early disease progression or recurrence within 12 months?",
        use_case=(
            "A breast oncologist after primary surgery uses baseline tumor microarray gene expression (20,384 genes) "
            "and standard clinicopathologic staging (NPI, lymph nodes, tumor size, grade, ER/PR/HER2) to identify "
            "patients at high risk of rapid 12-month progression."
        ),
        row="One unique METABRIC primary breast cancer patient with complete 12-month PFI follow-up across 5 site cohorts (1,957 of 1,980).",
        predicted="Whether progression or recurrence occurred within 12 months ('Yes': 89, 4.55%; 'No': 1,868, 95.45%).",
        known="Baseline Illumina HT-12 expression of 20,384 genes plus 18 baseline clinicopathologic covariates (age, grade, stage, nodes, size, ER/PR/HER2, NPI, TMB).",
        split="Leave-one-site-out grouped CV (`site`: 5 balanced METABRIC recruiting cohorts of 168-757 patients each).",
        changes=(
            "Dropped 23 `<NA>` target rows (22 early-censored + 1 missing = 1.16%), dropped constant cols and duplicate "
            "`cohort`, dropped RNA-derived cluster labels (`intclust`, `claudin_subtype`, `threegene`), fixed typo "
            "`er_ihc='Positve'` -> `'Positive'`, set `her2_snp6='UNDEF'` to missing, and recoded target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Only 1.16% early censoring before 12 months and 5 balanced multi-center cohorts (`chi2 p=0.585`) give a "
            "clean cross-site prognostic benchmark; auxiliary CNA and somatic mutation blocks are documented separately."
        ),
    )

    unique_name = "metabric_breast_cancer_clinical"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=brca_metabric",
            license="ODbL 1.0 (cBioPortal METABRIC; attribution notices verified)",
            year="2012",
            bibtex="""
                @article{curtis2012metabric,
                  title={The genomic and transcriptomic architecture of 2,000 breast tumours reveals novel subgroups},
                  author={Curtis, Christina and Shah, Sohrab P and Chin, Suet-Feung and Turashvili, Gulisa and Rueda, Oscar M and Dunning, Mark J and Speed, Doug and Lynch, Andy G and Samarajiwa, Shamith and Yuan, Yinyin and others},
                  journal={Nature},
                  volume={486},
                  number={7403},
                  pages={346--352},
                  year={2012},
                  doi={10.1038/nature10983}
                }
            """,
        ),
    )
    download_description = """
        Harmonized METABRIC primary Clinical + RNA expression table from BioGAPs Tier A (`MO1_METABRIC_CBIOPORTAL`),
        derived from cBioPortal METABRIC (Curtis et al. 2012, Nature; Pereira et al. 2016; Rueda et al. 2019; ODbL).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_METABRIC_CBIOPORTAL` primary table `mo1_metabric.parquet` (1,980 patients x 20,422 cols -> 1,957 labeled patients).

        - Censoring hygiene (`BIO-CENS`, `CLEAN-15`): dropped only 23 rows (1.16%: 22 early-censored + 1 missing) -> N=1,957 (89 progressed Yes [4.55%] / 1,868 event-free No [95.45%]).
        - Data cleaning (`CLEAN-5`, `LEAK-10`, `LEAK-33`): dropped constant columns (`sex`, `cancer_type`, `sample_type`, `type`), numeric duplicate `cohort` (exact copy of `tss`), all survival/censoring columns (`OS/RFS/PFI`, `os_12m_event`, `censoring_status_12m`), and expression-derived molecular cluster labels (`intclust`, `claudin_subtype`, `threegene`) to avoid collinearity/circularity with the 20,384 gene expression features. Fixed typo `er_ihc='Positve'` -> `'Positive'` and converted `her2_snp6='UNDEF'` to missing.
        - Multi-site split (`L-PLACE.groups`): 5 METABRIC site cohorts (`METABRIC_COHORT_1..5`) have balanced 12m progression rates (chi2 p=0.585) and every cohort holds 8-32 events -> clean leave-one-site-out evaluation (`GroupedSplits(kind="leave_one_group_out")`).
        - Zero global z-scoring (`frac_z_like=0.0`, median expression mean 6.17); auxiliary CNA (22,542 genes) and Mut (175 genes) blocks documented separately under `BIO-MULTI`.
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment predicts 12-month progression at unseen UK/Canadian breast cancer centers; per-patient
        diagnosis dates are not shipped in cBioPortal METABRIC, so cross-site transfer is tested while temporal drift
        stays untested.
        """,
    )
    grouping = Grouping(
        on="site",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one of the 5 METABRIC recruiting site cohorts (`METABRIC_COHORT_1`..`METABRIC_COHORT_5`, "
            "holding 168 to 757 patients and 8 to 32 early progression events each; balanced chi2 p=0.585)."
        ),
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-site-out grouped CV (`GroupedSplits(kind="leave_one_group_out")` on `site`, 5 folds; leaf
        `L-PLACE.groups`). With 5 site cohorts, leave-one-site-out avoids duplicate random 3-fold partitions and
        directly tests transfer to each unseen METABRIC center (8-32 positives per held-out center).
    """

    target = "pfi_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "METABRIC publications analyze continuous survival without fixing a 12-month binary decision threshold or "
            "cost matrix (MET-1, MET-6, MET-8, MET-9), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Five METABRIC recruiting site cohorts are every center in the study; leave-one-site-out evaluates each "
            "complete unseen hospital (`heart_disease` leave-one-hospital-out precedent)."
        ),
        "groups_largest_share_high": (
            "`METABRIC_COHORT_3` contributes 757/1,957 (38.7%) and `METABRIC_COHORT_1` 515/1,957 (26.3%) of patients; "
            "natural hospital accrual distribution preserved."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one row per patient."
        df = raw[raw["pfi_12m_event"].notna()].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        df = df.rename(columns={"tss": "site"})
        if "er_ihc" in df.columns:
            df["er_ihc"] = df["er_ihc"].replace({"Positve": "Positive"})
        if "her2_snp6" in df.columns:
            df = set_missing(df, {"her2_snp6": ["UNDEF"]})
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
        df["pfi_12m_event"] = df["pfi_12m_event"].astype(int).map({0: "No", 1: "Yes"})
        assert df["pfi_12m_event"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CAT_COLS if c in df.columns])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        ct = pd.crosstab(df["site"], df[self.target])
        return [
            Decision(
                title="Leave-one-site-out across 5 balanced METABRIC cohorts and strip RNA-derived clusters",
                why=(
                    "Only 23 rows (1.16%) had `<NA>` 12m PFI; all 5 site cohorts have balanced progression rates "
                    "(chi2 p=0.585). Fixed `er_ihc='Positve'` typo and dropped RNA-derived `intclust`/`claudin_subtype`/`threegene`."
                ),
                evidence=ct,
            ),
        ]
