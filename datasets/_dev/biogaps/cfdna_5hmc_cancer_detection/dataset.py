"""Curated dataset definition for `cfdna_5hmc_cancer_detection` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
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

BIOGAPS_ID = "ME2_GSE89570"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "patient_id",
    "collection_site",
    "tissue_of_origin",
    "disease_state",
    "dataset_id",
    "assay",
)


class Cfdna5hmcCancerDetection(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cfDNA 5-hydroxymethylcytosine profile indicate cancer?",
        use_case=(
            "A clinician uses a genome-wide plasma cell-free DNA 5-hydroxymethylcytosine (5hmC-Seal) assay to decide "
            "whether a patient should undergo diagnostic imaging and tissue workup for one of five solid cancers "
            "(colorectal, gastric, pancreatic, liver, or thyroid)."
        ),
        row=(
            "One unique individual's plasma cfDNA 5hmC-Seal gene-body profile (412 plasma draws from China and the "
            "US; tissue and adjacent-normal biopsy rows from GSE89570 are excluded)."
        ),
        predicted="Whether the individual has cancer (`Yes`) versus healthy or benign disease (`No`).",
        known="17,680 non-constant gene-body 5hmC counts (per-sample CPM-normalized to remove raw sequencing depth).",
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 412 unique individuals (no blood-draw dates "
            "ship, and hospital prefixes are 1:1 confounded with disease class)."
        ),
        changes=(
            "Dropped hospital-encoded `patient_id`, `collection_site`, `tissue_of_origin`, `disease_state`, and 1,420 "
            "zero-variance genes; applied strictly per-sample CPM normalization so raw library depth cannot leak "
            "class; recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Cases (245 recently diagnosed cancers, 59.5%) and controls (96 healthy + 71 benign) come from a "
            "case-control recruitment design where originating hospitals correlate 1:1 with specific cancer organs and "
            "healthy status (e.g., `SHZ` 90/90 healthy, `HXG` 34/34 pancreas, `HXJ` 46/46 thyroid), creating "
            "irremovable site-processing confounding."
        ),
    )

    unique_name = "cfdna_5hmc_cancer_detection"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE89570",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2017",
            bibtex="""
                @article{li20175hydroxymethylcytosine,
                  title={5-Hydroxymethylcytosine signatures in circulating cell-free DNA as diagnostic biomarkers for human cancers},
                  author={Li, Wei and Zhang, Xuanyu and Lu, Xingyu and You, Lei and Song, Yanqun and Luo, Zhongguang and
                          Zhang, Jun and Nie, Ji and Zheng, Wanwei and Xu, Diannan and others},
                  journal={Cell Research},
                  volume={27},
                  number={10},
                  pages={1243--1257},
                  year={2017},
                  doi={10.1038/cr.2017.121}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients and controls were recruited across Chinese and US hospitals over time without per-sample collection
        dates in GEO GSE89570; each plasma row is a unique individual, and site prefixes are 1:1 confounded with
        diagnosis so cannot form a valid multi-class group split.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse89570.parquet`, 34 MB, SHA-256 `c846073d6097...`) derived from
        NCBI GEO GSE89570 (Li et al. 2017, *Cell Research*; plasma subset only, excluding paired tumour/adjacent
        tissues). Link zero-copy into `local-data-warehouse/cfdna_5hmc_cancer_detection/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE89570` (412 plasma samples x 19,100 raw gene-body 5hmC read counts, 0%
        missing values; tissue/adjacent-tissue samples from GSE89570 already excluded).

        - Prediction point: plasma cfDNA is profiled by 5hmC-Seal prior to treatment; the model predicts cancer
          presence (`cancer_status`).
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (167 non-cancer: 96 healthy + 71 benign) and `Yes`
          (245 cancers: 78 colon, 62 stomach, 46 thyroid, 34 pancreas, 25 liver; 59.5% positive).
        - Features & strictly per-sample CPM normalization: 1,420 zero-variance genes are dropped (CLEAN-5), leaving
          17,680 gene-body features. Raw counts in GSE89570 differ in total library depth across classes (median
          6.64M reads in cancer vs 5.38M in non-cancer, univariate `row_sum` AUROC = 0.576). We apply strictly
          per-sample CPM (`1e6 * x_i / sum(x_i)`), which reads only a single sample's own reads (zero cross-sample
          leakage, LEAK-30/LEAK-31 clean) and removes technical library-size confounding.
        - Dropped: `patient_id` (contains hospital/country prefixes that encode diagnosis 1:1 — `SHZ` 90/90 healthy,
          `HXG` 34/34 pancreas, `HXJ` 46/46 thyroid, `SHD` 25/25 liver, `MAC` 5/5 US colon, `MAZ` 6/6 US healthy,
          LEAK-33), `sample_id`, `collection_site` (`China` 401 vs `US` 11), `tissue_of_origin`, `disease_state`
          (LEAK-10), `dataset_id`, and `assay`.
        - Potential leak, kept on purpose: because healthy controls and organ-specific cancers were recruited at
          distinct hospitals (`SHZ`, `HXG`, `HXJ`, `SHD`, `SHB`), hospital-level pre-analytical blood processing batch
          effects remain embedded in the 5hmC count profiles (`Class-dependent Recording`, LEAK-39, BIO-CC). Dropping
          `patient_id` removes the explicit identifier, but residual batch signal inside the assay cannot be separated
          from disease class without multi-site balanced controls; surfaced as an open review issue.
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`). Every row is a distinct individual
        (412/412), no dates are released, and hospital prefixes are 1:1 single-class so cannot form a multi-class group
        split (`collection_site` has only `China` n=401 and `US` n=11, too few sites for grouped CV under SPLIT-33).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Li et al. (2017) evaluate weighted 5hmC diagnostic signatures using ROC-AUC across cancer types without "
            "defining a single custom ranking loss (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` directly "
            "matches the paper's evaluation."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "2 sparse gene pairs located on distinct chromosomes (`KRTCAP2` chr1 vs `RP11_685N3_1` chr2; `PRAMEF3` chr1 "
            "vs `CCDC103` chr17) share identical low-count CPM vectors across n=412 samples; both distinct genomic "
            "loci are preserved intact (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df["patient_id"].is_unique, "Expected one plasma draw per unique individual"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c != "cancer_status"]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=True)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_count = int((~keep_mask).sum())
        assert drop_count == 1420, f"Expected 1420 zero-variance cols, found {drop_count}"
        kept_cols = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if keep]
        arr = arr[:, keep_mask]
        # Strictly per-sample CPM normalization (row-wise only, zero cross-sample leakage)
        row_sums = arr.sum(axis=1, keepdims=True, dtype=np.float64)
        assert (row_sums > 0).all(), "Zero-total-count sample encountered"
        cpm = (arr.astype(np.float64) * (1_000_000.0 / row_sums)).astype(np.float32)
        out = pd.DataFrame(cpm, columns=kept_cols, index=df.index)
        out["cancer_status"] = df["cancer_status"].map(BINARY_MAP)
        return out

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        pref = raw_df["patient_id"].str.extract(r"^([A-Za-z]+)")[0]
        pref_tbl = pd.crosstab(pref, raw_df["tissue_of_origin"], margins=True)
        return [
            Decision(
                title="Dropped hospital-prefixed patient_id and applied per-sample CPM",
                why=(
                    "Hospital prefixes in `patient_id` map 1:1 to healthy status or specific cancer organs "
                    "(LEAK-33, LEAK-39). Per-sample CPM removes raw library-depth differences (median 6.64M pos vs "
                    "5.38M neg) without touching other samples, and 1,420 zero-variance genes are dropped (CLEAN-5)."
                ),
                evidence=pref_tbl,
            ),
        ]
