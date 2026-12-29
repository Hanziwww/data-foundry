"""Curated dataset definition for `hannon_schizophrenia_methylation_gse84727` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
import warnings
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

BIOGAPS_ID = "ME1_HANNON_SCZ_GSE84727"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "task_type",
    "phenotype_label",
    "age_years",
    "sex",
    "tissue_type",
    "array_version",
    "cohort_shift_group",
)


def _find_all_nan_and_constant(
    df: pd.DataFrame, exclude: set[str], chunk_size: int = 5000
) -> tuple[list[str], list[str]]:
    """Return (all_nan_cols, constant_cols) across numeric feature columns in bounded RAM."""
    cols = [c for c in df.columns if c not in exclude and pd.api.types.is_numeric_dtype(df[c])]
    n_rows = len(df)
    all_nan: list[str] = []
    constant: list[str] = []
    for start in range(0, len(cols), chunk_size):
        chunk = cols[start : start + chunk_size]
        arr = df[chunk].to_numpy(dtype=np.float32, copy=False)
        nan_counts = np.isnan(arr).sum(axis=0)
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore", RuntimeWarning)
            cmin = np.nanmin(arr, axis=0)
            cmax = np.nanmax(arr, axis=0)
        for j, col in enumerate(chunk):
            if nan_counts[j] == n_rows:
                all_nan.append(col)
            elif cmin[j] == cmax[j]:
                constant.append(col)
    return all_nan, constant


class HannonSchizophreniaMethylationGse84727(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does whole-blood 450K DNA methylation distinguish established schizophrenia cases from controls in Aberdeen?",
        use_case=(
            "A psychiatric epigenetics researcher benchmarks high-dimensional whole-blood DNA methylation models "
            "for schizophrenia case-control discrimination in the Hannon et al. (2016) Aberdeen Phase 2 EWAS cohort; "
            "not a clinical replacement for psychiatric assessment."
        ),
        row=(
            "One adult participant's whole-blood Illumina 450K profile from the Hannon et al. (2016) Aberdeen Phase 2 "
            "cohort (847 individuals: 414 schizophrenia cases and 433 controls)."
        ),
        predicted="Whether the participant belongs to the schizophrenia case group (`Yes`) or control group (`No`).",
        known=(
            "Whole-blood DNA methylation beta values (0 to 1) across all 485,577 Illumina 450K probes (0.03% natural "
            "missingness preserved); `age_years` and `sex` are dropped."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 10 times over unique participants; recruitment time drift "
            "and cross-cohort transfer stay untested."
        ),
        changes=(
            "Decoded `target_binary` to `No`/`Yes`, dropped `age_years` (5.8x class-dependent missingness leak) and "
            "`sex`, and removed all identifiers and constant metadata columns."
        ),
        fit="approximate",
        fit_reason=(
            "Chronic case-control EWAS of established treated schizophrenia cases against controls with heavy "
            "smoking and antipsychotic confounding; stripping the leaky `age_years` column prevents direct missingness "
            "shortcutting, though blood methylation still captures smoking and medication signatures."
        ),
    )

    unique_name = "hannon_schizophrenia_methylation_gse84727"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE84727",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2016",
            bibtex="""
                @article{hannon2016integrated,
                  title={An integrated genetic-epigenetic analysis of schizophrenia: evidence for co-localization of genetic associations and differential DNA methylation},
                  author={Hannon, Eilis and Dempster, Emma and Viana, Joana and Burrage, Joe and
                          Smith, Adam R and Macdonald, Ruby and St Clair, David and Mustard, Colette and
                          Breen, Gerome and Therman, Sebastian and others},
                  journal={Genome Biology},
                  volume={17},
                  number={1},
                  pages={176},
                  year={2016},
                  doi={10.1186/s13059-016-1041-x}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        Aberdeen Phase 2 schizophrenia cases and controls were recruited over time, but GEO GSE84727 releases no
        per-participant recruitment date or assay batch/plate identifier; temporal drift and batch shift stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_hannon_scz_gse84727.parquet`, 1.389 GiB, SHA-256 `bb9064d475dd...`),
        assembled from NCBI GEO `GSE84727` (Hannon et al. 2016, *Genome Biology*,
        `https://doi.org/10.1186/s13059-016-1041-x`). Link zero-copy into
        `local-data-warehouse/hannon_schizophrenia_methylation_gse84727/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_HANNON_SCZ_GSE84727` (847 unique Aberdeen whole-blood participants x 485,577
        full Illumina 450K beta probes plus 10 metadata/covariate columns; 0.03% natural probe missingness).

        - Target: `target_binary` decoded from `{0, 1}` to `No` (433 controls) and `Yes` (414 established
          schizophrenia cases; 48.9% positive, CLEAN-25).
        - Critical leakage drop (`LEAK-13`, `Class-dependent Recording`): `age_years` is missing in 154/414 (37.2%)
          schizophrenia cases versus only 28/433 (6.5%) controls — a 5.8x class-dependent recording gap that allows
          any missingness-aware model to shortcut case status directly. Both `age_years` and `sex` are dropped from
          `X` (matching sibling `hannon_schizophrenia_methylation_gse80417`).
        - Features: all 485,577 float32 Illumina 450K beta probes (482,421 `cg`, 3,091 `ch`, and 65 `rs` SNP control
          probes as deposited in GEO; CLEAN-22, 0 all-NaN, 0 zero-variance), preserving 0.03% natural probe NaN
          un-imputed (CLEAN-2).
        - Dropped: `sample_id` (unique GEO accession), `phenotype_label` (target duplicate, LEAK-10), `age_years`
          (5.8x class-dependent missingness leak, LEAK-13), `sex`, and `dataset_id`, `task_type`, `tissue_type`,
          `array_version`, `cohort_shift_group` (constants).
        - Limitations: chronic EWAS design (`SEL-7`, `USE-2`, `BIO-CC`) with heavy smoking and antipsychotic
          confounding; no BeadChip/plate column is retained in the Parquet (`LEAK-15`); and GEO processed betas
          reflect whole-cohort normalization (`LEAK-30`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 10 times over the 847 unique Aberdeen participants (leaf
        `L-FORCED.random`). Each test fold holds 282 to 283 individuals (138 schizophrenia cases and 144 to 145
        controls); cross-cohort transfer to UCL (GSE80417) or Dublin (GSE147221) stays external.
    """

    target = "target_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Hannon et al. (2016) perform epigenome-wide association and co-localization analyses without fixing a "
            "single predictive classifier loss or clinical threshold (MET-1, MET-8, BIO-MET); binary fallback "
            "`roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "411,284,566 cells exceed the 50,000,000-cell check budget due to full Illumina 450K width (847 unique "
            "subjects x 485,577 probes, CLEAN-22). All 847 `sample_id` GEO accessions and all 485,577 probe IDs are "
            "unique; full-column Stage-A scanning verified zero all-NaN, zero constant, and zero leak columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "411,284,566 cells exceed the 50,000,000-cell check budget. Full-column zero-sampling Stage-A scanning "
            "across 100% of probes verified zero single-probe target leaks (|r| >= 0.85) and zero probe missingness "
            "gaps (>= 0.15) after dropping the leaky `age_years` column."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO participant."
        df = raw.drop(columns=[c for c in NON_FEATURE_DROP if c in raw.columns])
        df = decode(df, {"target_binary": BINARY_MAP})
        all_nan, constant = _find_all_nan_and_constant(df, exclude={"target_binary"})
        bad_cols = list(dict.fromkeys(all_nan + constant))
        if bad_cols:
            df = df.drop(columns=bad_cols)
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del df
        rows = []
        for val, label in ((0, "No (control)"), (1, "Yes (schizophrenia)")):
            sub = raw.loc[raw["target_binary"] == val]
            n_na = int(sub["age_years"].isna().sum())
            rows.append(
                {
                    "class": label,
                    "n": len(sub),
                    "age_missing_n": n_na,
                    "age_missing_pct": round(100.0 * n_na / len(sub), 1),
                    "age_mean_observed": round(float(sub["age_years"].mean()), 1),
                    "male_pct": round(100.0 * float((sub["sex"] == "M").mean()), 1),
                }
            )
        leak_tbl = pd.DataFrame(rows).set_index("class")
        return [
            Decision(
                title="Drop age_years due to 5.8x class-dependent missingness (37.2% cases vs 6.5% controls)",
                why=(
                    "`age_years` is missing 5.8x more often in schizophrenia cases (154/414 = 37.2%) than controls "
                    "(28/433 = 6.5%), constituting a severe class-dependent recording leak (LEAK-13). Both `age_years` "
                    "and `sex` are dropped from features."
                ),
                evidence=leak_tbl,
            ),
        ]
