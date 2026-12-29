"""Curated dataset definition for `gse243474_plasma_cfchip_profiles` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PARKED_CFCHIP_GSE243474"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "dataset_id",
    "assay",
    "histone_mark",
    "collection_site",
    "tissue_of_origin",
)


class Gse243474PlasmaCfchipProfiles(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma H3K4me3 cell-free chromatin (cfChIP-seq) profile indicate cancer?",
        use_case=(
            "An oncology diagnostics lab uses plasma H3K4me3 cell-free chromatin immunoprecipitation sequencing "
            "(cfChIP-seq) to detect active-promoter tumour chromatin in blood and guide liquid-biopsy subtyping "
            "when direct tissue biopsy is unavailable."
        ),
        row=(
            "One plasma H3K4me3 cfChIP-seq profile binned across genomic regions (559 labeled profiles from 437 "
            "unique donors in the Dana-Farber Freedman Lab GSE243474 cohort: 397 cancer donors and 40 healthy donors)."
        ),
        predicted="Whether the donor has cancer (`Yes`) versus healthy control (`No`).",
        known="29,828 non-constant genomic-bin plasma H3K4me3 cfChIP-seq signal values from fragment BED profiles.",
        split=(
            "Grouped by `patient_id` (437 unique donors across 20 repeats of 3 folds), ensuring multiple plasma draws "
            "from the same patient never cross train and test (~13 healthy donors per test fold)."
        ),
        changes=(
            "Filtered strictly to the `H3K4me3` antibody (removing the 3-antibody class-confounding mix), dropped 19 "
            "`post_BMT` rows with missing `cancer_status`, dropped zero-variance bins, grouped on `patient_id`, and "
            "recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Advanced-cancer referral cohort with 91.8% cancer rows (397 cancer donors across 15 types vs 40 healthy "
            "donors) rather than a prospective screening population, and features come from custom BED-file binning."
        ),
    )

    unique_name = "gse243474_plasma_cfchip_profiles"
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
        plasma samples were accrued over time at Dana-Farber Cancer Institute without calendar dates in GEO GSE243474;
        grouping on `patient_id` blocks longitudinal/replicate draws from the same patient.
        """,
    )
    split_leaf = "L-FORCED.groups"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`parked_cfchip_gse243474.parquet`, 144 MB, SHA-256 `253abf2eb577...`)
        constructed by binning the 966 plasma cfChIP-seq BED profiles from NCBI GEO GSE243474 (Baca et al. 2023,
        *Nature Medicine*). Link zero-copy into `local-data-warehouse/gse243474_plasma_cfchip_profiles/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `PARKED_CFCHIP_GSE243474` (966 plasma cfChIP-seq profiles across 3 ChIP antibodies
        — `H3K4me3` 578, `H3K27ac` 309, `PanH3ac` 79 — x 30,970 genomic bins, 0% feature missingness).

        - Single-antibody restriction (`H3K4me3`, LEAK-14 / Class-dependent Recording fix): the raw 966-row table pools
          three biologically distinct ChIP antibodies with markedly unequal cancer prevalence (`H3K27ac`: 97.1% cancer,
          only 9 control donors; `H3K4me3`: 91.8% cancer, 40 control donors; `PanH3ac`: 84.8% cancer, 9 control
          donors). Pooling antibodies lets models exploit antibody-specific chromatin distributions as a proxy for
          class (`Class-dependent Recording`, LEAK-14). Restricting cleanly to `H3K4me3` (the primary active-promoter
          mark, matching `cfchip_sclc_subtyping`) eliminates antibody mixing completely while retaining 559 labeled
          profiles across 437 unique donors (397 cancer / 40 healthy -> ~13 healthy donors/test fold).
        - Missing targets dropped (CLEAN-15): 19 `post_BMT` rows within `H3K4me3` carry `<NA>` `cancer_status` and are
          dropped (`578 -> 559` rows).
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (46 profiles from 40 healthy donors) and `Yes` (513
          profiles from 397 cancer donors; 91.8% positive).
        - Features: all non-constant float32 genomic bins after dropping constant zero-variance bins within the 559
          `H3K4me3` rows (CLEAN-5, CLEAN-22).
        - Grouping: repeat plasma draws exist per donor (559 rows / 437 unique `patient_id`s); every donor has a single
          consistent label (`labels="per_group"`), so `patient_id` is retained strictly as the group key (LEAK-17,
          SPLIT-24).
        - Dropped: `sample_id`, `dataset_id`, `assay`, `histone_mark`, `collection_site`, and `tissue_of_origin`
          (direct diagnosis, LEAK-10).
        - Cross-assay provenance note: distinct molecular assay from `gse243474_cfdna_medip_profiles` (MeDIP-seq,
          PROV-7), sharing 82 donor-roots across the GSE243474 super-series.
    """
    splits_comment = """
        Grouped by `patient_id` (437 unique donors: 397 cancer, 40 healthy across 20 repeats x 3 folds, leaf
        `L-FORCED.groups`) so repeat draws from the same patient never split across train and test (LEAK-17, SPLIT-24).
        Each test fold holds 13-14 healthy control donors, clearing BIO-TP5 Tier 1 (N_min >= 15).
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Baca et al. (2023) report ROC-AUC across plasma epigenomic classifiers without establishing one custom "
            "loss function (MET-5, MET-8, BIO-MET); the binary fallback `roc_auc` aligns with standard diagnostic "
            "discrimination."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_group",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one unique donor (`patient_id`, 437 unique donors across 559 labeled H3K4me3 cfChIP-seq "
            "plasma profiles). Every donor carries a single cancer status (`labels='per_group'`)."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "6 sparse chr21/chrY genomic-bin pairs coincide in sparse read counts across n=559 H3K4me3 samples; all "
            "non-constant genomic bins are retained to preserve exact genomic coordinate coverage (CLEAN-22)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"]
        df = df[(df["histone_mark"] == "H3K4me3") & df["cancer_status"].notna()].copy()
        assert len(df) == 559, f"Expected 559 labeled H3K4me3 rows, got {len(df)}"
        df["cancer_status"] = df["cancer_status"].astype(int)
        assert df.groupby("patient_id")["cancer_status"].nunique().eq(1).all(), "Inconsistent label within donor"
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        feat_cols = [c for c in df.columns if c not in ("cancer_status", "patient_id")]
        arr = df[feat_cols].to_numpy(dtype=np.float32, copy=False)
        keep_mask = np.nanmin(arr, axis=0) != np.nanmax(arr, axis=0)
        drop_const = [c for c, keep in zip(feat_cols, keep_mask, strict=True) if not keep]
        if drop_const:
            df = df.drop(columns=drop_const)
        df = decode(df, {"cancer_status": BINARY_MAP})
        df["patient_id"] = df["patient_id"].astype("string")
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        mark_tbl = pd.crosstab(
            raw_df["histone_mark"],
            raw_df["cancer_status"].fillna(-1).astype(int),
            margins=True,
        )
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw_df),
                    int((raw_df["histone_mark"] == "H3K4me3").sum()),
                    19,
                    len(df),
                    int(df["patient_id"].nunique()),
                    len(df.columns) - 2,
                ]
            },
            index=pd.Index(
                [
                    "raw cfChIP rows (3 marks)",
                    "H3K4me3 rows",
                    "post_BMT missing-target rows dropped",
                    "analytic H3K4me3 rows",
                    "unique donors (`patient_id`)",
                    "non-constant genomic bins",
                ],
                name="item",
            ),
        )
        return [
            Decision(
                title="Restricted strictly to H3K4me3 antibody and dropped 19 unlabeled post_BMT rows",
                why=(
                    "Mixing H3K4me3 (91.8% pos), H3K27ac (97.1% pos), and PanH3ac (84.8% pos) creates antibody-class "
                    "confounding (LEAK-14). Restricting to H3K4me3 removes antibody heterogeneity while retaining 437 "
                    "donors (40 healthy); 19 post_BMT rows lack `cancer_status` (CLEAN-15)."
                ),
                evidence=mark_tbl,
            ),
            Decision(
                title="Donor-grouped split and zero-variance bin removal",
                why="Blocks repeat plasma draws per patient (LEAK-17, SPLIT-24) and drops constant bins (CLEAN-5).",
                evidence=summary,
            ),
        ]
