"""Curated dataset definition for `ventham_ibd_methylation_gse87648` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME1_VENTHAM_IBD_GSE87648"
BINARY_MAP = {0: "No", 1: "Yes"}
SEX_MAP = {"F": "female", "M": "male"}
NON_FEATURE_DROP = (
    "sample_id",
    "donor_id",
    "dataset_id",
    "task_type",
    "phenotype_label",
    "disease_subtype",
    "scan_date",
    "cohort_shift_group",
    "tissue_type",
    "array_version",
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


class VenthamIbdMethylationGse87648(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does whole-blood DNA methylation distinguish newly diagnosed inflammatory bowel disease from non-IBD controls?",
        use_case=(
            "A gastroenterology clinic uses a non-invasive whole-blood DNA methylation signature alongside basic "
            "demographics to triage patients presenting with gastrointestinal symptoms for inflammatory bowel disease "
            "prior to or alongside diagnostic endoscopy."
        ),
        row=(
            "One unique adult donor profiled on the Illumina 450K whole-blood array (379 participants: 204 newly "
            "diagnosed IBD cases [103 Crohn's, 101 ulcerative colitis] and 175 non-IBD controls)."
        ),
        predicted="Whether the individual has newly diagnosed inflammatory bowel disease (`Yes`) versus non-IBD (`No`).",
        known=(
            "Whole-blood DNA methylation beta values at 460,398 Illumina 450K probes plus donor age in years, sex, "
            "and smoking status."
        ),
        split=(
            "Stratified 3-fold cross-validation repeated 20 times over unique donors; calendar recruitment drift and "
            "cross-batch assay transfer stay untested."
        ),
        changes=(
            "Decoded the binary target to `No`/`Yes`, decoded sex to `female`/`male`, preserved natural missingness "
            "in age and smoking status, and dropped identifiers, subtype labels, and array scan-date metadata."
        ),
        fit="approximate",
        fit_reason=(
            "Enrollment at new diagnosis avoids chronic-treatment confounding and includes 75 symptomatic non-IBD GI "
            "clinic controls, but 100 of 175 controls are healthy volunteers rather than symptomatic GI referrals, "
            "introducing case-control selection bias relative to routine endoscopy triage."
        ),
    )

    unique_name = "ventham_ibd_methylation_gse87648"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87648",
            license=(
                "None stated by the GEO series; NCBI GEO public data disclaimer governs access "
                "(https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)"
            ),
            year="2016",
            bibtex="""
                @article{ventham2016integrative,
                  title={Integrative epigenome-wide analysis demonstrates that DNA methylation may mediate genetic risk in inflammatory bowel disease},
                  author={Ventham, Nicholas T and Kennedy, Nicholas A and Adams, Alex T and Kalla, Rahul and
                          Heath, Simon and O'Leary, Kate R and Drummond, Hazel and Wilson, David C and
                          Gut, Ivo G and Nimmo, Elaine R and others},
                  journal={Nature Communications},
                  volume={7},
                  pages={13507},
                  year={2016},
                  doi={10.1038/ncomms13507}
                }
            """,
        ),
    )
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        prospective Edinburgh GI clinic patients and controls were recruited over time, but GEO GSE87648 releases no
        per-donor recruitment date (`scan_date` records only two laboratory scanning runs); chronological drift and
        external hospital transfer stay untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me1_ventham_ibd_gse87648.parquet`, 0.644 GiB, SHA-256 `d0fe9e4d7cfd...`),
        assembled from NCBI GEO `GSE87648` (Ventham et al. 2016, *Nature Communications*,
        `https://doi.org/10.1038/ncomms13507`). Link zero-copy into
        `local-data-warehouse/ventham_ibd_methylation_gse87648/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME1_VENTHAM_IBD_GSE87648` (379 unique donors x 460,398 Illumina 450K whole-blood
        beta probes plus 14 metadata/covariate columns; 0% probe missingness).

        - Prediction point: whole blood is drawn at initial GI clinic evaluation (newly diagnosed, avoiding chronic
          immunosuppressive therapy confounding) and profiled on the 450K array; the model predicts IBD status
          (`target_binary`) from the methylation profile and basic clinical demographics (`age_years`, `sex`,
          `smoking_status`).
        - Target: `target_binary` decoded from `{0, 1}` to `No` (175 controls: 100 healthy lab volunteers `control_hl`
          and 75 symptomatic non-IBD GI clinic controls `control_hs`) and `Yes` (204 newly diagnosed IBD cases: 103
          Crohn's disease and 101 ulcerative colitis; 53.8% positive, CLEAN-25).
        - Features: all 460,398 float32 Illumina 450K beta probes (457,313 `cg`, 3,022 `ch`, and 63 `rs` SNP control
          probes as deposited in the GEO processed matrix; CLEAN-22, 0 all-NaN, 0 zero-variance) plus `age_years`
          (mean 38.0 IBD vs 35.9 controls; 2 natural nulls in controls kept un-imputed, CLEAN-2), `sex` decoded to
          `female`/`male` (53.4% vs 48.6% male), and `smoking_status` (`never`, `ex`, `current`; 7 natural nulls kept
          un-imputed, modest biological smoking enrichment in IBD with low missingness gap: 1.0% vs 2.9%).
        - Batch audit: the two laboratory `scan_date` runs are near-identically balanced across classes (`11/13/2014`:
          102 IBD / 87 controls = 54.0% IBD; `11/20/2014`: 102 IBD / 88 controls = 53.7% IBD), ruling out scan-date
          class confounding (LEAK-15). Both `scan_date` and `cohort_shift_group` are dropped from `X` (LEAK-33), and
          two batches are too few for grouped CV (SPLIT-33).
        - Dropped: `sample_id`, `donor_id` (379/379 unique identifiers), `phenotype_label`, `disease_subtype` (direct
          target-revealing labels, LEAK-10), `scan_date`, `cohort_shift_group` (assay batch metadata, LEAK-33), and
          `dataset_id`, `task_type`, `tissue_type`, `array_version` (constants).
        - Limitations: 100/175 controls are healthy volunteers (`control_hl`) rather than symptomatic GI referrals
          (`Selection Bias`, USE-8, BIO-CC); the GEO processed matrix reflects whole-cohort normalization (LEAK-30);
          and 63 `rs` genotyping control probes remain in the GEO deposit alongside CpG probes.
    """
    splits_comment = """
        Stratified 3-fold cross-validation repeated 20 times over the 379 unique donors (leaf `L-FORCED.random`). Each
        test fold holds 126 to 127 donors (68 IBD cases and 58 to 59 controls). Only two laboratory `scan_date` batches
        exist (balanced 54.0% vs 53.7% IBD), too few for leave-one-batch-out CV (SPLIT-33).
    """

    target = "target_binary"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Ventham et al. (2016) perform epigenome-wide association and genetic-mediation analyses without fixing a "
            "single diagnostic classifier loss or threshold (MET-1, MET-8, BIO-MET); binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "174,492,358 cells exceed the 50,000,000-cell check budget because of biological 450K array width "
            "(379 unique donors x 460,401 features, CLEAN-22). All 379 `donor_id` and `sample_id` keys are verified "
            "unique with zero replicate donors, all 460,398 probe IDs are unique Illumina 450K manifest identifiers, "
            "and full-column zero-sampling Stage-A scanning verified zero all-NaN, zero constant, and zero leak columns."
        ),
        "dataset_pure_feature_value_skipped": (
            "174,492,358 cells exceed the 50,000,000-cell check budget. Full-column zero-sampling Stage-A scanning "
            "across 100% of numeric probes verified zero high-correlation leaks (|r| >= 0.85), zero class-conditional "
            "missingness artifacts (gap >= 0.15), and balanced scan-date batches (54.0% vs 53.7% IBD)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one row per unique donor."
        assert raw["sample_id"].is_unique, "Expected one row per unique GEO sample."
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
        scan_ct = pd.crosstab(raw["scan_date"], raw["target_binary"].map(BINARY_MAP), margins=True)
        scan_ct["ibd_pct"] = (100.0 * scan_ct["Yes"] / scan_ct["All"]).round(1)
        subtype_ct = raw["phenotype_label"].value_counts().rename_axis("phenotype_label").to_frame("samples")
        return [
            Decision(
                title="Drop scan_date metadata after confirming 54.0% vs 53.7% class balance",
                why=(
                    "Both laboratory scanning dates have nearly identical IBD prevalence (54.0% on 11/13/2014 vs "
                    "53.7% on 11/20/2014), ruling out scan-date class confounding (LEAK-15). Dropping `scan_date` and "
                    "`cohort_shift_group` prevents batch identifiers from entering `X` (LEAK-33)."
                ),
                evidence=scan_ct,
            ),
            Decision(
                title="Retain newly diagnosed IBD subtypes against symptomatic and healthy controls",
                why=(
                    "Pooling newly diagnosed Crohn's (103) and ulcerative colitis (101) against symptomatic GI controls "
                    "(75) and healthy lab volunteers (100) avoids chronic-treatment confounding while keeping healthy "
                    "control selection bias documented (`fit='approximate'`, USE-8)."
                ),
                evidence=subtype_ct,
            ),
        ]
