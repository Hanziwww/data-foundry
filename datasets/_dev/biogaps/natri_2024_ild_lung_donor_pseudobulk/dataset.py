"""Curated dataset definition for `natri_2024_ild_lung_donor_pseudobulk` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SC2_ILD_LUNG_ATLAS"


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


class Natri2024IldLungDonorPseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a human lung tissue donor have interstitial lung disease (ILD/IPF) based on lung scRNA-seq pseudobulk?",
        use_case=(
            "A translational pulmonary research group benchmarks single-cell lung tissue transcriptional signatures "
            "of interstitial lung disease across unseen sequencing flowcells."
        ),
        row=(
            "One human lung donor's scRNA-seq pseudobulk profile from the unconfounded Vanderbilt 10x 5' v2 mixed-flowcell "
            "subcohort (43 unique donors: 17 ILD / 26 controls across 5 balanced flowcells; one row per donor)."
        ),
        predicted='Whether the lung tissue came from an interstitial lung disease donor ("Yes") vs non-ILD control donor ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 33 "
            "lung cell-type composition proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Leave-one-flowcell-out grouped CV across the 5 sequencing flowcells containing both ILD and control "
            "donors, eliminating run-level batch leakage."
        ),
        changes=(
            "We filter to Vanderbilt `10x 5' v2` mixed-class flowcells (n=43: 17 ILD / 26 controls across 5 flowcells), "
            "removing single-class external sources (`DNA`, `NTI`), `10x 5' v1` controls, and 13 ILD-only flowcells, "
            "normalize raw UMI via per-donor log1p(CPM), drop `shortcut_meta_*`, and decode `disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Explanted end-stage ILD transplant lungs vs declined organ-donor control lungs represent established "
            "severe pathology rather than prospective screening, and removing confounded sources and 13 ILD-only "
            "flowcells leaves a compact n=43 cohort across 5 mixed-class flowcells."
        ),
    )

    unique_name = "natri_2024_ild_lung_donor_pseudobulk"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41588-024-01702-0",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2024",
            bibtex="""
                @article{natri2024cell,
                  title={Cell-type-specific and disease-associated expression quantitative trait loci in the human lung},
                  author={Natri, Heini M and Delorey, Toni M and Banovich, Nicholas E and Kropski, Jonathan A and others},
                  journal={Nature Genetics},
                  volume={56},
                  pages={595--604},
                  year={2024},
                  doi={10.1038/s41588-024-01702-0}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover Natri 2024 Lung Atlas (via BioGAPs SC2_ILD_LUNG_ATLAS)",
            url="https://datasets.cellxgene.cziscience.com/c3d9262e-0dc5-4eca-bf20-56e6d96d0306.h5ad",
            license="CC BY 4.0",
            year="2024",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        the use case evaluates pulmonary transcriptional signatures on donors sequenced on unseen Illumina flowcells,
        not across calendar time; tissue collection dates are not shipped.
        """,
    )
    download_description = """
        CZ CELLxGENE Discover Natri et al. 2024 lung donor pseudobulk curated as BioGAPs `SC2_ILD_LUNG_ATLAS`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("natri_2024_ild_lung_donor_pseudobulk", "SC2_ILD_LUNG_ATLAS")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_ILD_LUNG_ATLAS` (`119` lung donors x `31,481` columns).

        - Two-step source, assay, and flowcell deconfounding (`LEAK-14`/`LEAK-15`): in the full 119-donor table,
          `shortcut_meta_sample_source` is 100% class-pure outside Vanderbilt (`DNA`: 19 controls / 0 ILD; `NTI`: 0
          controls / 28 ILD) and `shortcut_meta_assay == "10x 5' v1"` holds 10 controls / 0 ILD. Filtering first to
          `sample_source == 'Vanderbilt'` and `assay == "10x 5' v2"` yields `65` matched donors (`39` ILD / `26`
          controls across 18 flowcells); `13` of those 18 flowcells (`22` donors) are 100% ILD-only, so retaining only
          the `5` mixed-class flowcells yields `n=43` (`17` ILD / `26` controls) for clean leave-one-flowcell-out CV.
        - Library-size fix: raw summed UMI counts exhibit strong cell-count confounding (`libsize_auroc = 0.711`,
          `n_cells_donor` AUROC `0.724`); per-donor row-wise `log1p(CPM)` normalization removes this strictly row-wise.
        - Dropped: secondary targets (`ipf_vs_control_binary`, `disease_status`, `disease_severity`), `n_cells_donor`,
          all `shortcut_meta_*` columns (retaining `flowcell` solely as group key), IDs, and zero-variance genes.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Natri et al. 2024 (Nature Genetics) is an eQTL/atlas study without a supervised competition metric; "
            "ROC AUC is the binary fallback."
        )
    )
    grouping = Grouping(
        on="flowcell",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is an Illumina sequencing flowcell (`shortcut_meta_flowcell`, 5 mixed-class flowcells within the
            Vanderbilt 10x 5' v2 subcohort). Leave-one-flowcell-out holds out each sequencing run to prevent batch leakage.
        """,
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-flowcell-out grouped CV across the 5 mixed-class Vanderbilt `10x 5' v2` flowcells (`n=43`: 17 ILD /
        26 controls), leaf `L-PLACE.groups`. Retaining only flowcells carrying both classes removes 13 single-class
        ILD-only flowcells (22 rows) and guarantees valid ROC AUC in every held-out run.
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "1,498 rare singleton/doubleton Ensembl gene pairs share identical minimal UMI detection across 1-2 of 43 "
            "donors; all are distinct Ensembl genes retained under CLEAN-22."
        ),
        "groups_test_groups_few": (
            "5 mixed-class sequencing flowcells are all unconfounded Vanderbilt 10x 5' v2 runs containing both ILD "
            "and control lungs. `probe group` confirms strong cross-flowcell signal (2,000-gene sample: RF ROC AUC "
            "0.950, Linear 0.912; full-gene Stage-B Linear 0.992 / LGBM 1.000 vs shuffled 0.296 / 0.558)."
        ),
        "groups_largest_share_high": (
            "The largest flowcell (`HLKH5DSXY`, n=16/43 = 37.2%, 7 ILD / 9 controls) is a real balanced sequencing "
            "run, not a catch-all value."
        ),
        "splits_test_minority_few": (
            "Under leave-one-flowcell-out across 5 real sequencing runs, held-out runs contain 1-7 minority donors "
            "(total n=43: 17 ILD / 26 controls, clearing BIO-TP5 Tier 1 N>=40 and N_min=17>=15); multi-family models "
            "beat dummy on 100% of splits."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        mask = (raw["shortcut_meta_sample_source"] == "Vanderbilt") & (raw["shortcut_meta_assay"] == "10x 5' v2")
        df = raw.loc[mask].copy()
        fc_nclasses = df.groupby("shortcut_meta_flowcell")["disease_binary"].transform("nunique")
        df = df.loc[fc_nclasses == 2].reset_index(drop=True)
        df["flowcell"] = df["shortcut_meta_flowcell"].astype(str)
        drop_cols = [
            c
            for c in df.columns
            if c.startswith("shortcut_meta_")
            or c
            in {
                "donor_id",
                "cohort",
                "n_cells_donor",
                "disease_status",
                "ipf_vs_control_binary",
                "disease_severity",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["flowcell"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        tab = raw.groupby(["shortcut_meta_sample_source", "shortcut_meta_assay"])["disease_binary"].agg(
            rows="size", ild="sum", control=lambda s: int((s == 0).sum())
        )
        return [
            Decision(
                title="Filtered to unconfounded Vanderbilt 10x 5' v2 mixed-class flowcells (119 -> 65 -> 43) with flowcell LOGO",
                why=(
                    "External sources (`DNA` 19/0, `NTI` 0/28) and `10x 5' v1` (10/0) are 100% single-class (`LEAK-14`), "
                    "reducing 119 donors to 65 Vanderbilt `10x 5' v2` donors across 18 flowcells; dropping 13 ILD-only "
                    "flowcells (22 donors) retains 5 mixed-class flowcells (`n=43`: 17 ILD / 26 controls) with valid "
                    "ROC AUC in every leave-one-flowcell-out fold."
                ),
                evidence=tab,
            )
        ]
