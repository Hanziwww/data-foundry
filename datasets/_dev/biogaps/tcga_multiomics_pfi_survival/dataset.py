"""Curated dataset definition for `tcga_multiomics_pfi_survival` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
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
    set_missing,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "MO1_TCGA_GDC_CDR"
STEP0_MAX_DX_YEAR = 2012  # Administrative cutoff: 2013 jumps to 27.4% early censoring and 27.7% apparent 12m PFI rate

CLIN_DROP_COLS = (
    "patient_id",
    "gdc_gender",  # 100% NaN (11,160/11,160)
    "birth_days_to",  # exact negative-days duplicate of age_at_initial_pathologic_diagnosis
    "gdc_project_id",  # exact duplicate of type (`TCGA-<type>`)
    "gdc_age_at_diagnosis_years",  # near-duplicate of age_at_initial_pathologic_diagnosis
    "gdc_year_of_diagnosis",  # sparser duplicate of initial_pathologic_dx_year
    "OS",
    "OS.time",
    "DSS",
    "DSS.time",
    "DFI",
    "DFI.time",
    "PFI",
    "PFI.time",
    "censoring_status_12m",
    "pfi_24m_event",
    "censoring_status_24m",
    "os_12m_event",
    "censoring_status_os_12m",
    "modality_present_rna",
    "aliquot_id_rna",
    "modality_present_meth",
    "aliquot_id_meth",
    "modality_present_cna",
    "aliquot_id_cna",
    "modality_present_mut",
    "aliquot_id_mut",
    "modality_present_rppa",
    "aliquot_id_rppa",
    "modality_present_atac",
    "aliquot_id_atac",
    "n_core_modalities_present",
    "all_5_core_modalities_present",
)

CAT_COLS = (
    "tss",
    "type",
    "gender",
    "race",
    "ajcc_pathologic_tumor_stage",
    "clinical_stage",
    "histological_type",
    "histological_grade",
    "menopause_status",
    "gdc_disease_type",
    "gdc_primary_site",
    "gdc_race",
    "gdc_ethnicity",
    "gdc_ajcc_stage",
    "gdc_ajcc_t",
    "gdc_ajcc_n",
    "gdc_ajcc_m",
    "gdc_figo_stage",
    "gdc_tumor_grade",
    "gdc_primary_diagnosis",
    "gdc_morphology",
    "gdc_tissue_origin",
    "gdc_prior_malignancy",
)


class TcgaMultiomicsPfiSurvival(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a newly diagnosed solid-tumor cancer patient experience disease progression within 12 months?",
        use_case=(
            "A clinical oncologist at initial tumor diagnosis/resection uses pan-cancer tumor RNA-seq (19,570 active genes) "
            "and baseline clinicopathologic staging to estimate 12-month progression-free interval (PFI) failure risk "
            "for adjuvant therapy intensification and imaging surveillance."
        ),
        row="One unique TCGA patient diagnosed <=2012 with RNA-seq and complete 12-month PFI status across 564 tissue source sites (8,004 patients).",
        predicted="Whether progression occurred within 12 months ('Yes': 1,561, 19.5%; 'No': 6,443, 80.5%).",
        known="Baseline tumor RNA-seq expression of 19,570 active genes plus 24 baseline clinicopathologic staging/pathology covariates.",
        split="Grouped 3-fold CV (3 repeats) holding out whole TCGA tissue source sites (`tss`, 564 hospitals).",
        changes=(
            "Applied `BIO-CENS` Step 0 cutoff (`initial_pathologic_dx_year <= 2012`, removing 2013's 27.4% early-censoring "
            "spike), dropped `<NA>` PFI rows (incl. LAML which lacks solid-tumor PFI), joined primary RNA-seq, dropped "
            "confounded `modality_present_*` flags, all-NaN `gdc_gender`, and duplicates, and cleaned `'[Not Evaluated]'`/`'Unknown'` strings."
        ),
        fit="approximate",
        fit_reason=(
            "Fixed-horizon 12-month PFI projection still drops ~16% pre-2013 lost-to-follow-up rows (`BIO-CENS`), and "
            "auxiliary CNA/Meth27K/Mut/RPPA blocks plus 20 full 450K methylation shards (17.4 GiB) are documented separately."
        ),
    )

    unique_name = "tcga_multiomics_pfi_survival"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://gdc.cancer.gov/about-data/publications/pancanatlas",
            license="NCI GDC Open-Tier Public Access (Liu et al. 2018, Cell)",
            year="2018",
            bibtex="""
                @article{liu2018tcgacdr,
                  title={An integrated TCGA pan-cancer clinical data resource to drive high-quality survival outcome analytics},
                  author={Liu, Jianfang and Lichtenberg, Tara and Hoadley, Katherine A and Poisson, Laila M and Lazar, Alexander J and Cherniack, Andrew D and Kovatich, Albert J and Benz, Christopher C and Levine, Douglas A and Lee, Adrian V and others},
                  journal={Cell},
                  volume={173},
                  number={2},
                  pages={400--416},
                  year={2018},
                  doi={10.1016/j.cell.2018.02.052}
                }
            """,
        ),
    )
    download_description = """
        Harmonized TCGA GDC open-tier Clinical (`mo1_tcga_clinical_cdr.parquet`) joined to primary RNA-seq
        (`mo1_tcga_rna.parquet`, 19,938 genes) from BioGAPs Tier A (`MO1_TCGA_GDC_CDR`). Linked zero-copy via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_TCGA_GDC_CDR` joining `mo1_tcga_clinical_cdr.parquet` (11,160 patients) with primary RNA-seq block `mo1_tcga_rna.parquet` (10,471 patients x 19,938 genes).

        - CRITICAL `BIO-CENS` Step 0 administrative cutoff (`LEAK-24`, `SPLIT-9`): in raw TCGA-CDR, `initial_pathologic_dx_year == 2013` (n=886) jumps to 27.4% early censoring and a 27.7% apparent 12m PFI rate (vs 18.5%-22.0% in 2009-2012). Applying `initial_pathologic_dx_year <= 2012` BEFORE dropping remaining `<NA>` PFI rows (including all 200 TCGA-LAML hematologic patients where solid-tumor PFI is undefined) and joining RNA yields N=8,004 across 564 tissue source sites (1,561 Yes [19.5%] / 6,443 No [80.5%]).
        - Modality-presence confounding (`LEAK-13`): `modality_present_rna` (p=1.38e-57), `meth` (p=1.29e-32), `mut` (p=2.33e-14), and `rppa` (p=1.10e-07) strongly predict PFI via cancer type -> all `modality_present_*`, `aliquot_id_*`, `n_core_modalities_present`, `all_5_core_modalities_present`, all survival/censoring cols, all-NaN `gdc_gender`, and redundant duplicates (`birth_days_to`, `gdc_project_id`, `gdc_age_at_diagnosis_years`, `gdc_year_of_diagnosis`) are stripped.
        - Missing-value string cleanup (`CLEAN-3`): converted `'[Not Evaluated]'`, `'not reported'`, `'Not Reported'`, and `'Unknown'` to `pd.NA`.
        - Multi-site grouping (`L-PLACE.groups`): 564 tissue source sites (`tss`), held out whole in 3-fold CV (3 repeats per SPLIT-33 for N~5,336 train rows).
        - Multi-block & wide-omics (`BIO-MULTI`, `BIO-WIDE`): ~159.7M cells (>50M check budget); verified unique patients, unique genes, and full-column Stage-A scan. Auxiliary CNA/Meth27K/Mut/RPPA blocks and 20 full 450K methylation shards (17.4 GiB) are documented separately.
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment predicts 12-month progression for patients treated at unseen hospitals (tissue source sites);
        per split_tree.md, a use case meeting both another hospital and a later time takes the place step on the 564
        TCGA tissue source sites, leaving temporal drift after 2012 untested.
        """,
    )
    grouping = Grouping(
        on="tss",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one TCGA tissue source site (`tss`, 564 contributing hospitals/biobanks). Holding out whole "
            "sites tests cross-hospital clinical generalization."
        ),
    )
    splits_comment = """
        Stratified grouped 3-fold CV (3 repeats per SPLIT-33 for ~5,336 training rows) holding out whole TCGA tissue
        source sites (`tss`, 564 sites; leaf `L-PLACE.groups`). Each test fold holds ~188 unseen hospitals (~2,668
        patients, ~520 progression events).
    """

    target = "pfi_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "TCGA-CDR (Liu et al. 2018) establishes continuous PFI endpoints without fixing a 12-month binary "
            "probability threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "8,004 patients x ~19,960 columns (~159.7M cells > 50M cell budget), so pairwise duplicate scans are "
            "skipped under `BIO-WIDE`; verified 8,004 unique `patient_id`s, unique gene symbols, and Stage-A full scan."
        ),
        "dataset_pure_feature_value_skipped": (
            "159.7M cells exceed the 50M pure-feature-value scan budget; verified zero single-feature target leaks or "
            "class-conditional missingness artifacts across 100% of columns via `BIO-WIDE` Stage-A scan."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        clin = load_biogaps_parquet(
            raw_dir, BIOGAPS_ID, filename="mo1_tcga_clinical_cdr.parquet", preserve_float32=True
        )
        rna = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename="mo1_tcga_rna.parquet", preserve_float32=True)
        return {"clin": clin, "rna": rna}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        clin = raw["clin"].copy()
        rna = raw["rna"].copy()
        assert clin["patient_id"].is_unique
        assert rna["patient_id"].is_unique
        # Step 0 administrative cutoff FIRST (removes 2013 27.4% early censoring spike)
        clin = clin[
            clin["initial_pathologic_dx_year"].notna() & (clin["initial_pathologic_dx_year"] <= STEP0_MAX_DX_YEAR)
        ].copy()
        clin = clin[clin["pfi_12m_event"].notna()].copy()
        rna_feat_cols = [
            "patient_id",
            *[c for c in rna.columns if c.startswith("rna_") and pd.api.types.is_numeric_dtype(rna[c])],
        ]
        df = clin.merge(rna[rna_feat_cols], on="patient_id", how="inner")
        df = df.drop(columns=[c for c in CLIN_DROP_COLS if c in df.columns])
        # Prefix TCGA 2-letter TSS codes (e.g. real hospital code `NA` -> `TSS_NA`) so they are not flagged as missing
        df["tss"] = "TSS_" + df["tss"].astype(str)
        miss_map = {
            col: ["[Not Evaluated]", "not reported", "Not Reported", "Unknown"]
            for col in CAT_COLS
            if col in df.columns and col != "tss"
        }
        if miss_map:
            df = set_missing(df, miss_map)
        rna_cols = [c for c in df.columns if c.startswith("rna_") and pd.api.types.is_numeric_dtype(df[c])]
        arr = df[rna_cols].to_numpy(dtype=np.float32, copy=False)
        with np.errstate(all="ignore"):
            drop_rna = [
                c
                for c, mn, mx, an in zip(
                    rna_cols, np.nanmin(arr, axis=0), np.nanmax(arr, axis=0), np.isnan(arr).all(axis=0), strict=False
                )
                if an or mn == mx
            ]
        if drop_rna:
            df = df.drop(columns=drop_rna)
        df["pfi_12m_event"] = df["pfi_12m_event"].astype(int).map({0: "No", 1: "Yes"})
        assert df["pfi_12m_event"].notna().all()
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CAT_COLS if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        clin = raw["clin"]
        recent = (
            clin[clin["initial_pathologic_dx_year"] >= 2009]
            .groupby("initial_pathologic_dx_year")
            .agg(
                n_total=("pfi_12m_event", "size"),
                n_na=("pfi_12m_event", lambda s: int(s.isna().sum())),
                pos_if_dropna=(
                    "pfi_12m_event",
                    lambda s: round(float(s.dropna().mean()), 3) if s.notna().any() else np.nan,
                ),
            )
        )
        return [
            Decision(
                title="Apply `BIO-CENS` Step 0 cutoff (`<= 2012`), join primary RNA-seq, and strip `modality_present_*`",
                why=(
                    "2013 jumps to 27.4% early censoring and 27.7% apparent 12m PFI rate; cutting at `<= 2012` and "
                    "stripping confounded `modality_present_*` flags (p <= 1.1e-07) yields 8,004 patients across 564 hospitals."
                ),
                evidence=recent,
            ),
        ]
