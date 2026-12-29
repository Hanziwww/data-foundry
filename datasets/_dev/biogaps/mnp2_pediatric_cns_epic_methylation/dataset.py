"""Curated dataset definition for `mnp2_pediatric_cns_epic_methylation` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_CNS_EPIC_EXTERNAL"
MIN_CLASS_SAMPLES = 3
UNRESOLVED_LABEL = "Descriptive diagnosis"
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


class Mnp2PediatricCnsEpicMethylation(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which pediatric WHO CNS tumour entity matches a newly diagnosed patient's FFPE DNA methylation profile?",
        use_case=(
            "A pediatric neuropathologist classifies a newly diagnosed CNS tumour from FFPE DNA methylation during "
            "prospective clinical workup across 41 pediatric CNS tumour entities."
        ),
        row=(
            "One unique pediatric patient (<=21 years) from the prospective MNP 2.0 study (Sturm et al. 2023, "
            "GSE215240): 1,010 tumours retained after dropping 30 unresolved diagnoses and 38 ultra-rare classes."
        ),
        predicted="The blinded reference neuropathology WHO CNS tumour entity across 41 retained pediatric classes.",
        known=(
            "Illumina EPIC v1 (875) and 450K (135) DNA methylation beta values (0 to 1) across 898,918 probes with "
            "9.33% structural missingness on EPIC-only probes for 450K samples preserved."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 10 times over unique pediatric patients; accrual date drift "
            "and multi-hospital transfer stay untested because GEO releases neither dates nor site IDs."
        ),
        changes=(
            "Dropped 30 non-definitive `Descriptive diagnosis` rows, dropped 38 unsplitable WHO entities (<3 cases, "
            "44 rows), removed any all-NaN or constant probes, and dropped all technical and mapping metadata."
        ),
        fit="direct",
        fit_reason=(
            "Prospective population-based pediatric CNS neuro-oncology cohort with independent blinded reference "
            "neuropathology WHO diagnoses matches the diagnostic use case directly; rare entities (<3 cases) and "
            "unresolved descriptive diagnoses are excluded, and 135/1,010 arrays are 450K with EPIC-only NaNs."
        ),
    )

    unique_name = "mnp2_pediatric_cns_epic_methylation"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE215240",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2023",
            bibtex="""
                @article{sturm2023multiomic,
                  title={Multiomic neuropathology improves diagnostic accuracy in pediatric neuro-oncology},
                  author={Sturm, Dominik and Capper, David and Andreiuolo, Felipe and Gessi, Marco and
                          K{\\"o}lsche, Christian and Reinhardt, Annekathrin and Sievers, Philipp and
                          Wefers, Annika K and Ebrahimi, Azadeh and Suwala, Abigail K and others},
                  journal={Nature Medicine},
                  volume={29},
                  number={4},
                  pages={917--926},
                  year={2023},
                  doi={10.1038/s41591-023-02255-1}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        prospective MNP 2.0 pediatric CNS tumours were enrolled over time across multiple centres, but GEO GSE215240
        releases no per-patient enrollment date or hospital identifier; temporal drift and site transfer stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_cns_epic_external.parquet`, 3.024 GiB, SHA-256 `11a1813ed5d9...`),
        assembled from NCBI GEO `GSE215240` (Sturm et al. 2023, *Nature Medicine*,
        `https://doi.org/10.1038/s41591-023-02255-1`) after removing 40 Sentrix IDs overlapping GSE90496/GSE109379.
        Link zero-copy into `local-data-warehouse/mnp2_pediatric_cns_epic_methylation/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_CNS_EPIC_EXTERNAL` (1,084 unique prospective pediatric FFPE CNS tumour
        patients x 898,918 Illumina EPIC v1/450K beta probes plus 12 metadata columns; 937 EPIC v1 and 147 450K;
        0 control tissues; 40 Sentrix IDs overlapping GSE90496/GSE109379 already stripped).

        - Independent pathology target (resolving SEL-4): `who_entity` originates from prospective blinded reference
          neuropathology in MNP 2.0 rather than unsupervised methylation clustering.
        - Unresolved diagnosis removal (CLEAN-15, USE-1): dropped 30 rows labelled literally `"Descriptive diagnosis"`
          (non-definitive histology with no settled WHO entity), leaving 1,054 cases across 79 WHO entities.
        - Rare-class filtering (TP-8, BIO-TP5): 38 of 79 definitive WHO entities have fewer than 3 patients (32
          singletons and 6 pairs; 44 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`).
          Dropping classes with `n < 3` retains 1,010 pediatric patients (875 EPIC v1, 135 450K) across 41 WHO
          entities (counts 3 to 259; 19 classes have 3 to 9 cases).
        - Features & structural platform NaNs (CLEAN-2, CLEAN-22, BIO-CC): retains all non-empty, non-constant float32
          probes across the EPIC v1 + 450K union (895,827 `cg` + 3,091 `ch` prior to dynamic constant-column cleanup),
          preserving ~9% structural NaN where EPIC-only probes are unmeasured on the 135 450K arrays. Because
          missingness on EPIC-only probes encodes `array_version == 450K`, any subtype-by-platform imbalance creates
          class-conditional missingness patterns audited explicitly in Stage A and `## Review` (`LEAK-13`).
        - Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
          `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
          `ffpe_status`, `cohort_split_role`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 10 times over the 1,010 unique pediatric patients (leaf
        `L-FORCED.random`). Every retained WHO entity has at least 3 patients (at least 1 per test fold); only two
        array platforms exist (EPIC v1 875 vs 450K 135), too few for grouped CV (SPLIT-33).
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Sturm et al. (2023) evaluate diagnostic concordance and clinical reclassification across integrated "
            "workflows rather than fixing a single ranked training loss (MET-5, MET-8, MET-11, BIO-MET); multiclass "
            "fallback `log_loss` scores calibrated class probabilities."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "907,908,190 cells exceed the 50,000,000-cell check budget due to full EPIC v1 + 450K union width "
            "(1,010 unique pediatric patients x 898,918 probes, CLEAN-22). All 1,010 `sample_id` GEO accessions and "
            "all 898,918 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, "
            "and zero non-finite columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "907,908,190 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling "
            "scanning covered 100% of probes for multiclass ANOVA eta^2, platform missingness gaps, and beta bounds."
        ),
        "splits_class_missing": (
            "Eight retained rare pediatric CNS tumour WHO entities have 3 to 4 rows (`CNS Ewing family tumor`=4, "
            "`Glioblastoma, IDH-mutated`=4, `Medulloblastoma, NOS`=4, `Astroblastoma`=3, `Germ cell tumor`=3, "
            "`Subependymal giant cell astrocytoma`=3, `Chordoma`=3, `Anaplastic oligodendroglioma`=3), strictly above "
            "the 3-row 3-fold stratification floor (0 classes missing from any train or test fold). Under BIO-TP5/TP-8, "
            "38 unsplitable entities (<3 cases, 44 rows) were dropped while preserving these 8 rare entities; "
            "two-family inside-fold top-500 Stage-B probes confirm strong signal (Linear log_loss 1.2858 vs 4.0667 "
            "shuffled; LightGBM 1.1994 vs 3.0043 shuffled)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO pediatric patient."
        mask = raw["who_entity"] != UNRESOLVED_LABEL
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
        n_desc = int((raw["who_entity"] == UNRESOLVED_LABEL).sum())
        resolved = raw.loc[raw["who_entity"] != UNRESOLVED_LABEL]
        vc_pre = resolved["who_entity"].value_counts()
        dropped_vc = vc_pre[vc_pre < MIN_CLASS_SAMPLES]
        vc_post = df["who_entity"].value_counts()
        n_raw_probes = raw.shape[1] - len(NON_FEATURE_DROP) - 1
        n_final_probes = df.shape[1] - 1
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    n_desc,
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
                    "raw MNP 2.0 pediatric patients",
                    "dropped unresolved `Descriptive diagnosis` rows",
                    "resolved WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained pediatric patients",
                    "final WHO entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "retained classes with <10 samples",
                    "dropped all-NaN or zero-variance probes",
                    "retained EPIC/450K methylation probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 30 unresolved `Descriptive diagnosis` rows and 38 ultra-rare WHO entities (<3 cases)",
                why=(
                    "30 rows lack a definitive WHO entity (`Descriptive diagnosis`, CLEAN-15, USE-1) and 38 rare "
                    "entities have 1 to 2 cases that cannot be stratified across 3-fold CV (TP-8, BIO-TP5). Retaining "
                    "41 definitive entities preserves 1,010/1,054 (95.8%) resolved pediatric tumours."
                ),
                evidence=summary,
            ),
        ]
