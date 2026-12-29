"""Curated dataset definition for `msk_met_2021_somatic_cancer_type` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_MSK_MET_2021"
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

EXPECTED_ALL_NAN_COLS = 563
EXPECTED_CONST_COLS = 18
EXPECTED_FINAL_FEATURES = 932


class MskMet2021SomaticCancerType(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a tumour belong to from its clinical MSK-IMPACT targeted panel profile?",
        use_case=(
            "A molecular tumour board or pathologist predicts the primary site of a cancer of unknown primary from "
            "routine clinical targeted DNA sequencing (MSK-IMPACT) when histology and immunohistochemistry do not "
            "resolve the tissue of origin."
        ),
        row=(
            "One unique solid-tumour patient profiled at Memorial Sloan Kettering Cancer Center across 25,775 "
            "patients spanning three clinical MSK-IMPACT panel generations (341, 410, and 468 genes)."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 15 solid-tumour families (from Mesothelium with "
            "244 patients to Gastrointestinal with 5,346)."
        ),
        known=(
            "932 somatic DNA panel features measured at sequencing: binary nonsilent mutation status across 466 "
            "genes, focal copy-number calls across 453 genes, and 13 panel-wide mutation, CNA, and 6-channel "
            "single-base-substitution summary statistics; genes absent from earlier panels stay missing."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre cohort, so test folds stand for "
            "new patients sequenced at Memorial Sloan Kettering under the same panel mix."
        ),
        changes=(
            "Dropped patient and sample identifiers, cohort, centre, assay and panel-size metadata, the finer "
            "20-class cancer label, 563 all-missing union-padding columns, and 18 constant columns; preserved "
            "natural panel-version missingness un-imputed and kept all mutation-quiet patients."
        ),
        fit="approximate",
        fit_reason=(
            "Known primary tumours from a single tertiary cancer centre stand in for cancers of unknown primary "
            "across hospitals. Panel upgrades from IMPACT341 to IMPACT468 co-occur with shifting cancer-family mix "
            "over time, creating class-dependent missingness on panel-specific genes; cross-centre transfer is untested."
        ),
    )

    unique_name = "msk_met_2021_somatic_cancer_type"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=msk_met_2021",
            license="Open Academic Terms (cBioPortal)",
            year="2022",
            bibtex="""
                @article{nguyen2022genomic,
                  title   = {Genomic characterization of metastatic patterns from prospective clinical sequencing of
                             25,000 patients},
                  author  = {Nguyen, Bastien and Fong, Christopher and Luthra, Anisha and Smith, Shaleigh A and
                             DiNatale, Renzo G and Nandakumar, Subhiksha and Walch, Henry and Chatila, Walid K and
                             Madupuri, Ramyasree and Kundra, Ritika and others},
                  journal = {Cell},
                  volume  = {185},
                  number  = {3},
                  pages   = {563--575.e11},
                  year    = {2022},
                  doi     = {10.1016/j.cell.2022.01.003}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_msk_met_2021.parquet`, 2.30 MB, SHA-256 `5dd2f8d7385e7505...`),
        assembled from cBioPortal `msk_met_2021` (`https://datahub.assets.cbioportal.org/msk_met_2021.tar.gz`,
        Nguyen et al. 2022). Link zero-copy into `local-data-warehouse/msk_met_2021_somatic_cancer_type/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_MSK_MET_2021` (`d1_msk_met_2021.parquet`, 25,775 unique MSK-IMPACT patients
        x 1,522 columns mapped to the 750-gene cross-cohort panel union, 1 tumour per patient verified).

        - Target: `harmonized_cancer_family` (15 solid-tumour families, minimum 244 Mesothelium, maximum 5,346
          Gastrointestinal, 0 missing values).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort` and `centre`
          (constants), `cancer_type` (finer 20-class subtype leak, LEAK-10), and panel-version metadata
          (`seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, LEAK-33).
        - Dropped uninformative columns (CLEAN-5): 563 all-missing off-panel columns from the 750-gene cross-cohort
          union plus 18 zero-variance columns (14 of which were constant 0.0 when non-null with NaN on older panels,
          carrying only panel-era missingness). 932 active somatic features remain (466 `mut_*`, 453 `cna_*`, and 13
          `dna_*` mutation/CNA/SBS6 summaries; 4.86% overall missingness).
        - Missingness kept as published (CLEAN-2): genes introduced in IMPACT410 (n = 6,372) or IMPACT468 (n = 17,602)
          are naturally missing for tumours sequenced on earlier IMPACT341 (n = 1,801) or IMPACT410 panels. Because
          enrolment mix shifted across panel eras (e.g. Breast 17.5% in IMPACT341 vs 8.3% in IMPACT468; Gynecologic
          8.4% vs 13.0%), panel-specific gene missingness creates a mild recording shortcut audited in the record
          review (`Class-dependent Recording`, LEAK-13).
        - Duplicate feature rows kept (LEAK-18): 1,990 distinct patients share 295 sparse discrete panel profiles
          (1,695 repeat rows, including 305 conflicting-label repeats), dominated by somatic-panel-quiet tumours with
          zero detected CNAs (1,865 of 1,990) or zero mutations and zero CNAs (575 of 1,990). Every row is a distinct
          patient and is retained.
        - Note (cross-release overlap, PROV-6): 7,382 patients also appear in `msk_impact_2017_somatic_cancer_type`
          and 13,015 in `msk_chord_2024_somatic_cancer_type`; this release is the broadest pan-cancer MSK cohort.
    """
    splits_comment = """
        Random stratified folds over the 25,775 unique patients (one tumour per patient, leaf `L-PLACE.random`). All
        patients come from a single tertiary centre (MSK), and no calendar sequencing date is released per patient;
        the three MSK-IMPACT panel generations are too few periods for temporal windows.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were prospectively sequenced at MSK between 2013 and 2021, but no per-patient sequencing date is
        released; only three chronological panel versions (IMPACT341, IMPACT410, IMPACT468) exist, too few periods
        for temporal windows. A dated release would test prospective prediction across changing referral cohorts and
        future panel expansions.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across external hospitals and sequencing laboratories, which
        whole centres held out would test, but every patient in this release comes from one institution (MSK).
        Overlap left: every test fold draws from the same hospital, pipeline, and three-panel era mix as training.
        """,
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "The 1,695 repeat feature rows are distinct MSK patients (unique `patient_id`) with sparse discrete "
            "targeted-panel profiles: 1,865 of the 1,990 involved patients have zero focal CNAs and 575 have zero "
            "nonsilent mutations and zero CNAs on the 341-468 gene panel (natural mutation-quiet tumours, LEAK-18)."
        ),
        "dataset_conflicting_duplicate_rows": (
            "The 305 conflicting duplicate rows occur among distinct patients whose tumours have identical sparse or "
            "all-zero targeted-panel profiles across different primary cancer families, reflecting limited panel "
            "coverage rather than labelling errors."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Nguyen et al. (2022) characterize genomic patterns of metastasis without defining a benchmark tissue-of-"
            "origin loss, and published CUP panel classifiers report accuracy, F1, and AUROC side by side (MET-5, "
            "MET-8, MET-11); multiclass log loss scores calibrated tissue-of-origin probabilities."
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
        dup_tbl = pd.DataFrame(
            {
                "count": [
                    len(df),
                    int(dup_mask.sum()),
                    int(df[feat_cols].duplicated().sum()),
                    int(dup_sub[feat_cols].drop_duplicates().shape[0]),
                    int((dup_sub["dna_cna_altered_frac"].fillna(0) == 0).sum()),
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
                    "total unique patients",
                    "patients sharing a feature profile",
                    "repeat feature rows",
                    "distinct shared profiles",
                    "shared-profile patients with zero focal CNAs",
                    "shared-profile patients with zero mutations and zero CNAs",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Dropped panel metadata and 581 empty/constant union columns",
                why=(
                    "Dropping `seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, 563 off-panel all-NaN "
                    "columns, and 18 zero-variance columns (14 constant-when-non-null panel-only indicators) removes "
                    "direct assay tags while leaving natural IMPACT341/410/468 gene missingness un-imputed."
                ),
                evidence=panel_tbl,
            ),
            Decision(
                title="Retained all 25,775 patients despite sparse panel-profile collisions",
                why=(
                    "Every row is a distinct patient; shared discrete profiles arise naturally from mutation-quiet "
                    "or CNA-quiet tumours on the targeted panel (LEAK-18)."
                ),
                evidence=dup_tbl,
            ),
        ]
