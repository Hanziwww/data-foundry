"""Curated dataset definition for `sle_plasma_somascan_zenodo20342569` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupBasis,
    Metric,
    NonFeature,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "PR1_ZENODO_20342569_SLE_SOMASCAN"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "dataset_id",
    "platform",
    "specimen_type",
    "primary_target_name",
    "primary_target_label",
    "outcome_sledai_2k",
    "outcome_disease_activity",
    "outcome_ln_group",
)


class SlePlasmaSomascanZenodo20342569(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a plasma SomaScan v4.1 aptamer profile distinguish a systemic lupus erythematosus (SLE) patient from a healthy control?",
        use_case=(
            "A translational rheumatology lab evaluates a 7,288-aptamer plasma SomaScan v4.1 proteomic signature to "
            "discriminate systemic lupus erythematosus from healthy controls."
        ),
        row="One unique participant from Leung et al. (2026) profiled on SomaScan v4.1 (346 participants across 2 assay batches).",
        predicted="Whether the participant has SLE ('Yes': 260, 75.1%; 'No': 86, 24.9%).",
        known="Baseline plasma abundance of 7,288 SomaScan v4.1 aptamers plus age band and sex.",
        split="Stratified random 3-fold CV (20 repeats); only two batches exist (`Batch_A` 82% SLE vs `Batch_B` 56% SLE), too few for group CV.",
        changes=(
            "Dropped SLE-only direct target leaks (`outcome_sledai_2k`, `outcome_disease_activity`, `outcome_ln_group`), "
            "kept `batch` strictly as a provenance non-feature, and recoded target to 'No'/'Yes'."
        ),
        fit="approximate",
        fit_reason=(
            "Case-control design comparing established SLE cases against healthy volunteers (`Selection Bias`, `BIO-CC`), "
            "compounded by class imbalance across the two assay batches (`Batch_A` 82.1% SLE vs `Batch_B` 56.4% SLE, "
            "chi2 p=1.65e-06) that cannot be held out in repeated CV."
        ),
    )

    unique_name = "sle_plasma_somascan_zenodo20342569"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://zenodo.org/records/20342569",
            license="CC BY 4.0",
            year="2026",
            bibtex="""
                @article{leung2026sle,
                  title={Mapping the plasma proteomic architecture of systemic lupus erythematosus},
                  author={Leung, Geoffrey H D and others},
                  journal={JCI Insight},
                  year={2026},
                  doi={10.1172/jci.insight.206938}
                }
            """,
        ),
    )
    download_description = """
        Harmonized SLE plasma SomaScan v4.1 cohort from BioGAPs Tier A (`PR1_ZENODO_20342569_SLE_SOMASCAN`),
        published by Leung et al. (2026, JCI Insight, DOI 10.1172/jci.insight.206938) on Zenodo (`20342569`, CC BY 4.0).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_ZENODO_20342569_SLE_SOMASCAN` (346 unique participants x 7,302 columns).

        - Dropped direct target leaks (`LEAK-10`): `outcome_sledai_2k` (disease activity score), `outcome_disease_activity` (100% NaN in the 86 Healthy controls), and `outcome_ln_group` (`'Healthy'` for all 86 controls -> 100% target leak).
        - Batch and demographic confounding (`LEAK-14`, `Class-dependent Recording`): `batch_id` differs significantly by SLE status (`Batch_A`: 207 SLE / 45 Healthy = 82.1% SLE vs `Batch_B`: 53 SLE / 41 Healthy = 56.4% SLE; chi2 p=1.65e-06), and `clin_sex` is skewed (`p=2.18e-05`). `batch_id` is renamed to `batch` and declared strictly as a `NonFeature` for cross-batch (`Batch_A` <-> `Batch_B`) transfer audits.
        - Proteomics integrity: 7,288 log-scale SomaScan v4.1 aptamers, 0.0% missing in aptamers (1 missing `clin_age_group` kept missing), zero global z-scoring (`frac_z_like=0.0`, median mean 9.58, std 0.45).
    """
    non_features = (
        NonFeature(
            "batch",
            "provenance",
            "assay batch (`Batch_A` n=252, 82.1% SLE vs `Batch_B` n=94, 56.4% SLE; chi2 p=1.65e-06)",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        cross-sectional case-control biobank draws without per-participant calendar dates, so temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        only two assay batches exist (`Batch_A` n=252 and `Batch_B` n=94), failing the enough-groups check for repeated
        CV; random stratified 3-fold CV is primary while cross-batch transfer stays auditable via the `batch` non-feature.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 346 unique participants (leaf `L-PLACE.random`). Each test fold
        holds 115-116 participants (~29 healthy controls, ~87 SLE cases).
    """

    target = "sle_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Leung et al. (2026) characterize SLE proteomic architecture without fixing a diagnostic probability "
            "threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one row per donor."
        df = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns]).copy()
        df = df.rename(columns={"batch_id": "batch"})
        df["sle_status"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["sle_status"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["batch", "clin_age_group", "clin_sex"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        batch_ct = pd.crosstab(raw["batch_id"], raw["primary_target_label"])
        return [
            Decision(
                title="Drop SLE-only leak columns and retain `batch` only as provenance non-feature",
                why=(
                    "`outcome_sledai_2k`, `outcome_disease_activity`, and `outcome_ln_group` directly encode SLE status "
                    "(`LEAK-10`). `batch_id` is confounded with SLE status (p=1.65e-06) and has only 2 levels, so it is "
                    "excluded from model inputs and preserved as a provenance non-feature."
                ),
                evidence=batch_ct,
            ),
        ]
