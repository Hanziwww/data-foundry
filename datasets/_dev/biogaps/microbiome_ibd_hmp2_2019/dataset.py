"""Curated dataset definition for `microbiome_ibd_hmp2_2019` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "MICROBIOME_IBD_HMP2_2019"


class MicrobiomeIbdHmp22019(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does this participant have inflammatory bowel disease (IBD) based on their baseline gut shotgun metagenome?",
        use_case="A gastroenterologist evaluates a non-invasive stool shotgun metagenomics model to triage patients with gastrointestinal symptoms for confirmatory endoscopy and biopsy.",
        row="One unique adult participant's baseline stool shotgun metagenome from Lloyd-Price et al. 2019 US HMP2/IBDMDB baseline cohort (n=130).",
        predicted='Whether the participant has clinically diagnosed inflammatory bowel disease (Crohn\'s disease or ulcerative colitis) ("Yes") vs control ("No").',
        known="Sample-level compositional MetaPhlAn3 microbial species relative abundances (non-negative proportions summing to 1.0 per sample across the full reference catalogue; zero-variance columns dropped per cohort; no cross-sample CLR scaling), plus participant age, sex, and body mass index (BMI).",
        known_at_scoring="",
        split="Random patient folds (20 repeats x 3-fold stratified CV) because this single-cohort release contains no per-sample collection dates or site identifiers.",
        changes="We drop the leaky direct-label copy `study_condition`, sample/subject IDs, single-study constants, and within-cohort all-zero species columns, and map binary `disease_label` to No/Yes.",
        fit="approximate",
        fit_reason="Compact cohort collapsed to 1 baseline stool draw per subject (103 IBD [79.2%] vs 27 non-IBD controls [~9/test fold]), with well-matched age (AUROC 0.503) but 36.9% missing BMI, missing hospital site IDs, and established/treated IBD medication confounding.",
    )

    unique_name = "microbiome_ibd_hmp2_2019"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41586-019-1237-9",
            license="Artistic-2.0 (Bioconductor curatedMetagenomicData v3 redistribution)",
            year="2019",
            bibtex="""
                @article{lloydprice2019multiomics,
                  title={Multi-omics of the gut microbial ecosystem in inflammatory bowel diseases},
                  author={Lloyd-Price, Jason and Arze, Cesar and Ananthakrishnan, Ashwin N and Schirmer, Melanie and Avila-Pacheco, Julian and Poon, Tiffany W and Andrews, Elizabeth and Ajami, Nadim J and Bonham, Kevin S and Brislawn, Colin J and others},
                  journal={Nature},
                  volume={569},
                  number={7758},
                  pages={655--662},
                  year={2019},
                  doi={10.1038/s41586-019-1237-9}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Bioconductor curatedMetagenomicData v3 (via BioGAPs MICROBIOME_IBD_HMP2_2019)",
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
        Bioconductor curatedMetagenomicData v3 table curated as BioGAPs Tier-A module `MICROBIOME_IBD_HMP2_2019`
        (one baseline stool sample per unique participant, zero global CLR scaling).
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("microbiome_ibd_hmp2_2019", "MICROBIOME_IBD_HMP2_2019")`
        or place `microbiome_ibd_hmp2_2019.parquet` in `local-data-warehouse/microbiome_ibd_hmp2_2019/`.
    """
    curation_comments = """
        We start from the BioGAPs Tier-A curated parquet for `MICROBIOME_IBD_HMP2_2019` (sourced from Bioconductor
        `curatedMetagenomicData` v3; one baseline stool sample per unique subject, `zero_global_clr_leakage=True`).

        - Prediction point: a participant submits a baseline stool sample for non-invasive inflammatory bowel disease (IBD) screening;
          clinical/endoscopic diagnosis is established independently. Compact cohort collapsed to 1 baseline stool draw per subject (103 IBD [79.2%] vs 27 non-IBD controls [~9/test fold]), with well-matched age (AUROC 0.503) but 36.9% missing BMI, missing hospital site IDs, and established/treated IBD medication confounding.
        - Target: `disease_label` mapped to `"No"` (control) and `"Yes"` (inflammatory bowel disease (IBD)); `study_condition` is an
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
        "splits_test_minority_few": (
            "Clinical baseline IBDMDB metagenomics cohort (n=130: 103 IBD / 27 non-IBD controls -> 9 controls per 3-fold test split). Clears BIO-TP5 Tier 1 (N>=40, N_min=27>=15, >=5 minority/fold); probe task RandomForest ROC AUC 0.645 vs dummy 0.500."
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
