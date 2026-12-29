"""Curated dataset definition for `msk_impact_2017_somatic_cancer_type` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_MSK_IMPACT_2017"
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

EXPECTED_ALL_NAN_COLS = 681
EXPECTED_CONST_COLS = 2
EXPECTED_DUP_COLS = 2
EXPECTED_FINAL_FEATURES = 828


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


class MskImpact2017SomaticCancerType(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a tumour belong to from its MSK-IMPACT 2017 targeted panel profile?",
        use_case=(
            "A molecular tumour board or pathologist predicts the primary tissue of origin of a cancer of unknown "
            "primary from clinical MSK-IMPACT targeted DNA sequencing across 19 cancer families when pathology is "
            "inconclusive."
        ),
        row=(
            "One unique Memorial Sloan Kettering Cancer Center patient across 10,117 patients profiled on the "
            "clinical IMPACT341 (2,656) and IMPACT410 (7,461) sequencing panels."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 19 solid and hematologic cancer families (from "
            "Thymus with 18 patients to Lung with 1,644)."
        ),
        known=(
            "828 somatic DNA panel features measured at sequencing: binary nonsilent mutation status across 409 "
            "genes, focal copy-number calls across 406 genes, and 13 panel-wide mutation, CNA, and 6-channel "
            "single-base-substitution summaries; IMPACT410-only genes stay missing on IMPACT341."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre cohort, so test folds stand for "
            "new patients sequenced at Memorial Sloan Kettering on the same two clinical panel versions."
        ),
        changes=(
            "Dropped patient and sample identifiers, cohort, centre, assay and panel-size metadata, the finer "
            "28-class cancer label, 681 all-missing union columns, 2 constant columns, and 2 exact duplicate CNA "
            "columns; kept natural IMPACT341/410 missingness and mutation-quiet patients."
        ),
        fit="approximate",
        fit_reason=(
            "Known primary tumours from a single tertiary cancer centre stand in for cancers of unknown primary; "
            "73% of patients (7,382) are superseded inside MSK-MET 2021, and panel-version shifts between IMPACT341 "
            "and IMPACT410 create class-dependent missingness on 69 added genes."
        ),
    )

    unique_name = "msk_impact_2017_somatic_cancer_type"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=msk_impact_2017",
            license="Open Academic Terms (cBioPortal)",
            year="2017",
            bibtex="""
                @article{zehir2017mutational,
                  title   = {Mutational landscape of metastatic cancer revealed from prospective clinical sequencing
                             of 10,000 patients},
                  author  = {Zehir, Ahmet and Benayed, Ryma and Shah, Ronak H and Syed, Aijazuddin and Middha, Sumit
                             and Kim, Hyunjae R and Srinivasan, Preethi and Gao, Jianjiong and Chakravarty, Debyani
                             and Devlin, Sean M and others},
                  journal = {Nature Medicine},
                  volume  = {23},
                  number  = {6},
                  pages   = {703--713},
                  year    = {2017},
                  doi     = {10.1038/nm.4333}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_msk_impact_2017.parquet`, 1.27 MB, SHA-256 `64833a908666fc00...`),
        assembled from cBioPortal `msk_impact_2017` (`https://datahub.assets.cbioportal.org/msk_impact_2017.tar.gz`,
        Zehir et al. 2017). Link zero-copy into `local-data-warehouse/msk_impact_2017_somatic_cancer_type/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_MSK_IMPACT_2017` (`d1_msk_impact_2017.parquet`, 10,117 unique MSK-IMPACT
        patients x 1,522 columns mapped to the 750-gene cross-cohort panel union, 1 tumour per patient verified).

        - Target: `harmonized_cancer_family` (19 cancer families, minimum 18 Thymus and 26 Adrenal, maximum 1,644
          Lung, 0 missing values; retains 4 rare families absent from MSK-MET 2021: CNS, Hematologic, Adrenal, and
          Thymus).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort` and `centre`
          (constants), `cancer_type` (finer 28-class subtype leak, LEAK-10), and panel-version metadata
          (`seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, LEAK-33).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): 681 all-missing union-padding columns, 2
          zero-variance columns (including `mut_H3C14`, constant 0.0 when non-null with NaN on IMPACT341), and 2
          exact duplicate histone-cluster CNA columns (`cna_H3C12` == `cna_H3C11`, `cna_H3C7` == `cna_H3C6`). 828
          active features remain (409 `mut_*`, 406 `cna_*`, and 13 `dna_*` summaries; 4.25% overall missingness).
        - Anomaly (`Class-dependent Recording`, LEAK-13): IMPACT341 (n = 2,656) and IMPACT410 (n = 7,461) differ in
          cancer-family mix (Breast 15.8% vs 11.0%, Gynecologic 8.6% vs 4.7%), so genes added in IMPACT410 exhibit
          class-dependent missingness; kept un-imputed (CLEAN-2) and quantified in the record review.
        - Duplicate feature rows kept (LEAK-18): 1,015 distinct patients share 149 sparse discrete panel profiles
          (866 repeat rows, 188 conflicting-label repeats), including 946 with zero focal CNAs and 462 with zero
          mutations and zero CNAs; every row is a distinct patient and stays.
        - Note (cross-release overlap, PROV-6): 7,382 of 10,117 patients (73.0%) appear in the newer, larger
          `msk_met_2021_somatic_cancer_type` release; surfaced in the record review as a 2nd-Tier overlap decision.
    """
    splits_comment = """
        Random stratified folds over the 10,117 unique patients (one tumour per patient, leaf `L-PLACE.random`). All
        patients were sequenced at MSK with no per-patient date released, and only two panel versions (IMPACT341 and
        IMPACT410) exist, too few for temporal windows.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were prospectively sequenced at MSK between 2014 and 2016, but no per-patient sequencing date is
        released and the two panel versions (IMPACT341, IMPACT410) are too few periods for temporal windows. A dated
        release would test prospective generalisation across shifting referral populations and panel upgrades.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across external hospitals and laboratories, which whole centres
        held out would test, but every patient in this cohort comes from Memorial Sloan Kettering Cancer Center.
        Overlap left: every test fold shares MSK's sequencing pipeline and referral mix with training.
        """,
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "The 866 repeat feature rows are distinct MSK-IMPACT 2017 patients (unique `patient_id`) with sparse "
            "discrete targeted-panel profiles: 946 of the 1,015 involved patients have zero focal CNAs and 462 have "
            "zero nonsilent mutations and zero CNAs (natural panel-quiet tumours, LEAK-18)."
        ),
        "dataset_conflicting_duplicate_rows": (
            "The 188 conflicting duplicate rows (1.86%) occur among distinct patients sharing identical sparse or "
            "all-zero 341/410-gene panel profiles across different cancer families."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Zehir et al. (2017) characterize clinical sequencing findings without fixing a tissue-of-origin loss "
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
                    "dropped constant columns",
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
                title="Panel-version shift between IMPACT341 and IMPACT410",
                why=(
                    "Assay metadata and 681 off-panel union columns are dropped while natural gene-level missingness "
                    "between IMPACT341 and IMPACT410 stays un-imputed and is audited in the record review (LEAK-13)."
                ),
                evidence=panel_tbl,
            ),
            Decision(
                title="Column cleanup and sparse panel-profile collisions",
                why="Every row is a distinct patient; shared profiles come from quiet tumours on the clinical panel.",
                evidence=cleanup,
            ),
        ]
