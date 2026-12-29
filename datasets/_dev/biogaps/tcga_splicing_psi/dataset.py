"""Curated dataset definition for `tcga_splicing_psi` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "PARKED_SPLICING_TCGA_PANCAN_2018"
BINARY_MAP = {0: "No", 1: "Yes"}
SURVIVAL_AND_LEAK_DROP = (
    "sample_id",
    "patient_id",
    "dataset_id",
    "os_event",
    "os_days",
    "pfi_event",
    "pfi_days",
    "dss_event",
    "dss_days",
    "pfi_24m_event",
    "os_12m_event",
)
SAMPLE_TYPE_MAP = {
    "01": "Primary Solid Tumor",
    "02": "Recurrent Solid Tumor",
    "05": "Additional - New Primary",
    "06": "Metastatic",
}
CATEGORICAL_COLS = ("cancer_type", "sample_type_code", "sex", "ajcc_stage")


class TcgaSplicingPsi(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a solid-tumour patient experience cancer progression within 12 months based on tumour RNA splicing PSI?",
        use_case=(
            "A molecular oncology team uses tumour alternative-splicing percent-spliced-in (PSI) profiles alongside "
            "tumour type, clinical stage, and patient demographics at surgical resection to stratify 12-month "
            "progression-free survival risk across solid cancers."
        ),
        row=(
            "One TCGA PanCanAtlas cancer patient with known 12-month progression-free interval outcome (7,292 unique "
            "patients across 32 cancer types and 686 tissue source sites after dropping 1,324 early-censored rows)."
        ),
        predicted="Whether the patient experienced tumour progression or death within 12 months (`Yes`) versus progression-free past 12 months (`No`).",
        known=(
            "54,953 non-constant TCGA PanCanAtlas alternative-splicing PSI values (in [0, 1]) plus 5 baseline "
            "clinical covariates (`cancer_type`, `ajcc_stage`, `sample_type_code`, `age_years`, and `sex`; 54,958 total)."
        ),
        split=(
            "Grouped by tissue source site (`tss`, 633 contributing hospitals across 20 repeats of 3 folds), testing "
            "generalization to unseen hospitals and pathology laboratories."
        ),
        changes=(
            "Projected native PFI survival to fixed-horizon 12-month progression (`pfi_12m_event`), dropped 1,324 "
            "early-censored rows (15.4%), stripped all follow-up/survival columns, converted literal `'NA'` in "
            "`ajcc_stage` to missing, dropped zero-variance PSI junctions, and grouped by `tss`."
        ),
        fit="approximate",
        fit_reason=(
            "Projects native right-censored progression-free survival to a fixed 12-month binary horizon with 15.37% "
            "early-censoring attrition (and no calendar diagnosis dates in open-tier TCGA-CDR for Step 0 cutoff), "
            "and includes 342 metastatic/recurrent specimens alongside 6,940 primary tumours."
        ),
    )

    unique_name = "tcga_splicing_psi"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://gdc.cancer.gov/about-data/publications/PanCanAtlas-Splicing-2018",
            license="NCI GDC Open-Tier Public Access (TCGA PanCanAtlas; zero controlled-access files used)",
            year="2018",
            bibtex="""
                @article{kahles2018comprehensive,
                  title={Comprehensive analysis of alternative splicing across tumors from 8,705 patients},
                  author={Kahles, Andr{\\'e} and Lehmann, Kjong-Van and Toussaint, Nora C and H{\\"u}ser, Matthias and
                          Stark, Stefan G and Sachsenberg, Timo and Stegle, Oliver and Kohlbacher, Oliver and
                          Sander, Chris and R{\\"a}tsch, Gunnar},
                  journal={Cancer Cell},
                  volume={34},
                  number={2},
                  pages={211--224.e6},
                  year={2018},
                  doi={10.1016/j.ccell.2018.07.001}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        a prognostic splicing classifier built from TCGA is applied to tumours resected and processed at unseen
        hospitals (`tss`); no calendar diagnosis dates ship in the open-tier splicing matrix, so holding out whole
        tissue source sites tests inter-hospital generalization directly.
        """,
    )
    split_leaf = "L-PLACE.groups"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`parked_splicing_tcga_pancan_2018.parquet`, 0.54 GiB, SHA-256
        `e95b0327ca09...`) joining Kahles et al. (2018, *Cancer Cell*) open-tier TCGA PanCanAtlas alternative-splicing
        PSI matrices with Liu et al. (2018, *Cell*) TCGA-CDR clinical survival endpoints. Link zero-copy into
        `local-data-warehouse/tcga_splicing_psi/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `PARKED_SPLICING_TCGA_PANCAN_2018` (8,616 TCGA patients x 55,000 open-tier
        alternative-splicing PSI values in `[0, 1]`, float32, 0.04% feature missingness, joined to TCGA-CDR survival
        endpoints; zero controlled-access GDC files used, SEL-1 clean).

        - Fixed-horizon survival projection (`BIO-CENS`, LEAK-23, CLEAN-15): native PFI survival is projected to
          12-month progression-free interval (`pfi_12m_event`). Dropping 1,324 (15.37%) patients censored prior to 12
          months (`pfi_12m_event` NaN, never coded `No`) yields analytic `n = 7,292` (1,417 progressed `Yes` [19.43%]
          vs 5,875 progression-free `No`; all 32 cancer types retain >= 1 event). Because censoring attrition slightly
          exceeds 15% and open-tier TCGA-CDR omits calendar enrollment/cutoff dates for BIO-CENS Step 0, `fit` is set
          to `approximate` and native time-to-event survival is documented in `_nonstandard_methyl_cfdna.md`.
        - Strict survival-leak removal (LEAK-10, LEAK-41): dropped ALL time/event/competing survival endpoints
          (`os_event`, `os_days`, `pfi_event`, `pfi_days`, `dss_event`, `dss_days`, `pfi_24m_event`, `os_12m_event`),
          plus identifiers (`sample_id`, `patient_id`, `dataset_id`).
        - Hospital grouping (`tss`, SPLIT-24): retained `tss` (633 TCGA tissue source sites) strictly as the group key
          (`labels="per_sample"`) and withheld from `X` (LEAK-33).
        - Baseline clinical cleaning: literal `'NA'` strings in `ajcc_stage` (2,634 raw rows) are converted to proper
          missing `<NA>`; `cancer_type`, `sample_type_code` (primary `01` vs metastatic `06` / recurrent `02` /
          additional primary `05`), `age_years` (natural NaNs preserved), and `sex` are retained alongside all
          non-constant/non-all-NaN PSI features (CLEAN-2, CLEAN-5, CLEAN-22).
        - Provenance note: distinct splicing-PSI modality over the TCGA PanCanAtlas cohort (PROV-7); shares patient
          universe with `tcga_multiomics_pfi_survival` / `tcga_pancancer_tumor_type`.
    """
    splits_comment = """
        Grouped by TCGA tissue source site (`tss`, 633 unique contributing hospitals across 20 repeats x 3 folds, leaf
        `L-PLACE.groups`). Holding out whole source hospitals tests inter-institution generalization and blocks
        hospital-level batch and clinical-coding artifacts (LEAK-15, SPLIT-24).
    """

    target = "pfi_12m_event"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Kahles et al. (2018) release PanCanAtlas PSI matrices as a discovery resource without a fixed predictive "
            "metric (MET-1, MET-8, BIO-MET, BIO-CENS); the binary fallback `roc_auc` evaluates 12-month progression "
            "risk discrimination."
        ),
    )
    grouping = Grouping(
        on="tss",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one TCGA Tissue Source Site (`tss`, the contributing hospital/institution barcode code). "
            "Patients at the same hospital have independent survival outcomes (`labels='per_sample'`), while holding "
            "out whole hospitals tests unseen-site generalization."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "~401 million cells (7,292 x ~55,000) exceed the 50,000,000 heavy-check budget (BIO-WIDE). Unique patients "
            "are asserted via `patient_id.is_unique`, unique PSI columns correspond to distinct PanCanAtlas splicing "
            "event IDs, and BIO-WIDE Stage A scanned 100% of columns without sampling."
        ),
        "dataset_pure_feature_value_skipped": (
            "~401 million cells exceed the 50,000,000 budget (BIO-WIDE); BIO-WIDE Stage A audited 100% of numeric PSI "
            "features and clinical covariates for target leakage and class-conditional missingness."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"]
        assert df["patient_id"].is_unique, "Expected one tumour sample per unique TCGA patient"
        df = df[df["pfi_12m_event"].notna()].copy()
        assert len(df) == 7292, f"Expected 7292 uncensored 12m PFI rows, got {len(df)}"
        df["pfi_12m_event"] = df["pfi_12m_event"].astype(int)
        df = df.drop(columns=[c for c in SURVIVAL_AND_LEAK_DROP if c in df.columns])
        df["ajcc_stage"] = df["ajcc_stage"].replace("NA", pd.NA)
        df = decode(df, {"sample_type_code": SAMPLE_TYPE_MAP})
        # Prefix TCGA TSS codes so valid 2-letter hospital code 'NA' (TCGA-NA-*, UCS) is never misparsed as missing
        df["tss"] = ("TSS_" + df["tss"].astype(str)).astype("string")
        # Drop any all-NaN or constant PSI columns (CLEAN-5) in bounded float32 chunks
        psi_cols = [c for c in df.columns if c not in (*CATEGORICAL_COLS, "age_years", "tss", "pfi_12m_event")]
        drop_bad: list[str] = []
        for start in range(0, len(psi_cols), 5000):
            chunk = psi_cols[start : start + 5000]
            arr = df[chunk].to_numpy(dtype=np.float32, copy=False)
            with np.errstate(all="ignore"):
                cmin = np.nanmin(arr, axis=0)
                cmax = np.nanmax(arr, axis=0)
            bad_mask = np.isnan(cmin) | (cmin == cmax)
            drop_bad.extend(c for c, bad in zip(chunk, bad_mask, strict=True) if bad)
        if drop_bad:
            df = df.drop(columns=drop_bad)
        df = decode(df, {"pfi_12m_event": BINARY_MAP})
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=list(CATEGORICAL_COLS))

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        st_tbl = pd.crosstab(
            raw_df["sample_type_code"],
            raw_df["pfi_12m_event"].fillna(-1).astype(int),
            margins=True,
        )
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw_df),
                    int(raw_df["pfi_12m_event"].isna().sum()),
                    len(df),
                    int((df["pfi_12m_event"] == "Yes").sum()),
                    int(df["tss"].nunique()),
                    len(df.columns) - 2,
                ]
            },
            index=pd.Index(
                [
                    "raw TCGA patients",
                    "early-censored <12m rows dropped (15.37%)",
                    "analytic 12m PFI rows",
                    "progressed within 12m (`Yes`)",
                    "unique TCGA Tissue Source Sites (`tss`)",
                    "retained model features (PSI + clinical)",
                ],
                name="item",
            ),
        )
        return [
            Decision(
                title="Fixed-horizon 12m PFI projection dropping 1,324 early-censored rows",
                why=(
                    "Patients censored before 12 months (`pfi_12m_event` NaN, 15.37%) have unknown 12-month outcome "
                    "and are dropped under BIO-CENS (LEAK-23, CLEAN-15); all survival times and competing endpoints "
                    "are removed (LEAK-10, LEAK-41)."
                ),
                evidence=summary,
            ),
            Decision(
                title="Sample-type breakdown and hospital (`tss`) grouping",
                why=(
                    "Retains primary (`01`), metastatic (`06`), recurrent (`02`), and additional-primary (`05`) "
                    "tumours with `sample_type_code` explicit, and groups by contributing hospital `tss` (SPLIT-24)."
                ),
                evidence=st_tbl,
            ),
        ]
