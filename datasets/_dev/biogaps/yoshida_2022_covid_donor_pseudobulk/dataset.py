"""Curated dataset definition for `yoshida_2022_covid_donor_pseudobulk` (data-foundry v2). Evidence: README.md."""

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
    decode,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "SC2_YOSHIDA_2022_COVID"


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


class Yoshida2022CovidDonorPseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a paediatric or adult blood donor have SARS-CoV-2 / post-COVID immune status rather than healthy control status based on PBMC scRNA-seq pseudobulk?",
        use_case=(
            "A paediatric and adult immunology group evaluates PBMC single-cell immune signatures of COVID-19 and "
            "post-COVID MIS-C across unseen 10x sequencing libraries."
        ),
        row=(
            "One unique donor's PBMC scRNA-seq pseudobulk profile from Yoshida et al. 2022 (64 primary donors after "
            "removing 11 Stephenson 2021 duplicates: 29 COVID/Post-COVID vs 35 healthy controls across 21 libraries)."
        ),
        predicted='Whether the donor belongs to the COVID-19 / post-COVID cohort ("Yes") vs healthy control ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across 25,936 active Ensembl genes (`pb_ENSG*`) and "
            "29 PBMC cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Whole 10x multiplexing libraries (`library`, 21 libraries) are held out in 3-fold repeated grouped CV "
            "because 14 of 21 libraries are single-class (`LEAK-15`)."
        ),
        changes=(
            "We group splits by `library` (21 10x libraries, preventing library-batch leakage across 14 single-class "
            "libraries), apply strictly per-donor log1p(CPM) normalization, drop 6,408 zero-variance genes, secondary "
            "targets, `n_cells_donor`, `age_group_cohort`, and `shortcut_meta_*`, and decode `disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Compact n=64 cohort where 15 of 29 positives (51.7%) are `PostCOVID19_*` convalescent/MIS-C donors "
            "(`SEL-7` caveat; restricting to active COVID leaves only 14 positives, below the BIO-TP5 Tier 1 floor), "
            "with strong library-level class imbalance (14/21 single-class libraries) and age shift."
        ),
    )

    unique_name = "yoshida_2022_covid_donor_pseudobulk"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41586-021-04345-x",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2022",
            bibtex="""
                @article{yoshida2022local,
                  title={Local and systemic responses to SARS-CoV-2 infection in children and adults},
                  author={Yoshida, Masahiro and Worlock, Kaylee B and Huang, Ni and Lindeboom, Rik G H and Butler, Colin R and Kumasaka, Natsuhiko and Dominguez Conde, Cecilia and Mamanova, Lira and Bolt, Liam and Richardson, Laura and others},
                  journal={Nature},
                  volume={602},
                  number={7896},
                  pages={321--327},
                  year={2022},
                  doi={10.1038/s41586-021-04345-x}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover Yoshida 2022 Atlas (via BioGAPs SC2_YOSHIDA_2022_COVID)",
            url="https://datasets.cellxgene.cziscience.com/4554d5bf-9182-47af-8caf-6b2c93513829.h5ad",
            license="CC BY 4.0",
            year="2022",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        14 of 21 10x multiplexing libraries are single-class (`LEAK-15`), so holding out whole sequencing libraries
        tests generalization to unseen batches rather than later calendar dates (which are not shipped).
        """,
    )
    download_description = """
        CZ CELLxGENE Discover Yoshida et al. 2022 PBMC donor pseudobulk curated as BioGAPs `SC2_YOSHIDA_2022_COVID`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("yoshida_2022_covid_donor_pseudobulk", "SC2_YOSHIDA_2022_COVID")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_YOSHIDA_2022_COVID` (`64` unique donors x `32,388` columns; 11 Stephenson
        2021 duplicates already removed upstream).

        - Library-batch confounding fix (`LEAK-15`): direct inspection revealed 14 of 21 10x multiplexing libraries in
          `shortcut_meta_library` are 100% single-class (6 `KM9166*` libraries hold 22/35 controls with 0 COVID; 8
          libraries hold 15/29 positives with 0 controls). Grouping CV splits on `library` blocks library batch leakage.
        - `SEL-7` & small-N note: 15/29 positives are `PostCOVID19_*` convalescent/MIS-C; dropping them leaves only 14
          active positives (`N_min=14 < 15`, `BIO-TP5` Tier 2), so we ship `disease_binary` (`29+/35-`, ~9-10 positives
          per library-grouped fold) and elevate active-only restriction / pooled COVID LOCO to Review.
        - Features: `25,936` active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)` + `29` `comp_*`
          proportions. Dropped: `6,408` zero-variance genes, secondary targets, `age_group_cohort`, `n_cells_donor`,
          all `shortcut_meta_*` (keeping `library` solely as group key), and IDs.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Yoshida et al. 2022 (Nature) is a single-cell paediatric/adult COVID-19 atlas without a fixed supervised "
            "benchmark metric; ROC AUC is the binary fallback."
        )
    )
    grouping = Grouping(
        on="library",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a 10x Genomics multiplexing library (`shortcut_meta_library`, 21 libraries across 64 donors, 14
            of which are single-class). Holding out whole libraries prevents batch memorization.
        """,
    )
    splits_comment = """
        Grouped by 10x multiplexing `library` (21 libraries, 3-fold repeated grouped CV), leaf `L-PLACE.groups`.
        Upgraded from Wave 1 IID screening after Stage 2 audit revealed 14/21 single-class libraries (`LEAK-15`).
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "1,752 ultra-rare Ensembl gene pairs share identical minimal UMI detection in the same 1-2 of 64 donors (86.6% in 1 donor, 99.5% in <=2 donors); all are distinct Ensembl genes retained under CLEAN-22."
        ),
        "groups_test_groups_few": (
            "21 10x multiplexing libraries (6-8 libraries per 3-fold test split) are all libraries in Yoshida 2022; grouping removes +0.125 AUC of library batch leakage (`probe group` IID 0.908 vs grouped 0.783) while retaining real unseen-library signal (RF 0.808, Linear 0.796; Stage-B Linear 0.922 / LGBM 0.818)."
        ),
        "splits_test_minority_few": (
            "Compact paediatric/adult PBMC cohort (n=64: 29 positive / 35 healthy across 21 libraries; smallest fold holds 5 minority rows). Meets BIO-TP5 Tier 1 (N>=40, N_min=29>=15, >=5 minority/fold); multi-family models beat dummy across unseen libraries."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        df["library"] = df["shortcut_meta_library"].astype(str)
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
                "active_covid_vs_healthy_binary",
                "covid_severe_binary",
                "disease_severity",
                "age_group_cohort",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["library"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        lib_tab = raw.groupby("shortcut_meta_library")["disease_binary"].agg(
            donors="size", positive="sum", healthy=lambda s: int((s == 0).sum())
        )
        return [
            Decision(
                title="Upgraded split to `Grouped` by 10x `library` (21 libraries, 14 single-class)",
                why=(
                    "14 of 21 multiplexing libraries contain exclusively healthy or exclusively COVID/Post-COVID "
                    "donors (`LEAK-15`), so holding out whole libraries is mandatory to prevent batch shortcuts."
                ),
                evidence=lib_tab,
            )
        ]
