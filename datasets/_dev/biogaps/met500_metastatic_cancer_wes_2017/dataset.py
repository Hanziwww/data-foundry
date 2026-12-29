"""Curated dataset definition for `met500_metastatic_cancer_wes_2017` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_MET500_MICH_2017"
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
EXPECTED_CONST_COLS = 67
EXPECTED_DUP_COLS = 22
EXPECTED_FINAL_FEATURES = 671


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


class Met500MetastaticCancerWes2017(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a metastatic tumour belong to from its MET500 somatic mutation profile?",
        use_case=(
            "A molecular tumour board classifies the primary tissue of origin of a metastatic cancer of unknown "
            "primary from somatic mutation profiles mapped onto clinical cancer-panel genes when copy-number "
            "profiles are unavailable."
        ),
        row=(
            "One unique metastatic solid-tumour patient profiled by whole-exome sequencing at the University of "
            "Michigan (MET500) across 417 patients."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 11 metastatic solid-tumour families (from "
            "Pancreas with 13 patients to Prostate with 92)."
        ),
        known=(
            "671 complete mutation-only somatic DNA features mapped onto the 750-gene panel union: binary nonsilent "
            "mutation status across 661 genes and 10 mutation-burden, truncation, indel, and 6-channel "
            "single-base-substitution summary statistics."
        ),
        split=(
            "Random patients stratified by cancer family across the single-centre University of Michigan cohort, "
            "so test folds stand for new metastatic patients sequenced by the same programme."
        ),
        changes=(
            "Dropped patient and sample identifiers, constant cohort, centre, and assay columns, the finer 13-class "
            "cancer label, all 753 missing copy-number columns absent from the public release, 67 zero-variance "
            "columns, and 22 exact duplicate rare-mutation columns."
        ),
        fit="approximate",
        fit_reason=(
            "Small single-centre metastatic cohort with known primaries standing in for cancers of unknown primary; "
            "copy-number calls are entirely absent from the cBioPortal release and two classes hold only 13 to 14 "
            "patients (4 to 5 per test fold), placing standalone evaluation in Tier 2."
        ),
    )

    unique_name = "met500_metastatic_cancer_wes_2017"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.cbioportal.org/study/summary?id=metastatic_solid_tumors_mich_2017",
            license="Open Academic Terms (cBioPortal)",
            year="2017",
            bibtex="""
                @article{robinson2017integrative,
                  title   = {Integrative clinical genomics of metastatic cancer},
                  author  = {Robinson, Dan R and Wu, Yi-Mi and Lonigro, Robert J and Vats, Pankaj and Cobain, Erin
                             and Everett, Jessica and Cao, Xuhong and Rabban, Erica and Kumar-Sinha, Chandan and
                             Raymond, Victoria and others},
                  journal = {Nature},
                  volume  = {548},
                  pages   = {297--303},
                  year    = {2017},
                  doi     = {10.1038/nature23306}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_met500_mich_2017.parquet`, 0.78 MB, SHA-256 `8e498c9920ad48c8...`),
        assembled from cBioPortal `metastatic_solid_tumors_mich_2017`
        (`https://datahub.assets.cbioportal.org/metastatic_solid_tumors_mich_2017.tar.gz`, Robinson et al. 2017).
        Link zero-copy into `local-data-warehouse/met500_metastatic_cancer_wes_2017/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_MET500_MICH_2017` (`d1_met500_mich_2017.parquet`, 417 unique metastatic WES
        patients from University of Michigan MET500 x 1,522 columns mapped to the 750-gene panel union, 1 tumour per
        patient verified).

        - Target: `harmonized_cancer_family` (11 solid-tumour families, 0 missing values). Two smallest classes fall
          below 15 patients (`Pancreas` 13, `Gynecologic` 14 -> 4 to 5 test patients per 3-fold split), surfaced as a
          Tier-2 small-class review item (`TP-8`, `BIO-TP5`).
        - Dropped non-features: `patient_id` and `sample_id` (unique identifiers, CLEAN-3), `cohort`, `centre`,
          `seq_assay_id`, `gene_panel`, and `dna_panel_genes_measured` (constants), and `cancer_type` (finer 13-class
          subtype leak, LEAK-10).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): all 753 copy-number columns (750 `cna_*` plus 3
          `dna_cna_*` summaries) are 100% NaN because the public cBioPortal MET500 release ships somatic mutations
          without a gene-level CNA matrix; dropping those 753 all-missing columns, 67 zero-variance mutation columns,
          and 22 exact duplicate rare-mutation columns (12 groups co-occurring in single hypermutated tumours) leaves
          671 complete mutation-only features (661 `mut_*` + 10 `dna_*`, 0.0% missingness, 0 duplicate feature rows).
        - Note: completely patient-disjoint (0 overlap) from MSK, TCGA, OrigiMed, POG570, and CUPLR; clean external
          mutation-only metastatic shift cohort.
    """
    splits_comment = """
        Random stratified folds over the 417 unique patients (one tumour per patient, leaf `L-PLACE.random`). Every
        patient comes from one clinical sequencing programme (`UMich_MET500`) with no per-patient sequencing date
        released; the two smallest classes (13 and 14 patients) yield 4 to 5 test patients per fold.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        metastatic patients were accrued into MET500 between 2011 and 2016, but no biopsy or sequencing date is
        released per patient, so calendar time is lost. A dated clinical release would test prospective stability
        across changing referral cohorts and sequencing chemistry.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed across external hospitals and laboratories, which whole centres
        held out would test, but all 417 patients come from a single University of Michigan sequencing programme
        (`UMich_MET500`). Overlap left: every test fold shares the same WES pipeline and referral mix as training.
        """,
    )

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Robinson et al. (2017) profile integrative metastatic genomics without defining a tissue-of-origin loss "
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
                title="Small-class tail across 11 metastatic cancer families",
                why=(
                    "Two classes (`Pancreas` 13, `Gynecologic` 14) fall below 15 patients, yielding 4 to 5 test "
                    "patients per fold in 3-fold CV; kept intact per TP-8 and surfaced for curator review."
                ),
                evidence=class_tbl,
            ),
            Decision(
                title="Dropped all 753 missing CNA columns plus 89 constant/duplicate columns",
                why=(
                    "The public cBioPortal MET500 release lacks gene-level CNA calls, so all 753 CNA columns are "
                    "100% NaN; dropping them with 67 constants and 22 duplicates leaves 671 complete features."
                ),
                evidence=cleanup,
            ),
        ]
