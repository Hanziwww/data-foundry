"""Curated dataset definition for `ren_covid_pbmc_atlas_gse158055` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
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

BIOGAPS_ID = "SC2_REN_2021_COVID_PBMC"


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


class RenCovidPbmcAtlasGse158055(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a blood donor have active progressive COVID-19 rather than healthy control status based on 10x 5' PBMC scRNA-seq pseudobulk?",
        use_case=(
            "An immunology group benchmarks acute SARS-CoV-2 blood host-response signatures from uniform 10x 5' "
            "PBMC single-cell pseudobulk profiles."
        ),
        row=(
            "One unique donor's 10x 5' PBMC scRNA-seq pseudobulk profile from Ren et al. 2021 (68 donors: 48 acute "
            "progression COVID-19 vs 20 healthy controls after removing 100%-COVID 10X 3' rows and post-acute "
            "convalescent donors)."
        ),
        predicted='Whether the donor has active progression-phase COVID-19 ("Yes") vs healthy control ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active gene features (`pb_*`) and 10 PBMC "
            "cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Random stratified donor folds (20 repeats x 3-fold CV): no draw dates are shipped and multiple "
            "recruitment cities hold only COVID cases, precluding city-level LOGO."
        ),
        changes=(
            "We filter to `assay == \"10X 5'\"` (removing 22 `10X 3'` rows that are 100% COVID, `LEAK-14`) and drop "
            "61 post-acute `convalescence` donors (`SEL-7`), yielding 68 acute/control donors (48/20), apply strictly "
            "per-donor log1p(CPM) normalization, drop secondary targets and `shortcut_meta_*`, and decode "
            "`disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Compact multi-city case-control cohort (20 healthy controls, ~6-7 per 3-fold test split), PCR diagnoses "
            "active SARS-CoV-2 directly, and surviving mortality outcomes (`outcome_status`) have only 10 deaths."
        ),
    )

    unique_name = "ren_covid_pbmc_atlas_gse158055"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1016/j.cell.2021.01.053",
            license="GEO Open Access (GSE158055)",
            year="2021",
            bibtex="""
                @article{ren2021covid,
                  title={COVID-19 immune features revealed by a large-scale single-cell transcriptome atlas},
                  author={Ren, Xianwen and Wen, Wen and Fan, Xiaoying and Hou, Wenhong and Su, Bin and Cai, Pengfei and Li, Jiesheng and Liu, Yang and Tang, Fei and Zhang, Fan and others},
                  journal={Cell},
                  volume={184},
                  number={7},
                  pages={1895--1913},
                  year={2021},
                  doi={10.1016/j.cell.2021.01.053}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="NCBI GEO GSE158055 (via BioGAPs SC2_REN_2021_COVID_PBMC)",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE158055",
            license="GEO Open Access",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        a host-response classifier is evaluated on future patients, but GSE158055 does not ship per-donor draw dates
        and multiple Chinese hospital cities are 100% COVID cases, so random stratified folds are used and temporal
        and city transfer remain untested.
        """,
    )
    download_description = """
        NCBI GEO GSE158055 PBMC donor-level pseudobulk curated as BioGAPs `SC2_REN_2021_COVID_PBMC`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("ren_covid_pbmc_atlas_gse158055", "SC2_REN_2021_COVID_PBMC")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_REN_2021_COVID_PBMC` (`151` donors x `27,969` columns).

        - Assay (`LEAK-14`) and convalescent (`SEL-7`) fixes: (1) `shortcut_meta_assay == "10X 3'"` holds 22 COVID /
          0 controls, so we restrict strictly to uniform `"10X 5'"` (`n=129`); (2) `61` of the remaining 109 COVID
          donors were sampled during post-acute `convalescence`, so restricting to `sampling_phase != "convalescence"`
          yields `68` active-progression COVID (`48`) vs healthy (`20`) donors (`N_min = 20 >= 15`, `BIO-TP5` Tier 1).
        - Features: active `pb_*` genes (note: BioGAPs retains 7,993 unmapped gene symbols alongside Ensembl IDs; all
          active genes are normalized strictly row-wise via per-donor `log1p(CPM)`) + `10` `comp_*` proportions.
        - Dropped: secondary targets (`covid_vs_healthy_binary`, `covid_severe_binary`, `disease_status`,
          `disease_severity`, `sampling_phase`, `outcome_status`), `n_cells_donor`, all `shortcut_meta_*`, IDs, and
          zero-variance genes.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Ren et al. 2021 (Cell) is a single-cell COVID-19 immune atlas without a supervised competition metric; "
            "ROC AUC is the binary fallback."
        )
    )
    splits_comment = """
        Random stratified 20 x 3-fold CV (leaf `L-FORCED.random`): 68 uniform `10X 5'` acute/control donors (48 COVID
        / 20 healthy, 6-7 controls per test fold).
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "388 ultra-rare gene pairs share identical minimal UMI detection in the same 1-2 of 68 donors; all are distinct gene features retained under CLEAN-22."
        ),
        "dataset_row_order_leaks_target": (
            "Rows are deterministically shuffled by `order_rows(..., shuffle=True)` (`SHUFFLE_RANDOM_STATE`); Spearman rho=-0.26 on n=68 is finite-sample random-permutation fluctuation (null SE=0.122)."
        ),
        "splits_test_minority_few": (
            "Uniform 10X 5' acute-progression COVID vs healthy PBMC cohort (n=68: 48 acute COVID / 20 healthy controls -> 6-7 controls per 3-fold test split). Clears BIO-TP5 Tier 1 (N>=40, N_min=20>=15, >=5/fold); Stage-B Linear 1.000 / LGBM 0.973."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        mask = (raw["shortcut_meta_assay"] == "10X 5'") & (raw["sampling_phase"] != "convalescence")
        df = raw.loc[mask].copy().reset_index(drop=True)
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
                "covid_vs_healthy_binary",
                "covid_severe_binary",
                "disease_severity",
                "sampling_phase",
                "outcome_status",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        tab = raw.groupby(["shortcut_meta_assay", "sampling_phase"])["disease_binary"].agg(
            rows="size", covid="sum", control=lambda s: int((s == 0).sum())
        )
        return [
            Decision(
                title="Filtered to uniform `10X 5'` acute-progression and control donors (`n=151 -> 68`)",
                why=(
                    "`10X 3'` holds 22 COVID / 0 controls (`LEAK-14`) and 61 of 109 `10X 5'` COVID donors were "
                    "sampled during post-acute convalescence (`SEL-7`); retaining acute progression (48) vs healthy "
                    "(20) on `10X 5'` removes both assay confounding and convalescent mixing."
                ),
                evidence=tab,
            )
        ]
