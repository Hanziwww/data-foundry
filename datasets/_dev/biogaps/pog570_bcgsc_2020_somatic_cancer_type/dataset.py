"""Curated dataset definition for `pog570_bcgsc_2020_somatic_cancer_type` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_POG570_BCGSC_2020"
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

EXPECTED_ALL_NAN_COLS = 17
EXPECTED_CONST_COLS = 99
EXPECTED_DUP_COLS = 34
EXPECTED_FINAL_FEATURES = 1363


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


class Pog570Bcgsc2020SomaticCancerType(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a metastatic tumour belong to from its BC Cancer POG570 WGS panel profile?",
        use_case=(
            "A molecular tumour board classifies the primary tissue of origin of a metastatic cancer of unknown "
            "primary from whole-genome somatic mutation and copy-number profiles mapped onto clinical cancer-panel "
            "genes."
        ),
        row=(
            "One unique metastatic cancer patient profiled by whole-genome sequencing at BC Cancer (POG570, "
            "Canada) across 525 patients."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 11 solid and hematologic cancer families (from "
            "Hematologic with 11 patients to Breast with 148)."
        ),
        known=(
            "1,363 complete somatic DNA features projected onto the 750-gene panel union: binary nonsilent "
            "mutation status across 619 genes, five-level copy-number calls across 731 genes, and 13 mutation, "
            "CNA, and 6-channel single-base-substitution summary statistics."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre Canadian cohort, so test folds "
            "stand for new metastatic patients sequenced at BC Cancer."
        ),
        changes=(
            "Dropped patient and sample identifiers, constant cohort, centre, and assay columns, the finer 15-class "
            "cancer label, 17 all-missing columns, 99 zero-variance columns, and 34 exact duplicate feature columns."
        ),
        fit="approximate",
        fit_reason=(
            "Small single-centre cohort of heavily treated metastatic patients with known primaries standing in for "
            "cancers of unknown primary; three rarest classes hold only 11 to 14 patients (3 to 5 per test fold), "
            "placing standalone evaluation in Tier 2."
        ),
    )

    unique_name = "pog570_bcgsc_2020_somatic_cancer_type"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=pog570_bcgsc_2020",
            license="Open Academic Terms (cBioPortal)",
            year="2020",
            bibtex="""
                @article{pleasance2020pan,
                  title   = {Pan-cancer analysis of advanced patient tumors reveals interactions between therapy and
                             genomic landscapes},
                  author  = {Pleasance, Erin and Titmuss, Emma and Williamson, Laura and Kwan, Helen and
                             Culibrk, Luka and Zhao, Eric Y and Dixon, Katherine and Fan, Kevin and Bowlby, Reanne
                             and Jones, Martin R and others},
                  journal = {Nature Cancer},
                  volume  = {1},
                  pages   = {452--468},
                  year    = {2020},
                  doi     = {10.1038/s43018-020-0050-6}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_pog570_bcgsc_2020.parquet`, 0.95 MB, SHA-256 `1d52704a7c151da7...`),
        assembled from cBioPortal `pog570_bcgsc_2020` (`https://datahub.assets.cbioportal.org/pog570_bcgsc_2020.tar.gz`,
        Pleasance et al. 2020). Link zero-copy into `local-data-warehouse/pog570_bcgsc_2020_somatic_cancer_type/`
        via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_POG570_BCGSC_2020` (`d1_pog570_bcgsc_2020.parquet`, 525 unique metastatic
        WGS patients from BC Cancer x 1,522 columns mapped to the 750-gene panel union, 1 tumour per patient verified).

        - Target: `harmonized_cancer_family` (11 cancer families, 0 missing values). Three smallest classes fall
          below 15 patients (`Hematologic` 11, `HeadAndNeck` 12, `CNS` 14 -> 3 to 5 test patients per 3-fold split),
          surfaced as a Tier-2 small-class review item (`TP-8`, `BIO-TP5`).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort`, `centre`,
          `seq_assay_id`, `gene_panel`, and `dna_panel_genes_measured` (constants), and `cancer_type` (finer 15-class
          subtype leak, LEAK-10).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): 17 all-missing union columns, 99 zero-variance
          columns, and 34 exact duplicate feature columns across 23 groups (32 rare single-mutant gene columns
          co-occurring in the same hypermutated tumour plus 2 co-amplified adjacent CNA genes, `cna_FGF4` ==
          `cna_FGF3` and `cna_SERPINB4` == `cna_SERPINB3`). All 1,363 retained features have 0.0% missing values and
          0 duplicate feature rows.
        - Note: completely patient-disjoint (0 overlap) from MSK, TCGA, OrigiMed, and CUPLR; clean external Canadian
          metastatic WGS shift cohort.
    """
    splits_comment = """
        Random stratified folds over the 525 unique patients (one tumour per patient, leaf `L-PLACE.random`). Every
        patient was sequenced at BC Cancer (`BCGSC_Canada`) with no per-patient biopsy date released; the three
        smallest classes (11 to 14 patients) yield 3 to 5 test patients per fold.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        advanced cancer patients were enrolled in POG570 between 2012 and 2017, but no biopsy or sequencing date is
        released per patient, so calendar time is lost. A dated release would test prospective stability across
        changing metastatic treatment eras.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across external oncology centres, which whole hospitals held
        out would test, but every tumour in POG570 comes from a single Canadian sequencing programme (`BCGSC_Canada`).
        Overlap left: every test fold shares BC Cancer's WGS pipeline and referral mix with training.
        """,
    )
    accepted_check_warnings = {
        "dataset_missing_value_sentinel": (
            "Six chromosome 8p copy-number columns (including `cna_ATP6V1B2` 44.2%, `cna_BLK` 43.0%, `cna_DUSP4` "
            "42.7%, `cna_ESCO2` 41.5%, and `cna_GATA4` 42.9%) frequently take `-1`, which in 5-level GISTIC2 coding "
            "`{-2, -1, 0, 1, 2}` denotes real biological hemizygous (shallow) chr8p loss, not a missing sentinel."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Pleasance et al. (2020) analyse metastatic genomic landscapes without fixing a tissue-of-origin loss "
            "(MET-5, MET-8, MET-11); multiclass log loss scores calibrated tissue-of-origin probabilities."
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
                    "dropped all-NaN columns",
                    "dropped zero-variance columns",
                    "dropped exact duplicate columns",
                    "shipped complete features",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Small-class tail across 11 metastatic cancer families",
                why=(
                    "Three classes (`Hematologic` 11, `HeadAndNeck` 12, `CNS` 14) fall below 15 patients, yielding "
                    "3 to 5 test patients per fold in 3-fold CV; kept intact per TP-8 and raised for curator review."
                ),
                evidence=class_tbl,
            ),
            Decision(
                title="Dropped 17 empty, 99 constant, and 34 duplicate columns",
                why="Obeys CLEAN-5 and leaves 1,363 complete features with 0% missing values.",
                evidence=cleanup,
            ),
        ]
