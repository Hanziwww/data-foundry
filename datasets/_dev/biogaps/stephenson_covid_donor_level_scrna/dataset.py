"""Curated dataset definition for `stephenson_covid_donor_level_scrna` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SC2_STEPHENSON_2021"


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


class StephensonCovidDonorLevelScrna(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a blood donor have COVID-19 rather than healthy or non-COVID illness status based on PBMC scRNA-seq pseudobulk?",
        use_case=(
            "An immunology team benchmarks PBMC donor-level host-response signatures separating SARS-CoV-2 infection "
            "from healthy and non-COVID clinical comparators across UK cohorts."
        ),
        row=(
            "One unique donor's PBMC scRNA-seq pseudobulk profile from Stephenson et al. 2021 (114 clinical donors: "
            "86 COVID-19 vs 28 healthy/non-COVID controls after removing 6 ex-vivo LPS-stimulated lab samples)."
        ),
        predicted='Whether the donor has COVID-19 ("Yes") vs healthy or non-COVID comparator ("No").',
        known=(
            "Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 46 "
            "PBMC cell-type proportions (`comp_*`)."
        ),
        known_at_scoring="",
        split=(
            "Random stratified donor folds (20 repeats x 3-fold CV): no draw dates are shipped and the `Sanger` "
            "centre holds 11 COVID / 0 control donors, preventing 3-centre LOGO."
        ),
        changes=(
            "We drop 6 ex-vivo `LPS_90mins` laboratory-stimulated rows lumped into `disease_binary=0` (`USE-7`/`CLEAN-11`), "
            "apply strictly per-donor log1p(CPM) normalization (neutralizing raw-UMI `libsize_auroc = 0.676`), drop "
            "secondary targets, `n_cells_donor`, `shortcut_meta_*`, and zero-variance genes, and decode `disease_binary` "
            "to No/Yes."
        ),
        fit="approximate",
        fit_reason=(
            "Case-control recruitment across 3 UK centres (`Sanger` 11/0 COVID-only, `Cambridge` 36/11, `Ncl` 39/23 "
            "pre-LPS filter), compact minority class (28 controls, ~9/test fold), and PCR diagnoses SARS-CoV-2 directly."
        ),
    )

    unique_name = "stephenson_covid_donor_level_scrna"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41591-021-01329-2",
            license="CC BY 4.0 (CZ CELLxGENE Discover / ArrayExpress E-MTAB-10026)",
            year="2021",
            bibtex="""
                @article{stephenson2021single,
                  title={Single-cell multi-omics analysis of the immune response in COVID-19},
                  author={Stephenson, Emily and Reynolds, Gary and Botting, Rachel A and Calero-Nieto, Fernando J and Morgan, Michael D and Tuong, Zewen Kelvin and Bach, Karsten and Sungnak, Waradon and Worlock, Kaylee B and Yoshida, Masahiro and others},
                  journal={Nature Medicine},
                  volume={27},
                  number={5},
                  pages={904--916},
                  year={2021},
                  doi={10.1038/s41591-021-01329-2}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="CZ CELLxGENE Discover Stephenson 2021 PBMC Atlas (via BioGAPs SC2_STEPHENSON_2021)",
            url="https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-10026",
            license="CC BY 4.0",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        a blood host-response classifier is applied to future patients, but draw dates are absent and `Sanger` holds
        only COVID cases (11/0), precluding 3-centre LOGO; temporal and site shift remain untested.
        """,
    )
    download_description = """
        Stephenson et al. 2021 PBMC donor-level pseudobulk curated as BioGAPs `SC2_STEPHENSON_2021`.
        Link locally via `_biogaps_utils.ensure_warehouse_link("stephenson_covid_donor_level_scrna", "SC2_STEPHENSON_2021")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC2_STEPHENSON_2021` (`120` rows x `24,302` columns).

        - Ex-vivo lab artifact removal (`USE-7`/`CLEAN-11`): BioGAPs includes `6` ex-vivo `LPS_90mins` stimulated blood
          samples inside `disease_binary=0`. Because LPS stimulation is an in-vitro lab perturbation rather than a
          clinical comparator, all 6 rows are dropped, leaving `114` clinical donors (`86` COVID / `28` controls).
        - Library-size fix: raw summed UMI counts have `libsize_auroc = 0.676` (`n_cells_donor` AUROC `0.692`); per-donor
          row-wise `log1p(CPM)` normalization neutralizes cell-count leakage strictly row-wise.
        - Dropped: `covid_severe_binary` (`SEL-7` severity at sampling), `covid_vs_healthy_binary`, `disease_status`,
          `disease_severity`, `n_cells_donor`, `shortcut_meta_*`, IDs, and zero-variance genes.
    """

    target = "disease_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Stephenson et al. 2021 (Nature Medicine) is a multi-omics profiling atlas without a fixed supervised "
            "competition metric; ROC AUC is the binary fallback."
        )
    )
    splits_comment = """
        Random stratified 20 x 3-fold CV (leaf `L-FORCED.random`): 114 clinical donors (86 COVID / 28 controls, ~9
        controls per test fold). `Sanger` has 11 COVID / 0 controls, so centre-level confounding is flagged in Review.
    """

    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "181 ultra-rare Ensembl gene pairs share identical minimal UMI detection in the same 1-2 of 114 donors; all are distinct Ensembl genes retained under CLEAN-22."
        ),
        "dataset_row_order_leaks_target": (
            "Rows are deterministically shuffled by `order_rows(..., shuffle=True)` (`SHUFFLE_RANDOM_STATE`); Spearman rho=-0.19 on n=114 is finite-sample random-permutation fluctuation (null SE=0.094)."
        ),
        "splits_test_minority_few": (
            "Clinical PBMC scRNA cohort after dropping 6 ex-vivo LPS rows (n=114: 86 COVID / 28 controls -> 9 controls in 40/60 test folds). Clears BIO-TP5 Tier 1 (N>=40, N_min=28>=15, >=5/fold); Stage-B Linear 0.985 / LGBM 0.971."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.loc[raw["disease_status"] != "LPS_90mins"].copy().reset_index(drop=True)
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
        tab = raw.groupby("disease_status")["disease_binary"].agg(rows="size", label="first")
        return [
            Decision(
                title="Dropped 6 ex-vivo `LPS_90mins` laboratory-stimulated rows (`n=120 -> 114`)",
                why=(
                    "BioGAPs lumped 6 in-vitro LPS-stimulated blood samples into `disease_binary=0`; removing them "
                    "restricts the table to 114 real clinical donors (86 COVID vs 23 Healthy + 5 Non_covid)."
                ),
                evidence=tab,
            )
        ]
