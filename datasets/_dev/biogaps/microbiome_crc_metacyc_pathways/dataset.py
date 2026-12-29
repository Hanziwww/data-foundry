"""Curated dataset definition for `microbiome_crc_metacyc_pathways` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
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

BIOGAPS_ID = "MICROBIOME_CRC_METACYC_PATHWAYS"


class MicrobiomeCrcMetacycPathways(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does this participant have colorectal cancer based on their baseline gut shotgun metagenome?",
        use_case="A gastroenterology screening programme evaluates a non-invasive stool functional metagenomics model to triage adults for diagnostic colonoscopy in a new hospital or country not seen during training.",
        row="One unique adult participant's baseline stool shotgun metagenome from 10 pooled CRC shotgun metagenomics cohorts across 8 countries (n=1,340).",
        predicted='Whether the participant has clinically diagnosed colorectal cancer (CRC) ("Yes") vs control ("No").',
        known="Sample-level compositional HUMAnN3 MetaCyc functional pathway relative abundances (non-negative proportions summing to 1.0 per sample across the full reference catalogue; zero-variance columns dropped per cohort; no cross-sample CLR scaling), plus participant age, sex, and body mass index (BMI).",
        known_at_scoring="",
        split="Whole independent clinical studies (10 cohorts across 8 countries) are held out in 3-fold repeated grouped cross-validation, testing transfer to unseen hospitals and countries.",
        changes="We drop the leaky direct-label copy `study_condition`, sample/subject IDs, constant `disease_group`, group-coarsening proxies (`country`, `sequencing_platform`), 2 all-zero pathways, and 19 bitwise-identical HUMAnN3 pathway aliases, map binary `disease_label` to No/Yes, and hold out whole studies via `study_name`.",
        fit="approximate",
        fit_reason="Pooled case-control recruitment (~50% CRC prevalence vs ~0.5-1% population screening prevalence), giving approximate clinical fit. Represents the HUMAnN3 MetaCyc functional pathway view across the same 10 studies profiled taxonomically in `phlame_colorectal_cancer_metagenome`.",
    )

    unique_name = "microbiome_crc_metacyc_pathways"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nmeth.4468",
            license="Artistic-2.0 (Bioconductor curatedMetagenomicData v3 redistribution)",
            year="2021",
            bibtex="""
                @article{pasolli2017curatedmetagenomicdata,
                  title={Accessible, curated metagenomic data through ExperimentHub},
                  author={Pasolli, Edoardo and Schiffer, Lucas and Manghi, Paolo and Renson, Audrey and Obenchain, Valerie and Truong, Duy Tin and Beghini, Francesco and Malik, Faizan and Ramos, Marcel and Dowd, Jennifer B and Huttenhower, Curtis and Morgan, Martin and Segata, Nicola and Waldron, Levi},
                  journal={Nature Methods},
                  volume={14},
                  number={11},
                  pages={1023--1024},
                  year={2017},
                  doi={10.1038/nmeth.4468}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Bioconductor curatedMetagenomicData v3 (via BioGAPs MICROBIOME_CRC_METACYC_PATHWAYS)",
            url="https://doi.org/10.18129/B9.bioc.curatedMetagenomicData",
            license="Artistic-2.0",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        the use case transfers a stool metagenomic CRC classifier to patients assayed at unseen hospitals and
        countries, not to a later calendar period; individual sample dates are not released in curatedMetagenomicData
        v3, so calendar drift over time stays untested.
        """,
    )
    download_description = """
        Bioconductor curatedMetagenomicData v3 table curated as BioGAPs Tier-A module `MICROBIOME_CRC_METACYC_PATHWAYS`
        (one baseline stool sample per unique participant, zero global CLR scaling).
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("microbiome_crc_metacyc_pathways", "MICROBIOME_CRC_METACYC_PATHWAYS")`
        or place `microbiome_crc_metacyc_pathways.parquet` in `local-data-warehouse/microbiome_crc_metacyc_pathways/`.
    """
    curation_comments = """
        We start from the BioGAPs Tier-A curated parquet for `MICROBIOME_CRC_METACYC_PATHWAYS` (sourced from Bioconductor
        `curatedMetagenomicData` v3; one baseline stool sample per unique subject, `zero_global_clr_leakage=True`).

        - Prediction point: a participant submits a baseline stool sample for non-invasive colorectal cancer screening;
          clinical/endoscopic diagnosis is established independently. Pooled case-control recruitment (~50% CRC prevalence vs ~0.5-1% population screening prevalence), giving approximate clinical fit. Represents the HUMAnN3 MetaCyc functional pathway view across the same 10 studies profiled taxonomically in `phlame_colorectal_cancer_metagenome`.
        - Target: `disease_label` mapped to `"No"` (control) and `"Yes"` (colorectal cancer); `study_condition` is an
          exact string copy of the target and is dropped (`LEAK-10`).
        - Features: active within-cohort HUMAnN3 MetaCyc functional pathway relative abundances (`pw_*`, proportions in `[0, 1]` summing strictly to
          1.0 per sample across the catalogue) plus participant demographics (age, sex, and body mass index (BMI)). Within-cohort all-zero
          columns (retained in BioGAPs for cross-study alignment) are dropped (`CLEAN-5`), natural missingness in
          `age_years`/`bmi` is preserved without pre-imputation (`CLEAN-2`), and compositional transforms (CLR/ALR)
          must be fitted strictly inside training folds (`LEAK-30`).
        - Dropped: `study_condition` (target copy), `sample_id` and `subject_id` (identifiers), and single-cohort
          constant or group-proxy metadata (`sample_id`, `subject_id`, `disease_group`, `study_condition`, `country`, `sequencing_platform`).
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
    grouping = Grouping(
        on="study_name",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is an independent published CRC metagenomics study (10 studies across 8 countries, each holding
            both CRC cases and healthy controls: 53 to 509 subjects per study). Whole studies are held out so every
            test patient comes from an unseen clinical cohort and geography, matching cross-cohort deployment in
            Thomas et al. 2019 and Wirbel et al. 2019.
        """,
    )
    splits_comment = """
        Grouped by `study_name` (10 independent CRC studies across 8 countries), leaf `L-PLACE.groups` of the split
        tree. Every constituent study contains both CRC cases and controls (24-251 controls and 29-258 cases per
        study), allowing strict unseen-cohort 3-fold grouped CV without single-class folds. Because `country` and
        `sequencing_platform` (`IlluminaNextSeq` is 100% `GuptaA_2019`) coarsen or proxy the study key, both are
        dropped from the feature matrix.
    """

    accepted_check_warnings = {
        "groups_test_groups_few": (
            "10 independent published CRC shotgun metagenomics studies across 8 countries (2-5 unseen studies per "
            "3-fold test split) are all cohorts in the harmonized BioGAPs/curatedMetagenomicData v3 CRC MetaCyc "
            "release. `probe group` confirms genuine cross-study generalization (LightGBM ROC AUC 0.721 across unseen "
            "studies vs 0.500 baseline; IID-vs-grouped gap only +0.016)."
        ),
        "groups_largest_share_high": (
            "The largest study (`YachidaS_2019`, Japan, n=509 / 1,340 = 38.0%) is a real, well-balanced single-country "
            "cohort (258 CRC / 251 controls), not a catch-all bucket."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        # Drop target copy (`study_condition`), identifiers, and constant/proxy cohort metadata.
        df = drop_columns(
            df, ["sample_id", "subject_id", "disease_group", "study_condition", "country", "sequencing_platform"]
        )
        # Drop within-cohort all-zero / zero-variance compositional columns kept in BioGAPs for schema alignment.
        feat_cols = [c for c in df.columns if c.startswith("pw_")]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        zero_var = [
            c
            for c, is_const in zip(feat_cols, np.nanmin(arr, axis=0) == np.nanmax(arr, axis=0), strict=True)
            if is_const
        ]
        if zero_var:
            df = df.drop(columns=zero_var)
        # Drop 19 bitwise-identical HUMAnN3 MetaCyc pathway aliases sharing identical reaction definitions (CLEAN-5).
        active_pw = [c for c in df.columns if c.startswith("pw_")]
        seen_pw: set[bytes] = set()
        dup_pw: list[str] = []
        for col in active_pw:
            sig = df[col].to_numpy(dtype=np.float32, copy=False).tobytes()
            if sig in seen_pw:
                dup_pw.append(col)
            else:
                seen_pw.add(sig)
        if dup_pw:
            df = df.drop(columns=dup_pw)
        # Encode binary target as "No" / "Yes" (CLEAN-25).
        df = decode(df, {"disease_label": {0: "No", 1: "Yes"}})
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["sex", "study_name"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_study = (
            raw.groupby(["study_name", "country", "sequencing_platform"])["disease_label"]
            .agg(rows="size", crc_cases="sum", controls=lambda s: int((s == 0).sum()))
            .assign(crc_rate=lambda t: (t["crc_cases"] / t["rows"]).round(3))
        )
        return [
            Decision(
                title="Grouped by `study_name` across 10 balanced CRC studies and dropped `country`/`sequencing_platform`",
                why=(
                    "Every constituent study holds both CRC cases and controls (24-251 controls per study), enabling "
                    "honest unseen-cohort evaluation. `country` and `sequencing_platform` (`IlluminaNextSeq` maps "
                    "100% to `GuptaA_2019`) coarsen or proxy the group key and are dropped (LEAK-33)."
                ),
                evidence=by_study,
            )
        ]
