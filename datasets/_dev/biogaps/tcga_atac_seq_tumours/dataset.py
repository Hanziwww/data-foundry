"""Curated dataset definition for `tcga_atac_seq_tumours` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    NonFeature,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "MO1_TCGA_ATAC_AWG"

DROP_COLS = (
    "patient_id",
    "aliquot_id",
    "atac_replicate_count",  # technical replicate count metadata (LEAK-13)
)


class TcgaAtacSeqTumours(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which of 22 primary TCGA cancer types does a tumor chromatin-accessibility (ATAC-seq) profile originate from?",
        use_case=(
            "A molecular pathologist working up a cancer of unknown primary (CUP) or ambiguous solid tumor uses "
            "genome-wide chromatin accessibility (562,709 pan-cancer ATAC-seq peaks) to classify tumor tissue of origin."
        ),
        row="One unique primary TCGA tumor profiled by bulk ATAC-seq (401 of 403 tumors after dropping 2 unsplitable CESC cases).",
        predicted="One of 22 normalized TCGA primary cancer types (`BRCA` 74 down to `CHOL` 4).",
        known="Raw normalized chromatin-accessibility peak counts across 562,709 pan-cancer ATAC-seq peaks (`float32`).",
        split="Stratified random 3-fold CV (20 repeats) across the 401 tumors; `tss` sites fail enough-groups across 22 classes.",
        changes=(
            "Normalized 31 corrupted `x`-suffixed BioGAPs labels (`LGGx` 13, `ACCx` 9, `GBMx` 9 -> `LGG`/`ACC`/`GBM`), "
            "dropped the 2 `CESC` tumors (n=2 < 3, mathematically unsplitable in 3-fold CV under `TP-8`), stripped "
            "`atac_replicate_count` and IDs, and kept `tss` strictly as a provenance non-feature."
        ),
        fit="approximate",
        fit_reason=(
            "Primary tumors of known origin stand in for a CUP tissue-of-origin assay (`USE-1`), pan-cancer union peak "
            "calling uses the 403 tumors (`LEAK-30`), and 22-class stratified splitting cannot simultaneously hold out "
            "148 `tss` sites without dropping rare classes."
        ),
    )

    unique_name = "tcga_atac_seq_tumours"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://gdc.cancer.gov/about-data/publications/ATACseq-AWG",
            license="NCI GDC Open-Tier Public Access (Corces et al. 2018, Science)",
            year="2018",
            bibtex="""
                @article{corces2018tcgaatac,
                  title={The chromatin accessibility landscape of primary human cancers},
                  author={Corces, M Ryan and Granja, Jeffrey M and Shams, Shadi and Louie, Bryan H and Seoane, Jose A and Zhou, Wanding and Silva, Tiago C and Groeneveld, Clarice and Wong, Christopher K and Cho, Seung Woo and others},
                  journal={Science},
                  volume={362},
                  number={6413},
                  pages={eaav1898},
                  year={2018},
                  doi={10.1126/science.aav1898}
                }
            """,
        ),
    )
    download_description = """
        Harmonized TCGA tumor pan-cancer ATAC-seq peak matrix from BioGAPs Tier A (`MO1_TCGA_ATAC_AWG`), derived from
        NCI GDC ATACseq-AWG (Corces et al. 2018, Science). Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_TCGA_ATAC_AWG` (`mo1_tcga_atac_awg.parquet`, 403 tumors x 562,714 cols -> 401 tumors x 562,711 cols incl. target and `tss`).

        - BioGAPs label-corruption & registry bug fix: `biogaps_master_registry.csv` mislabels `MO1_TCGA_ATAC_AWG` as `fixed_horizon_censored`, whereas the actual parquet targets `cancer_type` (multiclass, no survival cols). Moreover, 31/403 rows carried corrupted `x`-suffixed labels (`LGGx` 13, `ACCx` 9, `GBMx` 9), verified 403/403 against `MO1_TCGA_GDC_CDR` to be canonical `LGG`, `ACC`, and `GBM` -> normalized cleanly via `.str.rstrip("x")`.
        - Ultra-rare class handling (`TP-8`, `BIO-TP5`): `CESC` has only `n=2` samples (both from 1 `tss`), making 3-fold CV mathematically impossible (`splits_class_missing` error). Dropping the 2 `CESC` rows leaves 401 tumors across 22 cancer types (smallest class `CHOL` n=4 -> 0/60 folds missing a class under stratified 3-fold CV). Surfaced explicitly for curator review.
        - Dropped `atac_replicate_count` (technical replicate count metadata, `LEAK-13`) and IDs; kept `tss` strictly as a `NonFeature`.
        - Potential leak, kept on purpose (`LEAK-30`): the 562,709 pan-cancer union peaks were called per cancer type across the 403 TCGA ATAC-seq tumors and merged by Corces et al. (2018) (hence peak IDs carry cancer-type prefixes like `atac_ACC_67941`, with 5,058 lineage-specific peaks reaching ANOVA `eta^2 >= 0.70`, max `0.943`); this upstream per-cancer peak definition is unavoidable in the public count matrix and is surfaced explicitly in the curation review.
        - Ultra-wide memory protocol (`BIO-WIDE`): 401 x 562,709 = 225.6M `float32` cells (>50M check budget); loaded zero-copy as `float32` and audited across 100% of columns via `wide_matrix_leak_scan` (multiclass ANOVA `eta^2` + missingness scan; zero missingness gaps, zero z-scoring).
    """
    non_features = (
        NonFeature(
            "tss",
            "provenance",
            "TCGA tissue source site (148 sites across 401 tumors; cannot group 22 classes with rare CHOL=4 / ACC=9 / TGCT=9)",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "Timeless",
        """
        primary tumor chromatin accessibility profiles were generated on banked TCGA specimens as a closed experimental
        atlas (Corces et al. 2018); tumor tissue of origin does not depend on profiling date.
        """,
    )
    group_basis = GroupBasis(
        """
        grouping 22 cancer types on 148 `tss` sites failed 56/60 StratifiedGroupKFold splits (`splits_class_missing`)
        because rare classes (`CHOL` n=4, `ACC` n=9, `TGCT` n=9) sit in only 3 `tss` sites; stratified random 3-fold
        CV ensures all 22 classes appear in every train and test fold while `tss` remains as a provenance non-feature.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 401 primary tumors across 22 normalized cancer types (leaf
        `L-PLACE.random`; 0/60 folds missing a class).
    """

    target = "cancer_type"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Corces et al. (2018) analyze chromatin accessibility clusters and cancer-type specificity without fixing a "
            "multiclass decision cost matrix (MET-1, MET-6, MET-11), so multiclass fallback `log_loss` applies."
        ),
    )
    accepted_check_warnings = {
        "splits_class_missing": (
            "`CHOL` (cholangiocarcinoma, n=4) is a canonical TCGA cancer type with n=4 >= 3 folds, so 0/60 train or "
            "test splits actually lack `CHOL` (2-3 train, 1-2 test per fold); kept as a real source class while "
            "dropping mathematically unsplitable `CESC` (n=2 < 3 folds)."
        ),
        "dataset_duplicates_skipped": (
            "401 tumors x 562,711 columns (225.6M cells > 50M cell budget), so pairwise duplicate scans are skipped under "
            "`BIO-WIDE`; verified 401 unique `patient_id`s, unique peak coordinates, and full-column multiclass Stage-A scan."
        ),
        "dataset_pure_feature_value_skipped": (
            "225.6M cells exceed the 50M pure-feature-value scan budget; verified across 100% of 562,709 peaks via "
            "vectorized multiclass ANOVA `eta^2` and missingness scan (`BIO-WIDE` Stage A)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one tumor per patient."
        df = raw.copy()
        # Normalize corrupted `x`-suffixed cancer labels (`LGGx`, `ACCx`, `GBMx`) verified against TCGA-CDR
        df["cancer_type"] = df["cancer_type"].astype(str).str.rstrip("x")
        # Drop mathematically unsplitable CESC (n=2 < 3 folds, TP-8)
        df = df[df["cancer_type"] != "CESC"].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        # Vectorized zero-variance check across float32 ATAC peaks in chunks to keep RAM flat
        peak_cols = [c for c in df.columns if c.startswith("atac_")]
        drop_peaks: list[str] = []
        for start in range(0, len(peak_cols), 25_000):
            chunk = peak_cols[start : start + 25_000]
            arr = df[chunk].to_numpy(dtype=np.float32, copy=False)
            with np.errstate(all="ignore"):
                mn = np.nanmin(arr, axis=0)
                mx = np.nanmax(arr, axis=0)
                an = np.isnan(arr).all(axis=0)
            drop_peaks.extend(c for c, lo, hi, n_ in zip(chunk, mn, mx, an, strict=False) if n_ or lo == hi)
        if drop_peaks:
            df = df.drop(columns=drop_peaks)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["tss"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_x = raw["cancer_type"].value_counts()
        tbl = pd.DataFrame(
            {
                "raw_count": [
                    int(raw_x.get("LGGx", 0)),
                    int(raw_x.get("ACCx", 0)),
                    int(raw_x.get("GBMx", 0)),
                    int(raw_x.get("CESC", 0)),
                ],
                "action": [
                    "normalized -> LGG",
                    "normalized -> ACC",
                    "normalized -> GBM",
                    "dropped (n=2 < 3 folds, TP-8)",
                ],
            },
            index=pd.Index(["LGGx", "ACCx", "GBMx", "CESC"], name="raw_label"),
        )
        return [
            Decision(
                title="Normalize 31 corrupted `x`-suffixed labels and drop unsplitable `CESC` (n=2)",
                why=(
                    "31 rows carried corrupted `LGGx`/`ACCx`/`GBMx` labels (verified 403/403 against `MO1_TCGA_GDC_CDR`), "
                    "and `CESC` (n=2) cannot span 3 CV folds (`splits_class_missing`). Leaves 401 tumors across 22 classes."
                ),
                evidence=tbl,
            ),
        ]
