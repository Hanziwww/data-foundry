"""Curated dataset definition for `cns_tumor_methylation_antwerp_epicv2` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_GSE325845"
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


class CnsTumorMethylationAntwerpEpicv2(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which WHO CNS5 tumour entity matches an Antwerp FFPE specimen's EPIC v2 DNA methylation profile?",
        use_case=(
            "A neuropathologist classifies a newly resected FFPE central nervous system tumour on the Illumina EPIC "
            "v2 methylation array during routine hospital diagnostics, primarily acting as an external cross-platform "
            "validation cohort for CNS classifiers."
        ),
        row=(
            "One FFPE CNS tumour specimen from Antwerp University Hospital profiled on Illumina EPIC v2 (178 cases "
            "retained across 7 WHO CNS5 entities after removing 3 control tissues and 18 rare classes with <3 cases)."
        ),
        predicted="The integrated WHO CNS5 diagnostic tumour entity across 7 retained CNS tumour classes.",
        known=(
            "Full Illumina EPIC v2 DNA methylation beta values (0 to 1) across 918,544 non-constant CpG, non-CpG, "
            "and EPIC v2 somatic-variant probes from FFPE tumour tissue."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 20 times over tumours from a single hospital; transfer to "
            "other centres and chronological arrival drift stay untested."
        ),
        changes=(
            "Dropped 3 non-tumour control tissue rows, dropped 18 unsplitable WHO entities with fewer than 3 cases "
            "(24 rows), dropped constant/all-NaN probes, and removed all technical and mapping metadata columns."
        ),
        fit="approximate",
        fit_reason=(
            "Single-centre retrospective cohort dominated by glioblastoma (74) and meningioma (65), where 18 rare "
            "WHO entities (<3 cases) must be excluded for 3-fold CV and integrated WHO CNS5 diagnoses may partly "
            "incorporate DNA methylation classifier calls."
        ),
    )

    unique_name = "cns_tumor_methylation_antwerp_epicv2"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE325845",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2026",
            bibtex="""
                @article{dahnoun2026clinical,
                  title={Clinical evaluation of the CrossNN DNA methylation classifier for central nervous system tumors},
                  author={Dahnoun, Y and van Kempen, L C and Koljenovi{\\'c}, S and Op de Beeck, K and
                          Menovsky, T and Feyen, B and Ahmed, I and Sieben, A and Zwaenepoel, K},
                  journal={Brain Pathology},
                  year={2026},
                  doi={10.1111/bpa.70137}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        routine diagnostic FFPE CNS tumours were collected over time at Antwerp University Hospital, but GEO GSE325845
        releases no per-sample resection or diagnosis date; temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        all specimens come from one hospital (Antwerp University Hospital) with no patient recurrence key or assay
        batch key released in the harmonized Parquet, so inter-hospital transfer and batch generalization stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_gse325845.parquet`, 0.856 GiB, SHA-256 `e04487e25017...`), built from
        NCBI GEO `GSE325845_merged_bval2.txt.gz` (Dahnoun et al. 2026, *Brain Pathology*,
        `https://doi.org/10.1111/bpa.70137`). Link zero-copy into
        `local-data-warehouse/cns_tumor_methylation_antwerp_epicv2/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_GSE325845` (205 Antwerp University Hospital FFPE specimens x 918,565 Illumina
        EPIC v2 beta probes plus 12 metadata columns; 202 primary CNS tumours + 3 non-tumour controls across 26
        harmonized `who_entity` labels). Note that BioGAPs module `ME1_EPIC_V2_FULL` is a verified 100% duplicate of
        `ME1_GSE325845` and is excluded (`PROV-4`, `PROV-6`).

        - Non-tumour control removal (USE-8): dropped the 3 rows marked `is_control_tissue == True`, leaving 202 CNS
          tumours across 25 WHO CNS5 entities.
        - Rare-class filtering (TP-8, BIO-TP5): 18 of the 25 tumour entities have fewer than 3 samples (12 singletons
          and 6 pairs; 24 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`). Dropping
          entities with `n < 3` leaves 178 tumours across 7 classes: Glioblastoma, IDH-wildtype (74), Meningioma (65),
          Astrocytoma, IDH-mutant (11), Pilocytic astrocytoma (9), Oligodendroglioma, IDH-mutant and 1p/19q-codeleted
          (8), Myxopapillary ependymoma (7), and Diffuse midline glioma, H3 K27-altered (4).
        - Features: full EPIC v2 probe matrix (914,855 `cg`, 2,906 `ch`, and 804 `nv` EPIC v2 somatic-variant probes
          prior to constant-column cleanup; CLEAN-22), retaining natural partial NaN (~0.14%) un-imputed (CLEAN-2) and
          dynamically dropping all-NaN and zero-variance columns after row filtering (CLEAN-5).
        - Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
          `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
          `ffpe_status`, `cohort_split_role`).
        - Limitations: extreme width-to-sample ratio (`p / N > 5,100`), heavy two-class dominance (glioblastoma +
          meningioma = 78.1% of retained rows), and potential circularity because integrated WHO CNS5 diagnoses in
          routine practice can incorporate DNA methylation classifier predictions (USE-5, SEL-5). Best paired with
          `cns_tumor_methylation_classification` (GSE90496) as an external EPIC v2 test cohort.
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 20 times over the 178 retained Antwerp tumours (leaf
        `L-PLACE.random`). Every retained class has at least 4 cases (1 to 2 per test fold for the smallest class);
        single-hospital transfer remains untested.
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Dahnoun et al. (2026) report classification accuracy and concordance of fixed external classifiers "
            "against WHO CNS5 pathology without fixing a single ranked training loss (MET-5, MET-8, MET-11, BIO-MET); "
            "the multiclass fallback `log_loss` evaluates calibrated class probabilities."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "163,501,010 cells exceed the 50,000,000-cell check budget due to full Illumina EPIC v2 array width "
            "(178 samples x 918,544 probes, CLEAN-22). All 178 retained `sample_id` GEO accessions are unique and "
            "all 918,544 probe IDs are unique EPIC v2 manifest identifiers; Stage-A full-column scanning verified zero "
            "all-NaN, zero constant, and zero leak columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "163,501,010 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling "
            "scanning covered 100% of numeric probes for ANOVA eta^2, missingness gaps, and beta-range integrity."
        ),
        "splits_class_missing": (
            "One retained rare CNS tumour WHO entity has fewer than 5 rows (`Diffuse midline glioma, H3 K27-altered`=4), "
            "strictly above the 3-row 3-fold stratification floor (0 classes missing from any train or test fold). "
            "Under BIO-TP5/TP-8, 18 truly unsplitable entities (<3 cases, 24 rows) were dropped while preserving this "
            "clinically distinct pediatric/midline WHO CNS5 entity; two-family inside-fold top-1,000 Stage-B probes "
            "confirm strong signal (Linear log_loss 0.2471 vs 1.9164 shuffled; LightGBM 0.4104 vs 1.5359 shuffled)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO specimen."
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
        n_raw_probes = raw.shape[1] - len(NON_FEATURE_DROP) - 1
        n_final_probes = df.shape[1] - 1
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
                    n_raw_probes - n_final_probes,
                    n_final_probes,
                ]
            },
            index=pd.Index(
                [
                    "raw Antwerp EPIC v2 specimens",
                    "dropped non-tumour control tissues",
                    "raw tumour WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained tumours",
                    "final WHO entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "dropped all-NaN or zero-variance probes",
                    "retained EPIC v2 beta probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 3 control tissues, 18 ultra-rare WHO entities (<3 cases), and constant EPIC v2 probes",
                why=(
                    "Control tissues are not tumours (USE-8), 18 tumour entities have 1 to 2 samples and cannot be "
                    "split across 3-fold CV (TP-8, BIO-TP5), and zero-variance probes carry no signal (CLEAN-5)."
                ),
                evidence=summary,
            ),
        ]
