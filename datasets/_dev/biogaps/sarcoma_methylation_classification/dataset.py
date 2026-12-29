"""Curated dataset definition for `sarcoma_methylation_classification` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

BIOGAPS_ID = "ME1_GSE140686"
MIN_CLASS_SAMPLES = 3
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "who_entity_raw",
    "capper_class",
    "capper_who_mapped_entity",
    "mapping_status",
    "is_ambiguous_mapping",
    "is_control_tissue",
    "array_version",
    "ffpe_status",
    "cohort_split_role",
)


def _find_all_nan_and_constant(
    df: pd.DataFrame, exclude: set[str], chunk_size: int = 5000
) -> tuple[list[str], list[str]]:
    """Return (all_nan_cols, constant_cols) across numeric feature columns in bounded RAM."""
    cols = [c for c in df.columns if c not in exclude and pd.api.types.is_numeric_dtype(df[c])]
    n_rows = len(df)
    all_nan: list[str] = []
    constant: list[str] = []
    for start in range(0, len(cols), chunk_size):
        chunk = cols[start : start + chunk_size]
        arr = df[chunk].to_numpy(dtype=np.float32, copy=False)
        nan_counts = np.isnan(arr).sum(axis=0)
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore", RuntimeWarning)
            cmin = np.nanmin(arr, axis=0)
            cmax = np.nanmax(arr, axis=0)
        for j, col in enumerate(chunk):
            if nan_counts[j] == n_rows:
                all_nan.append(col)
            elif cmin[j] == cmax[j]:
                constant.append(col)
    return all_nan, constant


class SarcomaMethylationClassification(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which sarcoma diagnostic entity matches a soft-tissue or bone tumour's DNA methylation profile?",
        use_case=(
            "A surgical pathologist confirms or revises the subtype diagnosis of a soft-tissue or bone tumour from "
            "its DNA methylation profile during routine workup, mirroring the DKFZ online sarcoma classifier."
        ),
        row=(
            "One unique patient's sarcoma specimen from Koelsche et al. (2021) GEO GSE140686 (1,449 tumours retained "
            "across 75 entities after removing 28 control tissues and 25 rare entities with <3 cases)."
        ),
        predicted="The sarcoma diagnostic entity across 75 retained soft-tissue and bone tumour classes.",
        known=(
            "Intersected Illumina 450K and EPIC v1 DNA methylation beta values (0 to 1) at 408,768 CpG probes from "
            "FFPE (951) and frozen (498) sarcoma specimens."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 10 times over unique patients; chronological accrual drift "
            "and cross-hospital/cross-platform transfer stay untested."
        ),
        changes=(
            "Dropped 28 non-tumour control tissue rows, dropped 25 unsplitable entities with fewer than 3 cases "
            "(28 rows), and removed all classifier-class, platform, FFPE, and split-role metadata columns."
        ),
        fit="approximate",
        fit_reason=(
            "Directly mirrors the routine diagnostic sarcoma methylation classifier, but BioGAPs `who_entity` aligns "
            "1:1 with Koelsche et al.'s clustering-derived reference classes (residual unsupervised-label concern), "
            "GEO betas underwent whole-cohort batch correction, and 450K/EPIC v1 platforms vary across subtypes."
        ),
    )

    unique_name = "sarcoma_methylation_classification"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140686",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2020",
            bibtex="""
                @article{koelsche2021sarcoma,
                  title={Sarcoma classification by DNA methylation profiling},
                  author={Koelsche, Christian and Schrimpf, Daniel and Stichel, Damian and Sill, Martin and
                          Sahm, Felix and Reuss, David E and Blattner, Mirjam and Worst, Barbara and
                          Heilig, Christoph E and Beck, Katja and others},
                  journal={Nature Communications},
                  volume={12},
                  pages={498},
                  year={2021},
                  doi={10.1038/s41467-020-20603-4}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        multi-centre sarcoma diagnostic specimens accrued over time across reference and validation cohorts, but GEO
        GSE140686 releases no per-patient resection date or contributing hospital key; temporal drift and site
        transfer stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_gse140686.parquet`, 2.064 GiB, SHA-256 `5f7a7337565d...`), combining
        the Koelsche et al. (2021) reference (1,077) and validation (428) cohorts from NCBI GEO `GSE140686` with
        Supplementary Data 1 labels (`https://doi.org/10.1038/s41467-020-20603-4`). Link zero-copy into
        `local-data-warehouse/sarcoma_methylation_classification/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_GSE140686` (1,505 unique sarcoma/control patients x 408,768 intersected
        Illumina 450K/EPIC v1 CpG beta probes plus 12 metadata columns; 1,077 reference + 428 validation; 1,020 EPIC
        v1 + 485 450K; 982 FFPE + 523 frozen; 0% missingness).

        - Non-tumour control removal (USE-8): dropped the 28 rows marked `is_control_tissue == True`, leaving 1,477
          sarcoma tumours across 100 `who_entity` classes.
        - Rare-class filtering (TP-8, BIO-TP5): 25 of 100 tumour classes have fewer than 3 cases (22 singletons and
          3 pairs; 28 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`). Dropping classes
          with `n < 3` retains 1,449 patients (973 EPIC v1, 476 450K; 951 FFPE, 498 frozen) across 75 sarcoma entities
          (counts 3 to 81; 31 classes have 3 to 9 cases).
        - Features: 408,768 float32 CpG beta probes (`cg*`) in `[0, 1]` with 0% missingness, 0 all-NaN, and 0
          zero-variance columns after filtering (CLEAN-22, CLEAN-5).
        - Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
          `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
          `ffpe_status`, `cohort_split_role`).
        - Residual caveats (SEL-4, LEAK-30, BIO-CC): (1) `who_entity == capper_who_mapped_entity` holds for 100.0%
          of rows because BioGAPs maps Koelsche et al.'s reference classes (48 category-1 WHO entities plus 9
          category-2 subclasses, 3 category-3 combined, and 2 category-4 methylation-defined entities) 1:1 into
          `who_entity`; (2) Koelsche et al. applied whole-cohort `removeBatchEffect` for material/array type on the
          deposited processed betas (rebuilding per-sample betas from GEO IDATs per `PROV-13` remains an open
          upgrade); (3) array version (450K vs EPIC v1) and preparation (FFPE vs frozen) vary substantially across
          sarcoma entities.
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 10 times over the 1,449 unique sarcoma patients (leaf
        `L-FORCED.random`). Every retained entity has at least 3 patients (at least 1 per test fold); only two array
        versions (450K, EPIC v1) and two study cohorts (reference, validation) exist, too few for grouped CV
        (SPLIT-33).
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Koelsche et al. (2021) report cross-validated error rate, multiclass ROC-AUC, and Brier score side by "
            "side with a 0.9 calibrated-score reject cutoff (MET-5, MET-7, MET-8, MET-11, BIO-MET); multiclass "
            "fallback `log_loss` scores calibrated probabilities."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "592,306,281 cells exceed the 50,000,000-cell check budget due to intersected 450K/EPIC v1 width "
            "(1,449 unique sarcoma patients x 408,768 CpG probes, CLEAN-22). All 1,449 `sample_id` GEO accessions "
            "and all 408,768 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, "
            "and zero non-finite columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "592,306,281 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling scanning "
            "covered 100% of probes for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity."
        ),
        "splits_class_missing": (
            "Two retained rare sarcoma entities have 3 to 4 rows (`Pleomorphic liposarcoma`=4, "
            "`Liposarcoma (pleomorphic)`=3), strictly above the 3-row 3-fold stratification floor (0 classes missing "
            "from any train or test fold). Under BIO-TP5/TP-8, 25 unsplitable entities (<3 cases, 28 rows) were "
            "dropped; the potential synonym pair between reference and validation labels is kept unmerged and surfaced "
            "in the record review; two-family inside-fold top-500 Stage-B probes confirm strong signal (Linear "
            "log_loss 0.6269 vs 5.0295 shuffled; LightGBM 1.3006 vs 4.0169 shuffled)."
        ),
        "task_stratify_high_cardinality": (
            "`stratify_on='who_entity'` is the 75-class sarcoma diagnostic target itself. Stratifying on all 75 "
            "entities is strictly required so every retained rare entity (3 to 9 cases) appears in both train and "
            "test sides of every 3-fold split without triggering `splits_class_missing` errors."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO patient."
        df = raw.loc[raw["is_control_tissue"] != True].drop(  # noqa: E712
            columns=[c for c in NON_FEATURE_DROP if c in raw.columns]
        )
        counts = df["who_entity"].value_counts()
        keep_classes = counts[counts >= MIN_CLASS_SAMPLES].index
        df = df.loc[df["who_entity"].isin(keep_classes)].reset_index(drop=True)
        all_nan, constant = _find_all_nan_and_constant(df, exclude={"who_entity"})
        bad_cols = list(dict.fromkeys(all_nan + constant))
        if bad_cols:
            df = df.drop(columns=bad_cols)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        n_ctrl = int((raw["is_control_tissue"] == True).sum())  # noqa: E712
        tumours = raw.loc[raw["is_control_tissue"] != True]  # noqa: E712
        vc_pre = tumours["who_entity"].value_counts()
        dropped_vc = vc_pre[vc_pre < MIN_CLASS_SAMPLES]
        vc_post = df["who_entity"].value_counts()
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    n_ctrl,
                    int(vc_pre.size),
                    int(dropped_vc.size),
                    int(dropped_vc.sum()),
                    len(df),
                    int(vc_post.size),
                    int(vc_post.min()),
                    int(vc_post.max()),
                    int((vc_post < 10).sum()),
                    df.shape[1] - 1,
                ]
            },
            index=pd.Index(
                [
                    "raw GSE140686 patients (reference + validation)",
                    "dropped non-tumour control tissues",
                    "raw sarcoma WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained sarcoma patients",
                    "final sarcoma entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "retained classes with <10 samples",
                    "retained 450K/EPIC v1 CpG probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 28 control tissues and 25 ultra-rare sarcoma entities (<3 cases)",
                why=(
                    "Control tissues are non-tumour references (USE-8), and 25 sarcoma entities have 1 to 2 samples "
                    "that cannot be stratified across 3-fold CV (TP-8, BIO-TP5). Retaining 75 entities with >=3 cases "
                    "preserves 1,449/1,477 (98.1%) sarcoma tumours."
                ),
                evidence=summary,
            ),
        ]
