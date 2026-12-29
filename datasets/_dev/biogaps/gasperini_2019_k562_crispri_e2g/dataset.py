"""Curated dataset definition for `gasperini_2019_k562_crispri_e2g` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CH1_GASPERINI_2019_K562"
BINARY_MAP = {0: "No", 1: "Yes"}
METADATA_DROP = (
    "pair_id",
    "dataset_id",
    "cell_type",
    "screen_id",
    "reference",
    "chromStart",
    "chromEnd",
    "startTSS",
    "endTSS",
    "element_id",
    "gene_id",
    "gene_ensembl_id",
)
CONSTANT_WHEN_NONNULL_DROP = ("abc_target_gene_is_expressed",)
DUPLICATE_FEATURE_DROP = (
    "re2g_element_overlap_flag",
    "re2g_normalized_dnase_prom",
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


class Gasperini2019K562CrispriE2g(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate cis enhancer regulate a target gene within 1 Mb in the Gasperini 2019 at-scale "
            "K562 CRISPRi Perturb-seq screen?"
        ),
        use_case=(
            "A regulatory-genomics team ranks candidate enhancer-gene pairs across unseen chromosomes using "
            "baseline K562 chromatin, 3D-contact, and distance features to prioritize CRISPRi validation and "
            "nominate causal GWAS target genes."
        ),
        row=(
            "One CRISPRi-tested cis enhancer-gene pair from the Gasperini et al. (2019) at-scale K562 "
            "Perturb-seq screen (78,378 pairs spanning 23 chromosomes, 10,494 genes, and 5,720 elements)."
        ),
        predicted=(
            "Whether CRISPRi perturbation confirmed a significant cis regulatory link (`Yes`, 0.85%) versus "
            "no detected effect (`No`, 99.15%)."
        ),
        known=(
            "29 baseline K562 genomic-distance, promoter-class, 3D-contact, and Activity-by-Contact / rE2G "
            "epigenomic features joined prior to perturbation; all CRISPRi screen readouts are absent."
        ),
        split=(
            "Grouped by chromosome (`chrom`, 23 chromosomes across 1 repeat of 3 folds), ensuring neither "
            "shared enhancers nor shared target genes cross train and test folds."
        ),
        changes=(
            "Dropped 12 identifier and coordinate columns, 1 constant-when-nonnull column, and 5 exact "
            "duplicate feature columns; decoded `label` to `No`/`Yes` and preserved natural 14.2% unmapped "
            "rE2G/ABC missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Measurements come from a single K562 leukemia cell line with candidate enhancers pre-selected "
            "for open chromatin and H3K27ac marks, and single-cell Perturb-seq power varies by gene "
            "expression level."
        ),
    )

    unique_name = "gasperini_2019_k562_crispri_e2g"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1016/j.cell.2018.11.029",
            license="GEO Open Access (GSE120861)",
            year="2019",
            bibtex="""
                @article{gasperini2019genome,
                  title={A Genome-wide Framework for Mapping Gene Regulation via Cellular Genetic Screens},
                  author={Gasperini, Molly and Hill, Andrew J and McFaline-Figueroa, Jos{\'e} L and Martin, Beth
                          and Kim, Seungsoo and Zhang, Melissa D and Jackson, Dana and Leith, Anh and Schreiber, Jacob
                          and Noble, William S and Trapnell, Cole and Ahituv, Nadav and Shendure, Jay},
                  journal={Cell},
                  volume={176},
                  number={1-2},
                  pages={377--390.e19},
                  year={2019},
                  doi={10.1016/j.cell.2018.11.029}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        cis enhancer-gene regulation in K562 is a timeless experimental property with no calendar axis; the task
        generalizes to unseen chromosomes, so whole chromosomes are held out. Cross-cell-type transfer is untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_gasperini_2019_k562_enhancer_gene.parquet`, 5.80 MB, SHA-256
        `7fa63d0dafae...`), joining GEO GSE120861 (`GSE120861_all_deg_results.at_scale.txt.gz`) with K562
        ABC/rE2G epigenomic features. Link zero-copy into `local-data-warehouse/gasperini_2019_k562_crispri_e2g/`
        via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_GASPERINI_2019_K562` (78,378 K562 cis enhancer-gene pairs x 35 raw
        features + 13 metadata columns + binary `label`, 670 positives = 0.85%, 23 chromosomes all containing
        positives).

        - Prediction point: baseline K562 chromatin, promoter, and 3D-contact tracks are observed prior to Perturb-seq
          CRISPRi screening; perturbation effect sizes and p-values are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (77,708) and `Yes` (670; 0.85% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`,
          `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id` (LEAK-33).
        - Dropped 1 constant-when-nonnull column (`CLEAN-5`): `abc_target_gene_is_expressed` (always 1.0 when
          present, 11,146 NaNs). `re2g_is_self_promoter` varies (both 0.0 and 1.0) and is retained.
        - Dropped 5 exact duplicate feature columns (`CLEAN-5`): `re2g_element_overlap_flag`
          (`abc_element_overlap_flag`), `re2g_normalized_dnase_prom` (`abc_normalized_dhs_prom`), `re2g_3d_contact`
          (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score` (`abc_score`), and `abc_activity_base`
          (`abc_normalized_dhs`), leaving 29 clean features.
        - Missing values: 11,146 rows (14.22%) lack rE2G/ABC overlap (`re2g_element_class == "no_overlap"`) and
          2,491 rows (3.18%) lack promoter annotations; kept un-imputed (`CLEAN-2`).
        - Duplicate feature rows: 40 distinct `(element_id, gene_id)` pairs share identical feature vectors (0.05%,
          0 conflicting labels); retained as genuine biological pairs.
        - Note: overlaps BED intervals with the 5,299-row Gasperini2019 subset inside
          `encode_re2g_enhancer_gene_crispri` (`PROV-6`); this table is the full 78,378-pair at-scale screen.
    """
    splits_comment = """
        Whole chromosomes (`chrom`, 23 chromosomes, all containing positives, max chromosome share 12.6% on `chr1`)
        are held out so neither the 5,720 candidate enhancers nor the 10,494 target genes cross train/test folds
        (leaf `L-EXP.kind`).
    """

    target = "label"
    problem_type = "binary_classification"
    metric = Metric.source(
        "average_precision",
        original="AUPRC (area under the precision-recall curve)",
        reference="https://doi.org/10.1038/s41586-026-10781-4",
    )
    grouping = Grouping(
        on="chrom",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one human chromosome (`chrom`, 23 chromosomes). Holding out whole chromosomes isolates "
            "all cis enhancer elements and target genes on each chromosome from the training set."
        ),
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "At 0.85% overall positive rate (99.15% No), baseline unmapped/inactive chromatin strata reach >=99.6% "
            "No by biological rarity rather than post-outcome leakage (`probe leak` missingness AUC 0.538)."
        ),
        "groups_test_groups_few": (
            "23 human chromosomes yield 7-8 unseen chromosomes per test fold; `probe group` confirms an IID-vs-"
            "grouped gap of +0.011 and strong cross-chromosome signal (linear 0.866, LightGBM 0.860, RF 0.850 ROC "
            "AUC; linear AUPRC 0.156 vs dummy 0.009, beating dummy on 100% of splits)."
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
        df["chrom"] = df["chrom"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        chrom_tbl = raw_df.groupby("chrom")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        overlap_tbl = raw_df.groupby("re2g_element_class")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Retained natural unmapped-element missingness and dropped 5 duplicate columns",
                why=(
                    "14.2% of pairs lack ABC/rE2G overlap (`no_overlap`) with natural NaNs kept un-imputed "
                    "(CLEAN-2); 5 exact duplicate rE2G/ABC pairs and 1 constant-when-nonnull flag are dropped."
                ),
                evidence=overlap_tbl,
            ),
            Decision(
                title="Chromosome-blocked grouping across all 23 chromosomes",
                why="Every chromosome holds positives (219+ positives per test fold), cleanly isolating cis loci.",
                evidence=chrom_tbl.sort_values("rows", ascending=False, kind="stable").head(10),
            ),
        ]
