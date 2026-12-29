"""Curated dataset definition for `igvf_gersbach_mhc_crispri_e2g` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "CH1_IGVF_GERSBACH_MHC_MULTICELL"
BINARY_MAP = {0: "No", 1: "Yes"}
METADATA_DROP = (
    "pair_id",
    "dataset_id",
    "cell_type",
    "screen_id",
    "reference",
    "chrom",
    "chromStart",
    "chromEnd",
    "startTSS",
    "endTSS",
    "element_id",
    "gene_ensembl_id",
)
CONSTANT_WHEN_NONNULL_DROP = ("abc_target_gene_is_expressed",)
DUPLICATE_FEATURE_DROP = (
    "re2g_element_overlap_flag",
    "re2g_normalized_dnase_prom",
    "abc_target_gene_promoter_activity_quantile",
    "re2g_3d_contact",
    "re2g_abc_score",
    "abc_activity_base",
)
BINARY_FLAG_FEATURES = (
    "is_upstream_of_tss",
    "promoter_p2_class",
    "promoter_is_ubiquitous_uniform",
    "abc_element_overlap_flag",
    "re2g_is_self_promoter",
    "re2g_ubiquitous_expressed_gene",
)
CATEGORICAL_FEATURES = ("re2g_element_class", *BINARY_FLAG_FEATURES)


class IgvfGersbachMhcCrispriE2g(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate cis element in the chr6 MHC locus regulate a paired target gene across K562, "
            "WTC11, and WTC11 neural stem cells?"
        ),
        use_case=(
            "An immunogenetics researcher ranks enhancer-gene links within the dense human chr6 MHC locus "
            "using lineage-matched chromatin and 3D-contact tracks to prioritize causal autoimmune-GWAS target "
            "genes for CRISPRi validation."
        ),
        row=(
            "One CRISPRi-tested enhancer-gene-lineage observation from the IGVF Gersbach Lab MHC Perturb-seq "
            "screen (57,343 pairs across 3 cell lineages, 70 MHC genes, and 581 cis elements on chr6)."
        ),
        predicted=(
            "Whether CRISPRi perturbation produced a significant regulatory effect on the target gene (`Yes`, "
            "0.47%) versus no confirmed effect (`No`, 99.53%)."
        ),
        known=(
            "28 lineage-matched genomic-distance, promoter, 3D-contact, and ABC/rE2G epigenomic features "
            "collected prior to perturbation; all CRISPRi readouts, coordinates, and lineage identifiers are "
            "withheld."
        ),
        split=(
            "Grouped by target gene (`gene_id`, 70 genes across 1 repeat of 3 folds), holding out whole MHC "
            "genes; shared chr6 enhancer elements still recur across genes inside the single locus."
        ),
        changes=(
            "Grouped on `gene_id` because all rows lie on `chr6`; dropped 12 identifier, coordinate, and "
            "lineage columns, 1 constant-when-nonnull column, and 6 exact duplicate feature columns; decoded "
            "`label` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "All 57,343 pairs reside in one hyper-dense chr6 MHC locus with 0.47% positives and 47.1% unmapped "
            "rE2G/ABC rows, so gene-blocked splits still share the 581 perturbed elements across folds and "
            "cannot test generalization to other chromosomes."
        ),
    )

    unique_name = "igvf_gersbach_mhc_crispri_e2g"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://data.igvf.org/analysis-sets/IGVFDS7132YVKO/",
            license="CC BY 4.0",
            year="2025",
            bibtex="""
                @misc{igvf2025gersbachmhc,
                  title={IGVF Gersbach Lab 3-Lineage MHC Locus CRISPRi Perturb-seq Screen (IGVFDS7132YVKO)},
                  author={{Gersbach Lab} and {IGVF Consortium}},
                  year={2025},
                  howpublished={IGVF Data Portal, CC BY 4.0},
                  url={https://data.igvf.org/analysis-sets/IGVFDS7132YVKO/}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        MHC enhancer-gene regulation is an experimental perturbation property with no time axis; whole target genes
        (`gene_id`, 70 genes) are held out within the single chr6 MHC locus. Generalization to unseen chromosomes,
        unseen enhancers, or new cell lineages is untested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_igvf_gersbach_mhc_multicell_enhancer_gene.parquet`, 2.26 MB,
        SHA-256 `8560b3d6f0fc...`), combining IGVF analysis set IGVFDS7132YVKO (`IGVFFI4093WUVB`, `IGVFFI9490RJAU`,
        `IGVFFI4766SRSA`) with lineage-matched ABC/rE2G tracks. Link zero-copy into
        `local-data-warehouse/igvf_gersbach_mhc_crispri_e2g/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_IGVF_GERSBACH_MHC_MULTICELL` (57,343 enhancer-gene-lineage pairs x 35 raw
        features + 13 metadata columns + binary `label`, 272 positives = 0.47%, single chromosome `chr6`, 70 MHC
        genes, 581 perturbed elements, 3 lineages: K562 0.18% pos, WTC11 0.72% pos, WTC11-NSC 0.50% pos).

        - Prediction point: lineage-matched chromatin and 3D-contact tracks are observed prior to CRISPRi
          perturbation; CRISPRi effect sizes and p-values are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (57,071) and `Yes` (272; 0.47% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`, `chrom`
          (constant `chr6`), `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_ensembl_id`
          (LEAK-33).
        - Dropped 1 constant-when-nonnull column (`CLEAN-5`): `abc_target_gene_is_expressed` (always 1.0 when
          present, 26,989 NaNs).
        - Dropped 6 exact duplicate feature columns (`CLEAN-5`): `re2g_element_overlap_flag`
          (`abc_element_overlap_flag`), `re2g_normalized_dnase_prom` and
          `abc_target_gene_promoter_activity_quantile` (both identical to `abc_normalized_dhs_prom`),
          `re2g_3d_contact` (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score` (`abc_score`), and
          `abc_activity_base` (`abc_normalized_dhs`), leaving 28 clean features.
        - Missingness & duplicate rows (Anomaly): 26,989 rows (47.07%) lack rE2G/ABC overlap
          (`re2g_element_class == "no_overlap"`), leaving all lineage-specific epigenomic features NaN (`CLEAN-2`).
          Because the same `(element_id, gene_id)` pair is assayed in up to 3 lineages and `cell_type` is excluded,
          unmapped pairs share identical genomic-distance/promoter vectors across lineages, producing 11,702
          duplicate feature rows (20.41%) and 66 conflicting labels (0.12%) where regulation is lineage-specific.
          All 57,343 experimental observations are retained as genuine multi-lineage measurements, and all copies
          of a given gene stay strictly within the same `gene_id` fold (zero cross-fold feature copies).
        - Bipartite grouping caveat: because all rows lie in one dense chr6 MHC locus, grouping on `gene_id` (70
          genes, 58 with positives) prevents target-gene leakage but still allows the 581 cis elements to recur
          across train and test genes; surfaced explicitly in the curation record review.
    """
    splits_comment = """
        Grouped by `gene_id` (70 MHC genes, 58 with positives, max gene share 2.17% on `CCHCR1`) because all rows
        sit on `chr6` and only 3 cell lineages exist (leaf `L-EXP.kind`). Every test fold holds 23-24 unseen genes
        and >=66 positives, with all 3 lineage observations of a gene on the same side. Note that the 581
        perturbed MHC elements remain shared across genes in train and test (bipartite single-locus caveat).
    """

    target = "label"
    problem_type = "binary_classification"
    metric = Metric.source(
        "average_precision",
        original="AUPRC (area under the precision-recall curve)",
        reference="https://doi.org/10.1038/s41586-026-10781-4",
    )
    grouping = Grouping(
        on="gene_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one MHC target gene (`gene_id`, 70 genes on chr6 across 3 cell lineages). Holding out "
            "whole target genes keeps all multi-lineage pairs of a gene together; however, the 581 perturbed MHC "
            "elements are tested against many genes and still recur across train and test folds."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "All 11,636 exact duplicate rows (20.3%) arise from unmapped (`re2g_element_class == 'no_overlap'`) "
            "enhancer-gene pairs tested across 2-3 cell lineages after dropping `cell_type`; `probe leak` verifies "
            "0.0% cross-fold exact copies across all 172,029 test rows under `gene_id` grouping."
        ),
        "dataset_pure_feature_value": (
            "At 0.47% overall positive rate (99.53% No), routine feature strata exceed 99.5% No purely due to "
            "class imbalance rather than leakage (`probe leak` missingness AUC 0.541; linear AUPRC 0.194 vs dummy "
            "0.005 on 100% of splits)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        to_drop = list(METADATA_DROP) + list(CONSTANT_WHEN_NONNULL_DROP) + list(DUPLICATE_FEATURE_DROP)
        df = df.drop(columns=[c for c in to_drop if c in df.columns])
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["gene_id"] = df["gene_id"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        cell_tbl = raw_df.groupby("cell_type")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        overlap_tbl = raw_df.groupby("re2g_element_class")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Grouped by gene_id within single chr6 MHC locus",
                why=(
                    "Only 1 chromosome (`chr6`) and 3 lineages exist; grouping on 70 target genes yields >=66 "
                    "positives per test fold and zero cross-fold copies, while documenting the shared-element "
                    "bipartite caveat."
                ),
                evidence=cell_tbl,
            ),
            Decision(
                title="Preserved 47.1% natural no_overlap missingness and multi-lineage observations",
                why=(
                    "100% of duplicate feature rows arise from unmapped (`no_overlap`) pairs assayed across 2-3 "
                    "cell lineages with `cell_type` dropped; all rows stay within their `gene_id` group."
                ),
                evidence=overlap_tbl,
            ),
        ]
