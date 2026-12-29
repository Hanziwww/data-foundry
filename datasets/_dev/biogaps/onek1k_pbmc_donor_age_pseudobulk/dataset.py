"""Curated dataset definition for `onek1k_pbmc_donor_age_pseudobulk` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "SC2_ONEK1K_PBMC"


def _rowwise_log1p_cpm(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], int]:
    """Drop zero-variance `pb_*` genes (CLEAN-5) and apply strictly per-donor log1p(CPM).

    Per-donor row-wise library-size normalization uses only each donor's own UMI sum (zero cross-donor
    statistics -> zero LEAK-30) and neutralizes cell-count / sequencing-depth confounding in raw UMI sums.
    """
    pb_cols = [c for c in df.columns if c.startswith("pb_")]
    mat = df[pb_cols].to_numpy(dtype=np.float32, copy=True)
    active = np.nanmin(mat, axis=0) != np.nanmax(mat, axis=0)
    keep_pb = [c for c, ok in zip(pb_cols, active, strict=True) if ok]
    n_dropped = len(pb_cols) - len(keep_pb)
    mat = mat[:, active]
    row_sums = mat.sum(axis=1, keepdims=True)
    row_sums = np.where(row_sums > 0, row_sums, 1.0)
    mat = np.log1p((mat / row_sums) * 1e6).astype(np.float32)
    other_cols = [c for c in df.columns if not c.startswith("pb_")]
    out = pd.concat(
        [df[other_cols].reset_index(drop=True), pd.DataFrame(mat, columns=keep_pb)],
        axis=1,
    )
    return out, keep_pb, n_dropped


class Onek1kPbmcDonorAgePseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="How old is a healthy adult, in years, judged from their PBMC single-cell RNA-seq pseudobulk profile?",
        use_case=(
            "A translational immunosenescence laboratory building a transcriptomic immune-aging clock selects the "
            "model with the lowest held-out age error in years on donors multiplexed in unseen 10x sequencing pools."
        ),
        row=(
            "One healthy Australian adult donor's PBMC single-cell RNA-seq pseudobulk profile (981 unique donors aged "
            "19 to 97, multiplexed across 75 sequencing pools; one row per donor)."
        ),
        predicted="The donor's chronological age in years at the blood draw.",
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across 30,569 active Ensembl genes, 29 PBMC "
            "cell-type composition proportions (`comp_*`), and donor sex."
        ),
        known_at_scoring="",
        split=(
            "Whole 10x multiplexing pools (`pool`, 75 pools of ~13 donors each) are held out in 3-fold repeated "
            "grouped CV (~25 unseen pools per test fold), preventing pool-batch leakage."
        ),
        changes=(
            "We apply strictly per-donor row-wise log1p(CPM) normalization to raw UMI sums, drop 4,959 zero-variance "
            "genes, drop direct target leaks (`shortcut_meta_age`, `older_adult_65plus_binary`), `sex_binary`, "
            "`n_cells_donor`, IDs, and constant healthy-cohort fields, and group splits by `pool`."
        ),
        fit="direct",
        fit_reason=(
            "Direct transcriptomic analog of TabArena's accepted `gse40279_methylation_age` aging-clock benchmark: "
            "inputs are what an immune-age clock reads from PBMCs, target is chronological age in years, and "
            "pool-grouped splits test transfer to unseen sequencing batches (noting pool-age design correlation R^2=0.234)."
        ),
    )

    unique_name = "onek1k_pbmc_donor_age_pseudobulk"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1126/science.abf3041",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2022",
            bibtex="""
                @article{yazar2022single,
                  title={Single-cell eQTL mapping identifies cell type-specific genetic control of autoimmune disease},
                  author={Yazar, Seyhan and Alquicira-Hernandez, Jose and Wing, Kristof and Senabouth, Anne and Gordon, M Grace and Andersen, Stacey and Lu, Qinyi and Rowson, Antonia and Taylor, Thomas R P and Clarke, Linda and others},
                  journal={Science},
                  volume={376},
                  number={6589},
                  pages={eabf3041},
                  year={2022},
                  doi={10.1126/science.abf3041}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover OneK1K release (via BioGAPs SC2_ONEK1K_PBMC)",
            url="https://cellxgene.cziscience.com/collections/dde06e0f-ab3b-46be-96a2-a8082383c4a1",
            license="CC BY 4.0",
            year="2022",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        the use case applies an immune-aging clock to blood donors sequenced in an unseen multiplexing pool, not to a
        later calendar period; chronological age is fixed at blood draw and sample dates are not released.
        """,
    )
    download_description = """
        CZ CELLxGENE Discover OneK1K donor-level pseudobulk curated as BioGAPs Tier-A module `SC2_ONEK1K_PBMC`.
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("onek1k_pbmc_donor_age_pseudobulk", "SC2_ONEK1K_PBMC")`
        or place `sc2_onek1k_pbmc_donor_summary.parquet` in `local-data-warehouse/onek1k_pbmc_donor_age_pseudobulk/`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_ONEK1K_PBMC` (`981` healthy donors x `35,570` columns: `35,528` exact
        integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*`, `29` PBMC `comp_*` cell-type proportions, and donor metadata).

        - Prediction point: a donor's PBMCs are profiled in a new 10x multiplexing pool; the clock estimates chronological
          age in years from the donor-level transcriptomic profile and sex (paralleling `gse40279_methylation_age`).
        - Target: `age_years` (continuous years, 19.0 to 97.0, 0 missing).
        - Features: `30,569` active `pb_ENSG*` genes transformed via strictly per-donor row-wise `log1p(CPM)` (zero
          cross-donor statistics -> zero `LEAK-30`, removing donor cell-count scaling), `29` `comp_*` cell-type
          proportions (note: `comp_*` derive from reference cell-type annotations on the same scRNA cells, `LEAK-27`
          audit item in Review), and `sex` (`female` 565, `male` 416; matching `gse40279_methylation_age`).
        - Dropped: direct target copies (`shortcut_meta_age`, `older_adult_65plus_binary`, `LEAK-10`), `sex_binary`
          (duplicate of `sex`), `n_cells_donor` (technical sequencing/capture count, `r = -0.097` with age),
          identifiers (`donor_id`, `cohort`), constant healthy-cohort columns (`disease_status`, `disease_binary`,
          `disease_severity`, `shortcut_meta_ancestry`), and `4,959` zero-variance genes (`CLEAN-5`).
        - Grouping: `pool` (`shortcut_meta_pool`, 75 multiplexing pools). Direct inspection shows `pool` alone explains
          `R^2 = 0.234` of `age_years` (pool means 46.9-79.9 yr), so holding out whole pools prevents batch shortcuts.
    """

    target = "age_years"
    problem_type = "regression"
    metric = Metric.from_context(
        "mae",
        reason=(
            "Mean absolute error in years: following TabArena's settled `gse40279_methylation_age` precedent "
            "(biological aging clocks report and act on absolute age error in years; the Science 2022 eQTL paper "
            "did not define a prediction competition metric, so context overrules the RMSE fallback)."
        ),
    )
    grouping = Grouping(
        on="pool",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a 10x Genomics multiplexing pool (`shortcut_meta_pool`, 75 pools of ~13 donors each). Because
            pool membership explains R^2 = 0.234 of donor age and carries batch effects, whole pools are held out so
            every test donor comes from an unseen sequencing batch.
        """,
    )
    splits_comment = """
        Grouped by multiplexing `pool` (75 pools, ~25 pools per 3-fold test split), leaf `L-PLACE.groups`. Holding out
        whole pools blocks pool-level batch shortcuts (`pool` explains `R^2 = 0.234` of `age_years`).
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "780 ultra-rare Ensembl gene pairs share identical minimal UMI detection in the same 1-2 of 981 donors "
            "(778/780 = 99.7% detected in exactly 1 donor; 780/780 = 100% in <=2 donors); all are distinct Ensembl "
            "genes retained under CLEAN-22."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        df["pool"] = df["shortcut_meta_pool"].astype(str)
        df["sex"] = df["shortcut_meta_sex"].astype(str)
        drop_cols = [
            "donor_id",
            "cohort",
            "n_cells_donor",
            "disease_status",
            "disease_binary",
            "disease_severity",
            "older_adult_65plus_binary",
            "sex_binary",
            "shortcut_meta_pool",
            "shortcut_meta_sex",
            "shortcut_meta_age",
            "shortcut_meta_ancestry",
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["sex", "pool"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        pool_stats = raw.groupby("shortcut_meta_pool")["age_years"].agg(["count", "mean", "std"])
        summary = pd.DataFrame(
            {
                "value": [
                    len(pool_stats),
                    float(round(pool_stats["mean"].min(), 2)),
                    float(round(pool_stats["mean"].max(), 2)),
                    float(round(pool_stats["mean"].std(), 2)),
                ]
            },
            index=["n_pools", "min_pool_mean_age", "max_pool_mean_age", "sd_of_pool_means"],
        )
        return [
            Decision(
                title="Grouped by 10x multiplexing pool (`pool`, 75 pools) and normalized raw UMI via per-donor log1p(CPM)",
                why=(
                    "Multiplexing pool membership explains R^2 = 0.234 of chronological age (pool means 46.9 to 79.9 yr) "
                    "and carries sequencing batch effects; per-donor log1p(CPM) removes cell-count library-size scaling "
                    "strictly row-wise without cross-donor leakage."
                ),
                evidence=summary,
            )
        ]
