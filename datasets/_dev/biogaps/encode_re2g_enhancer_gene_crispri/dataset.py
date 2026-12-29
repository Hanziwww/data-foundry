"""Curated dataset definition for `encode_re2g_enhancer_gene_crispri` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CH1_ENCSR998YDI"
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
CONSTANT_WHEN_NONNULL_DROP = (
    "re2g_is_self_promoter",
    "abc_target_gene_is_expressed",
)
DUPLICATE_FEATURE_DROP = (
    "promoter_is_ubiquitous_uniform",
    "re2g_element_overlap_flag",
    "re2g_normalized_dnase_prom",
    "re2g_3d_contact",
    "re2g_abc_score",
    "abc_activity_base",
)
BINARY_FLAG_FEATURES = (
    "measured_gene_ubiquitous_expressed",
    "h3k27ac_peak_overlap",
    "ctcf_peak_overlap",
    "h3k27me3_peak_overlap",
    "h3k4me1_peak_overlap",
    "promoter_p2_class",
    "abc_element_overlap_flag",
    "re2g_ubiquitous_expressed_gene",
)
CATEGORICAL_FEATURES = ("element_chromatin_category", "re2g_element_class", *BINARY_FLAG_FEATURES)


class EncodeRe2gEnhancerGeneCrispri(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate non-coding enhancer element regulate a nearby target gene in K562 cells under "
            "CRISPRi perturbation?"
        ),
        use_case=(
            "A functional-genomics team ranks candidate enhancer-gene pairs on unseen chromosomes using K562 "
            "chromatin, 3D-contact, and genomic-distance tracks to prioritize experimental CRISPRi validation "
            "and GWAS target-gene nomination."
        ),
        row=(
            "One CRISPRi-tested enhancer-gene pair in K562 cells from the harmonized ENCODE-rE2G training "
            "compendium (10,356 pairs across 23 chromosomes, 2,113 genes, and 3,941 elements)."
        ),
        predicted=(
            "Whether CRISPRi perturbation of the enhancer significantly reduced expression of the paired "
            "target gene (`Yes`, 4.55%) versus no validated regulatory effect (`No`, 95.45%)."
        ),
        known=(
            "40 K562 baseline epigenomic, 3D-chromatin-contact, genomic-distance, promoter-activity, and "
            "unsupervised Activity-by-Contact features joined before perturbation; no CRISPRi screen readouts "
            "are included."
        ),
        split=(
            "Grouped by chromosome (`chrom`, 23 chromosomes across 3 repeats of 3 folds), holding out whole "
            "chromosomes so neither enhancer elements nor target genes straddle train and test."
        ),
        changes=(
            "Dropped 12 identifier, coordinate, and screen-metadata columns, 2 constant-when-nonnull columns, "
            "and 6 exact duplicate feature columns; decoded binary `label` to `No`/`Yes` and kept natural "
            "unmapped-element missingness."
        ),
        fit="approximate",
        fit_reason=(
            "All pairs come from K562 leukemia cells harmonized across three screens with varying detection "
            "power (Gasperini 2019, Nasser 2021, Schraivogel 2020), so cross-cell-type transfer and "
            "underpowered false negatives remain outside this single-cell-type benchmark."
        ),
    )

    unique_name = "encode_re2g_enhancer_gene_crispri"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.encodeproject.org/annotations/ENCSR998YDI/",
            license="ENCODE Open Data (unrestricted public release)",
            year="2023",
            bibtex="""
                @article{gschwind2023encode,
                  title={An encyclopedia of enhancer-gene regulatory interactions in the human genome},
                  author={Gschwind, Andreas R and Mualim, Kristy S and Karbalayghareh, Alireza and others},
                  journal={bioRxiv},
                  year={2023},
                  doi={10.1101/2023.11.09.563812}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        regulatory enhancer-gene linking is a fixed biological property of K562 chromatin state with no calendar time
        dimension; the use case prioritizes enhancers on unscreened chromosomes, so whole chromosomes are held out.
        Cross-cell-type transfer is untested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_encsr998ydi_enhancer_gene.parquet`, 1.36 MB, SHA-256
        `e650a19fbedc...`), integrating ENCODE annotation ENCSR998YDI (`ENCFF968BZL.tsv`) with K562 epigenomic,
        Hi-C, and ABC/rE2G tracks. Link zero-copy into `local-data-warehouse/encode_re2g_enhancer_gene_crispri/`
        via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_ENCSR998YDI` (10,356 K562 enhancer-gene pairs x 48 raw chromatin/ABC/rE2G
        features + 13 metadata columns + binary `label`, 471 positives = 4.55%, 23 chromosomes all containing
        positives).

        - Prediction point: baseline K562 epigenomic tracks (DNase/DHS, H3K27ac, H3K4me1, H3K27me3, CTCF, Hi-C
          contact, TSS distance) are measured prior to CRISPRi perturbation; CRISPRi screen readouts (`EffectSize`,
          `pValue`, `Significant`) are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (9,885) and `Yes` (471; 4.55% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id` (3 constituent screens
          with differing positive rates: Gasperini2019 6.79%, Nasser2021 2.35%, Schraivogel2020 1.76%), `reference`,
          `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id` (LEAK-33).
        - Dropped 2 constant-when-nonnull columns (`CLEAN-5`): `re2g_is_self_promoter` (always 0.0 when non-null,
          752 NaNs) and `abc_target_gene_is_expressed` (always 1.0 when non-null, 752 NaNs), which otherwise act as
          redundant missingness indicators for the unmapped rE2G/ABC block.
        - Dropped 6 exact duplicate feature columns (`CLEAN-5`): `promoter_is_ubiquitous_uniform` (identical to
          `measured_gene_ubiquitous_expressed`), `re2g_element_overlap_flag` (`abc_element_overlap_flag`),
          `re2g_normalized_dnase_prom` (`abc_normalized_dhs_prom`), `re2g_3d_contact`
          (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score` (`abc_score`), and `abc_activity_base`
          (`abc_normalized_dhs`), leaving 40 non-redundant features.
        - Missing values: 752 rows (7.26%) lack rE2G/ABC element overlap (`re2g_element_class == "no_overlap"`),
          creating natural missingness across the rE2G/ABC feature block; kept un-imputed (`CLEAN-2`).
        - Note: the Gasperini2019 subset (5,299 rows) overlaps physical BED intervals with the larger standalone
          `gasperini_2019_k562_crispri_e2g` at-scale screen (78,378 rows); documented for portfolio selection
          (`PROV-6`).
    """
    splits_comment = """
        Whole chromosomes (`chrom`, 23 groups, all with positives) are held out so neither shared candidate
        enhancers (3,941) nor shared target genes (2,113) cross train/test folds (leaf `L-EXP.kind`, matching
        ENCODE-rE2G's chromosome-held-out evaluation protocol). `chr19` holds 2,260 rows (21.82%), reflecting dense
        K562 gene/screen coverage on chromosome 19.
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
            "One group is one human chromosome (`chrom`, 23 chromosomes in K562). Holding out whole chromosomes "
            "prevents shared cis enhancers and target genes from leaking across folds and matches the ENCODE-rE2G "
            "benchmark's locus-disjoint evaluation of unseen genomic regions."
        ),
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "Baseline chromatin annotation `element_chromatin_category == 'No H3K27ac'` (984 rows, 99.8% No vs "
            "95.5% overall) reflects genuine enhancer biology (elements lacking active H3K27ac histone marks rarely "
            "regulate genes), measured strictly before CRISPRi perturbation."
        ),
        "groups_test_groups_few": (
            "23 human chromosomes yield 5-9 unseen chromosomes per test fold; `probe group` confirms an IID-vs-"
            "grouped gap of +0.016 and strong cross-chromosome signal across all model families (linear 0.950, "
            "LightGBM 0.943, RF 0.940 ROC AUC; linear AUPRC 0.708 vs dummy 0.045 on 100% of splits)."
        ),
        "groups_largest_share_high": (
            "`chr19` holds 21.8% of rows (2,260/10,356) because human chromosome 19 is highly gene-dense and "
            "heavily covered by K562 CRISPRi screens; it is a real chromosome group, not a catch-all bucket."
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
        screen_tbl = raw_df.groupby("screen_id")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        chrom_tbl = raw_df.groupby("chrom")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Dropped screen metadata, constants, and 6 duplicate feature columns",
                why=(
                    "`screen_id` carries a 3.9x positive-rate shift across constituent K562 screens (LEAK-33), "
                    "2 columns are constant whenever non-null (CLEAN-5), and 6 rE2G/ABC pairs are exact copies "
                    "(CLEAN-5)."
                ),
                evidence=screen_tbl,
            ),
            Decision(
                title="Grouped by chromosome across all 23 positive chromosomes",
                why=(
                    "Holding out whole chromosomes prevents bipartite enhancer/gene overlap across folds; "
                    "`chr19` holds 21.8% of rows due to dense K562 screen coverage."
                ),
                evidence=chrom_tbl.sort_values("rows", ascending=False, kind="stable").head(10),
            ),
        ]
