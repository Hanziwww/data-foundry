"""Curated dataset definition for `cuplr_wgs_tissue_of_origin` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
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
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
    drop_columns,
)

BIOGAPS_ID = "D1_CUPLR_WGS_ZENODO"
NON_FEATURE_DROP = (
    "patient_id",
    "sample_id",
    "cohort",
    "cancer_type",
)
GENDER_LABELS = {False: "male", True: "female"}

EXPECTED_CONST_COLS = 467
EXPECTED_DUP_COLS = 41
EXPECTED_FINAL_FEATURES = 3623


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


class CuplrWgsTissueOfOrigin(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a tumour belong to from its whole-genome somatic mutation profile?",
        use_case=(
            "A molecular tumour board or pathologist predicts the tissue of origin of a cancer of unknown primary "
            "from whole-genome sequencing already performed for treatment selection, guiding site-specific therapy "
            "when histology and immunohistochemistry are inconclusive."
        ),
        row=(
            "One unique tumour patient profiled by whole-genome sequencing across 7,043 patients: 4,393 metastatic "
            "tumours from the Hartwig Medical Foundation and 2,650 primary tumours from PCAWG."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 17 solid and hematologic tissue-of-origin "
            "families (from Mesothelium with 41 patients to Gastrointestinal with 1,080)."
        ),
        known=(
            "3,623 genome-wide somatic features extracted from whole-genome sequencing: regional mutational density "
            "bins, somatic gene alterations, chromosomal-arm copy-number gains, mutational signatures, structural "
            "variants, gene fusions, viral insertions, mutational load, genome ploidy, and patient sex."
        ),
        split=(
            "Random patients stratified by cancer family across the pooled Hartwig and PCAWG cohorts, so test folds "
            "stand for new patients from the same two sequencing consortia."
        ),
        changes=(
            "Dropped patient and sample identifiers, the cohort indicator, the finer 37-class cancer label, 467 "
            "zero-variance columns, and 41 chromosomal-arm loss columns that are exact copies of the gain columns; "
            "decoded biological sex and cast 584 binary alteration indicators to 0/1 integers."
        ),
        fit="approximate",
        fit_reason=(
            "Patients with known primary sites stand in for true cancers of unknown primary, and pooling metastatic "
            "Hartwig tumours with primary PCAWG tumours introduces pipeline and stage shifts across classes; "
            "transfer to an unseen sequencing pipeline or clinical centre is not tested by random folds."
        ),
    )

    unique_name = "cuplr_wgs_tissue_of_origin"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41467-022-31666-w",
            license="CC BY 4.0",
            year="2022",
            bibtex="""
                @article{nguyen2022cuplr,
                  title   = {Machine learning-based tissue of origin classification for cancer of unknown primary
                             diagnostics using genome-wide mutation features},
                  author  = {Nguyen, Luan and Van Hoeck, Arne and Cuppen, Edwin},
                  journal = {Nature Communications},
                  volume  = {13},
                  pages   = {4013},
                  year    = {2022},
                  doi     = {10.1038/s41467-022-31666-w},
                  note    = {Feature matrix: Zenodo, https://doi.org/10.5281/zenodo.5939805}
                }
            """,
        ),
        Source(
            role="copy",
            name="Zenodo CUPLR feature matrix",
            platform="Other",
            url="https://doi.org/10.5281/zenodo.5939805",
            license="CC BY 4.0",
            year="2022",
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_cuplr_wgs.parquet`, 154.42 MB, SHA-256 `5e5d441e1fe362fe...`),
        assembled from the open Zenodo CUPLR feature matrix (`https://doi.org/10.5281/zenodo.5939805`, CC BY 4.0,
        Nguyen, Van Hoeck and Cuppen 2022). Link zero-copy into
        `local-data-warehouse/cuplr_wgs_tissue_of_origin/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_CUPLR_WGS_ZENODO` (`d1_cuplr_wgs.parquet`, 7,043 unique WGS tumour patients
        x 4,136 columns, 0% missing values), derived from the published Hartwig Medical Foundation (HMF, n = 4,393
        metastatic) and PCAWG (n = 2,650 primary) CUPLR feature table with Unknown CUP cases and multi-biopsy patient
        duplicates already removed (every HMF patient stem and PCAWG donor ID appears exactly once).

        - Target: `harmonized_cancer_family` (17 nominal primary tissue-of-origin classes, minimum 41 Mesothelium,
          maximum 1,080 Gastrointestinal, 0 missing values).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cancer_type` (finer
          37-class subtype directly mapping to the target, LEAK-10), and `cohort` (`HMF` vs `PCAWG`, heavily
          confounded with cancer family, e.g. Mesothelium 41 HMF vs 0 PCAWG, Lung 555 vs 88, Hematologic 27 vs 271,
          LEAK-33).
        - Dropped constant columns (CLEAN-5): 467 zero-variance feature columns (282 `gene.*`, 183 `rmd.*`, and 2
          `viral_ins.*`: `viral_ins.HCV` and `viral_ins.HTLV`).
        - Dropped exact duplicate columns (CLEAN-5): all 41 `chrom_arm.loss.*` columns are bit-for-bit identical to
          their paired `chrom_arm.gain.*` columns (all values >= 1.0, range 1.0 to 12.67) in the published matrix, so
          all 41 redundant `chrom_arm.loss.*` columns are dropped.
        - Dtypes: `gender.gender` is decoded from boolean (`False` = `male`, 3,600 patients including all 588
          Prostate; `True` = `female`, 3,443 patients including all 443 Gynecologic and 999 of 1,007 Breast) and
          declared categorical (fair clinical input known at diagnosis). The remaining 584 non-constant boolean
          genomic alteration indicators (530 `gene.*`, 46 `fusion.*`, 7 `viral_ins.*`, and `genome.has_wgd`) are cast
          to `int8` (0/1) so mutation and structural alteration presence aligns cleanly with numeric count features.
        - Note: `sigs.SBS7` and `sigs.DBS1` show strong univariate association with `Skin` (UV radiation mutational
          signatures in cutaneous melanoma); this is genuine tumour biology rather than leakage.
        - Note (cohort shift): HMF (metastatic, Hartwig pipeline) and PCAWG (primary, ICGC/TCGA consensus pipeline)
          differ in both class composition and bioinformatics calling; because only two cohorts exist, random folds
          mix both cohorts and cannot measure unseen-pipeline transfer.
    """
    splits_comment = """
        Random stratified folds over the 7,043 deduplicated patients (one tumour per patient, leaf `L-PLACE.random`).
        The two source consortia (Hartwig metastatic and PCAWG primary) are too few groups for leave-one-cohort-out
        cross-validation, and one class (Mesothelium, n = 41) occurs only in Hartwig; cross-cohort transfer between
        Hartwig and PCAWG is evaluated separately in the record's review rather than as the benchmark split.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        tumours were accrued over years across Hartwig CPCT-02 and international PCAWG studies, but no sequencing or
        diagnosis date is released per patient, so calendar time is lost. A dated release would test whether tissue
        of origin classifiers remain calibrated across evolving sequencing chemistry and clinical referral mixes.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical deployment predicts tissue of origin for patients sequenced at other hospitals and bioinformatics
        pipelines, which whole centres or pipelines held out would test, but this release contains only two cohorts
        (Hartwig metastatic and PCAWG primary), too few groups to hold out and with Mesothelium absent from PCAWG.
        Overlap left: every test fold mixes Hartwig and PCAWG tumours from pipelines seen in training.
        """,
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "`fusion.TMPRSS2_ERG = 1` occurs in 290 of 588 Prostate tumours (100.0% Prostate) and 0 non-Prostate "
            "tumours: the androgen-regulated TMPRSS2::ERG ETS gene fusion is the canonical pathognomonic molecular "
            "hallmark of prostate adenocarcinoma (Tomlins et al. 2005), not target leakage."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Nguyen et al. (2022) report per-class and micro-averaged recall, precision, and top-2 accuracy side by "
            "side without specifying a single cost matrix or proper scoring rule (MET-5, MET-8, MET-11); multiclass "
            "log loss evaluates calibrated tissue-of-origin probabilities needed for CUP diagnostic triage."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert df["patient_id"].nunique() == len(df), "Expected 1 tumour per unique patient_id"
        df = drop_columns(df, list(NON_FEATURE_DROP))

        feat_cols = [c for c in df.columns if c != self.target]
        const_cols = [c for c in feat_cols if df[c].nunique(dropna=True) <= 1]
        assert len(const_cols) == EXPECTED_CONST_COLS, (
            f"Expected {EXPECTED_CONST_COLS} const cols, got {len(const_cols)}"
        )
        df = drop_columns(df, const_cols)

        rem_cols = [c for c in df.columns if c != self.target]
        dup_cols = _find_exact_duplicate_columns(df, rem_cols)
        assert len(dup_cols) == EXPECTED_DUP_COLS, f"Expected {EXPECTED_DUP_COLS} dup cols, got {len(dup_cols)}"
        assert all(c.startswith("chrom_arm.loss.") for c in dup_cols), f"Unexpected duplicate cols: {dup_cols[:5]}"
        df = drop_columns(df, dup_cols)

        df = decode(df, {"gender.gender": GENDER_LABELS})
        bool_cols = [c for c in df.columns if c != self.target and pd.api.types.is_bool_dtype(df[c])]
        if bool_cols:
            df[bool_cols] = df[bool_cols].astype(np.int8)

        assert df.shape[1] - 1 == EXPECTED_FINAL_FEATURES, (
            f"Expected {EXPECTED_FINAL_FEATURES} features, got {df.shape[1] - 1}"
        )
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["gender.gender"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        cohort_tbl = pd.crosstab(raw["harmonized_cancer_family"], raw["cohort"], margins=True)
        cleanup = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int(raw["patient_id"].nunique()),
                    raw.shape[1] - 5,
                    EXPECTED_CONST_COLS,
                    EXPECTED_DUP_COLS,
                    df.shape[1] - 1,
                ]
            },
            index=pd.Index(
                [
                    "patients (rows)",
                    "unique patient_id values",
                    "raw feature columns",
                    "dropped zero-variance columns",
                    "dropped duplicate chrom_arm.loss.* columns",
                    "shipped feature columns",
                ],
                name="item",
            ),
        )
        return [
            Decision(
                title="Dropped 467 zero-variance and 41 duplicate chrom_arm.loss.* columns",
                why=(
                    "467 raw features are constant across all 7,043 tumours, and all 41 `chrom_arm.loss.*` columns "
                    "are exact copies of their paired `chrom_arm.gain.*` columns (all >= 1.0); dropping them obeys "
                    "CLEAN-5 with zero information loss."
                ),
                evidence=cleanup,
            ),
            Decision(
                title="Dropped cohort indicator despite HMF vs PCAWG class skew",
                why=(
                    "`cohort` (`HMF` metastatic vs `PCAWG` primary) is strongly confounded with cancer family "
                    "(e.g. Mesothelium 41 vs 0, Lung 555 vs 88, Hematologic 27 vs 271) and is not a patient property "
                    "(LEAK-33)."
                ),
                evidence=cohort_tbl,
            ),
        ]
