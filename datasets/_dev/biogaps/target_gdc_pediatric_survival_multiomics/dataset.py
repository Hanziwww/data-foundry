"""Curated dataset definition for `target_gdc_pediatric_survival_multiomics` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    Temporal,
    TemporalSplits,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "MO1_TARGET_GDC_PEDIATRIC"
STEP0_MAX_DX_YEAR = 2014  # Administrative cutoff: 2016 has 68.2% early censoring -> 85.7% death artifact

CLIN_DROP_COLS = (
    "tss",  # exact copy of project_id
    "tumor_stage",  # 100% NaN (4,502/4,502)
    "tumor_grade",  # 100% NaN (4,502/4,502)
    "OS",
    "OS.time",
    "EFS",
    "EFS.time",
    "PFI",
    "PFI.time",
    "os_12m_event",
    "censoring_status_os_12m",
    "censoring_status_os_36m",
    "efs_12m_event",
    "censoring_status_efs_12m",
    "efs_36m_event",
    "censoring_status_efs_36m",
    "pfi_12m_event",
    "censoring_status_12m",
    "modality_present_rna",
    "aliquot_id_rna",
    "modality_present_meth",
    "aliquot_id_meth",
    "modality_present_cna",
    "aliquot_id_cna",
    "modality_present_mut",
    "aliquot_id_mut",
    "modality_present_mirna",
    "aliquot_id_mirna",
    "n_modalities_present",
)

CAT_COLS = (
    "project_id",
    "disease_type",
    "primary_site",
    "sex",
    "race",
    "ethnicity",
    "primary_diagnosis",
    "morphology",
    "tissue_or_organ_of_origin",
    "wilms_histologic_subtype",
    "type",
)


class TargetGdcPediatricSurvivalMultiomics(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a newly diagnosed pediatric cancer patient die within 36 months based on baseline clinical pathology and tumor RNA-seq?",
        use_case=(
            "A pediatric oncologist at initial cancer diagnosis uses baseline clinical pathology and tumor RNA-seq "
            "(19,575 active genes) across pediatric leukemias and solid tumors to estimate 3-year mortality risk and tailor "
            "treatment intensity and surveillance."
        ),
        row="One unique NCI TARGET pediatric cancer patient diagnosed <=2014 with RNA-seq and complete 36-month OS status (2,385 patients).",
        predicted="Whether the patient died within 36 months ('Yes': 795, 33.3%; 'No': 1,590, 66.7%).",
        known="Baseline clinical pathology (13 variables incl. diagnosis year) plus bulk tumor RNA-seq expression of 19,575 active genes.",
        split="Temporal expanding windows on `year_of_diagnosis` (3 annual windows: 2012, 2013, 2014; 3-year closed-outcome gap).",
        changes=(
            "Applied `BIO-CENS` Step 0 administrative cutoff (`year_of_diagnosis <= 2014`) before dropping `<NA>` targets "
            "(removing the 2015-2016 administrative censoring trap where 2016 reached 85.7% apparent mortality), joined "
            "primary RNA-seq (`mo1_target_rna.parquet`), dropped 2 all-NaN clinical cols and all `modality_present_*`/survival cols."
        ),
        fit="approximate",
        fit_reason=(
            "Mandatory Step 0 administrative cutoff (`<= 2014`) eliminates late-year censoring bias; fit stays "
            "approximate because residual lost-to-follow-up rows are dropped (`BIO-CENS`) and auxiliary Mut/miRNA/Meth/CNA "
            "blocks are documented separately."
        ),
    )

    unique_name = "target_gdc_pediatric_survival_multiomics"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://portal.gdc.cancer.gov/",
            license="NCI GDC Open-Tier Public Access (Ma et al. 2018, Nature)",
            year="2018",
            bibtex="""
                @article{ma2018target,
                  title={Pan-cancer genome and transcriptome analyses of 1,699 paediatric leukaemias and solid tumours},
                  author={Ma, Xiaotu and Liu, Yu and Liu, Yanling and Alexandrov, Ludmil B and Edmonson, Michael N and Gawad, Charles and Zhou, Xin and Li, Yongjin and Rusch, Michael C and Easton, John and others},
                  journal={Nature},
                  volume={555},
                  number={7696},
                  pages={371--376},
                  year={2018},
                  doi={10.1038/nature25795}
                }
            """,
        ),
    )
    download_description = """
        Harmonized NCI TARGET pediatric Clinical (`mo1_target_clinical.parquet`) joined to primary RNA-seq
        (`mo1_target_rna.parquet`, 19,938 genes) from BioGAPs Tier A (`MO1_TARGET_GDC_PEDIATRIC`).
        Linked zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from `MO1_TARGET_GDC_PEDIATRIC` joining `mo1_target_clinical.parquet` (4,502 patients) with primary RNA-seq block `mo1_target_rna.parquet` (3,113 patients x 19,938 genes).

        - CRITICAL `BIO-CENS` Step 0 administrative cutoff (`LEAK-24`, `SPLIT-9`): in raw TARGET clinical data, `year_of_diagnosis == 2016` has 68.2% early censoring (15/22), turning naive `dropna(os_36m_event)` into an 85.7% death class (6 deaths vs 1 survivor), and `2015` jumps to 25.2% early censoring. Applying `year_of_diagnosis <= 2014` BEFORE dropping remaining `<NA>` targets and restricting to RNA-profiled patients yields N=2,385 (795 deaths Yes [33.3%] / 1,590 alive No [66.7%]).
        - Modality-presence confounding & all-NaN columns (`LEAK-13`, `CLEAN-5`): dropped all `modality_present_*`, `aliquot_id_*`, `n_modalities_present` (strongly confounded with survival via `project_id`, p <= 2.77e-07), 2 all-NaN columns (`tumor_stage`, `tumor_grade`), duplicate `tss`, and all realized `OS`/`EFS`/`PFI` and censoring columns.
        - Multi-block scope (`BIO-MULTI`): primary aligned Clinical + RNA-seq table ships here; sparser Mut/miRNA/Meth/CNA blocks are documented separately.
        - Temporal split (`L-ORDER.windows`, `SPLIT-10`): three annual test windows (2014 n=230, 2013 n=207, 2012 n=250) with a 3-year closed-outcome-window gap (`gap=3`, `label_known_by="window_start"`) so training never uses patients whose 36-month survival window remained open at test diagnosis!
    """
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="year_of_diagnosis",
        splits=TemporalSplits(window=1, unit="unique", n_windows=3, gap=3),
        horizon=1,
        horizon_unit="years",
        gap=3,
        gap_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Three expanding annual temporal test windows on `year_of_diagnosis` (`2014`: n=230, `2013`: n=207, `2012`:
        n=250) against a SPLIT-33 target of 30 splits (3 annual windows are the maximum given the mandatory 3-year
        closed-outcome gap `SPLIT-10` and accrual history, leaving 110 patients diagnosed in `2011` unused inside the
        gap of window 0; leaf `L-ORDER.windows`). Window 2 (`2012`) trains on 43.1% (1,028/2,385) due to the strict
        3-year gap, raised explicitly in the record's `## Review` `**Horizon:**` block for curator sign-off.
    """

    target = "os_36m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "TARGET pediatric oncology survival studies evaluate continuous survival rather than a fixed-threshold "
            "36-month binary classifier (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Three expanding annual test windows (2012, 2013, 2014; 207-250 patients each) vs the 30-split IID target "
            "(SPLIT-33) are the maximum achievable under a 1-year horizon and mandatory 3-year closed-outcome-window "
            "gap (`SPLIT-10`, `SPLIT-15`) without dropping train share far below 50%."
        ),
        "splits_train_under_half": (
            "Window 2 (`2012`, n_test=250) trains on 43.1% (1,028/2,385 rows, `<= 2008`) because the mandatory 3-year "
            "gap (`SPLIT-10`) excludes 2009-2011 so every training patient's 36-month outcome window closed strictly "
            "before 2012; raised as an explicit curator exception in the record's `## Review` `**Horizon:**` block."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        clin = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename="mo1_target_clinical.parquet", preserve_float32=True)
        rna = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename="mo1_target_rna.parquet", preserve_float32=True)
        return {"clin": clin, "rna": rna}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        clin = raw["clin"].copy()
        rna = raw["rna"].copy()
        assert clin["patient_id"].is_unique
        assert rna["patient_id"].is_unique
        # Step 0 administrative cutoff FIRST (LEAK-24 / BIO-CENS)
        clin = clin[clin["year_of_diagnosis"].notna() & (clin["year_of_diagnosis"] <= STEP0_MAX_DX_YEAR)].copy()
        clin = clin[clin["os_36m_event"].notna()].copy()
        # Keep only patient_id + numeric rna_* gene columns (skips any string ID columns like rna_aliquot_id)
        rna_feat_cols = [
            "patient_id",
            *[c for c in rna.columns if c.startswith("rna_") and pd.api.types.is_numeric_dtype(rna[c])],
        ]
        df = clin.merge(rna[rna_feat_cols], on="patient_id", how="inner")
        df = df.drop(columns=[c for c in ("patient_id", *CLIN_DROP_COLS) if c in df.columns])
        df["year_of_diagnosis"] = df["year_of_diagnosis"].astype(int)
        # Drop any zero-variance RNA genes after filtering (CLEAN-5)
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
        df["os_36m_event"] = df["os_36m_event"].astype(int).map({0: "No", 1: "Yes"})
        assert df["os_36m_event"].notna().all()
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CAT_COLS if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        clin = raw["clin"]
        recent = (
            clin[clin["year_of_diagnosis"] >= 2012]
            .groupby("year_of_diagnosis")
            .agg(
                n_total=("os_36m_event", "size"),
                n_na=("os_36m_event", lambda s: int(s.isna().sum())),
                pos_if_dropna=(
                    "os_36m_event",
                    lambda s: round(float(s.dropna().mean()), 3) if s.notna().any() else np.nan,
                ),
            )
        )
        return [
            Decision(
                title="Apply `BIO-CENS` Step 0 cutoff (`year_of_diagnosis <= 2014`) before dropping `<NA>` targets",
                why=(
                    "2016 exhibits 68.2% early censoring and 85.7% apparent mortality under naive dropna, and 2015 "
                    "jumps to 25.2% early censoring. Cutting at `<= 2014` eliminates administrative censoring bias "
                    "and leaves N=2,385 RNA-profiled patients with clean 3-year temporal gap windows."
                ),
                evidence=recent,
            ),
        ]
