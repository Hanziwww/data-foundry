"""Curated dataset definition for `gse243474_cfdna_medip_profiles` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "ME2_GSE243474"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "collection_site",
    "tissue_of_origin",
    "dataset_id",
    "assay",
)


class Gse243474CfdnaMedipProfiles(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cfDNA MeDIP-seq methylation profile indicate cancer?",
        use_case=(
            "An oncology diagnostics lab uses plasma cell-free methylated DNA immunoprecipitation sequencing "
            "(cfMeDIP-seq) from 1 mL of blood to detect cancer and inform liquid-biopsy diagnostic workup when "
            "direct tumour tissue sampling is difficult."
        ),
        row=(
            "One plasma MeDIP-seq profile binned across genomic regions (301 profiles from 281 unique individuals "
            "spanning 15 cancer types and healthy controls from the Dana-Farber Freedman Lab cohort)."
        ),
        predicted="Whether the donor has cancer (`Yes`) versus healthy control (`No`).",
        known="29,837 non-constant genomic-bin plasma cfMeDIP-seq signal values derived from fragment BED profiles.",
        split=(
            "Grouped by `patient_id` (281 unique donors across 20 repeats of 3 folds), keeping repeat draws from the "
            "same patient strictly on one side of every split (~11 healthy control donors per test fold)."
        ),
        changes=(
            "Grouped on `patient_id`, dropped 1,133 zero-variance genomic bins plus `tissue_of_origin` and sample "
            "identifiers, and recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Advanced-cancer referral cohort with 88.7% cancer prevalence (248 cancer donors across 15 malignancies "
            "vs 33 healthy donors) rather than a prospective screening cohort, and genomic bin features reflect custom "
            "BED-file aggregation."
        ),
    )

    unique_name = "gse243474_cfdna_medip_profiles"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE243474",
            license="GEO Open Access (NCBI GEO Public Terms, https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html)",
            year="2023",
            bibtex="""
                @article{baca2023liquid,
                  title={Liquid biopsy epigenomic profiling for cancer subtyping},
                  author={Baca, Sylvan C and Seo, Ji-Heui and Davidsohn, Matthew P and Fortunato, Brad and
                          Semaan, Karl and Sotudian, Shahabeddin and Elmarakeby, Haitham and Hwang, Justin H and
                          Takeda, David Y and Freedman, Matthew L and others},
                  journal={Nature Medicine},
                  volume={29},
                  number={11},
                  pages={2737--2741},
                  year={2023},
                  doi={10.1038/s41591-023-02605-z}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedGroupedFromTemporal",
        """
        patients and healthy donors were profiled over time at Dana-Farber Cancer Institute without calendar sample
        dates in GEO GSE243474; grouping on `patient_id` blocks repeat draws from the same individual.
        """,
    )
    split_leaf = "L-FORCED.groups"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_gse243474.parquet`, 61 MB, SHA-256 `c70e40f49cb6...`) constructed by
        binning the 301 plasma MeDIP-seq BED profiles from NCBI GEO GSE243474 (Baca et al. 2023, *Nature Medicine*).
        Link zero-copy into `local-data-warehouse/gse243474_cfdna_medip_profiles/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_GSE243474` (301 plasma MeDIP-seq profiles across 281 unique donors x 30,970
        genomic bins, 0% missing values).

        - Prediction point: 1 mL of patient plasma is profiled by cfMeDIP-seq; the model predicts cancer presence
          (`cancer_status`) across 15 tumour types vs healthy controls.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (34 profiles from 33 healthy donors) and `Yes` (267
          profiles from 248 cancer donors; 88.7% positive). Binary cancer detection is targeted rather than 16-way
          `tissue_of_origin` because several individual tumour types have fewer than 10 samples (TP-5, TP-8).
        - Features: 29,837 non-constant float32 genomic-bin values after dropping 1,133 constant (zero-variance) bins
          (CLEAN-5). Full non-constant bin width is preserved (CLEAN-22).
        - Grouping: 15 donors have >1 plasma profile (301 rows / 281 unique `patient_id`s); every multi-row donor has a
          single consistent `cancer_status` (`labels="per_group"`), so `patient_id` is retained strictly as the group
          key and withheld from `X` (LEAK-17, SPLIT-24).
        - Dropped: `sample_id`, `tissue_of_origin` (direct diagnosis label, LEAK-10), `collection_site`, `dataset_id`,
          `assay` (constants), and 1,133 zero-variance bins.
        - Cross-assay provenance note: the 966 cfChIP-seq profiles from the same GSE243474 super-series live in
          `gse243474_plasma_cfchip_profiles` (distinct assay per PROV-7, sharing 82 donor-roots with this cohort —
          never pool the two assays across train/test without donor grouping).
    """
    splits_comment = """
        Grouped by `patient_id` (281 unique donors: 248 cancer, 33 healthy across 20 repeats x 3 folds, leaf
        `L-FORCED.groups`) so the 15 repeat-draw donors never cross train/test folds (LEAK-17, SPLIT-24). Each test
        fold holds ~11 healthy control donors, clearing BIO-TP5 Tier 1 (N_min >= 15).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Baca et al. (2023) demonstrate liquid-biopsy subtyping and cancer detection across ROC-AUC and subtype "
            "analyses without fixing one single global scoring rule (MET-5, MET-8, BIO-MET); the binary fallback "
            "`roc_auc` aligns with standard diagnostic discrimination."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_group",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one unique donor (`patient_id`, 281 individuals across 301 MeDIP-seq plasma profiles, "
            "including 15 repeat-draw donors). Every donor has one fixed cancer status (`labels='per_group'`)."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "3 sparse chrY genomic-bin pairs (`bin_chrY_38200000_38300000` vs `39900000_40000000`, `40500000_40600000` "
            "vs `41700000_41800000` and `43400000_43500000`) coincide in sparse counts across n=301 samples; all "
            "non-constant genomic bins are retained to preserve full coordinate coverage (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        assert df.groupby("patient_id")["cancer_status"].nunique().eq(1).all(), "Inconsistent label within donor"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c not in ("cancer_status", "patient_id")]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_const = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if not keep]
        assert len(drop_const) == 1133, f"Expected 1133 zero-variance cols, found {len(drop_const)}"
        df = df.drop(columns=drop_const)
        df = decode(df, {"cancer_status": BINARY_MAP})
        df["patient_id"] = df["patient_id"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        dup_donors = int((raw_df["patient_id"].value_counts() > 1).sum())
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw_df),
                    int(raw_df["patient_id"].nunique()),
                    dup_donors,
                    30970,
                    1133,
                    len(df.columns) - 2,
                ]
            },
            index=pd.Index(
                [
                    "MeDIP-seq profiles (rows)",
                    "unique donors (`patient_id`)",
                    "repeat-draw donors (>1 row)",
                    "raw genomic bins",
                    "zero-variance bins dropped",
                    "retained genomic-bin features",
                ],
                name="item",
            ),
        )
        return [
            Decision(
                title="Grouped by patient_id and dropped 1,133 zero-variance bins",
                why=(
                    "15 donors contribute multiple plasma draws (LEAK-17, SPLIT-24); 1,133 genomic bins have zero "
                    "variance across all 301 profiles (CLEAN-5)."
                ),
                evidence=summary,
            ),
        ]
