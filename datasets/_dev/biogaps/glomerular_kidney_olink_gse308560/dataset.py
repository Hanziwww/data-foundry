"""Curated dataset definition for `glomerular_kidney_olink_gse308560` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PR1_GSE308560_GLOMERULAR_OLINK_HT"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "gsm_accession",
    "dataset_id",
    "platform",
    "specimen_type",
    "batch_id",
    "primary_target",
    "primary_target_name",
    "outcome_disease_binary",
    "clin_proteinuria_upcr",
    "meta_cohort",
    "meta_bridgesample",
)


class GlomerularKidneyOlinkGse308560(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which primary glomerular kidney disease subtype (IgAN, MCD, FSGS, or MN) does a biopsy-referred nephrology patient have?",
        use_case=(
            "A nephrologist evaluating a patient with suspected primary glomerular disease uses plasma Olink Explore HT "
            "proteomics and baseline clinical covariates to non-invasively differentiate IgAN, MCD, FSGS, and MN as a "
            "biopsy-sparing diagnostic aid."
        ),
        row="One unique biopsy-confirmed primary glomerular disease patient across 5 Korean nephrology centers (194 patients).",
        predicted="Biopsy-confirmed glomerular disease subtype: IgAN (78), MCD (63), FSGS (28), or MN (25).",
        known=(
            "Plasma NPX abundance of 5,414 Olink Explore HT proteins plus 6 baseline clinical covariates (age, sex, "
            "eGFR, hypertension, diabetes, and immunosuppressant use)."
        ),
        split="Stratified random 3-fold CV (20 repeats) across the 194 biopsy patients; 5 centers fail enough-groups (KNU lacks MCD, SSV lacks MN).",
        changes=(
            "Dropped the 38 healthy Controls (100% recruited at exclusive center `AJH` with 0 disease cases, chi2 p=3.15e-43) "
            "and `clin_proteinuria_upcr` (100% NaN in Controls vs 0% in disease) to remove center confounding completely; "
            "kept `center` strictly as a provenance non-feature."
        ),
        fit="approximate",
        fit_reason=(
            "Independent renal biopsy pathology establishes ground truth (`USE-1`), and removing AJH controls eliminates "
            "100% site-class confounding; fit stays approximate because 5 centers cannot all be held out cleanly across "
            "4 classes (SNUH holds 63.4% of cases) and clinical referral prevalence may differ."
        ),
    )

    unique_name = "glomerular_kidney_olink_gse308560"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE308560",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2026",
            bibtex="""
                @article{hong2026glomerular,
                  title={Plasma protein patterns and clinical features of primary glomerular diseases},
                  author={Hong, Shaun G and Park, Sehoon and Kim, Dong Ki and others},
                  journal={Clinical Kidney Journal},
                  year={2026},
                  doi={10.1093/ckj/sfag442}
                }
            """,
        ),
    )
    download_description = """
        Harmonized primary glomerular disease Olink Explore HT table from BioGAPs Tier A (`PR1_GSE308560_GLOMERULAR_OLINK_HT`),
        derived from NCBI GEO `GSE308560` (Hong et al. 2026, Clinical Kidney Journal, DOI 10.1093/ckj/sfag442).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_GSE308560_GLOMERULAR_OLINK_HT` (232 raw rows -> 194 biopsy-confirmed primary glomerular patients x 5,422 cols incl. target and `center` provenance non-feature).

        - Critical center-confounding and missingness-leak remediation (`LEAK-14`, `LEAK-15`, `LEAK-10`): in the raw 5-class BioGAPs table (N=232), `meta_center_name == 'AJH'` holds 38/38 Controls and 0 disease cases while the 5 nephrology centers (`SNUH`, `DSM`, `BRM`, `KNU`, `SSV`) hold 194/194 disease cases and 0 Controls (chi2 p=3.15e-43); `batch_1` holds all 38 Controls (p=1.18e-05); and `clin_proteinuria_upcr` is 100% NaN in Controls vs 0% NaN in disease. Dropping the 38 AJH Controls and `clin_proteinuria_upcr` frames the task as **4-class biopsy-confirmed glomerular subtype differential diagnosis** (`IgAN` 78, `MCD` 63, `FSGS` 28, `MN` 25; all classes >= 25), completely eliminating the 100% center-vs-control confound and matching a genuine biopsy-sparing nephrology decision (`USE-1`).
        - Dropped: `outcome_disease_binary`, `clin_proteinuria_upcr`, `batch_id`, `meta_cohort`, `meta_bridgesample`, and identifiers; `meta_center_name` retained as `NonFeature("center", "provenance", ...)`.
        - Proteomics integrity: 5,414 Olink Explore HT proteins, 0.0% missing, zero global z-scoring (`frac_z_like=0.004`, median mean 0.33, std 1.07).
    """
    non_features = (
        NonFeature(
            "center",
            "provenance",
            "recruiting nephrology center (`SNUH` 123, `DSM` 36, `BRM` 14, `KNU` 12, `SSV` 9); kept for site-transfer audits",
        ),
    )
    split_leaf = "L-PLACE.random"
    time_basis = TimeBasis(
        "ForcedIIDFromTemporal",
        """
        patients were recruited cross-sectionally across five Korean nephrology centers without per-patient calendar
        dates in GEO, so temporal drift stays untested.
        """,
    )
    group_basis = GroupBasis(
        """
        the five biopsy centers fail the enough-groups check across 4 classes: `KNU` (n=12) has 0 MCD cases, `SSV`
        (n=9) has 0 MN cases, and `SNUH` holds 63.4% (123/194) of patients, causing 7/60 StratifiedGroupKFold splits
        to drop a class (`splits_class_missing`). Stratified random 3-fold CV is primary while `SNUH` vs external
        centers transfer stays auditable via the `center` provenance non-feature.
        """,
    )
    splits_comment = """
        Stratified 3-fold CV repeated 20 times on the 194 biopsy-confirmed patients (leaf `L-PLACE.random`). Every
        test fold holds all 4 classes (`IgAN` 26, `MCD` 21, `FSGS` 9-10, `MN` 8-9). Grouping by the 5 centers failed
        7/60 folds due to missing classes in `KNU`/`SSV` and 63.4% concentration in `SNUH`.
    """

    target = "glomerular_subtype"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Hong et al. (2026) characterize 4-subtype plasma proteomic profiles without fixing a multiclass decision "
            "cost matrix (MET-1, MET-6, MET-11), so multiclass fallback `log_loss` applies."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one row per patient."
        # Drop AJH-exclusive healthy Controls (38/38 Controls in AJH, 0 disease in AJH; chi2 p=3.15e-43)
        df = raw[raw["primary_target_label"] != "Control"].copy().reset_index(drop=True)
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        df = df.rename(columns={"primary_target_label": "glomerular_subtype", "meta_center_name": "center"})
        assert set(df["glomerular_subtype"].unique()) == {"IgAN", "MCD", "FSGS", "MN"}
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(
            categorical=[
                "center",
                "clin_sex",
                "clin_hypertension",
                "clin_diabetes",
                "clin_immunosuppressant",
            ],
        )

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_ct = pd.crosstab(raw["meta_center_name"], raw["primary_target_label"])
        return [
            Decision(
                title="Drop 38 AJH-exclusive Controls to form 4-class biopsy-confirmed glomerular subtype task",
                why=(
                    "All 38 Controls come exclusively from `AJH` (0 disease cases) while all 194 disease cases come from "
                    "the other 5 centers (chi2 p=3.15e-43), and `clin_proteinuria_upcr` is 100% NaN in Controls vs 0% in "
                    "disease. Retaining the 194 biopsy-confirmed cases removes 100% site confounding."
                ),
                evidence=raw_ct,
            ),
        ]
