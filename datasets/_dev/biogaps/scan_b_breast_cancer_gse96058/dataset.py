"""Curated dataset definition for `scan_b_breast_cancer_gse96058` (data-foundry v2). Evidence: README.md."""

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
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "MO1_SCANB_BREAST_GSE96058"

DROP_COLS = (
    "patient_id",
    "gsm_id",
    "type",  # constant BRCA
    "tss",  # exact copy of instrument_model
    "pam50_subtype",  # RNA-derived molecular cluster collinear with 28,601 active gene features
    "OS",
    "OS.time",
    "RFI",
    "RFI.time",
    "PFI",
    "PFI.time",
    "os_12m_event",
    "censoring_status_os_12m",
    "censoring_status_os_36m",
    "pfi_12m_event",
    "censoring_status_12m",
    "pfi_36m_event",
    "censoring_status_36m",
)

CAT_COLS = (
    "instrument_model",
    "lymph_node_group",
    "lymph_node_status",
    "er_status",
    "pgr_status",
    "her2_status",
    "ki67_status",
    "nhg",
    "clinical_groups",
    "histopathological_type",
)


class ScanBBreastCancerGse96058(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a primary breast cancer patient die within 36 months of diagnosis based on population-based tumor RNA-seq and pathology?",
        use_case=(
            "A breast oncologist in routine population-based clinical care uses baseline tumor RNA-seq (28,601 active "
            "genes) and surgical pathology (tumor size, nodal status, grade, ER/PgR/HER2/Ki67) to estimate 3-year "
            "mortality risk and guide adjuvant systemic therapy."
        ),
        row="One unique Swedish SCAN-B population-based breast cancer patient with complete 36-month OS status (3,249 of 3,273).",
        predicted="Whether the patient died within 36 months ('Yes': 184, 5.66%; 'No': 3,065, 94.34%).",
        known="Baseline tumor RNA-seq (`log2(FPKM+0.1)`) of 28,601 active genes plus 11 baseline clinicopathologic variables.",
        split="Stratified random 3-fold CV (10 repeats; 61 deaths/fold); only two sequencer models exist, too few for group CV.",
        changes=(
            "Dropped 24 early-censored rows (0.73%), dropped 2,264 zero-variance gene columns (`CLEAN-5`), stripped "
            "survival/RFI/PFI/censoring cols and RNA-derived `pam50_subtype`, kept `instrument_model` strictly as a "
            "provenance non-feature, and recoded target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Population-based prospective Swedish breast cancer registry (`SCAN-B`) with minimal 0.73% censoring "
            "attrition at 36 months and zero global z-scoring; only two sequencing instruments (`HiSeq 2000` vs "
            "`NextSeq 500`) prevent multi-instrument group CV."
        ),
    )

    unique_name = "scan_b_breast_cancer_gse96058"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96058",
            license="NCBI GEO Public Domain / Open Access (GSE96058 + GSE202203)",
            year="2020",
            bibtex="""
                @article{brueffer2020scanb,
                  title={The mutational landscape of the SCAN-B real-world primary breast cancer transcriptome},
                  author={Brueffer, Christian and Gladchuk, Sergii and Winter, Christof and Vallon-Christersson, Johan and Hegardt, Cecilia and H{\"a}kkinen, Jari and George, Anthony M and Chen, Yilun and Ehinger, Anna and Larsson, Christer and others},
                  journal={EMBO Molecular Medicine},
                  volume={12},
                  number={10},
                  pages={e12118},
                  year={2020},
                  doi={10.15252/emmm.202012118}
                }
            """,
        ),
    )
    download_description = """
        Harmonized SCAN-B Swedish population-based breast cancer RNA-seq & survival cohort from BioGAPs Tier A
        (`MO1_SCANB_BREAST_GSE96058`), integrating GEO `GSE96058` and `GSE202203`. Linked zero-copy via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_SCANB_BREAST_GSE96058` (`mo1_scanb_breast.parquet`, 3,273 patients x 30,896 cols -> 3,249 labeled patients x 28,612 features + target + `instrument_model` non-feature).

        - Censoring hygiene (`BIO-CENS`, `CLEAN-15`): dropped only 24 early-censored rows (0.73%) -> N=3,249 (184 Yes [5.66%] / 3,065 No [94.34%]).
        - Feature cleaning (`CLEAN-5`, `LEAK-10`, `LEAK-41`): dropped 2,264 zero-variance gene columns (leaving 28,601 active `log2(FPKM+0.1)` genes), dropped all survival/RFI/PFI/censoring cols, constant `type`, `tss` (duplicate of `instrument_model`), and RNA-derived `pam50_subtype` (collinear with shipped RNA-seq).
        - Sequencer provenance: `instrument_model` (`HiSeq 2000` 2,951 vs `NextSeq 500` 298 labeled; identical 36m mortality p=1.0, slight censoring NA shift 0.6% vs 2.3% p=0.0026) is kept strictly as a `NonFeature` for cross-sequencer sensitivity audits.
        - Wide-omics hygiene (`BIO-WIDE`): 93.0M cells (>50M check budget); verified 3,249 unique patients, unique gene symbols, zero global z-scoring (`frac_z_like=0.0`), and full-column Stage-A leak scan.
    """
    non_features = (
        NonFeature(
            "instrument_model",
            "provenance",
            "Illumina sequencer model (`HiSeq 2000` n=2,951 vs `NextSeq 500` n=298; identical 36m mortality p=1.0)",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were accrued prospectively across southern Sweden during 2010-2015 without per-patient calendar dates
        in GEO `GSE96058`, so temporal order is lost and temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        the public GEO release omits hospital site IDs and provides only two sequencer models (`HiSeq 2000` and
        `NextSeq 500`), too few for repeated group CV; cross-sequencer transfer stays auditable via `instrument_model`.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 10 times on the 3,249 unique breast cancer patients (leaf `L-PLACE.random`,
        SPLIT-33 10-repeat tier for train side ~2,166). Each test fold holds 1,083 patients and 61-62 deaths.
    """

    target = "os_36m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "SCAN-B studies report continuous survival and clinical subtypes without fixing a 36-month binary "
            "probability threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "3,249 patients x 28,617 columns (~93.0M cells > 50M cell budget), so pairwise duplicate scans are skipped "
            "under `BIO-WIDE`; verified unique `patient_id`s, unique gene symbols, and zero leaks via full-column Stage-A scan."
        ),
        "dataset_pure_feature_value_skipped": (
            "93.0M cells exceed the 50M pure-feature-value scan budget; verified zero single-feature target leaks or "
            "class-conditional missingness artifacts across 100% of columns via `BIO-WIDE` Stage-A scan."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one row per patient."
        df = raw[raw["os_36m_event"].notna()].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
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
        df["os_36m_event"] = df["os_36m_event"].astype(int).map({0: "No", 1: "Yes"})
        assert df["os_36m_event"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CAT_COLS if c in df.columns])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_rna = sum(1 for c in raw.columns if c.startswith("rna_"))
        kept_rna = sum(1 for c in df.columns if c.startswith("rna_"))
        tbl = pd.DataFrame(
            {"count": [len(raw), len(raw) - len(df), len(df), raw_rna, raw_rna - kept_rna, kept_rna]},
            index=pd.Index(
                [
                    "raw_patients",
                    "dropped_early_censored",
                    "curated_patients",
                    "raw_genes",
                    "dropped_const_genes",
                    "kept_genes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 24 early-censored rows (`BIO-CENS`) and 2,264 zero-variance genes (`CLEAN-5`)",
                why=(
                    "Removes 0.73% early-censored rows cleanly, eliminates 2,264 constant zero-variance genes, and "
                    "strips RNA-derived `pam50_subtype` and all realized survival/RFI/PFI columns."
                ),
                evidence=tbl,
            ),
        ]
