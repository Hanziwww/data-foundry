"""Curated dataset definition for `kim_psoriasis_olink_gse136435` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PR1_GSE136435_PSORIASIS_OLINK"

DROP_COLS = (
    "sample_id",
    "donor_id",
    "dataset_id",
    "platform",
    "specimen_type",
    "primary_target_name",
    "primary_target_label",
    "meta_plate_inf",
    "meta_plate_cvd",
)


class KimPsoriasisOlinkGse136435(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a psoriasis patient starting systemic tofacitinib or etanercept achieve a PASI75 clinical response by Week 12?",
        use_case=(
            "A dermatologist selecting systemic therapy for moderate-to-severe plaque psoriasis uses Day-1 baseline "
            "serum Olink Target 96 inflammatory/CVD proteomics, clinical PASI score, and assigned therapy arm to "
            "predict Week-12 PASI75 attainment."
        ),
        row="One unique Phase 3 RCT patient (NCT01241591) at Day-1 pre-treatment baseline (267 patients across 6 assay plates).",
        predicted="Whether the patient achieved >=75% PASI reduction at Week 12 ('Yes': 179, 67.0%; 'No': 88, 33.0%).",
        known=(
            "Day-1 baseline NPX abundance of 183 serum Olink Target 96 proteins (Inflammation + CVD panels), baseline "
            "age, sex, PASI score, and randomized treatment arm (Tofacitinib vs Etanercept)."
        ),
        split="Grouped 3-fold CV (20 repeats) holding out whole Olink assay plates (`plate`, 6 plates of 43-46 patients).",
        changes=(
            "Dropped per-panel plate IDs (`meta_plate_inf`, `meta_plate_cvd`) and identifiers, kept `plate` strictly "
            "as the non-feature grouping key, preserved natural 5.6% panel missingness un-imputed, and recoded target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Prospective randomized Phase 3 trial with pre-treatment Day-1 serum draw and fixed Week-12 clinical endpoint "
            "matching the dermatologist's treatment-selection decision; plate-grouped CV tests unseen assay-batch deployment."
        ),
    )

    unique_name = "kim_psoriasis_olink_gse136435"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136435",
            license="NCBI GEO Public Domain / Open Access (no explicit license stated in GEO deposit)",
            year="2020",
            bibtex="""
                @article{tomalin2020psoriasis,
                  title={Early quantification of systemic inflammatory proteins predicts long-term treatment response to tofacitinib and etanercept},
                  author={Tomalin, Lewis E and Kim, Jaehwan and Correa da Rosa, Joel and Lee, Juhee and Fitz, Lorna J and Berstein, Gabriel and Valdez, Hernan and Wolk, Robert and Krueger, James G and Suarez-Farinas, Mayte},
                  journal={Journal of Investigative Dermatology},
                  volume={140},
                  number={5},
                  pages={1026--1034},
                  year={2020},
                  doi={10.1016/j.jid.2019.09.023}
                }
            """,
        ),
    )
    download_description = """
        Harmonized Day-1 pre-treatment Olink Target 96 table from BioGAPs Tier A (`PR1_GSE136435_PSORIASIS_OLINK`),
        derived from NCBI GEO accession `GSE136435` (Phase 3 RCT NCT01241591; Tomalin et al. 2020, J Invest Dermatol).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `PR1_GSE136435_PSORIASIS_OLINK` (267 unique pre-treatment Day-1 patients x 198 columns).

        - Prediction point: Day-1 baseline prior to initiating randomized tofacitinib (n=138) or etanercept (n=129); Week-12 PASI75 outcome is balanced across treatment arms (chi2 p=0.798) and across all 6 assay plates (chi2 p=0.254).
        - Features: 183 Olink Target 96 NPX proteins plus `clin_age`, `clin_sex`, `clin_pasi_baseline`, and `meta_treatment_arm` (187 features). Zero global z-scoring (`frac_z_like=0.0`, median NPX mean 4.99, std 0.88).
        - Missingness: natural 5.60% protein missingness (23 patients lack the CVD panel and 7 lack the INF panel, leaving Plate 6 at 14.7% NaN vs 2.2%-5.7% on Plates 1-5; missingness rate is similar across classes: 7.37% No vs 4.73% Yes), preserved un-imputed (`CLEAN-22`).
        - Dropped: `meta_plate_inf`, `meta_plate_cvd` (redundant plate keys, `LEAK-33`), and identifiers; `batch_id` renamed to `plate` and declared strictly as the grouping key.
        - Signal caveat (`TP-1`, `TP-2`): official task probes flag `no_signal` and `unstable` on the pooled Day-1 cohort (LightGBM AUROC 0.506, beats dummy 43%; cross-plate group probe 0.434-0.488) because baseline protein effects are negatively correlated across Tofacitinib vs Etanercept (`r=-0.276`) and Tomalin et al. (2020) relied on Week-4 on-treatment deltas; recommended `No` (`Unpredictable`) in the curation review.
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment measures new patient sera on unseen Olink assay plates; the Phase 3 trial release records no
        per-patient enrollment dates, so temporal drift across years is untested while cross-plate transfer is tested.
        """,
    )
    grouping = Grouping(
        on="plate",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one Olink Target 96 assay plate (`Plate1` through `Plate6`, 43-46 patients/plate, every plate "
            "holding 11-19 non-responders and 25-34 responders; chi2 p=0.254). Holding out whole plates evaluates "
            "generalization to unseen laboratory runs."
        ),
    )
    splits_comment = """
        Stratified grouped 3-fold CV (20 repeats) holding out whole Olink assay plates (`plate`, 6 plates; leaf
        `L-PLACE.groups`). Every test fold holds 2 plates (~89 patients, ~29 non-responders and ~60 responders).
    """

    target = "pasi75_week12_response"
    problem_type = "binary_classification"
    metric = Metric.source(
        "roc_auc",
        original="AUROC",
        reference=(
            "Tomalin et al. 2020 (J Invest Dermatol, DOI 10.1016/j.jid.2019.09.023, Materials & Methods / Results): "
            "classifiers predicting Week-12 PASI75 response are evaluated by ROC AUC."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Six Olink assay plates (`Plate1`-`Plate6`) are every batch in the NCT01241591 baseline cohort; each 3-fold "
            "test fold holds two complete plates (87-91 patients, 23-38 non-responders), matching the `gse40279_methylation_age` "
            "assay-plate grouping precedent."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["donor_id"].is_unique, "Expected one Day-1 row per patient."
        df = raw.drop(columns=[c for c in DROP_COLS if c in raw.columns]).copy()
        df = df.rename(columns={"batch_id": "plate"})
        df["pasi75_week12_response"] = df.pop("primary_target").map({0: "No", 1: "Yes"})
        assert df["pasi75_week12_response"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["plate", "clin_sex", "meta_treatment_arm"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        plate_ct = pd.crosstab(df["plate"], df[self.target])
        return [
            Decision(
                title="Group by Olink assay plate (`plate`) and preserve natural panel missingness",
                why=(
                    "All six plates contain balanced responder shares (chi2 p=0.254); holding out whole plates prevents "
                    "plate-level batch leakage while keeping natural CVD/INF panel NaNs un-imputed."
                ),
                evidence=plate_ct,
            ),
        ]
