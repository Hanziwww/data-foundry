"""Curated dataset definition for `cgga_glioma_rnaseq` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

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
    set_missing,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "MO1_CGGA_GLIOMA"

DROP_COLS = (
    "patient_id",
    "tss",  # exact copy of cgga_batch
    "OS",
    "OS.time",
    "os_36m_event",
    "censoring_status_os_12m",
    "censoring_status_os_36m",
    "modality_present_rna",
    "modality_present_meth",
    "modality_present_mut",
)

CAT_COLS = (
    "cgga_batch",
    "prs_type",
    "histology",
    "who_grade",
    "sex",
    "idh_mutation_status",
    "codeletion_1p19q_status",
    "mgmtp_methylation_status",
    "type",
)


class CggaGliomaRnaseq(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a glioma patient die within 12 months of tumor resection based on baseline tumor RNA-seq and neuropathology?",
        use_case=(
            "A neuro-oncologist following glioma resection uses bulk tumor RNA-seq (23,271 genes) plus standard WHO "
            "pathology and molecular markers (IDH, 1p/19q, MGMT) to estimate 12-month mortality risk and plan adjuvant "
            "chemoradiotherapy intensity."
        ),
        row="One unique Chinese Glioma Genome Atlas (CGGA) patient with known 12-month survival status (954 of 1,018 patients).",
        predicted="Whether the patient died within 12 months ('Yes': 257, 26.9%; 'No': 697, 73.1%).",
        known="Bulk tumor RNA-seq abundance of 23,271 genes plus age, sex, WHO grade, histology, presentation type, IDH, 1p/19q, and MGMT status.",
        split="Stratified random 3-fold CV (20 repeats) across the 954 unique patients; only 2 CGGA batches exist, too few for group CV.",
        changes=(
            "Dropped 64 rows with `<NA>` 12-month survival (16 early-censored + 48 missing, 6.3%), converted literal "
            "`'None'` strings in 5 clinical columns to missing, stripped survival times/censoring/modality flags, kept "
            "`cgga_batch` strictly as a provenance non-feature, and recoded target to 'No'/'Yes'."
        ),
        fit="approximate",
        fit_reason=(
            "Low 6.3% censoring attrition cleanly supports fixed-horizon 12m survival; fit stays approximate because "
            "`prs_type` mixes Primary (17.1% 12m mortality), Recurrent (41.6%), and Secondary (72.4%) gliomas (p=3.13e-21) "
            "and only two sequencing cohorts exist."
        ),
    )

    unique_name = "cgga_glioma_rnaseq"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="http://www.cgga.org.cn/download.jsp",
            license="CGGA Open Academic Access (Zhao et al. 2021, GPB)",
            year="2021",
            bibtex=r"""
                @article{zhao2021cgga,
                  title={Chinese Glioma Genome Atlas (CGGA): a comprehensive resource with functional genomic data from Chinese glioma patients},
                  author={Zhao, Zheng and Zhang, Ke-Nan and Wang, Qiangwei and Li, Guanzhang and Zeng, Fan and Zhang, Ying and Wu, Fan and Chai, Ruichao and Wang, Zheng and Zhang, Chuanbao and others},
                  journal={Genomics, Proteomics \& Bioinformatics},
                  volume={19},
                  number={1},
                  pages={1--12},
                  year={2021},
                  doi={10.1016/j.gpb.2020.10.005}
                }
            """,
        ),
    )
    download_description = """
        Harmonized CGGA combined mRNAseq_693 + mRNAseq_325 primary table from BioGAPs Tier A (`MO1_CGGA_GLIOMA`),
        originally published at `http://www.cgga.org.cn/download.jsp` (Zhao et al. 2021, GPB).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_CGGA_GLIOMA` primary table `mo1_cgga_glioma.parquet` (1,018 patients x 23,292 cols -> 954 labeled patients).

        - Censoring hygiene (`BIO-CENS`, `CLEAN-15`): dropped 64 rows with `<NA>` `os_12m_event` (16 early-censored + 48 missing = 6.29%, cleanly below the 15% threshold -> N=954: 257 Yes / 697 No).
        - String sentinel remediation (`CLEAN-3`): converted literal `'None'` strings in `prs_type`, `who_grade`, `idh_mutation_status`, `codeletion_1p19q_status`, and `mgmtp_methylation_status` to true `pd.NA`.
        - Clinical presentation heterogeneity: `prs_type` mixes Primary (651, 17.1% 12m mortality), Recurrent (333, 41.6%), and Secondary (30, 72.4%, chi2 p=3.13e-21); retained as a legitimate baseline clinical feature known at resection and surfaced for curator review.
        - Provenance & auxiliary blocks: `cgga_batch` (`CGGA_mRNAseq_693` vs `CGGA_mRNAseq_325`, balanced mortality p=0.116) is kept strictly as a `NonFeature` for cross-batch transfer checks; auxiliary `mo1_cgga_meth.parquet` (only 26/151 rows overlap RNA!) and `mo1_cgga_mut.parquet` (231/286 overlap) are documented separately under `BIO-MULTI`. Zero global z-scoring (`frac_z_like=0.0`).
    """
    non_features = (
        NonFeature(
            "cgga_batch",
            "provenance",
            "CGGA RNA-seq sequencing cohort (`CGGA_mRNAseq_693` vs `CGGA_mRNAseq_325`; balanced mortality p=0.116)",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        glioma patients were accrued over multiple years in Beijing without per-patient surgery dates in the public
        CGGA release, so temporal order is lost and temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        only two sequencing cohorts exist (`CGGA_mRNAseq_693` and `CGGA_mRNAseq_325`), failing the enough-groups check
        for repeated CV; random stratified 3-fold CV is primary while cross-batch generalization stays auditable via
        the `cgga_batch` non-feature.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 10 times on the 954 labeled glioma patients (leaf `L-PLACE.random`, SPLIT-33
        10-repeat tier). Each test fold holds 318 patients and 85-86 12-month deaths.
    """

    target = "os_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "CGGA is a neuro-oncology resource reporting continuous overall survival without fixing a binary 12-month "
            "probability threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "Eight pairs of identical multi-copy paralogs/histones/miRNAs (`rna_ATF4P1/2`, `rna_CDH12P1/3`, "
            "`rna_H2AFB2/3`, `rna_HIST2H3A/C`, `rna_MIR3180-2/3`, etc.) arise from upstream CGGA multi-mapping RNA-seq "
            "quantification across distinct HGNC loci; preserved without silent biological feature removal (`CLEAN-22`)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one row per patient."
        df = raw[raw["os_12m_event"].notna()].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        miss_map = {
            col: ["None"]
            for col in (
                "prs_type",
                "who_grade",
                "idh_mutation_status",
                "codeletion_1p19q_status",
                "mgmtp_methylation_status",
            )
            if col in df.columns
        }
        if miss_map:
            df = set_missing(df, miss_map)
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
        return FeatureTypes(categorical=[c for c in CAT_COLS if c in df.columns])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        ct = pd.crosstab(df["prs_type"].astype(str), df[self.target])
        return [
            Decision(
                title="Drop 64 `<NA>` 12m survival rows (`BIO-CENS`) and clean literal `'None'` clinical strings",
                why=(
                    "16 early-censored and 48 missing-endpoint patients (6.3%) are removed without coding censored rows "
                    "as alive; literal `'None'` strings in 5 clinical columns are converted to missing."
                ),
                evidence=ct,
            ),
        ]
