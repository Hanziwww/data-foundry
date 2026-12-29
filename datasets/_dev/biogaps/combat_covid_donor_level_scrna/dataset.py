"""Curated dataset definition for `combat_covid_donor_level_scrna` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SC2_COMBAT_COVID19"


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


class CombatCovidDonorLevelScrna(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a hospitalized or control blood donor have COVID-19 rather than sepsis, influenza, or healthy status based on CITE-seq donor pseudobulk?",
        use_case=(
            "An infectious-disease immunology team benchmarks multi-modal blood host-response classifiers distinguishing "
            "SARS-CoV-2 infection from bacterial sepsis, influenza, and healthy controls."
        ),
        row=(
            "One unique donor's baseline PBMC CITE-seq donor-level pseudobulk profile from the UK COMBAT atlas "
            "(124 donors: 79 COVID-19 vs 45 non-COVID [23 sepsis, 12 influenza, 10 healthy volunteers])."
        ),
        predicted='Whether the donor has PCR-confirmed COVID-19 ("Yes") vs non-COVID control/comparator ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`), 192 "
            "surface-protein antibody-derived tags (`adt_*`), and 8 PBMC cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Random stratified donor folds (20 repeats x 3-fold CV): one baseline row per donor, with no sample dates "
            "and imbalanced two-centre recruitment (`St_Georges` holds only 2 COVID cases vs 12 non-COVID)."
        ),
        changes=(
            "We retain `disease_binary` (never targeting `covid_severe_binary`, which records severity at sampling "
            "and fails SEL-7), apply strictly per-donor log1p(CPM) normalization to `pb_ENSG*`, drop zero-variance "
            "genes, all secondary targets, `n_cells_donor`, and `shortcut_meta_*`, and decode `disease_binary` to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Case-control recruitment across separate disease arms (COVID-19, sepsis, influenza, healthy volunteers) "
            "with centre imbalance (`St_Georges` 2 COVID / 12 non-COVID vs `Oxford` 77 / 33), and routine PCR "
            "diagnoses SARS-CoV-2 directly; prospective 28-day mortality (`Death28`) is not shipped in this parquet."
        ),
    )

    unique_name = "combat_covid_donor_level_scrna"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1016/j.cell.2022.01.012",
            license="CC BY 4.0 (Zenodo 6120249)",
            year="2022",
            bibtex="""
                @article{combat2022blood,
                  title={A blood atlas of COVID-19 defines hallmarks of disease severity and specificity},
                  author={{COvid-19 Multi-omics Blood ATlas (COMBAT) Consortium}},
                  journal={Cell},
                  volume={185},
                  number={5},
                  pages={916--938},
                  year={2022},
                  doi={10.1016/j.cell.2022.01.012}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Zenodo 6120249 COMBAT CITE-seq atlas (via BioGAPs SC2_COMBAT_COVID19)",
            url="https://doi.org/10.5281/zenodo.6120249",
            license="CC BY 4.0",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        a host-response infection classifier is deployed on future febrile patients, but COMBAT's public CITE-seq
        donor table releases no calendar draw dates and `St_Georges` holds only 2 COVID cases (precluding balanced
        centre LOGO), so random stratified folds are used and temporal and hospital shift stay untested.
        """,
    )
    download_description = """
        Zenodo 6120249 COMBAT CITE-seq donor-level pseudobulk curated as BioGAPs `SC2_COMBAT_COVID19`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("combat_covid_donor_level_scrna", "SC2_COMBAT_COVID19")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_COMBAT_COVID19` (`124` unique baseline donors x `37,713` columns: `37,502`
        raw-UMI `pb_ENSG*`, `192` linear-scale `adt_*` surface proteins, and `8` `comp_*` proportions).

        - `SEL-7` guard: `covid_severe_binary` codes clinical severity *at blood sampling* (used for sample selection)
          and is strictly dropped. BioGAPs does not include `Death28` from `CBD-KEY-CLINVAR`, so we ship `disease_binary`
          (79 COVID-19 vs 45 sepsis/influenza/healthy comparators) and surface the centre imbalance (`St_Georges` 2/12
          vs `Oxford` 77/33) and upstream `Death28` framing in Review.
        - Features: `31,788` active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)`, `192` `adt_*`
          mean surface proteins (linear scale `0..709`, kept untransformed and separate from RNA), and `8` `comp_*`
          proportions (`LEAK-27` note). Dropped: `5,714` zero-variance genes, secondary targets, `n_cells_donor`,
          `shortcut_meta_*`, and IDs.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "COMBAT's Zenodo CBD-KEY-ML README and Cell 2022 paper do not fix a single competition metric for "
            "donor-level COVID-19 vs comparator classification; ROC AUC is the binary fallback."
        )
    )
    splits_comment = """
        Random stratified 20 x 3-fold CV (leaf `L-FORCED.random`): 124 unique baseline donors (79 COVID / 45 non-COVID).
        Two-centre LOGO (`Oxford` 77/33 vs `St_Georges` 2/12) leaves only 2 COVID cases in `St_Georges`, so centre
        generalization is documented as an open review item rather than enforced as a 2-case fold.
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "1,782 ultra-rare Ensembl gene pairs share identical minimal UMI detection in the same 1-2 of 124 donors (96.5% detected in exactly 1 donor, 100% in <=2 donors); all are distinct Ensembl genes retained under CLEAN-22."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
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
            }
        ]
        df = df.drop(columns=drop_cols)
        df, _, _ = _rowwise_log1p_cpm(df)
        df = decode(df, {"disease_binary": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_centre = raw.groupby("shortcut_meta_centre")["disease_binary"].agg(
            rows="size", covid="sum", non_covid=lambda s: int((s == 0).sum())
        )
        return [
            Decision(
                title="Used `disease_binary` (dropping `SEL-7` `covid_severe_binary`) and retained random folds due to 2-case `St_Georges` centre",
                why=(
                    "`covid_severe_binary` reflects severity already known at sampling (`SEL-7`), while `St_Georges` "
                    "holds only 2 COVID donors (preventing viable 2-centre LOGO)."
                ),
                evidence=by_centre,
            )
        ]
