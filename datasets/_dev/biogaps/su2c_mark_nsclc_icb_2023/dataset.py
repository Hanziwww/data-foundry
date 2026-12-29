"""Curated dataset definition for `su2c_mark_nsclc_icb_2023` (data-foundry v2). Evidence: README.md."""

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
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "R1_SU2C_MARK_NSCLC_2023"

DROP_COLS = (
    "patient_id",
    "sample_id",
    "recist_raw",
    "cohort_id",
    "therapy_class",
    "platform",
    "strand_protocol",
    "expression_unit",
    "timepoint",
    "cancer_type",
)


class Su2cMarkNsclcIcb2023(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a patient with advanced non-small cell lung cancer (NSCLC) achieve an objective response to anti-PD-1/PD-L1 checkpoint blockade (SU2C-MARK)?",
        use_case=(
            "A medical oncologist deciding whether to initiate anti-PD-1/PD-L1 checkpoint blockade (SU2C-MARK) in advanced non-small cell lung cancer (NSCLC) uses pre-treatment tumor "
            "transcriptomic profiling to estimate objective clinical response probability before starting therapy."
        ),
        row="One unique patient with pre-treatment tumor expression profiling (136 patients, `timepoint='pre'`).",
        predicted="Objective RECIST clinical response ('Yes': 52, 38.2%; 'No': 84, 61.8%).",
        known="Pre-treatment tumor gene expression (raw integer gene counts, harmonized HGNC symbols).",
        split="Grouped 3-fold CV (20 repeats) holding out whole clinical cancer centers (`center`, 7 centers extracted from `sample_id`).",
        changes=(
            "Extracted the 7 clinical cancer centers (`CLE`, `COL`, `DFC`, `MDA`, `MGH`, `MSK`, `UCD`) from `sample_id` "
            "prefixes for grouped CV, dropped direct target leak `recist_raw` (`CR/PR/SD/PD`), constant cohort "
            "metadata/IDs, and any all-NaN or zero-variance gene columns (`CLEAN-5`); recoded binary target to 'No'/'Yes'."
        ),
        fit="direct",
        fit_reason=(
            "Strictly pre-treatment tumor biopsies predicting future RECIST immunotherapy response (`USE-1`), with zero "
            "global z-scoring, zero library-size confounding, and genuine 7-center grouped cross-hospital validation "
            "(`L-PLACE.groups`)."
        ),
    )

    unique_name = "su2c_mark_nsclc_icb_2023"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://zenodo.org/records/7625517",
            license="CC BY 4.0",
            year="2023",
            bibtex="""
@article{ravi2023su2cmark,
  title={Genomic and transcriptomic analysis of checkpoint blockade response in advanced non-small cell lung cancer},
  author={Ravi, Arvind and Hellmann, Matthew D and Arniella, Monica B and Holton, Mark and Freeman, Samuel S and Naranbhai, Vivek and Stewart, Chip and Leshchiner, Ignaty and Kim, Jaegil and Akiyama, Yo and others},
  journal={Nature Genetics},
  volume={55},
  number={5},
  pages={807--819},
  year={2023},
  doi={10.1038/s41588-023-01355-5}
}
            """,
        ),
    )
    download_description = """
        Harmonized pre-treatment immunotherapy bulk expression table from BioGAPs Tier A (`R1_SU2C_MARK_NSCLC_2023`), linked zero-copy
        into `local-data-warehouse/su2c_mark_nsclc_icb_2023/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        Built from BioGAPs Tier-A `R1_SU2C_MARK_NSCLC_2023` (136 unique strictly pre-treatment `timepoint='pre'` patients).

        - Direct leak stripped (`LEAK-10`): dropped `recist_raw` (which encodes the RECIST categories defining `responder`) and constant metadata/identifiers.
        - Expression hygiene (`LEAK-30`, `CLEAN-5`): verified zero global z-scoring (`frac_z_like=0.0`) and no library-size confounding (`p > 0.11`). Extracts the 7 real clinical centers (`CLE`, `COL`, `DFC`, `MDA`, `MGH`, `MSK`, `UCD`) from `sample_id` (`SU2CLC-<CENTER>-...`) for honest multi-center grouped CV (`L-PLACE.groups`); every center has both responders and non-responders (0/60 folds missing a class, min class count/fold = 5).
        - Policy tier (`BIO-TP5` Tier 1): `N=136 >= 40` and `N_min=52 >= 15` (~17.3 minority cases/fold in 3-fold CV). Also participates in BioGAPs' pooled 16-cohort R1 RNA-seq LOCO benchmark (`N=1,210` over 17,367 shared HGNC genes).
    """
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        clinical deployment predicts response for patients biopsied at unseen cancer centers; per-patient calendar
        dates are omitted in the public release, so cross-center transfer is tested while temporal drift stays untested.
        """,
    )
    grouping = Grouping(
        on="center",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one recruiting clinical cancer center parsed from the `SU2CLC-<CENTER>-...` sample ID prefix "
            "(7 centers: `CLE` 11, `COL` 28, `DFC` 34, `MDA` 13, `MGH` 37, `MSK` 7, `UCD` 6; every center holds both "
            "responders and non-responders). Holding out whole centers prevents site-level sequencing or cohort shortcuts."
        ),
    )
    splits_comment = """
        Stratified grouped 3-fold CV (20 repeats) holding out whole clinical centers (`center`, 7 centers; leaf `L-PLACE.groups`). Every test fold holds 2-3 unseen centers with >= 5 minority-class patients (0/60 folds missing a class).
    """

    target = "responder"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "The clinical trial study evaluates RECIST objective response and biomarker associations without fixing a "
            "single clinical decision threshold or cost matrix (MET-1, MET-6, MET-8), so binary fallback `roc_auc` applies."
        ),
    )

    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Seven clinical cancer centers (`CLE`, `COL`, `DFC`, `MDA`, `MGH`, `MSK`, `UCD`) are every contributing institution in SU2C-MARK; holding out 2-3 complete centers per test fold directly tests cross-hospital generalization (`L-PLACE.groups`)."
        ),
        "groups_largest_share_high": (
            "`MGH` (37/136 = 27.2%) and `DFC` (34/136 = 25.0%) are the two largest contributing cancer centers in SU2C-MARK; holding whole centers out reflects real multi-center consortium accrual."
        ),
        "splits_test_minority_few": (
            "136 advanced NSCLC patients across 7 cancer centers yield 52 responders total, with smaller grouped test folds holding as few as 5-9 responders (clearing the `BIO-TP5` Tier 1 floor >= 5/fold while testing genuine unseen-hospital transfer)."
        ),
        "dataset_duplicate_columns": (
            "570 sparse rare-gene tie groups (3,599 coincident columns across 51,959 active raw-count genes, mostly distinct genes with count=1 in the same single patient across N=136); preserved as distinct biological genes under `CLEAN-22`."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        assert raw["patient_id"].is_unique, "Expected one pre-treatment row per patient."
        assert (raw["timepoint"] == "pre").all(), "Expected strictly pre-treatment biopsies."
        df = raw.copy()
        df["center"] = df["sample_id"].str.extract(r"^SU2CLC-([A-Z]+)-")[0]
        assert df["center"].notna().all(), "Failed to extract SU2C-MARK center prefix from sample_id."
        df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])
        gene_cols = [c for c in df.columns if c.startswith("gene_")]
        # Drop all-NaN and zero-variance gene columns cleanly (CLEAN-5)
        arr = df[gene_cols].to_numpy(dtype=np.float32, copy=False)
        with np.errstate(all="ignore"):
            col_min = np.nanmin(arr, axis=0)
            col_max = np.nanmax(arr, axis=0)
            all_nan = np.isnan(arr).all(axis=0)
        drop_genes = [g for g, mn, mx, an in zip(gene_cols, col_min, col_max, all_nan, strict=False) if an or mn == mx]
        if drop_genes:
            df = df.drop(columns=drop_genes)
        df["responder"] = df["responder"].map({0: "No", 1: "Yes"})
        assert df["responder"].notna().all()
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["center"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        raw_genes = sum(1 for c in raw.columns if c.startswith("gene_"))
        kept_genes = sum(1 for c in df.columns if c.startswith("gene_"))
        tbl = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int((df["responder"] == "Yes").sum()),
                    int((df["responder"] == "No").sum()),
                    raw_genes,
                    raw_genes - kept_genes,
                    kept_genes,
                ]
            },
            index=pd.Index(
                [
                    "patients",
                    "responders_yes",
                    "non_responders_no",
                    "raw_genes",
                    "dropped_const_or_allnan_genes",
                    "kept_genes",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Strip `recist_raw` and drop all-NaN / zero-variance gene columns (`LEAK-10`, `CLEAN-5`)",
                why=(
                    "Removed direct target encoding `recist_raw`, metadata identifiers, and uninformative constant or "
                    "all-NaN genes while preserving all informative biological features (`CLEAN-22`)."
                ),
                evidence=tbl,
            ),
        ]
