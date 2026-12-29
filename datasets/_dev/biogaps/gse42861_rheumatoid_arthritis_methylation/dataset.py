"""Curated dataset definition for `gse42861_rheumatoid_arthritis_methylation` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_LIU_RA_GSE42861"
BINARY_MAP = {0: "No", 1: "Yes"}
SEX_MAP = {"F": "female", "M": "male"}
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "task_type",
    "phenotype_label",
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


class Gse42861RheumatoidArthritisMethylation(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does peripheral-blood leukocyte 450K DNA methylation distinguish incident untreated rheumatoid arthritis from matched controls?",
        use_case=(
            "A translational rheumatology researcher benchmarks whole-blood DNA methylation signatures for "
            "distinguishing incident untreated ACPA-positive rheumatoid arthritis from matched controls in the "
            "Swedish EIRA case-control study."
        ),
        row=(
            "One Swedish EIRA participant's peripheral-blood leukocyte Illumina 450K profile (689 adults: 354 "
            "incident untreated ACPA-positive RA cases and 335 age/sex/smoking-matched healthy population controls)."
        ),
        predicted="Whether the participant has incident ACPA-positive rheumatoid arthritis (`Yes`) or is a healthy control (`No`).",
        known=(
            "Peripheral-blood leukocyte DNA methylation beta values (0 to 1) across all 485,577 Illumina 450K probes "
            "plus matched age in years, sex, and smoking status."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 20 times over unique participants; recruitment time drift "
            "and assay run-date batch generalization stay untested."
        ),
        changes=(
            "Decoded `target_binary` to `No`/`Yes`, decoded sex to `female`/`male`, preserved 2 natural nulls in "
            "smoking status, and dropped identifiers, phenotype labels, and smoking-mirroring shift metadata."
        ),
        fit="approximate",
        fit_reason=(
            "Controls are healthy population volunteers rather than patients presenting with other inflammatory "
            "arthritides, all cases are already defined by ACPA seropositivity, and the original authors reported "
            "case-control imbalance across assay run dates not recoverable from the Parquet alone."
        ),
    )

    unique_name = "gse42861_rheumatoid_arthritis_methylation"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE42861",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2013",
            bibtex="""
                @article{liu2013epigenome,
                  title={Epigenome-wide association data implicate DNA methylation as an intermediary of genetic risk in rheumatoid arthritis},
                  author={Liu, Yun and Aryee, Martin J and Padyukov, Leonid and Fallin, M Daniele and
                          Hesselberg, Espen and Runarsson, Arni and Reinius, Lovisa and Acevedo, Nathalie and
                          Taub, Margaret and Ronninger, Marcus and others},
                  journal={Nature Biotechnology},
                  volume={31},
                  number={2},
                  pages={142--147},
                  year={2013},
                  doi={10.1038/nbt.2487}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        Swedish EIRA incident RA cases and population controls were recruited over time, but GEO GSE42861 releases no
        per-participant recruitment date and the harmonized Parquet omits BeadChip/IDAT scan dates; temporal drift and
        assay-date batch shift stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_liu_ra_gse42861.parquet`, 1.150 GiB, SHA-256 `00d5b9fdb84f...`),
        assembled from NCBI GEO `GSE42861` (Liu, Aryee, Padyukov et al. 2013, *Nature Biotechnology*,
        `https://doi.org/10.1038/nbt.2487`). Link zero-copy into
        `local-data-warehouse/gse42861_rheumatoid_arthritis_methylation/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_LIU_RA_GSE42861` (689 unique Swedish EIRA participants x 485,577 full
        Illumina 450K beta probes plus 11 metadata/covariate columns; 0% probe missingness).

        - Target: `target_binary` decoded from `{0, 1}` to `No` (335 healthy matched controls) and `Yes` (354 incident
          untreated ACPA-positive RA cases; 51.4% positive, CLEAN-25).
        - Features: all 485,577 float32 Illumina 450K beta probes (482,421 `cg`, 3,091 `ch`, and 65 `rs` SNP control
          probes as deposited in GEO; CLEAN-22, 0 all-NaN, 0 zero-variance) plus tightly matched covariates `age_years`
          (mean 51.1 RA vs 52.8 controls, 0 nulls), `sex` decoded to `female`/`male` (71.5% vs 71.3% female), and
          `smoking_status` (`ex`, `current`, `never`, `occasional`; 2 natural nulls in controls kept un-imputed,
          CLEAN-2).
        - Dropped: `sample_id` (unique GEO accession), `phenotype_label` (target duplicate, LEAK-10),
          `cohort_shift_group` (redundant copy of `smoking_status` with `"unknown_smoking"` filled for the 2 nulls),
          and `dataset_id`, `task_type`, `tissue_type`, `array_version` (constants).
        - Limitations and assay-date warning (`LEAK-15`, `USE-2`, `USE-8`): Liu et al. (2013) explicitly noted an
          imbalance between cases and controls run per assay date affecting overall methylation, and the harmonized
          Parquet does not retain BeadChip barcode or IDAT `scan_date` metadata to group by run date or rebuild
          per-sample betas from IDATs (`LEAK-30`, `PROV-13`). Moreover, healthy population controls and ACPA+ case
          definition limit clinical diagnostic realism (`Selection Bias`, `BIO-CC`).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 20 times over the 689 unique EIRA participants (leaf
        `L-FORCED.random`). Each test fold holds 229 to 230 individuals (118 RA cases and 111 to 112 controls);
        BeadChip/IDAT assay run-date grouping is unavailable in this Parquet.
    """

    target = "target_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Liu et al. (2013) perform epigenome-wide association and genetic-mediation analyses without fixing a "
            "predictive classifier loss or decision threshold (MET-1, MET-8, BIO-MET); binary fallback `roc_auc` "
            "applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "334,565,289 cells exceed the 50,000,000-cell check budget due to full Illumina 450K width (689 unique "
            "subjects x 485,580 features, CLEAN-22). All 689 `sample_id` GEO accessions and all 485,577 probe IDs "
            "are unique; full-column Stage-A scanning verified zero all-NaN, zero constant, and zero leak columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "334,565,289 cells exceed the 50,000,000-cell check budget. Full-column zero-sampling Stage-A scanning "
            "across 100% of probes verified zero single-probe target leaks (|r| >= 0.85) and zero missingness gaps."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO participant."
        df = raw.drop(columns=[c for c in NON_FEATURE_DROP if c in raw.columns])
        df = decode(df, {"target_binary": BINARY_MAP, "sex": SEX_MAP})
        all_nan, constant = _find_all_nan_and_constant(df, exclude={"target_binary", "sex", "smoking_status"})
        bad_cols = list(dict.fromkeys(all_nan + constant))
        if bad_cols:
            df = df.drop(columns=bad_cols)
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["sex", "smoking_status"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del df
        rows = []
        for val, label in ((0, "No (healthy control)"), (1, "Yes (incident RA)")):
            sub = raw.loc[raw["target_binary"] == val]
            rows.append(
                {
                    "class": label,
                    "n": len(sub),
                    "age_mean": round(float(sub["age_years"].mean()), 1),
                    "age_median": round(float(sub["age_years"].median()), 1),
                    "female_pct": round(100.0 * float((sub["sex"] == "F").mean()), 1),
                    "current_smoker_pct": round(100.0 * float((sub["smoking_status"] == "current").mean()), 1),
                }
            )
        demo = pd.DataFrame(rows).set_index("class")
        return [
            Decision(
                title="Retain matched clinical covariates and drop redundant cohort_shift_group",
                why=(
                    "Swedish EIRA controls were matched to incident RA cases on age (mean 52.8 vs 51.1 yr), sex "
                    "(71.3% vs 71.5% female), and smoking; `cohort_shift_group` duplicates `smoking_status` with "
                    "filled nulls and is dropped."
                ),
                evidence=demo,
            ),
        ]
