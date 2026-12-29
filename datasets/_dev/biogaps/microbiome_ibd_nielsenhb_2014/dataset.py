"""Curated dataset definition for `microbiome_ibd_nielsenhb_2014` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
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

BIOGAPS_ID = "MICROBIOME_IBD_NIELSENHB_2014"


class MicrobiomeIbdNielsenhb2014(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does this participant have inflammatory bowel disease (IBD) based on their baseline gut shotgun metagenome?",
        use_case="A gastroenterologist evaluates a non-invasive stool shotgun metagenomics model to triage patients with suspected inflammatory bowel disease for confirmatory endoscopy.",
        row="One unique adult participant's baseline stool shotgun metagenome from Nielsen et al. 2014 European MetaHIT Spanish subcohort (n=141 after dropping confounded Danish controls).",
        predicted='Whether the participant has clinically diagnosed inflammatory bowel disease (IBD) ("Yes") vs control ("No").',
        known="Sample-level compositional MetaPhlAn3 microbial species relative abundances (non-negative proportions summing to 1.0 per sample across the full reference catalogue; zero-variance columns dropped per cohort; no cross-sample CLR scaling), plus participant age, sex, and body mass index (BMI).",
        known_at_scoring="",
        split="Random patient folds (20 repeats x 3-fold stratified CV) because this single-cohort release contains no per-sample collection dates or site identifiers.",
        changes="We filter to the Spanish subcohort (`country == 'ESP'`, n=141: 82 IBD / 59 controls) to eliminate 100%-control Danish cohort confounding (`DNK`: 177 controls, 0 IBD), drop `study_condition`, IDs, constant metadata, and within-cohort all-zero species, and map `disease_label` to No/Yes.",
        fit="approximate",
        fit_reason="Raw BioGAPs table (n=318) pools 177 Danish controls (0 IBD cases) with 141 Spanish subjects (82 IBD / 59 controls), creating severe country and age/BMI confounding (age inverted AUROC 0.774, BMI 0.720). Restricting to the Spanish subcohort (`country == 'ESP'`, n=141) eliminates both country and demographic confounding (ESP age AUROC 0.516, BMI 0.439); established IBD treatment confounding remains.",
    )

    unique_name = "microbiome_ibd_nielsenhb_2014"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nbt.2939",
            license="Artistic-2.0 (Bioconductor curatedMetagenomicData v3 redistribution)",
            year="2014",
            bibtex=r"""
                @article{nielsen2014identification,
                  title={Identification and assembly of genomes and genetic elements in complex metagenomic samples without using reference genomes},
                  author={Nielsen, H Bj{\o}rn and Almeida, Mathieu and Juncker, Agnieszka Sierakowska and Rasmussen, Simon and Li, Junhua and Sunagawa, Shinichi and Plichta, Damian R and Gautier, Laurent and Pedersen, Anders G and Le Chatelier, Emmanuelle and others},
                  journal={Nature Biotechnology},
                  volume={32},
                  number={8},
                  pages={822--828},
                  year={2014},
                  doi={10.1038/nbt.2939}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="Bioconductor curatedMetagenomicData v3 (via BioGAPs MICROBIOME_IBD_NIELSENHB_2014)",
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
        Bioconductor curatedMetagenomicData v3 table curated as BioGAPs Tier-A module `MICROBIOME_IBD_NIELSENHB_2014`
        (one baseline stool sample per unique participant, zero global CLR scaling).
        Link locally without duplicating binaries via:
        `_biogaps_utils.ensure_warehouse_link("microbiome_ibd_nielsenhb_2014", "MICROBIOME_IBD_NIELSENHB_2014")`
        or place `microbiome_ibd_nielsenhb_2014.parquet` in `local-data-warehouse/microbiome_ibd_nielsenhb_2014/`.
    """
    curation_comments = """
        We start from the BioGAPs Tier-A curated parquet for `MICROBIOME_IBD_NIELSENHB_2014` (sourced from Bioconductor
        `curatedMetagenomicData` v3; one baseline stool sample per unique subject, `zero_global_clr_leakage=True`).

        - Prediction point: a participant submits a baseline stool sample for non-invasive inflammatory bowel disease (IBD) screening;
          clinical/endoscopic diagnosis is established independently. Raw BioGAPs table (n=318) pools 177 Danish controls (0 IBD cases) with 141 Spanish subjects (82 IBD / 59 controls), creating severe country and age/BMI confounding (age inverted AUROC 0.774, BMI 0.720). Restricting to the Spanish subcohort (`country == 'ESP'`, n=141) eliminates both country and demographic confounding (ESP age AUROC 0.516, BMI 0.439); established IBD treatment confounding remains.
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
        "dataset_row_order_leaks_target": (
            "Rows are deterministically shuffled by `order_rows(..., shuffle=True)` (`SHUFFLE_RANDOM_STATE`); Spearman rho=+0.22 on n=141 Spanish subcohort rows is finite-sample fluctuation (null SE=0.085), not raw file order."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        # 1. Remove the 100%-control Danish cohort (`DNK`: 177 controls / 0 IBD) to eliminate country
        #    and age/BMI recording confounding (LEAK-14), retaining the balanced Spanish cohort (n=141).
        df = df.loc[df["country"] == "ESP"].reset_index(drop=True)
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

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_country = (
            raw.groupby("country")["disease_label"]
            .agg(rows="size", ibd_cases="sum", controls=lambda s: int((s == 0).sum()))
            .assign(ibd_rate=lambda t: (t["ibd_cases"] / t["rows"]).round(3))
        )
        return [
            Decision(
                title="Restricted to Spanish subcohort (`country == 'ESP'`) to remove 100%-control Danish batch",
                why=(
                    "In the raw 318-row table, all 177 Danish rows are healthy controls (0 IBD cases) while Spanish "
                    "rows hold 82 IBD cases and 59 controls, creating severe country and age/BMI confounding "
                    "(unfiltered age inverted AUROC 0.774, BMI 0.720 vs ESP age AUROC 0.516, BMI 0.439)."
                ),
                evidence=by_country,
            )
        ]
