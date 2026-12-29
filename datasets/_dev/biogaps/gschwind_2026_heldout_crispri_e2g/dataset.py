"""Curated dataset definition for `gschwind_2026_heldout_crispri_e2g` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CH1_GSCHWIND_2026"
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
    "promoter_is_ubiquitous_uniform",
    "re2g_element_overlap_flag",
    "re2g_normalized_dnase_prom",
    "abc_target_gene_promoter_activity_quantile",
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
    "re2g_is_self_promoter",
    "re2g_ubiquitous_expressed_gene",
)
CATEGORICAL_FEATURES = ("element_chromatin_category", "re2g_element_class", *BINARY_FLAG_FEATURES)


class Gschwind2026HeldoutCrispriE2g(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate non-coding element regulate a paired target gene across five human cell types in "
            "the ENCODE-rE2G held-out CRISPRi validation compendium?"
        ),
        use_case=(
            "A functional-genomics group prioritizes candidate enhancer-gene links across diverse human cell "
            "types from cell-type-matched epigenomic and 3D-contact tracks before targeted CRISPRi validation."
        ),
        row=(
            "One CRISPRi-tested enhancer-gene pair from the Gschwind et al. (2026) ENCODE-rE2G held-out "
            "compendium (4,378 pairs across 8 screens, 5 cell types, 22 chromosomes, and 535 genes)."
        ),
        predicted=(
            "Whether CRISPRi perturbation confirmed a significant regulatory effect (`Yes`, 4.34%) versus no "
            "confirmed effect (`No`, 95.66%)."
        ),
        known=(
            "40 cell-type-matched chromatin, histone-mark, CTCF, DHS, 3D-contact, genomic-distance, and "
            "ABC/rE2G features measured before perturbation; all screen readouts and study labels are excluded."
        ),
        split=(
            "Grouped by chromosome (`chrom`, 22 chromosomes across 3 repeats of 3 folds), ensuring disjoint "
            "genomic loci and target genes across train and test."
        ),
        changes=(
            "Dropped 12 identifier, coordinate, cell-type, and screen columns, 1 constant-when-nonnull column, "
            "and 7 exact duplicate feature columns; decoded `label` to `No`/`Yes` and kept natural unmapped "
            "missingness."
        ),
        fit="approximate",
        fit_reason=(
            "The 8 constituent screens mix unbiased TAP-seq screens (0.8%-1.0% positive) with targeted locus "
            "validations (up to 64%-100% positive), creating strong ascertainment heterogeneity across cell "
            "types and loci."
        ),
    )

    unique_name = "gschwind_2026_heldout_crispri_e2g"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41586-026-10781-4",
            license="CC BY 4.0",
            year="2026",
            bibtex="""
                @article{gschwind2026encode,
                  title={An encyclopedia of enhancer-gene regulatory interactions in the human genome},
                  author={Gschwind, Andreas R and Mualim, Kristy S and Karbalayghareh, Alireza and others},
                  journal={Nature},
                  year={2026},
                  doi={10.1038/s41586-026-10781-4}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        enhancer-gene regulation is an experimental chromatin property with no calendar axis; whole chromosomes are
        held out to evaluate generalization to unseen genomic loci across the five profiled cell types. Transfer to
        unseen cell types is not tested by the chromosome split.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_gschwind_2026_enhancer_gene.parquet`, 0.60 MB, SHA-256
        `e8ace762a9e2...`), from the Gschwind et al. (2026) ENCODE-rE2G held-out multi-cell-type CRISPRi
        validation compendium (`EngreitzLab/CRISPR_comparison`). Link zero-copy into
        `local-data-warehouse/gschwind_2026_heldout_crispri_e2g/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_GSCHWIND_2026` (4,378 CRISPRi enhancer-gene pairs x 48 raw features + 13
        metadata columns + binary `label`, 190 positives = 4.34%, spanning 5 cell types [GM12878, HCT116, Jurkat,
        K562, WTC11], 8 screens, 22 chromosomes [21 with positives], 535 genes, and 1,697 elements).

        - Prediction point: cell-type-matched baseline epigenomic and 3D-contact tracks are computed before CRISPRi
          perturbation; CRISPRi effect sizes and p-values are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (4,188) and `Yes` (190; 4.34% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`,
          `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id`. Dropping
          `screen_id` and `cell_type` is mandatory because positive rates vary 128-fold across screens
          (`WTC11_DC_TAP` 0.78%, `K562_DC_TAP` 0.96% vs `Klann` 63.6%, `Reilly` 100%; LEAK-33).
        - Dropped 1 constant-when-nonnull column (`CLEAN-5`): `abc_target_gene_is_expressed` (always 1.0 when
          present, 422 NaNs).
        - Dropped 7 exact duplicate feature columns (`CLEAN-5`): `promoter_is_ubiquitous_uniform`
          (`measured_gene_ubiquitous_expressed`), `re2g_element_overlap_flag` (`abc_element_overlap_flag`),
          `re2g_normalized_dnase_prom` and `abc_target_gene_promoter_activity_quantile` (both identical to
          `abc_normalized_dhs_prom`), `re2g_3d_contact` (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score`
          (`abc_score`), and `abc_activity_base` (`abc_normalized_dhs`), leaving 40 clean features.
        - Missing values: 422 rows (9.64%) lack rE2G/ABC overlap (`no_overlap`); kept un-imputed (`CLEAN-2`).
        - Note: 0 exact `(cell_type, element_id, gene_id)` overlaps with `encode_re2g_enhancer_gene_crispri`
          (`CH1_ENCSR998YDI`), serving as its held-out multi-cell-type companion benchmark.
    """
    splits_comment = """
        Whole chromosomes (`chrom`, 22 chromosomes, 21 with positives, max share 12.2% on `chr19`) are held out so
        cis loci and target genes never straddle folds (leaf `L-EXP.kind`). Grouping by the 5 cell types or 8
        screens is avoided because screen positive rates span 0.78% to 100% and leave too few balanced groups.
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
            "One group is one human chromosome (`chrom`, 22 chromosomes across 5 cell types). Holding out whole "
            "chromosomes prevents shared enhancers and target genes from crossing train/test folds."
        ),
    )
    accepted_check_warnings = {
        "dataset_pure_feature_value": (
            "Baseline repressive/inactive chromatin states (`No H3K27ac`, `CTCF element`, `H3K27me3 element`, "
            "`h3k27me3_peak_overlap='Yes'`) are 99.7%-100% No (vs 95.7% overall), reflecting real pre-perturbation "
            "epigenomic biology rather than outcome leakage."
        ),
        "groups_test_groups_few": (
            "22 human chromosomes yield 6-8 unseen chromosomes per test fold; `probe group` confirms an IID-vs-"
            "grouped gap of +0.021 and strong cross-chromosome signal (LightGBM 0.931, RF 0.925, linear 0.916 ROC "
            "AUC; LightGBM AUPRC 0.586 vs dummy 0.045, beating dummy on 100% of splits)."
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
        screen_tbl = raw_df.groupby(["cell_type", "screen_id"])["label"].agg(
            rows="count", positives="sum", pos_rate="mean"
        )
        chrom_tbl = raw_df.groupby("chrom")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Dropped screen and cell_type metadata to prevent ascertainment shortcuts",
                why=(
                    "Positive rates range from 0.78% (`WTC11_DC_TAP`) to 100% (`Reilly`) across the 8 screens; "
                    "`screen_id` and `cell_type` are dropped along with 7 exact duplicate features and 1 constant."
                ),
                evidence=screen_tbl,
            ),
            Decision(
                title="Chromosome-blocked grouping across 22 chromosomes",
                why="Every 3-fold test split receives >=24 positives across 7-8 unseen chromosomes.",
                evidence=chrom_tbl.sort_values("rows", ascending=False, kind="stable").head(10),
            ),
        ]
