"""Curated dataset definition for `tcga_pancan_mc3_somatic_cancer_type` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "D1_TCGA_PANCAN_MC3_PANEL"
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

EXPECTED_ALL_NAN_COLS = 24
EXPECTED_CONST_COLS = 19
EXPECTED_DUP_COLS = 12
EXPECTED_FINAL_FEATURES = 1458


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


class TcgaPancanMc3SomaticCancerType(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary cancer family does a tumour belong to from its TCGA somatic exome mutation and copy-number profile?",
        use_case=(
            "A molecular tumour board or pathologist predicts the tissue of origin of a cancer of unknown primary "
            "from somatic DNA mutation and copy-number profiles across clinical cancer-panel genes when histology "
            "and immunohistochemistry are inconclusive."
        ),
        row=(
            "One unique TCGA PanCanAtlas tumour patient profiled by whole-exome somatic mutation calling (MC3) and "
            "SNP6 GISTIC2 copy-number calling across 10,106 patients."
        ),
        predicted=(
            "The tumour's harmonized primary cancer family across 21 solid and hematologic cancer families (from "
            "Eye with 80 patients to Gynecologic with 1,287)."
        ),
        known=(
            "1,458 somatic DNA features mapped onto the 750-gene clinical panel union: binary nonsilent mutation "
            "status across 731 genes, five-level GISTIC2 copy-number calls across 714 genes, and 13 mutation, CNA, "
            "and 6-channel single-base-substitution summary statistics."
        ),
        split=(
            "Random patients stratified by cancer family across all 10,106 TCGA patients, so test folds stand for "
            "new patients drawn from the same consortium recruitment mix."
        ),
        changes=(
            "Dropped TCGA patient and sample barcodes (which encode tissue source sites), constant cohort and assay "
            "columns, the finer 31-class cancer label, 24 all-missing columns, 19 constant columns, and 12 exact "
            "duplicate adjacent-locus CNA columns; kept 249 missing-CNA rows un-imputed."
        ),
        fit="approximate",
        fit_reason=(
            "Resected primary tumours enrolled under disease-specific TCGA projects stand in for metastatic cancers "
            "of unknown primary; 249 tumours lack GISTIC2 copy-number calls with strong class skew (22.5% missing "
            "in Skin vs under 2% in most families), and transfer to external clinical centres is untested."
        ),
    )

    unique_name = "tcga_pancan_mc3_somatic_cancer_type"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://gdc.cancer.gov/about-data/publications/pancanatlas",
            license="NCI GDC Open-Tier Public Access",
            year="2018",
            bibtex="""
                @article{ellrott2018scalable,
                  title   = {Scalable Open Science Approach for Mutation Calling of Tumor Exomes Using Multiple
                             Genomic Pipelines},
                  author  = {Ellrott, Kyle and Bailey, Matthew H and Saksena, Gordon and Covington, Kyle R and
                             Kandoth, Cyriac and Stewart, Chip and Hess, Julian and Ma, Singer and Chiotti, Kami E and
                             McLellan, Michael and Sofia, Heidi J and Hutter, Carolyn and Getz, Gad and
                             Wheeler, David and Ding, Li},
                  journal = {Cell Systems},
                  volume  = {6},
                  number  = {3},
                  pages   = {271--281.e7},
                  year    = {2018},
                  doi     = {10.1016/j.cels.2018.03.002}
                }
            """,
        ),
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`d1_tcga_pancan_mc3_panel.parquet`, 4.13 MB, SHA-256
        `c1b22f616693148c...`), assembled from NCI GDC PanCanAtlas open-tier MC3 somatic mutations (Ellrott et al.
        2018), GISTIC2 thresholded copy-number calls, and TCGA-CDR clinical annotations
        (`https://gdc.cancer.gov/about-data/publications/pancanatlas`). Link zero-copy into
        `local-data-warehouse/tcga_pancan_mc3_somatic_cancer_type/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `D1_TCGA_PANCAN_MC3_PANEL` (`d1_tcga_pancan_mc3_panel.parquet`, 10,106 unique
        TCGA PanCanAtlas patients x 1,522 columns mapped to the 750-gene clinical panel union, 1 tumour per patient
        verified).

        - Target: `harmonized_cancer_family` (21 cancer families, minimum 80 Eye and 81 Mesothelium, maximum 1,287
          Gynecologic, 0 missing values).
        - Dropped non-features: `patient_id` and `sample_id` (unique TCGA barcodes containing Tissue Source Site
          codes that are confounded with TCGA cancer projects, CLEAN-3, LEAK-33), `cohort`, `centre`, `seq_assay_id`,
          `gene_panel`, and `dna_panel_genes_measured` (constants), and `cancer_type` (finer 31-class subtype leak,
          LEAK-10).
        - Dropped empty, constant, and duplicate columns (CLEAN-5): 24 all-missing union columns (genes absent from
          the TCGA GISTIC2/MC3 intersect), 19 zero-variance columns, and 12 exact duplicate adjacent-locus GISTIC2
          CNA columns across 9 cytoband groups (e.g. `cna_RTEL1` == `cna_ARFRP1`, `cna_LZTR1` == `cna_CRKL`,
          `cna_NOTCH4`/`cna_TAP1`/`cna_TAP2` == `cna_LTB`). 1,458 active features remain (731 `mut_*`, 714 `cna_*`,
          and 13 `dna_*` summaries; 1.21% overall missingness).
        - Anomaly (class-conditional CNA missingness, LEAK-13): 249 of 10,106 patients (2.46%) lack GISTIC2
          copy-number calls across all 714 `cna_*` and 3 `dna_cna_*` columns, heavily skewed toward `Skin` (105 of
          466 = 22.5%) and `Neuroendocrine` (17 of 179 = 9.5%) versus under 2% in most other families. Kept
          un-imputed as published (CLEAN-2) and surfaced in the record review for curator decision.
        - Duplicate feature rows kept (LEAK-18): 62 distinct patients share 22 sparse mutation/CNA profiles (40
          repeat rows, 27 conflicting-label repeats, all 62 with zero focal CNAs and 11 with zero mutations and zero
          CNAs); every row is a distinct patient and stays.
        - Note (sibling modality overlap, PROV-6/PROV-7): shares underlying TCGA patients with bulk RNA-seq sibling
          `tcga_pancancer_tumor_type` and the PCAWG-TCGA subset of `cuplr_wgs_tissue_of_origin`, using a distinct
          somatic DNA panel modality.
    """
    splits_comment = """
        Random stratified folds over the 10,106 unique TCGA patients (one tumour per patient, leaf `L-PLACE.random`).
        TCGA Tissue Source Sites (encoded in the dropped barcode) are disease-specific recruiting centres whose
        grouping removes entire cancer families from folds, and no per-patient sequencing calendar date is included.
    """
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        TCGA tumours were accrued across 2006 to 2016, but no per-patient diagnosis or sequencing date is shipped in
        this somatic panel matrix, so calendar time is lost. A dated clinical cohort would test prospective stability
        across modern sequencing pipelines and diagnostic practices.
        """,
    )
    group_basis = GroupBasis(
        """
        clinical tissue-of-origin models are deployed at external hospitals, which whole centres held out would test,
        but TCGA Tissue Source Sites recruit single tumour types so site-level grouping drops entire cancer families
        and the consortium is treated as one multi-project cohort without a balanced site key. Overlap left: every
        test fold shares TCGA recruiting centres and processing pipelines with training.
        """,
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "The 40 repeat feature rows (0.4% of 10,106) are distinct TCGA patients with zero focal CNAs and sparse "
            "or zero panel mutations across the 750-gene union (natural panel-quiet tumours, LEAK-18)."
        ),
        "dataset_conflicting_duplicate_rows": (
            "The 27 conflicting duplicate rows (0.27%) occur among distinct patients sharing identical CNA-quiet, "
            "sparse-mutation panel profiles across different cancer families."
        ),
    }

    target = "harmonized_cancer_family"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Ellrott et al. (2018) release consensus somatic mutation calls without fixing a tissue-of-origin loss, "
            "and pan-cancer classification studies report multiple metrics side by side (MET-5, MET-8, MET-11); "
            "multiclass log loss scores calibrated tissue-of-origin probabilities."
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
        cna_missing = raw["dna_cna_altered_frac"].isna()
        cna_tbl = pd.crosstab(raw["harmonized_cancer_family"], cna_missing)
        cna_tbl.columns = ["cna_present", "cna_missing"]
        cna_tbl["missing_pct"] = (
            100.0 * cna_tbl["cna_missing"] / (cna_tbl["cna_present"] + cna_tbl["cna_missing"])
        ).round(2)
        cna_tbl = cna_tbl.sort_values("missing_pct", ascending=False, kind="stable")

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
                    "dropped exact duplicate GISTIC2 CNA columns",
                    "shipped features",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Audited 249 TCGA patients missing GISTIC2 CNA calls",
                why=(
                    "249 of 10,106 tumours lack all GISTIC2 CNA features, skewed toward Skin (22.5%) and "
                    "Neuroendocrine (9.5%); kept un-imputed as published (CLEAN-2) and flagged for review (LEAK-13)."
                ),
                evidence=cna_tbl,
            ),
            Decision(
                title="Dropped 24 empty, 19 constant, and 12 duplicate adjacent-locus CNA columns",
                why="Obeys CLEAN-5 without dropping biological signal or TCGA patients.",
                evidence=cleanup,
            ),
        ]
