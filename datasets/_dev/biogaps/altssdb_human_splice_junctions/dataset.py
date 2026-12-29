"""Curated dataset definition for `altssdb_human_splice_junctions` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SEQ_SPLICE_JUNCTION_BENCHMARK"
BINARY_MAP = {0: "No", 1: "Yes"}
LEAK_AND_METADATA_DROP = (
    "alt_usage_level",
    "site_id",
    "chrom",
    "start_pos",
    "end_pos",
    "is_plus_strand",
    "is_donor_5ss",
)
BASE_POSITIONS = tuple(f"{prefix}_p0{i}" for prefix in ("con", "alt") for i in range(9))
BINARY_FLAG_FEATURES = (
    "exon_size_mod3_frame_preserving",
    "con_has_gt_center",
    "con_has_ag_center",
    "alt_has_gt_center",
    "alt_has_ag_center",
)
CATEGORICAL_FEATURES = ("strand", "splice_site_class", *BASE_POSITIONS, *BINARY_FLAG_FEATURES)


class AltssdbHumanSpliceJunctions(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a candidate human alternative 5' or 3' splice junction exhibit high alternative isoform usage "
            "(>=25% relative usage)?"
        ),
        use_case=(
            "An RNA-biology or transcriptomics researcher predicts whether an alternative splice junction in an "
            "unseen human gene reaches substantial alternative usage from exon/intron architecture, MaxEnt "
            "strength, and local sequence composition."
        ),
        row=(
            "One human GRCh38 alternative 5' donor or 3' acceptor splice junction from ALTssDB (11,090 "
            "junctions across 6,706 human genes and 24 chromosomes)."
        ),
        predicted=(
            "Whether the alternative splice site reaches >=25% relative isoform usage (`Yes`, 5.60%) versus low "
            "alternative usage (`No`, 94.40%)."
        ),
        known=(
            "102 pre-assay sequence and genomic-architecture descriptors: strand, splice-site class, 18 "
            "positional nucleotide categories across constitutive and alternative 9-mer motifs, MaxEnt "
            "constitutive/alternative/delta scores, exon/intron sizes, frame-preserving and canonical-center "
            "flags, GC composition, and local dinucleotide frequencies."
        ),
        split=(
            "Grouped by host gene (`gene_symbol`, 6,706 genes across 3 repeats of 3 folds), preventing multiple "
            "alternative junctions of the same gene from crossing train and test."
        ),
        changes=(
            "Dropped the deterministic continuous target `alt_usage_level` (`high_alt_usage == (alt_usage_level "
            ">= 0.25)`), coordinates, `site_id`, and redundant binary copies (`is_plus_strand`, `is_donor_5ss`); "
            "kept word-labeled `strand` and `splice_site_class`, collapsed 72 positional one-hot columns into "
            "18 nucleotide categories, and decoded 5 binary flags and `high_alt_usage` to `No`/`Yes`."
        ),
        fit="direct",
        fit_reason=(
            "Every input is a deterministic function of the reference genome sequence and splice-site motif "
            "known before RNA-seq quantification, and gene-grouped splits mirror scoring alternative junctions "
            "in uncharacterized genes."
        ),
    )

    unique_name = "altssdb_human_splice_junctions"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://zenodo.org/records/7030622",
            license="CC0 1.0 Universal",
            year="2022",
            bibtex="""
                @misc{altssdb2022zenodo,
                  title={ALTssDB: Human 5' and 3' Alternative Splice Sites Database},
                  author={{ALTssDB Authors}},
                  year={2022},
                  howpublished={Zenodo, doi:10.5281/zenodo.7030622},
                  url={https://zenodo.org/records/7030622}
                }
            """,
        ),
    )
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        alternative splice-site usage is a static reference-transcriptome property with no calendar time dimension;
        holding out whole host genes (`gene_symbol`, 6,706 genes) evaluates generalization to unmeasured genes.
        Tissue-specific usage shifts are not tested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_splice_junction_human_altssdb.parquet`, 1.30 MB, SHA-256
        `f48c8c7746c0...`), built from ALTssDB Zenodo record 7030622 (`doi:10.5281/zenodo.7030622`, CC0 1.0).
        Link zero-copy into `local-data-warehouse/altssdb_human_splice_junctions/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_SPLICE_JUNCTION_BENCHMARK` (11,090 human GRCh38 alternative 5'/3' splice
        junctions across 6,706 host genes x 156 features + 7 metadata/duplicate columns + 2 target columns; 621
        positives = 5.60%).

        - Task type: ships as `binary_classification` on `high_alt_usage` (`No`/`Yes`), correcting a BioGAPs
          registry metadata typo that listed `multiclass_classification` for this strictly binary target.
        - Dropped deterministic target leak (`LEAK-10`): `alt_usage_level` deterministically defines the binary
          target (`high_alt_usage == (alt_usage_level >= 0.25)` with 100.0% exact match) and is strictly dropped.
        - Dropped identifiers, coordinates, and redundant copies: `site_id` (unique ID), `chrom`, `start_pos`,
          `end_pos` (genomic coordinates, `LEAK-33`), `is_plus_strand` (binary copy of `strand`), and
          `is_donor_5ss` (binary copy of `splice_site_class`). Word-labeled `strand` and `splice_site_class`
          are kept as categoricals (`CLEAN-12`).
        - Reversed one-hot blocks (`CLEAN-13`) and typed binary flags (`CLEAN-14`): collapsed all 72 mutually
          exclusive positional nucleotide one-hot columns (`con_p00_A`..`con_p08_T`, `alt_p00_A`..`alt_p08_T`)
          into 18 categorical base columns (`con_p00`..`con_p08`, `alt_p00`..`alt_p08`) and decoded the 5 binary
          sequence/frame flags to `No`/`Yes` categoricals, yielding 102 features (25 categorical, 77 numeric;
          0 constant columns, 0 duplicate columns). Only 3 missing cells exist across the entire frame (in
          `alt_exon_gc`) and are kept un-imputed (`CLEAN-2`).
        - Duplicate feature rows: 17 distinct junctions share identical feature vectors (0.15%, 0 conflicting
          labels); retained as genuine junctions.
        - Grouping: `gene_symbol` (6,706 unique human genes) is held out whole so multiple alternative splice
          sites within one gene never straddle train and test folds (`L-EXP.kind`).
    """
    splits_comment = """
        Whole host genes (`gene_symbol`, 6,706 genes, max gene share 0.10%) are held out across repeated 3-fold CV
        so alternative splice junctions within the same gene never cross train/test boundaries (leaf `L-EXP.kind`).
    """

    target = "high_alt_usage"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "ALTssDB (Zenodo 7030622) is a reference splice-site database without a single prescribed benchmark "
            "metric (MET-5, MET-8, MET-9); at 5.60% positive rate the binary fallback `roc_auc` is declared, with "
            "`average_precision` tracked as a secondary ranking check."
        ),
    )
    grouping = Grouping(
        on="gene_symbol",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one human host gene (`gene_symbol`, 6,706 genes across 11,090 alternative splice "
            "junctions). Holding out whole genes prevents shared gene-level architecture or exon structure from "
            "leaking between train and test junctions."
        ),
    )

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        df = df.drop(columns=[c for c in LEAK_AND_METADATA_DROP if c in df.columns])
        for pos in BASE_POSITIONS:
            oh_cols = [f"{pos}_{base}" for base in ("A", "C", "G", "T")]
            assert (df[oh_cols].sum(axis=1) == 1).all(), f"expected one-hot row sum == 1 for {pos}"
            df[pos] = df[oh_cols].idxmax(axis=1).str.rsplit("_", n=1).str[-1]
            df = df.drop(columns=oh_cols)
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["gene_symbol"] = df["gene_symbol"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        cls_tbl = raw_df.groupby("splice_site_class").agg(
            rows=("high_alt_usage", "count"),
            positives=("high_alt_usage", "sum"),
            pos_rate=("high_alt_usage", "mean"),
            usage_median=("alt_usage_level", "median"),
        )
        return [
            Decision(
                title="Dropped deterministic alt_usage_level and reversed one-hot/binary copies",
                why=(
                    "`alt_usage_level >= 0.25` reproduces `high_alt_usage` with 100% accuracy (LEAK-10); word-"
                    "labeled `strand` and `splice_site_class` replace `is_plus_strand`/`is_donor_5ss` (CLEAN-12), "
                    "and 72 positional one-hot columns collapse into 18 base categories (CLEAN-13)."
                ),
                evidence=cls_tbl,
            ),
        ]
