"""Curated dataset definition for `perez_sle_donor_level_scrna` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupedSplits,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "SC2_PEREZ_2022_SLE"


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


class PerezSleDonorLevelScrna(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a blood donor have systemic lupus erythematosus (SLE) based on multiplexed PBMC scRNA-seq pseudobulk?",
        use_case=(
            "An autoimmune rheumatology research team evaluates blood single-cell transcriptomic SLE signatures "
            "separating SLE patients from healthy controls across unseen multiplexed processing pools."
        ),
        row=(
            "One unique donor's PBMC scRNA-seq pseudobulk profile from the 3 mixed-class multiplexing pools of Perez "
            "et al. 2022 (`Pools 2-4`, n=223: 162 SLE / 61 healthy controls after dropping 100%-control `Pool 1.0`)."
        ),
        predicted='Whether the donor has clinically diagnosed systemic lupus erythematosus ("Yes") vs healthy control ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 11 "
            "PBMC cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Leave-one-pool-out grouped CV across the 3 mixed-class multiplexing pools (`Pool 2.0`, `Pool 3.0`, "
            "`Pool 4.0`), holding out each processing pool to prevent pool-batch leakage."
        ),
        changes=(
            "We drop 100%-control `Pool 1.0` (38 controls / 0 SLE) to eliminate single-class pool confounding (`n=223`), "
            "group splits by `pool` (3-pool LOGO), normalize raw UMI via per-donor log1p(CPM), drop zero-variance "
            "genes, secondary targets, and `shortcut_meta_*`, and decode `disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Established SLE patients vs healthy controls (treatment/immunosuppression and case-control recruitment "
            "bias) with residual prevalence shift across the 3 remaining pools (`Pool 2.0` 108/12, `Pool 3.0` 19/7, `Pool 4.0` 35/42)."
        ),
    )

    unique_name = "perez_sle_donor_level_scrna"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1126/science.abf1970",
            license="CC BY 4.0 (CZ CELLxGENE Discover / GEO GSE174188)",
            year="2022",
            bibtex="""
                @article{perez2022single,
                  title={Single-cell RNA-seq reveals cell type-specific molecular and genetic associations to lupus},
                  author={Perez, Richard K and Gordon, M Grace and Subramaniam, Meena and Kim, Min Cheol and Hartoularos, George C and Targ, Sasha and Sun, Yang and Ogorodnikov, Anton and Bueno, Raymund and Lu, Andrew and others},
                  journal={Science},
                  volume={376},
                  number={6589},
                  pages={eabf1970},
                  year={2022},
                  doi={10.1126/science.abf1970}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover Perez 2022 SLE Atlas (via BioGAPs SC2_PEREZ_2022_SLE)",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE174188",
            license="CC BY 4.0",
            year="2022",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        a blood SLE classifier must generalize across unseen multiplexed scRNA-seq processing pools rather than
        relying on pool-level batch shortcuts; per-sample draw dates are not released.
        """,
    )
    download_description = """
        Perez et al. 2022 SLE PBMC donor-level pseudobulk curated as BioGAPs `SC2_PEREZ_2022_SLE`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("perez_sle_donor_level_scrna", "SC2_PEREZ_2022_SLE")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_PEREZ_2022_SLE` (`261` unique donors x `30,194` columns).

        - Multiplexing pool confounding fix (`LEAK-15`): `shortcut_meta_pool` is severely class-imbalanced in the raw
          cohort (`Pool 1.0`: 38 ctrl / 0 SLE [100% control]; `Pool 2.0`: 108 SLE / 12 ctrl; `Pool 3.0`: 19 SLE / 7
          ctrl; `Pool 4.0`: 35 SLE / 42 ctrl). We drop 100%-control `Pool 1.0` (38 rows) and hold out whole
          processing pools via leave-one-pool-out grouped CV across the 3 mixed-class pools (`n=223`: 162 SLE / 61
          controls, min 7 controls in `Pool 3.0` >= 5 Tier-1 floor), eliminating pool-batch leakage.
        - Features: active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)` + `11` `comp_*`
          proportions (`LEAK-27` note). Dropped: `disease_status`, `disease_severity`, `n_cells_donor`, all
          `shortcut_meta_*` columns (retaining `pool` solely as group key), IDs, and zero-variance genes.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Perez et al. 2022 (Science) focuses on cell-type-specific eQTLs and SLE signatures without fixing a "
            "single supervised benchmark criterion; ROC AUC is the binary fallback."
        )
    )
    grouping = Grouping(
        on="pool",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a multiplexed scRNA-seq processing pool (`shortcut_meta_pool`: `pool_2`, `pool_3`, `pool_4`;
            26 to 120 donors per pool, each containing both SLE cases and healthy controls after dropping
            100%-control `Pool 1.0`). Whole processing pools are held out via leave-one-pool-out CV.
        """,
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-pool-out grouped CV across the 3 mixed-class processing pools (`n=223`: 162 SLE / 61 controls),
        leaf `L-PLACE.groups`. Dropping 100%-control `Pool 1.0` (38/0) removes single-class pool confounding and
        guarantees valid ROC AUC in every held-out pool fold (min 7 controls in `Pool 3.0`).
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "1,152 rare singleton/doubleton Ensembl gene pairs share identical minimal UMI detection in the same 1-2 "
            "of 223 donors; all are distinct Ensembl genes retained under CLEAN-22."
        ),
        "groups_test_groups_few": (
            "3 mixed-class multiplexing pools (`Pool 2`, `Pool 3`, `Pool 4`) are every non-degenerate processing pool "
            "in Perez et al. 2022 after dropping 100%-control `Pool 1` (38/0); `probe group` (2,000-gene sample) "
            "confirms real cross-pool transfer (across-pool LightGBM ROC AUC 0.923, Linear 0.752, RF 0.712; IID vs "
            "grouped LGBM gap +0.023; full-gene Stage-B LGBM 0.939 / Linear 0.931 vs shuffled 0.468 / 0.465)."
        ),
        "groups_largest_share_high": (
            "`Pool 2` (n=120/223 = 53.8%, 108 SLE / 12 controls) is a real clinical processing cohort from the "
            "original Science study, not a catch-all bucket."
        ),
        "splits_test_minority_few": (
            "Under 3-pool LOGO, `Pool 3` holds 7 healthy controls (19 SLE / 7 ctrl), clearing the BioGAPs >=5 "
            "minority/fold floor (overall N_min=61 controls); models beat dummy on 100% of splits."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.loc[raw["shortcut_meta_pool"].astype(str) != "1.0"].reset_index(drop=True).copy()
        df["pool"] = df["shortcut_meta_pool"].map(lambda v: f"pool_{int(float(v))}")
        drop_cols = [
            c
            for c in df.columns
            if c.startswith("shortcut_meta_")
            or c in {"donor_id", "cohort", "n_cells_donor", "disease_status", "disease_severity"}
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["pool"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_pool = (
            raw.groupby("shortcut_meta_pool")["disease_binary"]
            .agg(rows="size", sle="sum", control=lambda s: int((s == 0).sum()))
            .assign(sle_rate=lambda t: (t["sle"] / t["rows"]).round(3))
            .assign(kept_in_logo=lambda t: t["sle"] > 0)
        )
        return [
            Decision(
                title="Dropped 100%-control `Pool 1.0` (38/0) and applied 3-pool leave-one-pool-out CV (`n=223`)",
                why=(
                    "Pool 1.0 holds exclusively healthy controls (38/0), creating severe batch-by-class confounding "
                    "(`LEAK-15`) and preventing valid 4-pool LOGO; dropping Pool 1.0 and holding out Pools 2, 3, and "
                    "4 via LOGO (`n=223`: 162 SLE / 61 controls) blocks multiplexing-pool batch shortcuts."
                ),
                evidence=by_pool,
            )
        ]
