"""Curated dataset definition for `cns_tumor_methylation_capper_val_gse109379` (data-foundry v2). Evidence: README.md."""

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
)

BIOGAPS_ID = "ME1_GSE109379"
MIN_CLASS_SAMPLES = 3
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "who_entity_raw",
    "capper_class",
    "capper_who_mapped_entity",
    "mapping_status",
    "is_ambiguous_mapping",
    "is_control_tissue",
    "array_version",
    "ffpe_status",
    "cohort_split_role",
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


class CnsTumorMethylationCapperValGse109379(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which WHO histopathological CNS tumour entity matches a prospective specimen's DNA methylation?",
        use_case=(
            "A neuropathologist classifies a newly resected CNS tumour specimen from its Illumina 450K methylation "
            "profile during routine diagnostic workup, resolving histological ambiguity across 26 CNS tumour entities."
        ),
        row=(
            "One prospective clinical CNS tumour specimen from Capper et al. (2018) validation series GSE109379 "
            "(1,069 unique patients retained after removing 24 ultra-rare classes with fewer than 3 cases)."
        ),
        predicted="The pre-methylation blinded WHO 2016 histopathological CNS tumour entity across 26 classes.",
        known=(
            "DNA methylation beta values (0 to 1) at 42,383 CpG probes from Illumina 450K profiling of the resected "
            "tumour tissue (1,059 FFPE and 10 frozen specimens)."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 10 times over unique patients; future diagnostic arrivals "
            "and external hospital transfer stay untested because no date or site key is released."
        ),
        changes=(
            "Dropped 24 unsplitable WHO entities with fewer than 3 samples (35 rows total) and removed all "
            "Capper classifier outputs, mapping audit flags, and technical metadata columns."
        ),
        fit="direct",
        fit_reason=(
            "Prospective routine neuropathology specimens with independent pre-methylation WHO diagnoses match the "
            "clinical diagnostic use case directly; the 42,383-probe GEO deposit is a reduced 450K subset relative "
            "to the full array, and rare entities (<3 cases) are excluded."
        ),
    )

    unique_name = "cns_tumor_methylation_capper_val_gse109379"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE109379",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2018",
            bibtex="""
                @article{capper2018dna,
                  title={DNA methylation-based classification of central nervous system tumours},
                  author={Capper, David and Jones, David T W and Sill, Martin and Hovestadt, Volker and
                          Schrimpf, Daniel and Sturm, Dominik and Koelsche, Christian and Sahm, Felix and
                          Chavez, Lukas and Reuss, David E and others},
                  journal={Nature},
                  volume={555},
                  number={7697},
                  pages={469--474},
                  year={2018},
                  doi={10.1038/nature26000}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        prospective clinical CNS tumour specimens were accrued over time in routine neuropathology, but GEO GSE109379
        releases no per-sample diagnosis or surgery date and no hospital identifier; chronological drift and inter-site
        transfer stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_gse109379.parquet`, 0.245 GiB, SHA-256 `cb64ec728544...`), built
        from NCBI GEO `GSE109379_processed_data.txt.gz` joined to Capper et al. (2018) Supplementary Table 4
        pre-methylation WHO 2016 histopathological diagnoses (`https://doi.org/10.1038/nature26000`). Link zero-copy
        into `local-data-warehouse/cns_tumor_methylation_capper_val_gse109379/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_GSE109379` (1,104 unique prospective CNS tumour patients x 42,383 Illumina
        450K beta probes plus 12 metadata/label columns; 1,094 FFPE and 10 frozen specimens; 0 control tissues).

        - Prediction point: a resected CNS tumour has been profiled on an Illumina 450K methylation array during
          prospective diagnostic workup; the model estimates the pre-methylation WHO 2016 histopathological diagnosis
          (`who_entity`) solely from the methylation beta matrix.
        - Independent pathology target (resolving SEL-4): `who_entity` comes from blinded pre-methylation WHO 2016
          histopathology (Capper et al. 2018 Supplementary Table 4), not from unsupervised methylation clustering.
          In the raw cohort, `who_entity == capper_who_mapped_entity` holds for only 49.9% of all 1,104 cases
          (78.5% of the 702 non-ambiguous mappings), reflecting genuine diagnostic discordance between histology
          and methylation calls rather than label circularity.
        - Rare-class filtering (TP-8, BIO-TP5): the raw 1,104 rows span 50 `who_entity` classes, of which 24 classes
          have fewer than 3 samples (13 singletons and 11 pairs; 35 rows total) and cannot be stratified across 3-fold
          CV without empty folds (`splits_class_missing`). Dropping classes with `n < 3` leaves 1,069 patients across
          26 WHO entities (class counts 3 to 300; 11 classes have 3 to 9 samples).
        - Features: 42,383 float32 methylation beta probes (`cg*`) in `[0, 1]` with 0.002% natural partial NaN
          preserved un-imputed (CLEAN-2) and 0 all-NaN / 0 zero-variance columns after filtering (CLEAN-5). Note that
          the GEO processed deposit ships 42,383 probes rather than the full 450K array (PROV-12, LEAK-31): if this
          subset was pre-filtered on the sibling reference cohort GSE90496, standalone CV on GSE109379 reflects that
          upstream probe panel while keeping zero test leakage within GSE109379.
        - Dropped: `sample_id` (unique GEO accession), `who_entity_raw`, `capper_class`, `capper_who_mapped_entity`,
          `mapping_status`, `is_ambiguous_mapping` (target/classifier/audit metadata, LEAK-10), `is_control_tissue`,
          `dataset_id`, `array_version`, `cohort_split_role` (constants), and `ffpe_status` (technical specimen
          preparation flag: 1,059 FFPE vs 10 frozen).
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 10 times across the 1,069 unique patients (leaf `L-FORCED.random`).
        Every retained WHO entity has at least 3 patients (at least 1 per test fold); 11 rare entities have 3 to 9
        patients total (1 to 3 per test fold).
    """

    target = "who_entity"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Capper et al. (2018) report misclassification error, multiclass ROC-AUC, and multiclass Brier score side "
            "by side without fixing a single training or ranking criterion (MET-5, MET-8, MET-11, BIO-MET); the "
            "multiclass fallback `log_loss` evaluates calibrated class probabilities directly."
        ),
    )
    accepted_check_warnings = {
        "splits_class_missing": (
            "Three retained rare CNS tumour WHO entities have 3 to 4 cases (`Medulloblastoma, NOS`=4, "
            "`Choroid plexus carcinoma`=3, `Paraganglioma`=3), below the 5-row warning floor but strictly above the "
            "3-row 3-fold stratification floor (0 classes missing from any train or test fold). Under BIO-TP5/TP-8, "
            "24 truly unsplitable entities (<3 cases, 35 rows) were dropped while preserving these clinically real "
            "rare neuropathology diagnoses; two-family inside-fold top-500 Stage-B probes confirm strong signal "
            "(Linear log_loss 0.7844 vs 3.5811 shuffled; LightGBM 0.9510 vs 2.6926 shuffled)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO specimen."
        mask = pd.Series(True, index=raw.index)
        if "is_control_tissue" in raw.columns:
            mask &= raw["is_control_tissue"] != True  # noqa: E712
        df = raw.loc[mask].drop(columns=[c for c in NON_FEATURE_DROP if c in raw.columns])
        counts = df["who_entity"].value_counts()
        keep_classes = counts[counts >= MIN_CLASS_SAMPLES].index
        df = df.loc[df["who_entity"].isin(keep_classes)].reset_index(drop=True)
        all_nan, constant = _find_all_nan_and_constant(df, exclude={"who_entity"})
        bad_cols = list(dict.fromkeys(all_nan + constant))
        if bad_cols:
            df = df.drop(columns=bad_cols)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_vc = raw["who_entity"].value_counts()
        final_vc = df["who_entity"].value_counts()
        dropped_vc = raw_vc[raw_vc < MIN_CLASS_SAMPLES]
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    int(raw_vc.size),
                    int(dropped_vc.size),
                    int(dropped_vc.sum()),
                    len(df),
                    int(final_vc.size),
                    int(final_vc.min()),
                    int(final_vc.max()),
                    int((final_vc < 10).sum()),
                    df.shape[1] - 1,
                ]
            },
            index=pd.Index(
                [
                    "raw prospective patients",
                    "raw WHO entities",
                    "dropped ultra-rare entities (<3 samples)",
                    "dropped rows from ultra-rare entities",
                    "final retained patients",
                    "final WHO entities",
                    "smallest retained class count",
                    "largest retained class count",
                    "retained classes with <10 samples",
                    "retained methylation beta probes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Drop 24 ultra-rare WHO entities (<3 cases) to enable 3-fold CV",
                why=(
                    "Across 50 raw WHO entities, 13 are singletons and 11 have only 2 cases, making stratified 3-fold "
                    "CV impossible (`splits_class_missing`, TP-8, BIO-TP5). Retaining all 26 entities with >=3 cases "
                    "preserves 1,069/1,104 (96.8%) patients."
                ),
                evidence=summary,
            ),
        ]
