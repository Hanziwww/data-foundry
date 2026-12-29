"""Curated dataset definition for `hannon_schizophrenia_methylation_gse80417` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_HANNON_SCZ_GSE80417"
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


class HannonSchizophreniaMethylationGse80417(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does whole-blood 450K DNA methylation distinguish established schizophrenia cases from controls?",
        use_case=(
            "A psychiatric epigenetics researcher benchmarks high-dimensional whole-blood DNA methylation models "
            "for schizophrenia case-control discrimination in the UCL Phase 1 EWAS cohort; not a routine clinical "
            "diagnostic replacement for psychiatric evaluation."
        ),
        row=(
            "One adult participant's whole-blood Illumina 450K profile from the Hannon et al. (2016) UCL Phase 1 "
            "cohort (675 individuals: 353 schizophrenia cases and 322 controls)."
        ),
        predicted="Whether the participant belongs to the schizophrenia case group (`Yes`) or control group (`No`).",
        known=(
            "Whole-blood DNA methylation beta values (0 to 1) at 483,636 Illumina 450K probes; age and sex are "
            "withheld to avoid directly leaking strong recruitment imbalance."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 20 times over unique participants; recruitment time drift "
            "and external-site transfer stay untested."
        ),
        changes=(
            "Decoded `target_binary` to `No`/`Yes`, dropped `age_years` and `sex` due to severe case-control "
            "recruitment imbalance, and removed all identifiers and constant metadata columns."
        ),
        fit="approximate",
        fit_reason=(
            "Chronic case-control EWAS of established, predominantly medicated schizophrenia cases against controls "
            "with substantial smoking, antipsychotic, age (+11 yr median), and sex (72% vs 44% male) confounding; "
            "even without explicit demographic columns, blood methylation itself reflects age, sex, and smoking."
        ),
    )

    unique_name = "hannon_schizophrenia_methylation_gse80417"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE80417",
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
        UCL Phase 1 schizophrenia cases and controls were recruited over time, but GEO GSE80417 releases no
        per-participant recruitment date or assay batch/plate key; chronological drift and batch transfer stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_hannon_scz_gse80417.parquet`, 1.127 GiB, SHA-256 `897136c699c6...`),
        assembled from NCBI GEO `GSE80417` (Hannon et al. 2016, *Genome Biology*,
        `https://doi.org/10.1186/s13059-016-1041-x`). Link zero-copy into
        `local-data-warehouse/hannon_schizophrenia_methylation_gse80417/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_HANNON_SCZ_GSE80417` (675 unique UCL whole-blood participants x 483,636
        Illumina 450K beta probes plus 10 metadata/covariate columns; 0% probe missingness).

        - Target: `target_binary` decoded from `{0, 1}` to `No` (322 controls) and `Yes` (353 established
          schizophrenia cases; 52.3% positive, CLEAN-25).
        - Dropped imbalanced demographics (`Selection Bias`, `LEAK-13`): `age_years` (cases median 42.0 yr, mean 43.7
          vs controls median 31.0 yr, mean 36.8 — a +11 year median imbalance with 39 nulls) and `sex` (cases 72.0%
          male [254 M / 99 F] vs controls 44.1% male [142 M / 180 F]) are dropped from `X` so recruitment imbalance is
          not handed directly to models as explicit covariates. Note that whole-blood methylation itself still encodes
          chronological age, chromosomal sex (chrX/Y probes), and smoking exposure (e.g., AHRR hypomethylation).
        - Features: all 483,636 float32 Illumina 450K beta probes (480,518 `cg`, 3,053 `ch`, and 65 `rs` SNP control
          probes as deposited in GEO; CLEAN-22, 0 all-NaN, 0 zero-variance, 0% missing).
        - Dropped: `sample_id` (unique GEO accession), `phenotype_label` (target duplicate, LEAK-10), `age_years`,
          `sex` (imbalanced recruitment covariates), and `dataset_id`, `task_type`, `tissue_type`, `array_version`,
          `cohort_shift_group` (constants).
        - Limitations: chronic EWAS design (`SEL-7`, `USE-2`, `BIO-CC`) where established treated cases differ from
          controls in smoking, antipsychotic medication, age, and sex; no BeadChip/plate column is retained in the
          Parquet (`LEAK-15`); and GEO processed betas reflect whole-cohort normalization (`LEAK-30`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 20 times over the 675 unique UCL participants (leaf
        `L-FORCED.random`). Each test fold holds 225 individuals (117 to 118 schizophrenia cases and 107 to 108
        controls); cross-cohort transfer to Aberdeen (GSE84727) or Dublin (GSE147221) stays external.
    """

    target = "target_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Hannon et al. (2016) report epigenome-wide association and genetic co-localization analyses without fixing "
            "a single predictive classifier loss or clinical threshold (MET-1, MET-8, BIO-MET); binary fallback "
            "`roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "326,454,975 cells exceed the 50,000,000-cell check budget due to full Illumina 450K width (675 unique "
            "subjects x 483,636 probes, CLEAN-22). All 675 `sample_id` GEO accessions and all 483,636 probe IDs are "
            "unique; full-column Stage-A scanning verified zero all-NaN, zero constant, and zero leak columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "326,454,975 cells exceed the 50,000,000-cell check budget. Full-column zero-sampling Stage-A scanning "
            "across 100% of probes verified zero single-probe target leaks (|r| >= 0.85) and zero missingness gaps."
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
            rows.append(
                {
                    "class": label,
                    "n": len(sub),
                    "age_median": round(float(sub["age_years"].median()), 1),
                    "age_mean": round(float(sub["age_years"].mean()), 1),
                    "age_missing": int(sub["age_years"].isna().sum()),
                    "male_pct": round(100.0 * float((sub["sex"] == "M").mean()), 1),
                }
            )
        demo = pd.DataFrame(rows).set_index("class")
        return [
            Decision(
                title="Drop age_years (+11 yr median gap) and sex (72% vs 44% male) from features",
                why=(
                    "Cases are substantially older (median 42.0 vs 31.0 years) and more often male (72.0% vs 44.1%) "
                    "than controls due to EWAS recruitment imbalance (Selection Bias, LEAK-13). Dropping both columns "
                    "prevents handing demographic imbalance directly to models as explicit covariates."
                ),
                evidence=demo,
            ),
        ]
