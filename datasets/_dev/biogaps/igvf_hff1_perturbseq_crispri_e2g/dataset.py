"""Curated dataset definition for `igvf_hff1_perturbseq_crispri_e2g` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CH1_IGVF_HFF1_PERTURBSEQ_2025"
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
    "re2g_ubiquitous_expressed_gene",
)
CATEGORICAL_FEATURES = ("re2g_element_class", *BINARY_FLAG_FEATURES)


class IgvfHff1PerturbseqCrispriE2g(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate non-coding element regulate a nearby target gene in human foreskin fibroblasts "
            "(HFF-1) under CRISPRi Perturb-seq?"
        ),
        use_case=(
            "A functional-genomics team prioritizes candidate regulatory enhancer-gene links on unseen "
            "chromosomes in primary fibroblasts from baseline chromatin and Hi-C features before CRISPRi "
            "Perturb-seq screening."
        ),
        row=(
            "One CRISPRi Perturb-seq tested enhancer-gene pair in HFF-1 fibroblasts from the IGVF Gersbach "
            "Lab screen (1,506 pairs across 22 chromosomes, 1,259 genes, and 94 perturbed elements)."
        ),
        predicted=(
            "Whether CRISPRi perturbation confirmed a significant cis regulatory link (`Yes`, 2.12%) versus "
            "no confirmed effect (`No`, 97.88%)."
        ),
        known=(
            "27 baseline fibroblast genomic-distance, promoter, 3D-contact, and ABC/rE2G epigenomic features "
            "measured prior to perturbation; all CRISPRi readouts and genomic coordinates are excluded."
        ),
        split=(
            "Grouped by chromosome (`chrom`, 22 chromosomes across 10 repeats of 3 folds), holding out whole "
            "chromosomes so neither elements nor target genes cross train and test."
        ),
        changes=(
            "Dropped 12 identifier and coordinate columns, 2 constant-when-nonnull columns, and 6 exact "
            "duplicate feature columns; decoded `label` to `No`/`Yes` and preserved 23.7% natural unmapped "
            "missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Only 32 positive pairs occur across 94 perturbed elements and 12 positive chromosomes in a single "
            "fibroblast line, making individual chromosome-blocked test folds small in positive count and "
            "leaving cross-tissue transfer untested."
        ),
    )

    unique_name = "igvf_hff1_perturbseq_crispri_e2g"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://data.igvf.org/analysis-sets/IGVFDS3405NGXF/",
            license="CC BY 4.0",
            year="2025",
            bibtex="""
                @misc{igvf2025gersbachhff1,
                  title={IGVF Gersbach Lab Human Foreskin Fibroblast (HFF-1) CRISPRi Perturb-seq Screen (IGVFDS3405NGXF)},
                  author={{Gersbach Lab} and {IGVF Consortium}},
                  year={2025},
                  howpublished={IGVF Data Portal, CC BY 4.0},
                  url={https://data.igvf.org/analysis-sets/IGVFDS3405NGXF/}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        fibroblast enhancer-gene regulation is an experimental chromatin property with no time axis; whole
        chromosomes are held out to evaluate generalization to unseen genomic loci. Cross-cell-type transfer is
        untested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_igvf_hff1_perturbseq_2025_enhancer_gene.parquet`, 0.21 MB, SHA-256
        `be39d03dbc27...`), joining IGVF analysis set IGVFDS3405NGXF (`IGVFFI6296RCJK.tsv.gz`) with HFF-1 ABC/rE2G
        tracks. Link zero-copy into `local-data-warehouse/igvf_hff1_perturbseq_crispri_e2g/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_IGVF_HFF1_PERTURBSEQ_2025` (1,506 HFF-1 fibroblast enhancer-gene pairs x
        35 raw features + 13 metadata columns + binary `label`, 32 positives = 2.12%, 22 chromosomes [12 with
        positives], 1,259 genes, 94 perturbed elements).

        - Prediction point: baseline fibroblast chromatin and 3D-contact features are measured prior to Perturb-seq;
          CRISPRi effect sizes and p-values are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (1,474) and `Yes` (32; 2.12% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`,
          `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id` (LEAK-33).
        - Dropped 2 constant-when-nonnull columns (`CLEAN-5`): `re2g_is_self_promoter` (always 0.0 when non-null,
          357 NaNs) and `abc_target_gene_is_expressed` (always 1.0 when non-null, 357 NaNs).
        - Dropped 6 exact duplicate feature columns (`CLEAN-5`): `re2g_element_overlap_flag`
          (`abc_element_overlap_flag`), `re2g_normalized_dnase_prom` and
          `abc_target_gene_promoter_activity_quantile` (both identical to `abc_normalized_dhs_prom`),
          `re2g_3d_contact` (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score` (`abc_score`), and
          `abc_activity_base` (`abc_normalized_dhs`), leaving 27 clean features.
        - Missing values: 357 rows (23.71%) lack ABC/rE2G element overlap (`re2g_element_class == "no_overlap"`);
          kept un-imputed (`CLEAN-2`).
        - Minority resolution caveat: 32 positives sit on 12 of 22 chromosomes (mean ~10.7 positives/test fold,
          minimum 2 on one imbalanced chromosome partition); surfaced explicitly in the curation record review
          (`BIO-TP5`).
    """
    splits_comment = """
        Whole chromosomes (`chrom`, 22 chromosomes, 12 with positives, max share 15.0% on `chr22`) are held out so
        neither elements nor genes cross train/test folds (leaf `L-EXP.kind`). Because 32 total positives are
        concentrated on 12 chromosomes, mean test-fold positives are ~10.7 while individual folds can dip to 2
        positives; surfaced as an open `BIO-TP5` review item.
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
            "One group is one human chromosome (`chrom`, 22 chromosomes in HFF-1 fibroblasts). Holding out whole "
            "chromosomes prevents shared perturbed enhancers and target genes from leaking across folds."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "22 chromosomes yield 6-8 unseen chromosomes per test fold; `probe group` confirms a large IID-vs-"
            "grouped gap of +0.097 (proving chromosome blocking is essential) and strong cross-chromosome signal "
            "(RF 0.830, LightGBM 0.811, linear 0.758 ROC AUC; RF AUPRC 0.252 vs dummy 0.020 on 100% of 30 splits)."
        ),
        "splits_test_minority_few": (
            "13 of 30 chromosome-blocked test folds hold fewer than 10 positives (minimum 2 across 32 total "
            "positives on 12 chromosomes in this primary fibroblast Perturb-seq screen); accepted provisionally "
            "with RF/LightGBM beating dummy on 100% of splits and surfaced as an open BIO-TP5 review issue."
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
        overlap_tbl = raw_df.groupby("re2g_element_class")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        chrom_tbl = raw_df.groupby("chrom")["label"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Retained natural unmapped missingness and dropped 6 duplicates + 2 constants",
                why=(
                    "23.7% of HFF-1 pairs lack ABC/rE2G element overlap (`CLEAN-2`), 2 non-null flags are constant "
                    "(`CLEAN-5`), and 6 rE2G/ABC pairs are exact duplicates (`CLEAN-5`)."
                ),
                evidence=overlap_tbl,
            ),
            Decision(
                title="Chromosome-blocked grouping across 22 chromosomes (32 positives on 12 chromosomes)",
                why=(
                    "Whole-chromosome blocking prevents element/gene leakage; tight minority count (32 total "
                    "positives across 12 chromosomes) is surfaced for human curator review."
                ),
                evidence=chrom_tbl.sort_values("positives", ascending=False, kind="stable").head(12),
            ),
        ]
