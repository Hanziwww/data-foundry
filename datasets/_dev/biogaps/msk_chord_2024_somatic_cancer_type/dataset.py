"""Curated dataset definition for `msk_chord_2024_somatic_cancer_type` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_MSK_CHORD_2024"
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

EXPECTED_ALL_NAN_COLS = 296
EXPECTED_CONST_COLS = 203
EXPECTED_DUP_COLS = 5
EXPECTED_FINAL_FEATURES = 1009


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


class MskChord2024SomaticCancerType(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which of five major primary cancer families does a tumour belong to from its MSK-CHORD targeted panel profile?",
        use_case=(
            "A molecular tumour board classifies the primary site of a solid tumour across five high-prevalence "
            "cancer families from clinical MSK-IMPACT targeted DNA sequencing when pathology is inconclusive."
        ),
        row=(
            "One unique Memorial Sloan Kettering Cancer Center patient across 24,950 patients profiled on clinical "
            "MSK-IMPACT panels spanning five assay versions (primarily IMPACT341 through IMPACT505)."
        ),
        predicted=(
            "The tumour's primary cancer family across 5 major solid-tumour families: Lung (7,769), "
            "Gastrointestinal (5,526), Breast (5,356), Prostate (3,203), and Pancreas (3,096)."
        ),
        known=(
            "1,009 somatic DNA panel features measured at sequencing: binary nonsilent mutation status across 500 "
            "genes, focal copy-number calls across 496 genes, and 13 panel-wide mutation, CNA, and 6-channel "
            "single-base-substitution summaries; off-panel genes stay missing."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre cohort, so test folds stand for "
            "new patients sequenced at Memorial Sloan Kettering under the same panel-version mix."
        ),
        changes=(
            "Dropped patient and sample identifiers, cohort, centre, assay and panel-size metadata, the duplicate "
            "cancer-type column, 296 all-missing columns, 203 constant-when-non-null panel-only columns, and 5 exact "
            "duplicate CNA columns; kept natural panel-era missingness and mutation-quiet patients."
        ),
        fit="approximate",
        fit_reason=(
            "Restricted to 5 known major solid-tumour families at a single tertiary cancer centre rather than a full "
            "cancer-of-unknown-primary differential, with 52% patient overlap against MSK-MET 2021 and strong "
            "panel-era class-mix shifts across IMPACT341 through IMPACT505."
        ),
    )

    unique_name = "msk_chord_2024_somatic_cancer_type"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=msk_chord_2024",
            license="Open Academic Terms (cBioPortal)",
            year="2024",
            bibtex="""
                @article{jee2024automated,
                  title   = {Automated real-world data integration improves cancer outcome prediction},
                  author  = {Jee, Justin and Fong, Christopher and Pichotta, Karl and Tran, Thinh Ngoc and
                             Luthra, Anisha and Waters, Michele and Fu, Chenlian and Altoe, Mirella and
                             Liu, Si-Yang and Maron, Steven B and others},
                  journal = {Nature},
                  volume  = {636},
                  pages   = {728--736},
                  year    = {2024},
                  doi     = {10.1038/s41586-024-08167-5}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_msk_chord_2024.parquet`, 2.22 MB, SHA-256 `a46ee1050c9555a2...`),
        assembled from cBioPortal `msk_chord_2024` (`https://datahub.assets.cbioportal.org/msk_chord_2024.tar.gz`,
        Jee et al. 2024). Link zero-copy into `local-data-warehouse/msk_chord_2024_somatic_cancer_type/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_MSK_CHORD_2024` (`d1_msk_chord_2024.parquet`, 24,950 unique MSK-CHORD
        patients x 1,522 columns mapped to the 750-gene cross-cohort panel union, 1 tumour per patient verified).

        - Target: `harmonized_cancer_family` (5 major solid-tumour families: Lung 7,769, Gastrointestinal 5,526,
          Breast 5,356, Prostate 3,203, Pancreas 3,096; 0 missing values).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort` and `centre`
          (constants), `cancer_type` (1:1 copy of the 5-class target, LEAK-10), and assay/panel metadata
          (`seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, LEAK-33).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): 296 all-missing off-panel columns, 203 columns
          that are constant 0.0 whenever non-null (mostly genes present only on the two `IMPACT-HEME-400` patients or
          never altered on `IMPACT505`, which acted solely as panel-era missingness flags), and 5 exact duplicate
          adjacent-locus CNA columns (`cna_USP8` == `cna_CYP19A1`, `cna_H3C3` == `cna_H3C1`, `cna_H3C12` ==
          `cna_H3C10`, and `cna_H3C6`/`cna_H3C7` == `cna_H3C4`). 1,009 active features remain (500 `mut_*`, 496
          `cna_*`, and 13 `dna_*` summaries; 7.67% overall missingness).
        - Anomaly (`Class-dependent Recording`, LEAK-13): assay versions span `IMPACT341` (1,017), `IMPACT410`
          (3,965), `IMPACT468` (12,848), `IMPACT505` (7,118), and `IMPACT-HEME-400` (2, both Prostate), with strong
          class-share shifts across panel eras (Breast 31.3% in IMPACT341 vs 14.9% in IMPACT505; Pancreas 3.2% vs
          15.4%). Natural off-panel missingness is kept un-imputed (CLEAN-2) and its shortcut is quantified in the
          record review. Additionally, 1,121 `cna_*` cells across 237 genes carry `-1.5` (shallow/hemizygous calls
          from cBioPortal) alongside `{-2, 0, 2}`, and 6 `IMPACT505` patients lack CNA summaries; both are kept as
          published.
        - Duplicate feature rows kept (LEAK-18): 2,190 distinct patients share 297 sparse discrete panel profiles
          (1,893 repeat rows, 163 conflicting-label repeats), including 2,107 with zero focal CNAs and 928 with zero
          mutations and zero CNAs; every row is a distinct patient and stays.
        - Note (cross-release overlap, PROV-6): 13,015 of 24,950 patients (52.2%) overlap with
          `msk_met_2021_somatic_cancer_type` and 4,261 with `msk_impact_2017_somatic_cancer_type`; surfaced in the
          record review as a 2nd-Tier overlap decision.
    """
    splits_comment = """
        Random stratified folds over the 24,950 unique patients (one tumour per patient, leaf `L-PLACE.random`). All
        patients come from one tertiary hospital (MSK) with no per-patient sequencing date released; panel versions
        correspond to coarse eras too few for temporal windows.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were sequenced at MSK between 2014 and 2022, but no per-patient sequencing date is released in this
        somatic panel table and the panel versions form too few coarse periods for temporal windows. A dated release
        would test forward generalisation as referral cohorts and panels evolve.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models must transfer to other hospitals and sequencing laboratories, which whole
        centres held out would test, but every patient in MSK-CHORD comes from a single institution (MSK). Overlap
        left: every test fold shares MSK's sequencing pipeline and panel-era mix with training.
        """,
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "The 1,893 repeat feature rows are distinct MSK-CHORD patients (unique `patient_id`) with sparse discrete "
            "targeted-panel profiles: 2,107 of the 2,190 involved patients have zero focal CNAs and 928 have zero "
            "nonsilent mutations and zero CNAs on the clinical panel (natural panel-quiet tumours, LEAK-18)."
        ),
        "dataset_conflicting_duplicate_rows": (
            "The 163 conflicting duplicate rows (0.65%) occur among distinct patients whose tumours share identical "
            "sparse or all-zero targeted-panel profiles across different cancer families."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Jee et al. (2024) evaluate clinical survival and multimodal outcome prediction rather than 5-class "
            "tissue-of-origin typing (MET-5, MET-8, MET-11); multiclass log loss scores calibrated tissue-of-origin "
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
        panel_tbl = pd.crosstab(raw["seq_assay_id"], raw["harmonized_cancer_family"], margins=True)
        feat_cols = [c for c in df.columns if c != self.target]
        dup_mask = df[feat_cols].duplicated(keep=False)
        dup_sub = df.loc[dup_mask]
        cleanup = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    EXPECTED_ALL_NAN_COLS,
                    EXPECTED_CONST_COLS,
                    EXPECTED_DUP_COLS,
                    len(feat_cols),
                    int(df[feat_cols].duplicated().sum()),
                    int(
                        (
                            (dup_sub["dna_mut_total_nonsilent"].fillna(0) == 0)
                            & (dup_sub["dna_cna_altered_frac"].fillna(0) == 0)
                        ).sum()
                    ),
                ]
            },
            index=pd.Index(
                [
                    "unique patients (rows)",
                    "dropped all-NaN union columns",
                    "dropped constant-when-non-null panel columns",
                    "dropped exact duplicate CNA columns",
                    "shipped active features",
                    "repeat feature rows (distinct patients)",
                    "shared-profile patients with zero mutations and zero CNAs",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Panel-version shift across IMPACT341 through IMPACT505",
                why=(
                    "Assay metadata columns are dropped and 203 zero-variance panel-only columns are stripped, while "
                    "natural gene-level missingness across panel upgrades stays un-imputed and is audited in the "
                    "record review (LEAK-13)."
                ),
                evidence=panel_tbl,
            ),
            Decision(
                title="Column cleanup and natural quiet-tumour profile collisions",
                why=(
                    "Every row is a distinct MSK-CHORD patient; shared sparse profiles arise from mutation-quiet and "
                    "CNA-quiet tumours (LEAK-18)."
                ),
                evidence=cleanup,
            ),
        ]
