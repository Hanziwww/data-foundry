"""Curated dataset definition for `cns_tumor_methylation_classification` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_GSE90496"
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


class CnsTumorMethylationClassification(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which WHO histopathological CNS tumour entity matches a patient's 450K DNA methylation profile?",
        use_case=(
            "A neuropathologist assigns a resected central nervous system tumour to a diagnostic WHO entity from "
            "its Illumina 450K methylation profile after surgery, mirroring the routine DKFZ clinical classifier."
        ),
        row=(
            "One unique patient's CNS tumour specimen from Capper et al. (2018) reference set GSE90496 (2,682 "
            "tumours retained across 61 WHO entities after dropping 119 non-tumour control tissue rows)."
        ),
        predicted="The histopathological WHO CNS tumour entity across 61 retained tumour classes.",
        known=(
            "Illumina 450K DNA methylation beta values (0 to 1) at 428,799 CpG probes measured on FFPE (1,808) and "
            "frozen (874) resected CNS tumour tissue."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 10 times over 2,682 unique patients; chronological accrual "
            "drift and external hospital transfer stay untested here (tested externally on GSE109379/GSE215240)."
        ),
        changes=(
            "Retargeted from Capper's 91 clustering-derived methylation classes to 61 histopathological WHO tumour "
            "entities, dropped 119 non-tumour control tissue rows, and removed all classifier and technical metadata."
        ),
        fit="direct",
        fit_reason=(
            "Directly mirrors the clinical DKFZ neuropathology classifier on 2,682 unique CNS tumours with "
            "histopathological WHO labels that separate from raw Capper clusters (67.5% raw agreement); minor "
            "residual reference-curation selection and FFPE/frozen mix remain."
        ),
    )

    unique_name = "cns_tumor_methylation_classification"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE90496",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2018",
            bibtex="""
                @article{capper2018dna,
                  title={DNA methylation-based classification of central nervous system tumours},
                  author={Capper, David and Jones, David T W and Sill, Martin and Hovestadt, Volker and
                          Schrimpf, Daniel and Sturm, Dominik and Koelsche, Christian and Sahm, Felix and
                          Chavez, Lukas and Reuss, David E and others},
                  journal={Nature},
                  volume={555},
                  number={7697},
                  pages={469--474},
                  year={2018},
                  doi={10.1038/nature26000}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        multi-centre CNS reference tumours accrued over years prior to 2018, but GEO GSE90496 releases no per-patient
        resection date or contributing hospital key; chronological drift and inter-hospital shift stay untested within
        GSE90496 (evaluated externally on prospective GSE109379 and MNP 2.0 GSE215240).
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_gse90496.parquet`, 4.549 GiB, SHA-256 `efaf5c4a46a0...`), assembled
        from NCBI GEO `GSE90496` reference cohort betas and Capper et al. (2018) histopathological metadata
        (`https://doi.org/10.1038/nature26000`). Link zero-copy into
        `local-data-warehouse/cns_tumor_methylation_classification/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_GSE90496` (2,801 unique patients x 428,799 Illumina 450K CpG beta probes
        plus 12 metadata columns; 1,878 FFPE and 923 frozen; 0% missingness; 2,682 tumours + 119 control tissues).

        - Histopathological WHO target (resolving SEL-4): rather than targeting `capper_class` (91 unsupervised
          methylation clustering classes), this definition targets `who_entity` mapped from Capper et al. (2018)
          histopathological diagnoses. Across the raw 2,801 rows, `who_entity == capper_who_mapped_entity` holds for
          67.5% overall (97.4% on the 2,059 non-ambiguous rows, with 742 rows carrying `is_ambiguous_mapping == True`
          across category-2/3/4 mappings), substantively separating the label from raw methylation cluster IDs while
          noting that reference-cohort selection itself curated canonical specimens.
        - Non-tumour control removal (USE-8): dropped the 119 rows marked `is_control_tissue == True` (which also
          contained all 4 singleton non-tumour labels). Remarkably, after dropping controls, every single one of the
          61 retained CNS tumour WHO entities has `n >= 3` patients (min 3, max 372; 0 tumour classes dropped for
          `< 3` cases; 11 entities have 3 to 9 cases), preserving all 2,682 tumour patients!
        - Features: all 428,799 float32 Illumina 450K CpG beta probes (`cg*`) in `[0, 1]` with 0% missingness, 0
          all-NaN, and 0 zero-variance columns (CLEAN-22, CLEAN-5).
        - Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
          `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
          `ffpe_status`, `cohort_split_role`). Note `ffpe_status` (1,808 FFPE vs 874 frozen) is withheld from `X`
          (`LEAK-33`) and audited for preparation-by-subtype imbalance.
        - Limitations: Capper's reference cohort excluded diagnostically ambiguous tumours during reference building
          (`Selection Bias` relative to prospective GSE109379), and deposited betas reflect whole-cohort normalization
          and FFPE/frozen batch adjustment (`LEAK-30`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 10 times over all 2,682 unique CNS tumour patients (leaf
        `L-FORCED.random`). Every one of the 61 retained WHO entities has at least 3 patients (at least 1 per test
        fold); prospective temporal and external hospital transfer are evaluated on sibling cohorts GSE109379,
        GSE215240, GSE289137, and GSE325845.
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Capper et al. (2018) evaluate misclassification error, multiclass ROC-AUC, and multiclass Brier score "
            "side by side with a 0.9 calibrated-score reject cutoff (MET-5, MET-7, MET-8, MET-11, BIO-MET); "
            "multiclass fallback `log_loss` scores calibrated class probabilities."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "1,150,041,600 cells exceed the 50,000,000-cell check budget due to full Illumina 450K reference width "
            "(2,682 unique tumour patients x 428,799 CpG probes, CLEAN-22). All 2,682 `sample_id` GEO accessions and "
            "all 428,799 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and "
            "zero non-finite columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "1,150,041,600 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling scanning "
            "covered 100% of probes for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity."
        ),
        "splits_class_missing": (
            "Two retained rare CNS tumour entities have fewer than 5 rows (`pediatric diffuse astrocytoma (unresolved "
            "status)`=3, `Anaplastic astrocytoma, IDH-wildtype`=3), strictly above the 3-row 3-fold stratification "
            "floor (0 classes missing from any train or test fold). All 61 CNS tumour WHO entities retained after "
            "dropping 119 control tissues have >=3 cases under BIO-TP5/TP-8; two-family inside-fold top-500 Stage-B "
            "probes confirm strong signal (Linear log_loss 0.2457 vs 4.6962 shuffled; LightGBM 0.5563 vs 3.6634 "
            "shuffled)."
        ),
        "task_stratify_high_cardinality": (
            "`stratify_on='who_entity'` is the 61-class histopathological CNS tumour target itself. Stratifying on all "
            "61 entities is strictly required so rare WHO entities (3 to 9 cases) appear in both train and test sides "
            "of every 3-fold split without triggering `splits_class_missing` errors."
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
                    "raw GSE90496 reference patients",
                    "dropped non-tumour control tissues",
                    "tumour WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained CNS tumour patients",
                    "final WHO entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "retained classes with <10 samples",
                    "retained 450K CpG probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Target histopathological WHO entities and drop 119 non-tumour control tissues",
                why=(
                    "Targeting `who_entity` instead of `capper_class` addresses SEL-4 unsupervised-clustering "
                    "circularity, while dropping 119 control tissues (USE-8) removes all 4 singleton labels and "
                    "retains all 2,682 CNS tumours across 61 WHO entities (all with >=3 cases)."
                ),
                evidence=summary,
            ),
        ]
