"""Curated dataset definition for `johansson_methylation_age_gse87571` (data-foundry v2). Evidence: README.md."""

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
    GroupBasis,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "ME1_JOHANSSON_GSE87571"
SEX_MAP = {"F": "female", "M": "male"}
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "task_type",
    "phenotype_label",
    "target_binary",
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


class JohanssonMethylationAgeGse87571(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="How old is a person, in years, estimated from their whole-blood 450K DNA methylation profile?",
        use_case=(
            "A laboratory building an epigenetic clock selects which model to deploy for forensic donor age "
            "estimation and biological aging evaluation by minimizing held-out error in years across the full "
            "adolescent-to-elderly human lifespan."
        ),
        row=(
            "One Northern Sweden Population Health Study (NSPHS) participant profiled on the Illumina 450K "
            "whole-blood array (729 individuals aged 14 to 94 years; 388 female and 341 male)."
        ),
        predicted="The donor's chronological age in years at the blood draw (range 14 to 94 years).",
        known=(
            "Whole-blood DNA methylation beta values (0 to 1) at 485,512 Illumina 450K probes (0.17% natural "
            "missingness preserved) and the participant's sex."
        ),
        split=(
            "Random 3-fold cross-validation repeated 20 times over the 729 participants; assay batch transfer and "
            "NSPHS extended-family relatedness stay untested because GEO releases neither plate nor pedigree IDs."
        ),
        changes=(
            "Decoded sex to `female`/`male`, preserved 0.17% natural probe missingness un-imputed, and dropped "
            "identifiers, constant metadata, and sex-mirroring shift labels."
        ),
        fit="approximate",
        fit_reason=(
            "Inputs and lifespan age target directly match epigenetic clock benchmarking, but GEO GSE87571 omits "
            "NSPHS extended-family pedigree IDs and assay plate identifiers (leaving hidden kinship and batch overlap "
            "in random CV) and has been included in published multi-cohort epigenetic clock training sets."
        ),
    )

    unique_name = "johansson_methylation_age_gse87571"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87571",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2013",
            bibtex="""
                @article{johansson2013continuous,
                  title={Continuous aging of the human DNA methylome throughout the human lifespan},
                  author={Johansson, {\\AA}sa and Enroth, Stefan and Gyllensten, Ulf},
                  journal={PLoS One},
                  volume={8},
                  number={6},
                  pages={e67378},
                  year={2013},
                  doi={10.1371/journal.pone.0067378}
                }
            """,
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        NSPHS participants were sampled across northern Swedish villages without per-sample collection dates in GEO
        GSE87571; chronological age is fixed at the blood draw, and assay drift over time stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        an epigenetic clock generalizes to unseen assay batches and unrelated external cohorts, but GEO GSE87571
        releases neither Illumina assay plate/BeadChip batch keys nor NSPHS extended-family pedigree identifiers
        (`cohort_shift_group` encodes only sex); hidden pedigree relatedness across random folds stays untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_johansson_gse87571.parquet`, 1.204 GiB, SHA-256 `c8e64beda4df...`),
        assembled from NCBI GEO `GSE87571` (Johansson, Enroth, and Gyllensten 2013, *PLoS One*,
        `https://doi.org/10.1371/journal.pone.0067378`). Link zero-copy into
        `local-data-warehouse/johansson_methylation_age_gse87571/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_JOHANSSON_GSE87571` (729 NSPHS white-blood-cell Illumina 450K profiles with
        recorded age x 485,512 beta probes plus 10 metadata columns; 388 female mean age 46.8 +/- 20.9 yr, 341 male
        mean age 48.0 +/- 21.0 yr, span 14 to 94 years).

        - Prediction point: blood has been drawn once and profiled on the 450K array; the model estimates the donor's
          chronological age in years (`age_years`) from methylation betas and sex.
        - Target: `age_years` (continuous age in years, 14 to 94, 0 missing).
        - Features: all 485,512 float32 Illumina 450K beta probes (482,421 `cg`, 3,091 `ch`, 0 `rs` controls;
          CLEAN-22, 0 all-NaN, 0 zero-variance) preserving 0.17% natural missingness un-imputed (CLEAN-2), plus `sex`
          decoded from `F`/`M` to `female`/`male` (matching `gse40279_methylation_age`).
        - Dropped: `sample_id` (unique GEO accession), `target_binary` (all-NaN placeholder), `cohort_shift_group`
          (exact copy of `sex`), and `dataset_id`, `task_type`, `phenotype_label`, `tissue_type`, `array_version`
          (constants).
        - Hidden pedigree kinship (LEAK-17, SPLIT-24): the Northern Sweden Population Health Study (NSPHS) is a
          family-based pedigree cohort (~150-200 extended families in isolated northern Swedish villages), and family
          IDs are not published in GEO GSE87571. Relatives split across random CV folds share mQTL genetics and can
          slightly inflate apparent accuracy relative to unrelated external cohorts; no assay plate key ships either
          (LEAK-15), and GEO processed betas reflect whole-cohort normalization (LEAK-30).
        - Potential leak, kept on purpose (LEAK-9, PROV-15): matching `gse40279_methylation_age`, GSE87571 has been
          widely included in published multi-cohort epigenetic clock fitting sets (e.g., Zhang et al. 2019, AltumAge,
          cAge). No table edit removes external published weights; protocol: benchmark entries must be fitted strictly
          on each split's training side and must never reuse pre-fitted epigenetic clock coefficients trained on
          GSE87571.
    """
    splits_comment = """
        Random 3-fold cross-validation repeated 20 times over the 729 unique NSPHS participants (leaf
        `L-PLACE.random`). Neither assay plate IDs nor NSPHS extended-family pedigree IDs are published in GEO
        GSE87571, so batch shift and within-family kinship remain untested in CV.
    """

    target = "age_years"
    problem_type = "regression"
    metric = Metric.from_context(
        "mae",
        reason=(
            "Mean absolute error in years, matching the established epigenetic clock convention and accepted sibling "
            "`gse40279_methylation_age` (MET-11, BIO-MET). Johansson et al. (2013) performed epigenome-wide linear "
            "age-association regressions without fixing a single predictive loss, so no source metric exists (MET-5); "
            "across forensic and clinical methylation clocks, practitioners evaluate and choose models by absolute "
            "error in years (MAE/median AE) rather than squared error dominated by extreme-age tails."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "353,939,706 cells exceed the 50,000,000-cell check budget due to full Illumina 450K array width (729 "
            "unique NSPHS donors x 485,513 features, CLEAN-22). All 729 `sample_id` GEO accessions and all 485,512 "
            "probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and zero "
            "non-finite columns."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO donor."
        df = raw.drop(columns=[c for c in NON_FEATURE_DROP if c in raw.columns])
        df = decode(df, {"sex": SEX_MAP})
        all_nan, constant = _find_all_nan_and_constant(df, exclude={"age_years", "sex"})
        bad_cols = list(dict.fromkeys(all_nan + constant))
        if bad_cols:
            df = df.drop(columns=bad_cols)
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["sex"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del df
        summary = raw.groupby("sex")["age_years"].agg(["count", "mean", "std", "min", "median", "max"]).round(1)
        return [
            Decision(
                title="Preserve 0.17% natural missingness and use MAE in years on lifespan age (14-94 yr)",
                why=(
                    "Unlike GSE40279's KNN-imputed deposit, GSE87571 preserves 0.17% natural missingness un-imputed "
                    "(CLEAN-2). `cohort_shift_group` duplicates `sex` and `target_binary` is all-NaN, so both are "
                    "dropped while retaining `sex` and all 485,512 probes."
                ),
                evidence=summary,
            ),
        ]
