"""Curated dataset definition for `clinvar_noncoding_regulatory_variants` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SEQ_CLINVAR_NONCODING_REGULATORY"
BINARY_MAP = {0: "No", 1: "Yes"}
METADATA_DROP = (
    "variant_id",
    "chrom",
    "pos_grch38",
)
DUPLICATE_FEATURE_DROP = (
    "is_canonical_splice_1_2",
    "is_splice_region_3_8",
)
REF_FIRST_COLS = ("ref_first_A", "ref_first_C", "ref_first_G", "ref_first_T")
ALT_FIRST_COLS = ("alt_first_A", "alt_first_C", "alt_first_G", "alt_first_T")
BINARY_FLAG_FEATURES = (
    "is_snv",
    "is_deletion",
    "is_insertion",
    "is_transition",
    "is_transversion",
    "is_cpg_proxy",
    "is_donor_side_intron",
    "is_acceptor_side_intron",
    "is_polypyrimidine_zone",
)
CATEGORICAL_FEATURES = ("reg_class", "ref_first_nt", "alt_first_nt", *BINARY_FLAG_FEATURES)


class ClinvarNoncodingRegulatoryVariants(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Is a >=2-star ClinVar non-coding, splice-region, or UTR variant classified as pathogenic versus "
            "benign from intron-offset and sequence-change features?"
        ),
        use_case=(
            "A clinical-genetics triage workflow prioritizes non-coding, splice, and UTR variants in unseen "
            "human genes for likely pathogenicity prior to functional splicing or ACMG evidence review."
        ),
        row=(
            "One GRCh38 >=2-star ClinVar human non-coding, splice, or UTR variant with a pathogenic or benign "
            "assertion (55,176 variants across 2,268 genes)."
        ),
        predicted=(
            "Whether the variant is clinically classified as pathogenic/likely pathogenic (`Yes`, 12.55%) "
            "versus benign/likely benign (`No`, 87.45%)."
        ),
        known=(
            "36 tabular genomic-annotation features capturing signed/absolute intron offset, 6-level regulatory "
            "class (`reg_class`), first reference/alternate nucleotide categories, polypyrimidine zone and "
            "variant-type flags, indel length changes, GC/purine shifts, and base composition."
        ),
        split=(
            "Grouped by host gene (`gene_symbol`, 2,268 genes across 1 repeat of 3 folds), preventing strong "
            "gene-level pathogenicity priors from leaking across train and test."
        ),
        changes=(
            "Kept source 6-level `reg_class` as categorical and dropped 6 one-hot `regcls_*` columns plus 2 "
            "duplicate splice flags (`is_canonical_splice_1_2`, `is_splice_region_3_8`); collapsed "
            "`ref_first_*`/`alt_first_*` one-hot blocks into categorical `ref_first_nt`/`alt_first_nt`, dropped "
            "identifiers/coordinates, and decoded 9 binary flags and `is_pathogenic` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "ClinVar non-coding submissions concentrate pathogenic calls in canonical +/-1,2 splice sites "
            "(99.15% pathogenic, 87.2% of all positives) via the ACMG PVS1 rule, creating a strong 1-feature "
            "ceiling over benign deep-intronic and UTR sites."
        ),
    )

    unique_name = "clinvar_noncoding_regulatory_variants"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://doi.org/10.1093/nar/gkx1153",
            license="Public Domain (NCBI ClinVar)",
            year="2018",
            bibtex="""
                @article{landrum2018clinvar,
                  title={ClinVar: improving access to variant interpretations and supporting evidence},
                  author={Landrum, Melissa J and Lee, Jennifer M and Benson, Mark and others},
                  journal={Nucleic Acids Research},
                  volume={46},
                  number={D1},
                  pages={D1062--D1067},
                  year={2018},
                  doi={10.1093/nar/gkx1153}
                }
            """,
        ),
    )
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        ClinVar is an expanding clinical variant catalogue whose export here carries no submission date; whole host
        genes (`gene_symbol`, 2,268 genes) are held out so gene-level pathogenicity priors do not leak across folds.
        Future temporal revision drift is untested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_clinvar_noncoding_regulatory.parquet`, 2.70 MB, SHA-256
        `0138ae8863e9...`), derived from NCBI ClinVar `variant_summary.txt.gz` (>=2-star GRCh38 non-coding, splice,
        and UTR variants, Public Domain). Link zero-copy into
        `local-data-warehouse/clinvar_noncoding_regulatory_variants/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_CLINVAR_NONCODING_REGULATORY` (55,176 >=2-star ClinVar GRCh38 non-coding,
        splice, and UTR variants across 2,268 genes x 49 raw numeric features + 5 metadata columns; 6,923 pathogenic
        = 12.55%, 48,253 benign = 87.45%, 0% missing values).

        - Target: `is_pathogenic` decoded from `{0, 1}` to `No` (48,253) and `Yes` (6,923; 12.55% positive).
        - Reversed one-hot blocks (`CLEAN-12`, `CLEAN-13`), dropped duplicates (`CLEAN-5`), and typed binary flags
          (`CLEAN-14`): dropped identifiers/coordinates (`variant_id`, `chrom`, `pos_grch38`), kept the source
          6-level `reg_class` as categorical, dropped all 6 one-hot `regcls_*` columns plus 2 redundant splice
          flags (`is_canonical_splice_1_2`, `is_splice_region_3_8`), collapsed `ref_first_*` and `alt_first_*`
          one-hot blocks into categorical `ref_first_nt` and `alt_first_nt`, and decoded 9 binary variant/intron
          flags to `No`/`Yes` categoricals, leaving 36 clean features (12 categorical, 24 numeric; 0 NaNs, 0
          duplicate columns).
        - Grouping: `gene_symbol` (2,268 genes, max share 2.32% on `ATM`) is held out whole (`L-FAMILY.key`)
          because 45.1% of genes with >=10 variants are single-class in ClinVar (`LEAK-17`).
        - Anomaly (critical single-feature ceiling): `reg_class == 'canonical_splice'` (`n=6,091`) is 99.15%
          pathogenic (`6,039/6,091`), representing 87.2% of all positives and giving a 1-feature AUROC of 0.9356
          (reflecting ACMG PVS1 canonical +/-1,2 splice-site rules), whereas the 49,085 non-canonical rows carry
          only 884 positives (1.80%). Retained untouched to mirror the source archive and surfaced as a primary
          curator decision in the curation record review (`TP-4`, `SEL-5`).
    """
    splits_comment = """
        Whole genes (`gene_symbol`, 2,268 groups, max gene share 2.32% on `ATM`) are held out across 3-fold CV
        (leaf `L-FAMILY.key`) so gene-level ClinVar pathogenicity rates cannot leak across folds.
    """

    target = "is_pathogenic"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "NCBI ClinVar does not define one evaluation metric; non-coding variant benchmarks report ROC-AUC "
            "alongside PR-AUC (MET-5, MET-8, MET-9), so the binary fallback `roc_auc` is declared."
        ),
    )
    grouping = Grouping(
        on="gene_symbol",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one human gene (`gene_symbol`, 2,268 genes across 55,176 ClinVar non-coding/splice "
            "variants). Holding out whole genes prevents gene-level pathogenicity priors from leaking across folds."
        ),
    )
    accepted_check_warnings = {
        "dataset_missing_value_sentinel": (
            "`gc_frac_delta == -1` (48.6% of rows) is not a missing-value sentinel; it is the biological GC-"
            "fraction change (`alt_gc_frac - ref_gc_frac` in `[-1, +1]`), equal to `-1.0` for every G/C-to-A/T SNV."
        ),
        "dataset_pure_feature_value": (
            "`reg_class` strata (`canonical_splice`: 6,091 rows, 99.15% Yes; `utr_3prime`: 3,568 rows, 99.7% No "
            "vs 87.5% overall) are reference transcript annotations known prior to clinical classification; "
            "ClinVar canonical +/-1,2 splice sites are overwhelmingly pathogenic under ACMG PVS1 while 3' UTR "
            "submissions are overwhelmingly benign (surfaced in the curation record review)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        regcls_cols = [c for c in df.columns if c.startswith("regcls_")]
        assert (df[list(REF_FIRST_COLS)].sum(axis=1) == 1).all(), "expected ref_first_* one-hot sum == 1"
        assert (df[list(ALT_FIRST_COLS)].sum(axis=1) == 1).all(), "expected alt_first_* one-hot sum == 1"
        df["ref_first_nt"] = df[list(REF_FIRST_COLS)].idxmax(axis=1).str.rsplit("_", n=1).str[-1]
        df["alt_first_nt"] = df[list(ALT_FIRST_COLS)].idxmax(axis=1).str.rsplit("_", n=1).str[-1]
        to_drop = (
            list(METADATA_DROP)
            + list(DUPLICATE_FEATURE_DROP)
            + regcls_cols
            + list(REF_FIRST_COLS)
            + list(ALT_FIRST_COLS)
        )
        df = df.drop(columns=[c for c in to_drop if c in df.columns])
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["gene_symbol"] = df["gene_symbol"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        reg_tbl = raw_df.groupby("reg_class")["is_pathogenic"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Documented 99.15% canonical-splice ceiling and reversed one-hot/duplicate splice flags",
                why=(
                    "Kept source `reg_class` as categorical and dropped 6 one-hot `regcls_*` columns plus "
                    "redundant `is_canonical_splice_1_2` and `is_splice_region_3_8` (CLEAN-5, CLEAN-12, "
                    "CLEAN-13); canonical +/-1,2 splice sites account for 87.2% of all pathogenic labels at "
                    "99.15% positivity and are surfaced for human review (TP-4, SEL-5)."
                ),
                evidence=reg_tbl,
            ),
        ]
