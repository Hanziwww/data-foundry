"""Curated dataset definition for `cns_tumor_methylation_charite_epic` (data-foundry v2). Evidence: README.md."""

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
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

BIOGAPS_ID = "ME1_GSE289137"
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


class CnsTumorMethylationChariteEpic(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which WHO CNS tumour entity matches a Charite FFPE specimen's EPIC v1/v2 DNA methylation profile?",
        use_case=(
            "A neuropathologist classifies a resected FFPE brain tumour from its Illumina EPIC v1 or EPIC v2 DNA "
            "methylation profile during routine hospital diagnostics, primarily serving as a cross-platform external "
            "validation cohort for reference CNS classifiers."
        ),
        row=(
            "One FFPE CNS tumour specimen from Charite Berlin profiled on Illumina EPIC v1 (533) or EPIC v2 (127) "
            "(660 tumours retained across 34 WHO entities after removing 19 ultra-rare classes with <3 cases)."
        ),
        predicted="The integrated WHO CNS diagnostic tumour entity across 34 retained CNS tumour classes.",
        known=(
            "Intersected Illumina EPIC v1/v2 DNA methylation beta values (0 to 1) across 426,301 non-empty CpG "
            "probes with 3.26% natural partial missingness preserved."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 20 times over Charite tumours; inter-hospital transfer and "
            "chronological diagnostic arrival drift stay untested."
        ),
        changes=(
            "Dropped 19 unsplitable WHO entities with fewer than 3 cases (27 rows), dropped all-NaN and zero-variance "
            "probes, and removed all array-version, mapping, and technical metadata columns."
        ),
        fit="approximate",
        fit_reason=(
            "Single-centre retrospective EPIC v1/v2 cohort where 19 rare WHO entities (<3 cases) must be dropped for "
            "3-fold CV and routine WHO 2021 integrated diagnoses can incorporate Heidelberg or crossNN methylation "
            "classifier calls for methylation-defined entities."
        ),
    )

    unique_name = "cns_tumor_methylation_charite_epic"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE289137",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2025",
            bibtex="""
                @article{yuan2025crossnn,
                  title={crossNN is an explainable framework for cross-platform DNA methylation-based classification of tumors},
                  author={Yuan, Dongsheng and Euskirchen, Philipp and others},
                  journal={Nature Cancer},
                  volume={6},
                  pages={1283--1294},
                  year={2025},
                  doi={10.1038/s43018-025-00976-5}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        diagnostic FFPE CNS tumours at Charite Berlin accrued over years, but GEO GSE289137 releases no per-sample
        resection or diagnosis date; temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        all tumours originate from a single hospital (Charite Berlin) with no patient-recurrence key or assay-plate
        batch column in the harmonized Parquet, so inter-hospital transfer stays untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_gse289137.parquet`, 1.138 GiB, SHA-256 `a3ad6564a986...`), assembled
        from NCBI GEO `GSE289137` (`GPL23976` EPIC v1 + `GPL33022` EPIC v2; Yuan, Euskirchen et al. 2025,
        *Nature Cancer*, `https://doi.org/10.1038/s43018-025-00976-5`). Link zero-copy into
        `local-data-warehouse/cns_tumor_methylation_charite_epic/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_GSE289137` (687 Charite Berlin FFPE CNS tumours x 426,357 intersected EPIC
        v1/v2 CpG probes plus 12 metadata columns; 555 EPIC v1 and 132 EPIC v2; 0 control tissues; 53 harmonized WHO
        entities).

        - Rare-class filtering (TP-8, BIO-TP5): 19 of 53 WHO entities have fewer than 3 samples (11 singletons and 8
          pairs; 27 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`). Dropping classes
          with `n < 3` retains 660 tumours (533 EPIC v1, 127 EPIC v2) across 34 WHO entities (counts 3 to 147; 21
          classes have 3 to 9 samples).
        - Empty/constant probe cleanup (CLEAN-5): the raw Parquet contains 56 all-NaN probe columns (and any columns
          becoming all-NaN or zero-variance after row filtering); these are dynamically dropped in `_clean()`, while
          ~3.27% natural partial NaN across remaining EPIC v1/v2 probes is preserved un-imputed (CLEAN-2).
        - Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
          `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
          `ffpe_status`, `cohort_split_role`). Note that `array_version` (EPIC v1 vs EPIC v2) is withheld from `X`
          (`LEAK-33`) and audited for platform-by-class confounding.
        - Limitations: routine WHO 2021 integrated neuropathology diagnoses may partly incorporate DNA methylation
          classifier outputs (`USE-5`, `SEL-5`); pooling EPIC v1 and EPIC v2 arrays introduces cross-platform missingness
          patterns audited in Stage A (`BIO-CC`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 20 times over the 660 retained Charite tumours (leaf
        `L-PLACE.random`). Every retained WHO entity has at least 3 cases (1 per test fold); only two array versions
        exist (EPIC v1 and EPIC v2), too few for grouped CV (SPLIT-33), and inter-hospital transfer stays untested.
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Yuan, Euskirchen et al. (2025) report accuracy, precision, sensitivity, and AUC side by side with a "
            "calibrated-score reject cutoff (MET-5, MET-7, MET-8, MET-11, BIO-MET); multiclass fallback `log_loss` "
            "evaluates calibrated class probabilities."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "281,359,320 cells exceed the 50,000,000-cell check budget due to intersected EPIC v1/v2 array width "
            "(660 tumours x 426,301 CpG probes, CLEAN-22). All 660 retained `sample_id` GEO accessions and all "
            "426,301 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and "
            "zero non-finite columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "281,359,320 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling "
            "scanning covered 100% of probes for multiclass ANOVA eta^2, platform missingness gaps, and beta bounds."
        ),
        "splits_class_missing": (
            "Eleven retained rare CNS tumour WHO entities have 3 to 4 rows (`Chordoma`=4, `CIC-rearranged sarcoma`=4, "
            "`Embryonal tumor with multilayered rosettes`=4, `Papillary tumor of the pineal region`=4, plus seven "
            "3-sample entities), strictly above the 3-row 3-fold stratification floor (0 classes missing from any train "
            "or test fold). Under BIO-TP5/TP-8, 19 unsplitable entities (<3 cases, 27 rows) were dropped while "
            "preserving these 11 rare neuropathology entities; two-family inside-fold top-500 Stage-B probes confirm "
            "strong signal (Linear log_loss 0.4436 vs 3.3047 shuffled; LightGBM 0.8502 vs 2.8442 shuffled)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO specimen."
        mask = pd.Series(True, index=raw.index)
        if "is_control_tissue" in raw.columns:
            mask &= raw["is_control_tissue"] != True  # noqa: E712
        df = raw.loc[mask].drop(columns=[c for c in NON_FEATURE_DROP if c in raw.columns])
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
        vc_pre = raw["who_entity"].value_counts()
        dropped_vc = vc_pre[vc_pre < MIN_CLASS_SAMPLES]
        vc_post = df["who_entity"].value_counts()
        n_raw_probes = raw.shape[1] - len(NON_FEATURE_DROP) - 1
        n_final_probes = df.shape[1] - 1
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    int(vc_pre.size),
                    int(dropped_vc.size),
                    int(dropped_vc.sum()),
                    len(df),
                    int(vc_post.size),
                    int(vc_post.min()),
                    int(vc_post.max()),
                    int((vc_post < 10).sum()),
                    n_raw_probes - n_final_probes,
                    n_final_probes,
                ]
            },
            index=pd.Index(
                [
                    "raw Charite FFPE tumours",
                    "raw WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained tumours",
                    "final WHO entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "retained classes with <10 samples",
                    "dropped all-NaN or zero-variance probes",
                    "retained EPIC v1/v2 CpG probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 19 ultra-rare WHO entities (<3 cases) and all-NaN/constant EPIC probes",
                why=(
                    "19 WHO entities have 1 to 2 samples and cannot be stratified across 3-fold CV (TP-8, BIO-TP5), "
                    "while all-NaN and zero-variance probes carry no signal (CLEAN-5). Natural ~3.27% partial NaN "
                    "across remaining probes is preserved un-imputed (CLEAN-2)."
                ),
                evidence=summary,
            ),
        ]
