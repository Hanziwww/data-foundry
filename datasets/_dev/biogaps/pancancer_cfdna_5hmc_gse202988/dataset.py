"""Curated dataset definition for `pancancer_cfdna_5hmc_gse202988` (data-foundry v2). Evidence: README.md."""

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
    decode,
)

BIOGAPS_ID = "ME2_GSE202988"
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


class PancancerCfdna5hmcGse202988(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cfDNA 5-hydroxymethylcytosine profile indicate one of five common solid cancers?",
        use_case=(
            "A clinical diagnostics lab uses genome-wide plasma cell-free DNA 5-hydroxymethylcytosine (nano-5hmC-Seal) "
            "profiling to detect common solid malignancies (prostate, breast, lung, kidney, or colorectal cancer) from "
            "a minimally invasive blood draw."
        ),
        row=(
            "One unique patient's CPM-normalized plasma cfDNA 5hmC gene profile (524 patients from Houston Methodist "
            "Hospital: 343 across five solid cancers and 181 non-cancer controls)."
        ),
        predicted="Whether the patient has cancer (`Yes`) versus non-cancer control (`No`).",
        known="27,669 non-constant CPM-normalized gene-level plasma cfDNA 5hmC abundances from one blood draw.",
        split=(
            "Stratified random 3-fold splits over 20 repeats across the 524 unique patients (60-61 controls per test "
            "fold; no collection dates or multi-site identifiers ship in GEO)."
        ),
        changes=(
            "Dropped 1,091 zero-variance gene columns, removed organ-prefixed `patient_id` and diagnosis metadata, "
            "and recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Single-institution case-control cohort with enriched 65.5% cancer prevalence across five solid tumours "
            "against healthy controls rather than a prospective general-population screening cohort."
        ),
    )

    unique_name = "pancancer_cfdna_5hmc_gse202988"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE202988",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2024",
            bibtex="""
                @article{shao2024cell,
                  title={Cell-free DNA 5-hydroxymethylcytosine signatures for lung cancer prognosis},
                  author={Shao, Jianming and Olsen, Randall J and Kasparian, Saro and He, Chuan and Bernicker, Eric H and Li, Zejuan},
                  journal={Cells},
                  volume={13},
                  number={4},
                  pages={298},
                  year={2024},
                  doi={10.3390/cells13040298}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients and controls were collected over time at Houston Methodist Hospital without per-sample collection
        dates in GEO GSE202988, and every row represents a unique individual.
        """,
    )
    split_leaf = "L-FORCED.random"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse202988.parquet`, 78 MB, SHA-256 `c0b8a8136ddf...`) derived from
        NCBI GEO GSE202988 (Houston Methodist Hospital, Shao & Li; 524 QC-passing samples across 5 cancers and
        controls). Link zero-copy into `local-data-warehouse/pancancer_cfdna_5hmc_gse202988/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE202988` (524 unique patients x 28,760 CPM-normalized gene-level plasma
        5hmC abundances, 0% missing values).

        - Prediction point: plasma cfDNA is profiled by nano-5hmC-Seal; the model detects solid cancer presence
          (`cancer_status`) across five major malignancies.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (181 non-cancer controls) and `Yes` (343 cancers: 125
          prostate, 62 breast, 57 lung, 54 kidney, 45 colorectal; 65.5% positive).
        - Features: 27,669 non-constant float32 CPM-normalized genes after dropping 1,091 constant (zero-variance)
          columns (CLEAN-5). Per-sample sums equal 1,000,000 CPM (univariate `row_sum` AUROC = 0.502, zero depth leak).
          Full feature width is preserved (CLEAN-22).
        - Dropped: `patient_id` (embeds organ prefix such as `CR_`, `BR_`, LEAK-33), `sample_id`, `tissue_of_origin`,
          `disease_state` (LEAK-10), `collection_site`, `dataset_id`, `assay` (constants), and 1,091 zero-variance cols.
        - Provenance note: GEO GSE202988 mentions 605 total samples including bladder cancer, while BioGAPs retains the
          524 QC-passing samples spanning 5 solid cancers and controls; GEO links PMID 38391911 (Shao et al. 2024
          *Cells*, lung subset) while the pan-cancer matrix became public on GEO in Feb 2024.
    """
    splits_comment = """
        Stratified random 3-fold splits over 20 repeats (leaf `L-FORCED.random`): single hospital, 524 unique donors,
        no per-sample dates or assay batch identifiers in GEO. Each test fold holds 60-61 controls and 114-115 cancers.
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "GEO GSE202988 and its linked Shao et al. (2024) publication evaluate 5hmC diagnostic classifiers via "
            "ROC-AUC without fixing a single custom loss (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` aligns "
            "directly with this evaluation."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df["patient_id"].is_unique, "Expected one plasma draw per unique patient"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c != "cancer_status"]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_const = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if not keep]
        assert len(drop_const) == 1091, f"Expected 1091 zero-variance cols, found {len(drop_const)}"
        df = df.drop(columns=drop_const)
        df = decode(df, {"cancer_status": BINARY_MAP})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        counts = raw_df["tissue_of_origin"].value_counts().rename_axis("tissue_of_origin").to_frame("rows")
        summary = pd.DataFrame(
            {"count": [len(raw_df), 28760, 1091, len(df.columns) - 1]},
            index=pd.Index(
                ["patients (unique)", "raw CPM genes", "zero-variance genes dropped", "retained features"],
                name="item",
            ),
        )
        return [
            Decision(
                title="Dropped 1,091 zero-variance genes and organ-prefixed identifiers",
                why=(
                    "Zero-variance columns carry no predictive information (CLEAN-5), and `patient_id` embeds cancer "
                    "organ codes (`CR_`, `BR_`) that leak the target (LEAK-33)."
                ),
                evidence=summary,
            ),
            Decision(
                title="Cohort organ composition for binary cancer detection",
                why="Five solid tumour types (343 cases) are evaluated against 181 non-cancer controls.",
                evidence=counts,
            ),
        ]
