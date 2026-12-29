"""Curated dataset definition for `microbiome_t2d_karlssonfh_2013` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "MICROBIOME_T2D_KARLSSONFH_2013"


class MicrobiomeT2dKarlssonfh2013(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does this participant have type 2 diabetes (T2D) based on their baseline gut shotgun metagenome?",
        use_case="A translational metabolic researcher evaluates gut microbial signatures associated with type 2 diabetes in postmenopausal women from stool shotgun metagenomics.",
        row="One unique adult participant's baseline stool shotgun metagenome from Karlsson et al. 2013 European 70-year-old women T2D cohort (n=96).",
        predicted='Whether the participant has clinically diagnosed type 2 diabetes ("Yes") vs control ("No").',
        known="Sample-level compositional MetaPhlAn3 microbial species relative abundances (non-negative proportions summing to 1.0 per sample across the full reference catalogue; zero-variance columns dropped per cohort; no cross-sample CLR scaling), plus participant age and body mass index (BMI; all participants are women, so sex is constant and dropped).",
        known_at_scoring="",
        split="Random patient folds (20 repeats x 3-fold stratified CV) because this single-cohort release contains no per-sample collection dates or site identifiers.",
        changes="We drop the leaky direct-label copy `study_condition`, sample/subject IDs, single-study constants (including constant `sex`), and within-cohort all-zero species columns, and map binary `disease_label` to No/Yes.",
        fit="approximate",
        fit_reason="Approximate fit and narrow population (100% 68-71-year-old European women; standard HbA1c/glucose diagnose T2D directly), plus strong unrecorded metformin medication confounding (Forslund et al. 2015) and BMI imbalance (BMI AUROC 0.674).",
    )

    unique_name = "microbiome_t2d_karlssonfh_2013"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nature12198",
            license="Artistic-2.0 (Bioconductor curatedMetagenomicData v3 redistribution)",
            year="2013",
            bibtex="""
                @article{karlsson2013gut,
                  title={Gut metagenome in European women with normal, impaired and diabetic glucose control},
                  author={Karlsson, Fredrik H and Tremaroli, Valentina and Nookaew, Intawat and Bergstr{\"o}m, G{\"o}ran and Behre, Carl Johan and Fagerberg, Bj{\"o}rn and Nielsen, Jens and B{\"a}ckhed, Fredrik},
                  journal={Nature},
                  volume={498},
                  number={7452},
                  pages={99--103},
                  year={2013},
                  doi={10.1038/nature12198}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Bioconductor curatedMetagenomicData v3 (via BioGAPs MICROBIOME_T2D_KARLSSONFH_2013)",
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
        Bioconductor curatedMetagenomicData v3 table curated as BioGAPs Tier-A module `MICROBIOME_T2D_KARLSSONFH_2013`
        (one baseline stool sample per unique participant, zero global CLR scaling).
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("microbiome_t2d_karlssonfh_2013", "MICROBIOME_T2D_KARLSSONFH_2013")`
        or place `microbiome_t2d_karlssonfh_2013.parquet` in `local-data-warehouse/microbiome_t2d_karlssonfh_2013/`.
    """
    curation_comments = """
        We start from the BioGAPs Tier-A curated parquet for `MICROBIOME_T2D_KARLSSONFH_2013` (sourced from Bioconductor
        `curatedMetagenomicData` v3; one baseline stool sample per unique subject, `zero_global_clr_leakage=True`).

        - Prediction point: a participant submits a baseline stool sample for non-invasive type 2 diabetes (T2D) screening;
          clinical/endoscopic diagnosis is established independently. Approximate fit and narrow population (100% 68-71-year-old European women; standard HbA1c/glucose diagnose T2D directly), plus strong unrecorded metformin medication confounding (Forslund et al. 2015) and BMI imbalance (BMI AUROC 0.674).
        - Target: `disease_label` mapped to `"No"` (control) and `"Yes"` (type 2 diabetes (T2D)); `study_condition` is an
          exact string copy of the target and is dropped (`LEAK-10`).
        - Features: active within-cohort MetaPhlAn3 microbial species relative abundances (`sp_*`, proportions in `[0, 1]` summing strictly to
          1.0 per sample across the catalogue) plus participant demographics (age and body mass index (BMI; all participants are women, so sex is constant and dropped)). Within-cohort all-zero
          columns (retained in BioGAPs for cross-study alignment) are dropped (`CLEAN-5`), natural missingness in
          `age_years`/`bmi` is preserved without pre-imputation (`CLEAN-2`), and compositional transforms (CLR/ALR)
          must be fitted strictly inside training folds (`LEAK-30`).
        - Dropped: `study_condition` (target copy), `sample_id` and `subject_id` (identifiers), and single-cohort
          constant or group-proxy metadata (`sample_id`, `subject_id`, `study_name`, `disease_group`, `study_condition`, `country`, `sequencing_platform`, `sex`).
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
                "sex",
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
        return FeatureTypes()
