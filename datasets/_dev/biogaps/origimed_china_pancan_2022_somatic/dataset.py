"""Curated dataset definition for `origimed_china_pancan_2022_somatic` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_ORIGIMED_CHINA_PANCAN_2022"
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

EXPECTED_ALL_NAN_COLS = 653
EXPECTED_CONST_COLS = 4
EXPECTED_DUP_COLS = 3
EXPECTED_FINAL_FEATURES = 853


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


class OrigimedChinaPancan2022Somatic(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a tumour belong to from its uniform 450-gene OrigiMed YuanSu panel profile?",
        use_case=(
            "A molecular tumour board or pathologist classifies the tissue of origin of a cancer of unknown primary "
            "from clinical targeted DNA sequencing in an East Asian clinical oncology setting when histology and "
            "immunohistochemistry are inconclusive."
        ),
        row=(
            "One unique Chinese solid-tumour patient profiled on the uniform 450-gene OrigiMed YuanSu clinical "
            "sequencing panel across 10,074 patients."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 13 solid-tumour families (from Thyroid with 32 "
            "patients to Gastrointestinal with 2,832)."
        ),
        known=(
            "853 complete somatic DNA panel features measured uniformly across all patients: binary nonsilent "
            "mutation status across 446 genes, focal copy-number calls across 394 genes, and 13 panel-wide "
            "mutation, CNA, and 6-channel single-base-substitution summaries."
        ),
        split=(
            "Random patients stratified by cancer family across the OrigiMed cohort, so test folds stand for new "
            "patients sequenced on the same clinical 450-gene panel."
        ),
        changes=(
            "Dropped patient and sample identifiers, constant cohort, centre, and assay columns, the finer 17-class "
            "cancer label, 653 off-panel all-missing union columns, 4 constant columns, and 3 exact duplicate CNA "
            "columns; retained all mutation-quiet patients."
        ),
        fit="approximate",
        fit_reason=(
            "Known primary solid tumours from one commercial Chinese clinical sequencing network stand in for true "
            "cancers of unknown primary, with tertiary referral selection bias and no multi-centre hospital key to "
            "test cross-laboratory transfer."
        ),
    )

    unique_name = "origimed_china_pancan_2022_somatic"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=pan_origimed_2020",
            license="Open Academic Terms (cBioPortal)",
            year="2022",
            bibtex="""
                @article{wu2022genomic,
                  title   = {Genomic landscape of Chinese patients with solid tumors},
                  author  = {Wu, Lin and Yao, Hui and Chen, Hua and Wang, Anqi and Guo, Kun and Gou, Wenfeng and
                             Yu, Yixiang and Li, Xi and Yao, Ming and Yuan, Shuai and others},
                  journal = {Nature Communications},
                  volume  = {13},
                  pages   = {4121},
                  year    = {2022},
                  doi     = {10.1038/s41467-022-31780-9}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_origimed_china_pancan_2022.parquet`, 1.26 MB, SHA-256
        `3a4e7874ebc5f7d2...`), assembled from cBioPortal `pan_origimed_2020`
        (`https://datahub.assets.cbioportal.org/pan_origimed_2020.tar.gz`, Wu et al. 2022). Link zero-copy into
        `local-data-warehouse/origimed_china_pancan_2022_somatic/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_ORIGIMED_CHINA_PANCAN_2022` (`d1_origimed_china_pancan_2022.parquet`, 10,074
        unique Chinese solid-tumour patients x 1,522 columns mapped to the 750-gene cross-cohort panel union, 1 tumour
        per patient verified).

        - Target: `harmonized_cancer_family` (13 solid-tumour families, minimum 32 Thyroid and 33 Thymus, maximum
          2,832 Gastrointestinal, 0 missing values).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort`, `centre`,
          `seq_assay_id`, `gene_panel`, and `dna_panel_genes_measured` (all constant across the uniform 450-gene
          YuanSu panel), and `cancer_type` (finer 17-class subtype leak, LEAK-10).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): 653 all-missing off-panel columns from the
          750-gene union alignment, 4 zero-variance columns, and 3 exact duplicate CNA columns (`cna_SLIT2` ==
          `cna_ADAM29`, `cna_FANCM` == `cna_ATM`, `cna_UGT1A1` == `cna_BARD1`, each altered in only a single shared
          tumour). All 853 retained features have 0.0% missing values, avoiding the intra-cohort panel-era missingness
          shift seen in multi-version MSK cohorts.
        - Duplicate feature rows kept (LEAK-18): 566 distinct patients share 79 sparse discrete panel profiles
          (487 repeat rows, 81 conflicting-label repeats), including 534 with zero focal CNAs and 272 with zero
          mutations and zero CNAs on the 450-gene panel. Every row is a distinct patient and is kept.
        - Note: completely patient-disjoint (0 overlap) from the MSK, TCGA, and CUPLR cohorts.
    """
    splits_comment = """
        Random stratified folds over the 10,074 unique patients (one tumour per patient, leaf `L-PLACE.random`). All
        tumours were profiled by a single commercial sequencing network (`OrigiMed_China`) on one uniform 450-gene
        panel with no per-patient sequencing date or hospital identifier released.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were sequenced clinically between 2017 and 2019, but no calendar date is released per patient, so
        time is lost. A dated release would test prospective stability across evolving referral patterns in Chinese
        oncology centres.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across independent hospitals and sequencing laboratories, which
        whole sites held out would test, but this release records only a single clinical sequencing network
        (`OrigiMed_China`) with no hospital identifier. Overlap left: every test fold shares the same assay pipeline
        and referral network as training.
        """,
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "The 487 repeat feature rows are distinct patients (unique `patient_id`) with sparse discrete 450-gene "
            "panel profiles: 534 of the 566 involved patients have zero focal CNAs and 272 have zero nonsilent "
            "mutations and zero CNAs (natural panel-quiet tumours, LEAK-18)."
        ),
        "dataset_conflicting_duplicate_rows": (
            "The 81 conflicting duplicate rows occur among distinct patients whose tumours share identical sparse or "
            "all-zero 450-gene panel profiles across different cancer families, reflecting finite panel coverage."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Wu et al. (2022) report a pan-cancer genomic landscape without fixing a tissue-of-origin loss, and CUP "
            "panel classifiers evaluate multiple threshold and ranking metrics side by side (MET-5, MET-8, MET-11); "
            "multiclass log loss evaluates calibrated tissue-of-origin probabilities."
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
        feat_cols = [c for c in df.columns if c != self.target]
        dup_mask = df[feat_cols].duplicated(keep=False)
        dup_sub = df.loc[dup_mask]
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    raw.shape[1] - 9,
                    EXPECTED_ALL_NAN_COLS,
                    EXPECTED_CONST_COLS,
                    EXPECTED_DUP_COLS,
                    len(feat_cols),
                    int(df[feat_cols].isna().sum().sum()),
                    int(df[feat_cols].duplicated().sum()),
                    int(((dup_sub["dna_mut_total_nonsilent"] == 0) & (dup_sub["dna_cna_altered_frac"] == 0)).sum()),
                ]
            },
            index=pd.Index(
                [
                    "unique patients (rows)",
                    "raw union-panel features",
                    "dropped off-panel all-NaN columns",
                    "dropped zero-variance columns",
                    "dropped exact duplicate CNA columns",
                    "shipped uniform-panel features",
                    "missing cells in shipped features",
                    "repeat feature rows (distinct patients)",
                    "shared-profile patients with zero mutations and zero CNAs",
                ],
                name="metric",
            ),
        )
        class_tbl = raw["harmonized_cancer_family"].value_counts().rename("patients").to_frame()
        return [
            Decision(
                title="Stripped 653 off-panel union columns leaving 853 complete features",
                why=(
                    "OrigiMed YuanSu assays one uniform 450-gene panel across all 10,074 patients; dropping off-panel "
                    "union padding, 4 constants, and 3 exact duplicate CNA columns leaves 0% missing values."
                ),
                evidence=summary,
            ),
            Decision(
                title="Cancer family class distribution (13 classes, min 32 Thyroid)",
                why="All 13 families clear 30+ patients (~10+ per fold in 3-fold CV).",
                evidence=class_tbl,
            ),
        ]
