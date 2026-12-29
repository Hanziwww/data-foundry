"""Curated dataset definition for `broad_dfci_mixed_solid_wes_2018` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    drop_columns,
)

BIOGAPS_ID = "D1_BROAD_DFCI_MIXED_2018"
NON_FEATURE_DROP = (
    "patient_id",
    "sample_id",
    "cohort",
    "centre",
    "seq_assay_id",
    "gene_panel",
    "cancer_type",
    "dna_panel_genes_measured",
)

EXPECTED_ALL_NAN_COLS = 753
EXPECTED_CONST_COLS = 55
EXPECTED_DUP_COLS = 16
EXPECTED_FINAL_FEATURES = 689


def _find_exact_duplicate_columns(df: pd.DataFrame, columns: list[str]) -> list[str]:
    """Return exact duplicate columns (keeping the first occurrence in column order)."""
    by_hash: dict[int, list[str]] = {}
    duplicates: list[str] = []
    for col in columns:
        col_hash = int(pd.util.hash_pandas_object(df[col], index=False).sum())
        kept = by_hash.setdefault(col_hash, [])
        if any(df[prev].equals(df[col]) for prev in kept):
            duplicates.append(col)
        else:
            kept.append(col)
    return duplicates


class BroadDfciMixedSolidWes2018(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which of four solid-tumour families does a tumour belong to from its Broad/DFCI WES somatic mutation profile?",
        use_case=(
            "A molecular tumour board classifies the primary tissue of origin across four solid-tumour families "
            "from somatic mutation profiles mapped onto clinical cancer-panel genes when copy-number profiles are "
            "unavailable."
        ),
        row=(
            "One unique microsatellite-stable immune-checkpoint-blockade-treated solid-tumour patient profiled by "
            "whole-exome sequencing at Broad/DFCI across 246 patients."
        ),
        predicted=(
            "The tumour's primary cancer family across 4 solid-tumour families: Skin (151), Lung (56), "
            "Urinary_Tract (27), and HeadAndNeck (12)."
        ),
        known=(
            "689 complete mutation-only somatic DNA features mapped onto the 750-gene panel union: binary nonsilent "
            "mutation status across 679 genes and 10 mutation-burden, truncation, indel, and 6-channel "
            "single-base-substitution summary statistics."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre Broad/DFCI cohort, so test folds "
            "stand for new patients drawn from the same immunotherapy trial cohort."
        ),
        changes=(
            "Dropped target-encoding patient and sample identifiers, constant cohort, centre, and assay columns, the "
            "duplicate cancer-type column, all 753 missing copy-number columns, 55 zero-variance columns, and 16 "
            "exact duplicate rare-mutation columns."
        ),
        fit="approximate",
        fit_reason=(
            "Originally accrued for immune checkpoint blockade response rather than cancer-of-unknown-primary "
            "diagnostics, heavily skewed toward Skin melanoma (61.4%), lacking copy-number features, and severely "
            "small in HeadAndNeck (12 patients, 4 per test fold), placing standalone evaluation in Tier 2."
        ),
    )

    unique_name = "broad_dfci_mixed_solid_wes_2018"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=mixed_allen_2018",
            license="Open Academic Terms (cBioPortal)",
            year="2018",
            bibtex="""
                @article{miao2018genomic,
                  title   = {Genomic correlates of response to immune checkpoint blockade in microsatellite-stable
                             solid tumors},
                  author  = {Miao, Diana and Margolis, Claire A and Vokes, Natalie I and Liu, David and
                             Taylor-Weiner, Amaro and Wankowicz, Stephanie M and Adeegbe, Dennis and Keliher, Daniel
                             and Schilling, Bastian and Tracy, Adam and others},
                  journal = {Nature Genetics},
                  volume  = {50},
                  pages   = {1271--1281},
                  year    = {2018},
                  doi     = {10.1038/s41588-018-0200-2}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_broad_dfci_mixed_2018.parquet`, 0.78 MB, SHA-256
        `adc58e442f56722d...`), assembled from cBioPortal `mixed_allen_2018`
        (`https://datahub.assets.cbioportal.org/mixed_allen_2018.tar.gz`, Miao et al. 2018). Link zero-copy into
        `local-data-warehouse/broad_dfci_mixed_solid_wes_2018/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_BROAD_DFCI_MIXED_2018` (`d1_broad_dfci_mixed_2018.parquet`, 246 unique
        microsatellite-stable ICB-treated solid-tumour WES patients from Broad/DFCI x 1,522 columns mapped to the
        750-gene panel union, 1 tumour per patient verified).

        - Target: `harmonized_cancer_family` (4 solid-tumour families: Skin 151, Lung 56, Urinary_Tract 27,
          HeadAndNeck 12; 0 missing values). `HeadAndNeck` has only 12 patients (4 per test fold in 3-fold CV),
          surfaced as a Tier-2 small-class review item (`TP-5`, `TP-8`, `BIO-TP5`).
        - Dropped non-features: `patient_id` and `sample_id` (identifiers whose string prefixes literally encode the
          cancer type, e.g. `BLADDER-*` and `BLCA-*`, CLEAN-3, LEAK-10), `cohort`, `centre`, `seq_assay_id`,
          `gene_panel`, and `dna_panel_genes_measured` (constants), and `cancer_type` (1:1 copy of the 4-class
          target, LEAK-10).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): all 753 copy-number columns (750 `cna_*` + 3
          `dna_cna_*`) are 100% NaN because the cBioPortal release ships somatic mutations without a gene-level CNA
          matrix; dropping those 753 all-missing columns, 55 zero-variance mutation columns, and 16 exact duplicate
          rare-mutation columns (10 groups co-occurring in single hypermutated tumours) leaves 689 complete
          mutation-only features (679 `mut_*` + 10 `dna_*`, 0.0% missingness, 0 duplicate feature rows).
        - Note (original study purpose and class skew): Miao et al. (2018) collected this cohort to study immune
          checkpoint blockade response; repurposing it for 4-class cancer typing yields strong UV-signature
          separability for melanoma (`Skin`, 61.4% of rows) but limited sample size for `HeadAndNeck`.
    """
    splits_comment = """
        Random stratified folds over the 246 unique patients (one tumour per patient, leaf `L-PLACE.random`). All
        patients belong to one collated Broad/DFCI immunotherapy cohort with no per-patient sequencing date released;
        the rarest class (`HeadAndNeck`, n = 12) contributes 4 test patients per fold.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        immunotherapy patients were accrued across multi-year Broad/DFCI clinical studies, but no sequencing or
        treatment date is released per patient, so calendar time is lost. A dated clinical cohort would test
        prospective stability across newer sequencing pipelines and tumour mixes.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across independent hospitals and laboratories, which whole
        centres held out would test, but this release records only a single collated cohort (`Broad_DFCI`) with no
        sub-study or hospital identifier. Overlap left: every test fold shares the same WES pipeline and trial mix
        as training.
        """,
    )

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Miao et al. (2018) study immune checkpoint blockade response rather than 4-class tissue-of-origin "
            "classification (MET-5, MET-8, MET-11); multiclass log loss scores calibrated tissue-of-origin "
            "probabilities."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert df["patient_id"].nunique() == len(df), "Expected 1 tumour per unique patient_id"
        df = drop_columns(df, list(NON_FEATURE_DROP))

        feat_cols = [c for c in df.columns if c != self.target]
        all_nan_cols = [c for c in feat_cols if df[c].isna().all()]
        assert len(all_nan_cols) == EXPECTED_ALL_NAN_COLS, (
            f"Expected {EXPECTED_ALL_NAN_COLS} all-NaN cols, got {len(all_nan_cols)}"
        )
        df = drop_columns(df, all_nan_cols)

        rem_cols = [c for c in df.columns if c != self.target]
        const_cols = [c for c in rem_cols if df[c].nunique(dropna=True) <= 1]
        assert len(const_cols) == EXPECTED_CONST_COLS, (
            f"Expected {EXPECTED_CONST_COLS} const cols, got {len(const_cols)}"
        )
        df = drop_columns(df, const_cols)

        rem_cols = [c for c in df.columns if c != self.target]
        dup_cols = _find_exact_duplicate_columns(df, rem_cols)
        assert len(dup_cols) == EXPECTED_DUP_COLS, f"Expected {EXPECTED_DUP_COLS} dup cols, got {len(dup_cols)}"
        df = drop_columns(df, dup_cols)

        assert df.shape[1] - 1 == EXPECTED_FINAL_FEATURES, (
            f"Expected {EXPECTED_FINAL_FEATURES} features, got {df.shape[1] - 1}"
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        class_tbl = raw["harmonized_cancer_family"].value_counts().rename("patients").to_frame()
        class_tbl["per_test_fold_approx"] = (class_tbl["patients"] / 3.0).round(1)
        cleanup = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    raw.shape[1] - 9,
                    EXPECTED_ALL_NAN_COLS,
                    EXPECTED_CONST_COLS,
                    EXPECTED_DUP_COLS,
                    df.shape[1] - 1,
                ]
            },
            index=pd.Index(
                [
                    "unique patients (rows)",
                    "raw union-panel features",
                    "dropped all-NaN CNA columns (absent in release)",
                    "dropped zero-variance mutation columns",
                    "dropped exact duplicate rare-mutation columns",
                    "shipped mutation-only features",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Small 4-class ICB cohort with HeadAndNeck n = 12",
                why=(
                    "61.4% of tumours are Skin melanoma while HeadAndNeck has only 12 patients (4 per test fold in "
                    "3-fold CV); kept intact per TP-8 and raised for curator review."
                ),
                evidence=class_tbl,
            ),
            Decision(
                title="Dropped 753 missing CNA columns, 71 constant/duplicate columns, and leaking IDs",
                why=(
                    "`patient_id` and `sample_id` encode cancer type prefixes directly, and all 753 CNA columns are "
                    "100% NaN; dropping them with 55 constants and 16 duplicates leaves 689 complete features."
                ),
                evidence=cleanup,
            ),
        ]
