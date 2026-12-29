"""Curated dataset definition for `igvf_hcasmc_tapseq_crispri_e2g` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "CH1_IGVF_HCASMC_TAPSEQ_2025"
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
    "element_length_bp",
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
    "abc_hic_pseudocount",
)
BINARY_FLAG_FEATURES = (
    "is_upstream_of_tss",
    "promoter_p2_class",
    "promoter_is_ubiquitous_uniform",
    "abc_element_overlap_flag",
    "re2g_ubiquitous_expressed_gene",
)
CATEGORICAL_FEATURES = ("re2g_element_class", *BINARY_FLAG_FEATURES)


class IgvfHcasmcTapseqCrispriE2g(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate cis element regulate a nearby target gene in human coronary artery smooth muscle "
            "cells (HCASMC-hTERT) under CRISPRi TAP-seq?"
        ),
        use_case=(
            "A cardiovascular-genetics team prioritizes candidate coronary-artery-disease GWAS enhancer-gene "
            "links on unseen chromosomes in vascular smooth muscle cells from baseline epigenomic tracks prior "
            "to targeted TAP-seq perturbation."
        ),
        row=(
            "One CRISPRi TAP-seq tested enhancer-gene pair in HCASMC-hTERT cells from the IGVF Quertermous Lab "
            "screen (1,637 pairs across 22 chromosomes, 401 genes, and 323 elements)."
        ),
        predicted=(
            "Whether CRISPRi perturbation confirmed a significant cis regulatory effect (`Yes`, 3.05%) versus "
            "no detected effect (`No`, 96.95%)."
        ),
        known=(
            "25 baseline vascular smooth muscle genomic-distance, promoter, 3D-contact, and ABC/rE2G features "
            "measured prior to perturbation; all CRISPRi readouts and genomic coordinates are excluded."
        ),
        split=(
            "Grouped by chromosome (`chrom`, 22 chromosomes across 10 repeats of 3 folds), holding out whole "
            "chromosomes so neither enhancer elements nor target genes cross folds."
        ),
        changes=(
            "Dropped 12 identifier and coordinate columns, 3 constant or constant-when-nonnull columns, and 7 "
            "exact duplicate feature columns; decoded `label` to `No`/`Yes` and kept 70.0% natural unmapped "
            "rE2G/ABC missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Although the screen tests vascular smooth muscle cells directly relevant to coronary artery "
            "disease loci, only 50 positive pairs occur across 14 chromosomes and 70% of pairs lack ABC/rE2G "
            "element overlap."
        ),
    )

    unique_name = "igvf_hcasmc_tapseq_crispri_e2g"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://data.igvf.org/analysis-sets/IGVFDS8572NQGC/",
            license="CC BY 4.0",
            year="2025",
            bibtex="""
                @misc{igvf2025quertermoushcasmc,
                  title={IGVF Quertermous Lab Coronary Artery Smooth Muscle (HCASMC-hTERT) CRISPRi TAP-seq Screen (IGVFDS8572NQGC)},
                  author={{Quertermous Lab} and {IGVF Consortium}},
                  year={2025},
                  howpublished={IGVF Data Portal, CC BY 4.0},
                  url={https://data.igvf.org/analysis-sets/IGVFDS8572NQGC/}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        vascular smooth muscle enhancer-gene linking is an experimental chromatin property with no time axis; whole
        chromosomes are held out to test generalization to unseen CAD loci. Transfer to other cell types is untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`ch1_igvf_hcasmc_tapseq_2025_enhancer_gene.parquet`, 0.16 MB, SHA-256
        `4f9fa1b62319...`), joining IGVF analysis set IGVFDS8572NQGC (`IGVFFI1168JUYR.tsv.gz`) with HCASMC
        ABC/rE2G tracks. Link zero-copy into `local-data-warehouse/igvf_hcasmc_tapseq_crispri_e2g/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `CH1_IGVF_HCASMC_TAPSEQ_2025` (1,637 HCASMC-hTERT enhancer-gene pairs x 35 raw
        features + 13 metadata columns + binary `label`, 50 positives = 3.05%, 22 chromosomes [14 with positives],
        401 genes, 323 elements).

        - Prediction point: baseline vascular smooth muscle epigenomic and 3D-contact features are observed prior to
          CRISPRi TAP-seq; perturbation effect sizes and p-values are strictly absent (LEAK-10).
        - Target: `label` decoded from `{0, 1}` to `No` (1,587) and `Yes` (50; 3.05% positive).
        - Dropped metadata/IDs/coordinates: `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`,
          `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id` (LEAK-33).
        - Dropped 3 constant / constant-when-nonnull columns (`CLEAN-5`): `element_length_bp` (constant 300 bp
          targeted window), `re2g_is_self_promoter` (always 0.0 when non-null, 1,146 NaNs), and
          `abc_target_gene_is_expressed` (always 1.0 when non-null, 1,146 NaNs).
        - Dropped 7 exact duplicate feature columns (`CLEAN-5`): `re2g_element_overlap_flag`
          (`abc_element_overlap_flag`), `re2g_normalized_dnase_prom` and
          `abc_target_gene_promoter_activity_quantile` (both identical to `abc_normalized_dhs_prom`),
          `re2g_3d_contact` (`abc_hic_contact_pl_scaled_adj`), `re2g_abc_score` (`abc_score`), `abc_activity_base`
          (`abc_normalized_dhs`), and `abc_hic_pseudocount` (identical to `abc_powerlaw_contact` in HCASMC),
          leaving 25 clean features.
        - Missing values: 1,146 rows (70.01%) lack ABC/rE2G element overlap (`re2g_element_class == "no_overlap"`),
          yielding natural block missingness kept un-imputed (`CLEAN-2`).
    """
    splits_comment = """
        Whole chromosomes (`chrom`, 22 chromosomes, 14 containing positives, max share 16.7% on `chr19`) are held
        out so neither elements nor genes cross train/test folds (leaf `L-EXP.kind`). With 50 positives across 14
        chromosomes, 3-fold test splits hold at least 6 positives per fold (clearing `BIO-TP5` Tier 1 floor of >=5
        minority units per fold).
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
            "One group is one human chromosome (`chrom`, 22 chromosomes in HCASMC-hTERT). Holding out whole "
            "chromosomes prevents shared CAD-locus enhancers and target genes from leaking across folds."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "22 chromosomes yield 4-10 unseen chromosomes per test fold; `probe group` confirms an IID-vs-grouped "
            "gap of +0.024 and consistent cross-chromosome signal (LightGBM 0.714, linear 0.710, RF 0.706 ROC AUC; "
            "RF AUPRC 0.172 vs dummy 0.032, beating dummy on 100% of 30 splits)."
        ),
        "splits_test_minority_few": (
            "4 of 30 chromosome-blocked test folds hold 6-9 positives (minimum 6, clearing BIO-TP5 Tier-1 floor "
            "of >=5 minority units/fold across 50 positives on 14 chromosomes in a primary coronary vascular "
            "TAP-seq screen; all three model families beat dummy on 100% of splits)."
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
                title="Kept 70% natural unmapped-element missingness and dropped 7 duplicates + 3 constants",
                why=(
                    "1,146 of 1,637 HCASMC pairs lack ABC/rE2G element overlap (`CLEAN-2`); `element_length_bp` "
                    "(300 bp) and two non-null flags are constant (`CLEAN-5`), and 7 feature pairs are exact copies "
                    "including `abc_powerlaw_contact == abc_hic_pseudocount`."
                ),
                evidence=overlap_tbl,
            ),
            Decision(
                title="Chromosome-blocked grouping across 22 chromosomes (50 positives)",
                why="Every 3-fold test split receives >=6 positives across 7-8 unseen chromosomes (`BIO-TP5`).",
                evidence=chrom_tbl.sort_values("rows", ascending=False, kind="stable").head(10),
            ),
        ]
