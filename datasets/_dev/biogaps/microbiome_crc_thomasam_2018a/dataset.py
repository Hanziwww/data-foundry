"""Curated dataset definition for `microbiome_crc_thomasam_2018a` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from data_foundry.definition import (
    AbstractCuratedDataset,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "MICROBIOME_CRC_THOMASAM_2018A"


class MicrobiomeCrcThomasam2018a(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does this participant have colorectal cancer based on their baseline gut shotgun metagenome?",
        use_case="A gastroenterology clinic evaluates a non-invasive stool shotgun metagenomics model to triage adults for confirmatory colonoscopy.",
        row="One unique adult participant's baseline stool shotgun metagenome from Thomas et al. 2019 Italian cohort 1 (ThomasAM_2018a, n=53).",
        predicted='Whether the participant has clinically diagnosed colorectal cancer (CRC) ("Yes") vs control ("No").',
        known="Sample-level compositional MetaPhlAn3 microbial species relative abundances (non-negative proportions summing to 1.0 per sample across the full reference catalogue; zero-variance columns dropped per cohort; no cross-sample CLR scaling), plus participant age, sex, and body mass index (BMI).",
        known_at_scoring="",
        split="Random patient folds (20 repeats x 3-fold stratified CV) because this single-cohort release contains no per-sample collection dates or site identifiers.",
        changes="We drop the leaky direct-label copy `study_condition`, sample/subject IDs, single-study constants, and within-cohort all-zero species columns, and map binary `disease_label` to No/Yes.",
        fit="approximate",
        fit_reason="Smallest CRC species cohort (29 CRC vs 24 controls, 8 controls per 3-fold test split; moderate age shift AUROC 0.653, BMI AUROC 0.525). Constituent species cohort of pooled multi-study CRC benchmarks.",
    )

    unique_name = "microbiome_crc_thomasam_2018a"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41591-019-0405-7",
            license="Artistic-2.0 (Bioconductor curatedMetagenomicData v3 redistribution)",
            year="2019",
            bibtex="""
                @article{thomas2019metagenomic_a,
                  title={Metagenomic analysis of colorectal cancer datasets identifies cross-cohort microbial diagnostic signatures and a link with choline degradation},
                  author={Thomas, Andrew Maltez and Manghi, Paolo and Asnicar, Francesco and Pasolli, Edoardo and Armanini, Federica and Zolfo, Moreno and Beghini, Francesco and Manara, Serena and Karcher, Nicolai and Pozzi, Chiara and others},
                  journal={Nature Medicine},
                  volume={25},
                  number={4},
                  pages={667--678},
                  year={2019},
                  doi={10.1038/s41591-019-0405-7}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Bioconductor curatedMetagenomicData v3 (via BioGAPs MICROBIOME_CRC_THOMASAM_2018A)",
            url="https://doi.org/10.18129/B9.bioc.curatedMetagenomicData",
            license="Artistic-2.0",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FORCED.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        a diagnostic stool classifier is deployed on future clinic patients, but curatedMetagenomicData v3 does not
        release per-sample collection dates or sequencing batch order for this single cohort, so random stratified
        folds are used and temporal drift stays untested; a dated release would allow a forward split.
        """,
    )
    download_description = """
        Bioconductor curatedMetagenomicData v3 table curated as BioGAPs Tier-A module `MICROBIOME_CRC_THOMASAM_2018A`
        (one baseline stool sample per unique participant, zero global CLR scaling).
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("microbiome_crc_thomasam_2018a", "MICROBIOME_CRC_THOMASAM_2018A")`
        or place `microbiome_crc_thomasam_2018a.parquet` in `local-data-warehouse/microbiome_crc_thomasam_2018a/`.
    """
    curation_comments = """
        We start from the BioGAPs Tier-A curated parquet for `MICROBIOME_CRC_THOMASAM_2018A` (sourced from Bioconductor
        `curatedMetagenomicData` v3; one baseline stool sample per unique subject, `zero_global_clr_leakage=True`).

        - Prediction point: a participant submits a baseline stool sample for non-invasive colorectal cancer screening;
          clinical/endoscopic diagnosis is established independently. Smallest CRC species cohort (29 CRC vs 24 controls, 8 controls per 3-fold test split; moderate age shift AUROC 0.653, BMI AUROC 0.525). Constituent species cohort of pooled multi-study CRC benchmarks.
        - Target: `disease_label` mapped to `"No"` (control) and `"Yes"` (colorectal cancer); `study_condition` is an
          exact string copy of the target and is dropped (`LEAK-10`).
        - Features: active within-cohort MetaPhlAn3 microbial species relative abundances (`sp_*`, proportions in `[0, 1]` summing strictly to
          1.0 per sample across the catalogue) plus participant demographics (age, sex, and body mass index (BMI)). Within-cohort all-zero
          columns (retained in BioGAPs for cross-study alignment) are dropped (`CLEAN-5`), natural missingness in
          `age_years`/`bmi` is preserved without pre-imputation (`CLEAN-2`), and compositional transforms (CLR/ALR)
          must be fitted strictly inside training folds (`LEAK-30`).
        - Dropped: `study_condition` (target copy), `sample_id` and `subject_id` (identifiers), and single-cohort
          constant or group-proxy metadata (`sample_id`, `subject_id`, `study_name`, `disease_group`, `study_condition`, `country`, `sequencing_platform`).
    """

    target = "disease_label"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "We checked the primary study publication and Bioconductor curatedMetagenomicData v3 / MetAML "
            "documentation; ROC AUC is the standard discrimination metric reported across gut-microbiome case-control "
            "meta-analyses without a fixed clinical operating threshold, matching the binary fallback."
        )
    )

    splits_comment = """
        Random stratified 20 x 3-fold CV (leaf `L-FORCED.random`): each row is one unique baseline participant from
        a single cohort with no sample collection date or sub-site batch key released in curatedMetagenomicData v3.
    """

    accepted_check_warnings = {
        "dataset_row_order_leaks_target": (
            "Rows are deterministically shuffled by `order_rows(..., shuffle=True)` (`SHUFFLE_RANDOM_STATE`); Spearman rho=-0.21 on n=53 is finite-sample random-permutation fluctuation (null SE=0.139), not unshuffled order."
        ),
        "splits_test_minority_few": (
            "Clinical shotgun metagenomics cohort (n=53: 29 CRC / 24 controls -> 8 controls per 3-fold test split). Clears BIO-TP5 Tier 1 (N>=40, N_min=24>=15, >=5 minority/fold); multi-family task probe beats dummy across 30 splits."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        # Drop target copy (`study_condition`), identifiers, and constant/proxy cohort metadata.
        df = drop_columns(
            df,
            [
                "sample_id",
                "subject_id",
                "study_name",
                "disease_group",
                "study_condition",
                "country",
                "sequencing_platform",
            ],
        )
        # Drop within-cohort all-zero / zero-variance compositional columns kept in BioGAPs for schema alignment.
        feat_cols = [c for c in df.columns if c.startswith("sp_")]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        zero_var = [
            c
            for c, is_const in zip(feat_cols, np.nanmin(arr, axis=0) == np.nanmax(arr, axis=0), strict=True)
            if is_const
        ]
        if zero_var:
            df = df.drop(columns=zero_var)
        # Encode binary target as "No" / "Yes" (CLEAN-25).
        df = decode(df, {"disease_label": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["sex"])
