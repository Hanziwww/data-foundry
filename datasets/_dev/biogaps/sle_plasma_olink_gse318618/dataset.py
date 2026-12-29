"""Curated dataset definition for `sle_plasma_olink_gse318618` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "PR1_GSE318618_SLE_OLINK"

# Four 100%-control plates (22 Healthy, 0 SLE) driving severe plate confounding (chi2 p=4.99e-35)
CONTROL_ONLY_PLATES = (
    "056-012 Plate map",
    "056-013 Plate map",
    "056-014 Plate map",
    "056-015 Plate map2",
)

DROP_COLS = (
    "sample_id",
    "donor_id",
    "gsm_accession",
    "dataset_id",
    "platform",
    "specimen_type",
    "primary_target_name",
    "primary_target_label",
    "meta_qc_warn_frac",
)


class SlePlasmaOlinkGse318618(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a blood plasma Olink Explore 3072 profile distinguish a systemic lupus erythematosus (SLE) patient from a healthy control?",
        use_case=(
            "A rheumatology diagnostic laboratory evaluates a high-plex plasma proteomic panel on unseen assay plates "
            "to screen for systemic lupus erythematosus against non-SLE controls."
        ),
        row="One unique donor from the 11 mixed Olink plates of the SLE-BRAVE Phase 3 multi-omic study (782 donors).",
        predicted="Whether the donor has SLE ('Yes': 720, 92.1%; 'No': 62, 7.9%).",
        known="Baseline plasma Olink Explore 3072 NPX abundance of 2,941 proteins and donor sex.",
        split="Grouped 3-fold CV (20 repeats) holding out whole Olink assay plates (`plate`, 11 mixed plates).",
        changes=(
            "Dropped the 4 control-only plates (`056-012`..`056-015`, 22 Healthy / 0 SLE) that caused severe plate-class "
            "confounding, dropped assay QC fraction `meta_qc_warn_frac` and identifiers, kept `plate` strictly as group key, "
            "and recoded target to 'No'/'Yes'."
        ),
        fit="approximate",
        fit_reason=(
            "Case-control design comparing established Phase 3 trial SLE patients against healthy volunteers rather than "
            "symptomatic rheumatology referrals (`Selection Bias`, `BIO-CC`); removing the 4 control-only plates and "
            "grouping by plate mitigates batch leakage across the 11 mixed plates."
        ),
    )

    unique_name = "sle_plasma_olink_gse318618"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE318618",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2026",
            bibtex="""
                @misc{gse318618sle2026,
                  title={Multi-omic analysis reveals molecular subtypes with distinct immunological phenotypes in SLE (Olink Explore 3072, GEO Accession GSE318618)},
                  author={{SLE-BRAVE Multi-Omic Consortium}},
                  howpublished={NCBI Gene Expression Omnibus, Accession GSE318618},
                  year={2026},
                  url={https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE318618}
                }
            """,
        ),
    )
    download_description = """
        Harmonized SLE plasma Olink Explore 3072 cohort from BioGAPs Tier A (`PR1_GSE318618_SLE_OLINK`),
        derived from NCBI GEO accession `GSE318618` (Phase 3 BRAVE-I/II SLE trials + healthy controls).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_GSE318618_SLE_OLINK` (804 raw rows -> 782 donors across 11 mixed plates x 2,944 cols incl. target and `plate`).

        - Critical plate-confounding remediation (`LEAK-14`, `Class-dependent Recording`): in the raw 15-plate GEO table, plates `056-012` through `056-015` hold 22 Healthy controls and 0 SLE cases (100% control plates, chi2 p=4.99e-35). Dropping those 4 control-only plates retains all 11 mixed plates (`056-001`..`056-011`, 63-77 donors/plate, every plate holding 2-8 Healthy controls and 56-72 SLE cases; total 720 SLE / 62 Healthy).
        - Dropped: `meta_qc_warn_frac` (assay QC technical warning rate, `LEAK-13`), specimen/GEO identifiers; `batch_id` renamed to `plate` and declared strictly as the grouping key (`LEAK-33`).
        - Case-control selection caveat (`BIO-CC`): Phase 3 moderate-to-severe trial SLE cases vs healthy volunteers (`Selection Bias`, `fit="approximate"`).
        - Proteomics scaling: native Olink Explore 3072 intensity-normalized NPX centered near 0 (median mean 0.04, std 0.73, `frac_z_like=0.002`), 0.0% missing.
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment scores plasma run on unseen Olink Explore 3072 assay plates; no per-donor collection dates
        ship in GEO, so cross-plate transfer is tested while temporal drift stays untested.
        """,
    )
    grouping = Grouping(
        on="plate",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one mixed Olink Explore 3072 assay plate (`056-001` through `056-011`, 11 plates of 63-77 "
            "donors each, all containing both SLE cases and healthy controls). Holding out whole plates prevents "
            "plate-level batch shortcuts."
        ),
    )
    splits_comment = """
        Stratified grouped 3-fold CV (20 repeats) holding out whole Olink assay plates (`plate`, 11 mixed plates; leaf
        `L-PLACE.groups`). Each test fold holds 3-4 complete plates (~260 donors, ~18-23 healthy controls).
    """

    target = "sle_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "GEO `GSE318618` is a multi-omic SLE profiling study without a fixed clinical diagnostic threshold or cost "
            "matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Eleven mixed Olink Explore 3072 assay plates are every usable mixed batch in `GSE318618` after removing "
            "the 4 control-only plates; each 3-fold test split holds 3-4 complete plates (18-23 healthy controls, "
            "210-290 total rows), following the `gse40279_methylation_age` assay-plate precedent."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one row per donor."
        df = raw[~raw["batch_id"].isin(CONTROL_ONLY_PLATES)].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        df = df.rename(columns={"batch_id": "plate"})
        df["sle_status"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["sle_status"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["plate", "clin_sex"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_ct = pd.crosstab(raw["batch_id"], raw["primary_target_label"])
        return [
            Decision(
                title="Drop 4 control-only Olink plates (`056-012`..`056-015`) and group by mixed plate",
                why=(
                    "Plates `056-012`..`056-015` hold 22 Healthy controls and 0 SLE cases (chi2 p=4.99e-35). Dropping "
                    "them leaves 11 mixed plates (782 donors: 720 SLE, 62 Healthy) suitable for honest plate-grouped CV."
                ),
                evidence=raw_ct,
            ),
        ]
