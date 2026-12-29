"""Curated dataset definition for `psychad_brain_atlas_donor_pseudobulk` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SC2_PSYCHAD_BRAIN_ATLAS"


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


class PsychadBrainAtlasDonorPseudobulk(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a post-mortem adult brain donor have a neuropathological or psychiatric disorder based on prefrontal cortex snRNA-seq pseudobulk?",
        use_case=(
            "A neurogenomics consortium benchmarks cross-bank molecular phenotyping models on post-mortem dorsolateral "
            "prefrontal cortex (DLPFC) single-nucleus RNA-seq to evaluate transfer across independent brain banks."
        ),
        row=(
            "One adult human brain donor's DLPFC single-nucleus RNA-seq pseudobulk profile (1,443 adult donors aged "
            ">=18 years across 3 brain banks: MSSM, HBCC, RADC; one row per donor)."
        ),
        predicted='Whether the donor had a diagnosed neurodegenerative or psychiatric brain disorder ("Yes") vs neurotypical control ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 25 "
            "cortical cell-type proportions (`comp_*`), uniformly profiled on 10x 3' v3."
        ),
        known_at_scoring="",
        split=(
            "Leave-one-brain-bank-out grouped CV across the 3 independent brain banks (`MSSM`, `HBCC`, `RADC`), "
            "testing cross-repository transfer."
        ),
        changes=(
            "We filter out 51 pediatric `<18` HBCC control donors (down to age 0.0 yr) to remove pediatric-vs-adult "
            "inclusion confounding, apply strictly per-donor log1p(CPM) normalization, drop all secondary diagnosis "
            "targets, `n_cells_donor`, and `shortcut_meta_*` columns (retaining `brain_bank` solely as the group key), "
            "and decode `disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Post-mortem DLPFC brain tissue cannot be sampled prospectively in living patients (mechanistic "
            "neuropathology benchmark rather than clinical diagnosis), brain-bank recruitment differs strongly by "
            "age and disorder spectrum (`HBCC` has 0 AD cases), and `MSSM` accounts for 72.2% of adult donors."
        ),
    )

    unique_name = "psychad_brain_atlas_donor_pseudobulk"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41586-025-09573-z",
            license="CC BY 4.0 (CZ CELLxGENE Discover)",
            year="2026",
            bibtex="""
                @article{lee2026psychad,
                  title={Single-cell atlas of transcriptomic vulnerability across brain disorders},
                  author={Lee, Donghoon and Koutrouli, Mikaela and Masse, Nicolas Y and Hoffman, Gabriel E and Kinrot, Seon and Wang, Xinyi and {PsychAD Consortium} and Bendl, Jaroslav and Fullard, John F and Roussos, Panos},
                  journal={Nature},
                  volume={657},
                  pages={988--1002},
                  year={2026},
                  doi={10.1038/s41586-025-09573-z}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover PsychAD release (via BioGAPs SC2_PSYCHAD_BRAIN_ATLAS)",
            url="https://cellxgene.cziscience.com/collections/84ce6837-548d-4a1f-919f-0bc0d9a3952f",
            license="CC BY 4.0",
            year="2026",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        the use case tests cross-repository transfer of post-mortem cortical transcriptomic signatures across
        independent brain banks rather than temporal forecasting; autopsy dates are not shipped.
        """,
    )
    download_description = """
        CZ CELLxGENE Discover PsychAD DLPFC donor-level pseudobulk curated as BioGAPs `SC2_PSYCHAD_BRAIN_ATLAS`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("psychad_brain_atlas_donor_pseudobulk", "SC2_PSYCHAD_BRAIN_ATLAS")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_PSYCHAD_BRAIN_ATLAS` (`1,494` donors x `34,228` columns; uniform `10x 3' v3`).

        - Prediction point: post-mortem DLPFC snRNA-seq pseudobulk from an unseen brain bank is classified as brain
          disorder vs neurotypical control (scientific/neuropathological phenotyping benchmark, approximate fit).
        - Pediatric inclusion fix: raw `HBCC` contains 51 pediatric controls (`<18` yr, min age `0.0` yr), whereas
          adult neuropsychiatric/AD cases sit in older adults; filtering to `shortcut_meta_age_years >= 18` yields
          `1,443` adult donors (`1,015` disorder / `428` control) with both classes well represented in all 3 banks.
        - Target: `disease_binary` mapped to `"No"`/`"Yes"`. Note a BioGAPs label wrinkle: `target_control` disagrees
          with `disease_binary` on 69 rows (32 `Other_brain_disorder` rows have `target_control=1`, 37 `normal` rows
          have `target_control=0`); we keep `disease_binary` (consistent with `disease_status`) and drop all 15
          secondary diagnosis indicators (`LEAK-10`).
        - Features: active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)` + `25` `comp_*`
          cell-type proportions (`LEAK-27` note). All `shortcut_meta_*` covariates (including bank-confounded age and
          ancestry) and `n_cells_donor` are dropped.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The PsychAD Nature 2026 atlas paper does not define a single supervised competition metric for pooled "
            "disorder classification; ROC AUC is the binary fallback."
        )
    )
    grouping = Grouping(
        on="brain_bank",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is an independent autopsy brain bank (`MSSM`: 1,042 adult donors; `HBCC`: 249 adult donors;
            `RADC`: 152 adult donors). Leave-one-brain-bank-out holds out each repository in turn to prevent
            bank-specific post-mortem interval, preparation, and demographic shortcuts.
        """,
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = """
        Leave-one-brain-bank-out across the 3 independent brain banks (`MSSM`, `HBCC`, `RADC`), leaf `L-PLACE.groups`.
        Every bank contains both classes (`MSSM` 735/307, `HBCC` 152/97, `RADC` 128/24). With only 3 banks, LOGO gives
        3 deterministic splits (rather than repeated random group CV) and `MSSM` holds 72.2% of adult donors.
    """

    accepted_check_warnings = {
        "groups_test_groups_few": (
            "3 independent autopsy brain banks (MSSM, HBCC, RADC) are all repositories in PsychAD, each holding both disorder and neurotypical adult donors (`n=1,443`). `probe group` (2,000 random genes) confirms cross-bank learnability (Linear ROC AUC 0.623, LGBM 0.607; full-gene Stage-B LGBM 0.665 vs shuffled 0.525)."
        ),
        "groups_largest_share_high": (
            "The largest brain bank (`MSSM`, n=1,042/1,443 = 72.2%, 735 disorder / 307 control) is a real autopsy repository, not a catch-all bucket."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.loc[raw["shortcut_meta_age_years"] >= 18].copy().reset_index(drop=True)
        df["brain_bank"] = df["shortcut_meta_brain_bank"].astype(str)
        drop_cols = [
            c
            for c in df.columns
            if c.startswith(("shortcut_meta_", "target_"))
            or c
            in {
                "donor_id",
                "cohort",
                "n_cells_donor",
                "disease_status",
                "ad_binary",
                "neurodegenerative_binary",
                "psychiatric_binary",
                "disease_severity",
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["brain_bank"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        adult = raw.loc[raw["shortcut_meta_age_years"] >= 18]
        by_bank = (
            adult.groupby("shortcut_meta_brain_bank")["disease_binary"]
            .agg(adult_rows="size", disorder="sum", control=lambda s: int((s == 0).sum()))
            .assign(
                dropped_pediatric=raw.groupby("shortcut_meta_brain_bank")["shortcut_meta_age_years"].apply(
                    lambda s: int((s < 18).sum())
                )
            )
        )
        return [
            Decision(
                title="Filtered to adult donors (`age_years >= 18`) and applied leave-one-brain-bank-out CV",
                why=(
                    "Raw HBCC includes 51 pediatric controls (<18 yr, min 0.0 yr), driving severe age confounding; "
                    "retaining 1,443 adult donors leaves both classes in all 3 brain banks for strict LOGO transfer."
                ),
                evidence=by_bank,
            )
        ]
