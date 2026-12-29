"""Curated dataset definition for `aml_scatlas_donor_pseudobulk` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SC2_AML_SCATLAS"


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


class AmlScatlasDonorPseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a newly diagnosed AML patient belong to the ELN adverse-risk group rather than ELN favourable-risk based on bone marrow scRNA-seq pseudobulk?",
        use_case=(
            "A hematology oncology team evaluates bone-marrow single-cell transcriptional risk signatures to stratify "
            "AML patients into ELN adverse vs favourable risk across unseen clinical centers to guide treatment intensity."
        ),
        row=(
            "One AML patient's bone marrow scRNA-seq pseudobulk profile with known ELN adverse or favourable risk "
            "from a multi-class study (96 unique AML patients across 7 mixed-class studies; one row per patient)."
        ),
        predicted='Whether the AML patient is classified as ELN adverse risk ("Yes") vs ELN favourable risk ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 14 "
            "bone marrow cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Leave-one-study-out grouped CV across all 7 clinical AML studies containing both ELN adverse and "
            "favourable patients, ensuring every held-out study evaluates unseen-center transfer on both classes."
        ),
        changes=(
            "We target `eln_adverse_vs_favourable_binary` on the 7 studies containing both classes (n=96: 50 adverse / "
            "46 favourable, dropping 17 rows from 7 single-class studies including `10x 3' v2`-confounded `jiang_2020`), "
            "apply per-donor log1p(CPM) normalization, drop secondary targets and `shortcut_meta_*`, and decode to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Clinically, ELN risk is assigned by cytogenetics and targeted DNA sequencing rather than scRNA alone; "
            "restricting to the 7 mixed-class studies drops single-class cohorts (including 0 adverse / 9 favourable "
            "`10x 3' v2` `jiang_2020`), leaving `n=96` across 7 studies with residual assay heterogeneity."
        ),
    )

    unique_name = "aml_scatlas_donor_pseudobulk"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.7554/eLife.104978",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2025",
            bibtex="""
                @article{whittle2025amlscatlas,
                  title={Single-cell atlas of AML reveals age-related gene regulatory networks in t(8;21) AML},
                  author={Whittle, J and others},
                  journal={eLife},
                  year={2025},
                  doi={10.7554/eLife.104978}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover AML scAtlas (via BioGAPs SC2_AML_SCATLAS)",
            url="https://datasets.cellxgene.cziscience.com/be1f3ced-6b8f-47b0-a3e2-7edc8d466abd.h5ad",
            license="CC BY 4.0",
            year="2025",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        the use case transfers AML molecular risk stratification to patients profiled at unseen clinical studies,
        not to a later calendar period; individual sample dates are not shipped.
        """,
    )
    download_description = """
        CZ CELLxGENE Discover AML scAtlas donor-level pseudobulk curated as BioGAPs `SC2_AML_SCATLAS`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("aml_scatlas_donor_pseudobulk", "SC2_AML_SCATLAS")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_AML_SCATLAS` (`207` bone marrow donors x `21,614` columns across 20 studies).

        - Target choice & mixed-study filtering (`LEAK-14`/`LEAK-15` fix): BioGAPs's default `disease_binary` (159 AML vs
          48 normal) is severely confounded by study and assay (36/48 = 75% of controls sit in 4 healthy-only studies,
          12 studies are 100% AML, and `10x 5'`/`Smart-seq2`/`SORT-seq` are 100% AML). Switching to the shipped clinical
          risk target `eln_adverse_vs_favourable_binary` yields `113` AML patients (`54` adverse / `59` favourable across
          14 studies, dropping 48 healthy and 46 intermediate/unclassified AML donors). Seven of those 14 studies (`17`
          donors, including `jiang_2020` with `0` adverse / `9` favourable on `10x 3' v2`) are 100% single-class;
          restricting to the `7` studies containing both ELN classes yields `n=96` (`50` adverse / `46` favourable) for
          clean leave-one-study-out transfer.
        - Features: active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)` (removing raw-UMI
          library-size differences) + `14` `comp_*` bone marrow proportions (`LEAK-27` note).
        - Dropped: all `shortcut_meta_*` covariates (keeping `study` solely as the group key), `n_cells_donor`,
          `age_group_cohort`, `disease_status`, `disease_binary`, `disease_severity`, IDs, and zero-variance genes.
    """

    target = "eln_adverse_vs_favourable_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The AML scAtlas eLife publication does not define a single competition metric for ELN risk prediction; "
            "ROC AUC is the binary fallback."
        )
    )
    grouping = Grouping(
        on="study",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a published constituent AML study (`shortcut_meta_study`, 7 studies containing both ELN
            adverse and ELN favourable donors: 4 to 33 patients per study). Whole studies are held out via
            leave-one-study-out CV so every test fold evaluates unseen-center generalization across both classes.
        """,
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-study-out grouped CV across the 7 multi-class AML studies (`n=96`: 50 adverse / 46 favourable),
        leaf `L-PLACE.groups`. Retaining only studies with both ELN classes eliminates 7 single-class studies
        (17 rows, including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`), guaranteeing valid ROC AUC in every held-out study fold.
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "8 rare singleton/doubleton Ensembl gene pairs share identical minimal UMI detection across 1-2 of 96 "
            "donors; all are distinct Ensembl genes retained under CLEAN-22."
        ),
        "groups_test_groups_few": (
            "7 clinical AML studies are every constituent study in AML scAtlas containing both ELN adverse and "
            "favourable patients. `probe group` confirms strong cross-study transfer (2,000-gene random sample: "
            "Linear ROC AUC 0.794, RF 0.744, LightGBM 0.716; full-gene Stage-B Linear 0.959 vs shuffled 0.495)."
        ),
        "groups_largest_share_high": (
            "The largest study (`lasry_2022`, n=33/96 = 34.4%, 22 adverse / 11 favourable) is a real published AML "
            "single-cell cohort, not a catch-all value."
        ),
        "splits_test_minority_few": (
            "Under leave-one-study-out across 7 real clinical studies, individual smaller studies contain 1-8 "
            "minority patients (`n=96` overall: 50 adverse / 46 favourable, clearing BIO-TP5 Tier 1 N_min>=15). "
            "Multi-family models beat dummy on 100% of splits (`probe task` Linear 0.872; Stage-B Linear 0.959)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.loc[raw["eln_adverse_vs_favourable_binary"].notna()].copy()
        # Keep the 7 studies containing both ELN classes (eliminates single-class study splits and 9/0 jiang_2020).
        study_nclasses = df.groupby("shortcut_meta_study")["eln_adverse_vs_favourable_binary"].transform("nunique")
        df = df.loc[study_nclasses == 2].reset_index(drop=True)
        df["study"] = df["shortcut_meta_study"].astype(str)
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
                "disease_binary",
                "disease_severity",
                "age_group_cohort",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df["eln_adverse_vs_favourable_binary"] = df["eln_adverse_vs_favourable_binary"].astype(int)
        df = decode(df, {"eln_adverse_vs_favourable_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["study"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        sub = raw.loc[raw["eln_adverse_vs_favourable_binary"].notna()]
        by_study = sub.groupby("shortcut_meta_study")["eln_adverse_vs_favourable_binary"].agg(
            rows="size", adverse=lambda s: int((s == 1).sum()), favourable=lambda s: int((s == 0).sum())
        )
        by_study["kept_in_logo"] = (by_study["adverse"] > 0) & (by_study["favourable"] > 0)
        return [
            Decision(
                title="Switched target to clinical `eln_adverse_vs_favourable_binary` across 7 mixed-class studies (n=96) with study LOGO",
                why=(
                    "Default `disease_binary` has 75% of controls (36/48) in 4 healthy-only studies (`LEAK-14`/`15`). "
                    "Of the 113 AML patients with ELN adverse/favourable labels across 14 studies, 7 studies (17 donors, "
                    "including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`) are single-class; retaining the 7 "
                    "mixed-class studies (`n=96`: 50 adverse / 46 favourable) enables leak-free leave-one-study-out "
                    "transfer with valid ROC AUC in every fold."
                ),
                evidence=by_study,
            )
        ]
