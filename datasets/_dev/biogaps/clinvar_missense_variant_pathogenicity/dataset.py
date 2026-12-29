"""Curated dataset definition for `clinvar_missense_variant_pathogenicity` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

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

BIOGAPS_ID = "SEQ_CLINVAR_MISSENSE_PATHOGENICITY"
BINARY_MAP = {0: "No", 1: "Yes"}
METADATA_DROP = (
    "variant_id",
    "chrom",
    "pos_grch38",
    "gene_pos_key",
)
DUPLICATE_FEATURE_DROP = (
    "aa_pos",
    "is_proline_gain",
    "is_proline_loss",
    "is_glycine_gain",
    "is_glycine_loss",
)
ONE_HOT_PREFIXES = ("ref_nt_", "alt_nt_", "wt_aa_", "mut_aa_")
CODON_POS_COLS = ("codon_pos_1", "codon_pos_2", "codon_pos_3")
BINARY_FLAG_FEATURES = (
    "is_transition",
    "is_transversion",
    "is_purine_to_pyr",
    "is_pyr_to_purine",
    "is_cpg_proxy_c_to_t",
    "charge_sign_flip",
    "is_cysteine_change",
    "is_aromatic_change",
    "wt_aromatic",
    "mut_aromatic",
    "wt_aliphatic",
    "mut_aliphatic",
)
CATEGORICAL_FEATURES = ("ref_nt", "alt_nt", "wt_aa", "mut_aa", "codon_pos", *BINARY_FLAG_FEATURES)


class ClinvarMissenseVariantPathogenicity(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Is a >=2-star ClinVar human missense single-nucleotide variant classified as pathogenic versus "
            "benign from tabular substitution and physicochemical properties?"
        ),
        use_case=(
            "A clinical-genetics variant-interpretation team screens novel missense substitutions in "
            "uncharacterized genes for likely pathogenicity using sequence-derived physicochemical properties "
            "prior to formal ACMG evidence review."
        ),
        row=(
            "One GRCh38 >=2-star ClinVar human missense SNV with an expert or multi-submitter pathogenic or "
            "benign assertion (55,086 variants across 6,086 human genes)."
        ),
        predicted=(
            "Whether the missense variant is clinically classified as pathogenic/likely pathogenic (`Yes`, "
            "37.21%) versus benign/likely benign (`No`, 62.79%) strictly within ClinVar."
        ),
        known=(
            "70 tabular biophysical, substitution-matrix (BLOSUM62, Grantham), nucleotide/amino-acid categorical "
            "(`ref_nt`, `alt_nt`, `wt_aa`, `mut_aa`, `codon_pos`), and CpG/transition/physicochemical flag "
            "features; no population allele frequency or evolutionary MSA embeddings are included."
        ),
        split=(
            "Grouped by host gene (`gene_symbol`, 6,086 genes across 1 repeat of 3 folds), blocking strong "
            "gene-level pathogenicity priors from leaking across train and test."
        ),
        changes=(
            "Kept source `ref_nt`, `alt_nt`, `wt_aa`, `mut_aa` as categoricals and dropped 48 one-hot columns "
            "plus 5 exact duplicates (`aa_pos`, `is_proline_*`, `is_glycine_*`); collapsed `codon_pos_1..3` into "
            "categorical `codon_pos`, dropped identifiers/coordinates, and decoded 12 binary flags and "
            "`is_pathogenic` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Tabular substitution descriptors omit evolutionary conservation, protein structure, and gnomAD "
            "allele frequencies used in clinical ACMG review, and zero-shot protein language models represent "
            "an open modality benchmark comparison."
        ),
    )

    unique_name = "clinvar_missense_variant_pathogenicity"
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
                  author={Landrum, Melissa J and Lee, Jennifer M and Benson, Mark and Brown, Garth R and Chao, Chen
                          and Chitipiralla, Shanmuga and Gu, Baoshan and Hart, Jennifer and Hoffman, Douglas and
                          Jang, Wonhee and others},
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
        ClinVar is an expanding clinical-genetics catalogue whose variant assertions can be revised later and whose
        export here carries no submission date; the task holds out whole genes (`gene_symbol`, 6,086 genes) to
        evaluate unseen genes without gene-prior leakage. Future temporal assertion drift is untested here.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_clinvar_missense_pathogenicity.parquet`, 4.75 MB, SHA-256
        `0e257ba08ceb...`), derived from NCBI ClinVar `variant_summary.txt.gz` (>=2-star GRCh38 missense SNVs,
        Public Domain). Link zero-copy into `local-data-warehouse/clinvar_missense_variant_pathogenicity/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_CLINVAR_MISSENSE_PATHOGENICITY` (55,086 >=2-star ClinVar GRCh38 human
        missense variants across 6,086 genes x 120 raw numeric features + 10 metadata columns; 20,499 pathogenic
        = 37.21%, 34,587 benign = 62.79%, 0% missing values).

        - Strictly within-ClinVar contrast: both pathogenic and benign variants come exclusively from >=2-star
          ClinVar clinical assertions, avoiding cross-database ClinVar-vs-gnomAD ascertainment confounding.
        - Target: `is_pathogenic` decoded from `{0, 1}` to `No` (34,587) and `Yes` (20,499; 37.21% positive).
        - Dropped identifiers and coordinates: `variant_id`, `chrom`, `pos_grch38`, `gene_pos_key`.
        - Reversed one-hot blocks (`CLEAN-12`, `CLEAN-13`), dropped duplicates (`CLEAN-5`), and typed binary flags
          (`CLEAN-14`): kept source categorical columns `ref_nt`, `alt_nt`, `wt_aa`, `mut_aa` and dropped the 48
          one-hot columns (`ref_nt_*`, `alt_nt_*`, `wt_aa_*`, `mut_aa_*`) plus 5 redundant/duplicate columns
          (`aa_pos` = `aa_pos_num`, `is_proline_gain/loss`, `is_glycine_gain/loss`); collapsed `codon_pos_1..3`
          into categorical `codon_pos` (`1`/`2`/`3`); decoded 12 binary substitution flags to `No`/`Yes`
          categoricals, leaving 70 non-redundant features (17 categorical, 53 numeric; 0 NaNs, 0 duplicate rows).
        - Grouping: `gene_symbol` (6,086 genes, max share 0.91% on `LDLR`) is held out whole (`L-FAMILY.key`)
          because 30.9% of genes with >=10 variants (and 73.7% of all genes) carry a single class in ClinVar;
          random splits leak gene-level pathogenicity priors (`LEAK-17`).
        - Note: `rel_chrom_pos` and `c_pos_num`/`aa_pos_num` are audited in `probe leak`; modality comparison
          against zero-shot protein language models (`SEL-12`) is surfaced explicitly in the curation record review.
    """
    splits_comment = """
        Whole genes (`gene_symbol`, 6,086 groups, max gene share 0.91% on `LDLR`) are held out across 3-fold CV
        (leaf `L-FAMILY.key`) so gene-level pathogenicity priors (30.9% of genes with >=10 variants are single-class)
        cannot leak across train and test folds.
    """

    target = "is_pathogenic"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "NCBI ClinVar is a clinical variant archive without a single prescribed evaluation metric; variant-effect "
            "benchmarks report ROC-AUC alongside PR-AUC (MET-5, MET-8, MET-9), so the binary fallback `roc_auc` is "
            "declared."
        ),
    )
    grouping = Grouping(
        on="gene_symbol",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one human gene (`gene_symbol`, 6,086 genes across 55,086 ClinVar missense SNVs). Holding "
            "out whole genes prevents gene-level pathogenicity-rate priors from leaking across train and test."
        ),
    )
    accepted_check_warnings = {
        "dataset_missing_value_sentinel": (
            "`gc_delta_nt == -1` (58.5% of rows) is not a missing-value sentinel; it is the exact nucleotide GC "
            "change (`alt_is_GC - ref_is_GC` in `{-1, 0, +1}`), where `-1` denotes G/C-to-A/T substitutions "
            "(including CpG C>T deamination, the most common human SNV class)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        oh_cols = [c for c in df.columns if c.startswith(ONE_HOT_PREFIXES)]
        assert (df[list(CODON_POS_COLS)].sum(axis=1) == 1).all(), "expected codon_pos_1..3 one-hot sum == 1"
        df["codon_pos"] = df[list(CODON_POS_COLS)].idxmax(axis=1).str.rsplit("_", n=1).str[-1]
        to_drop = list(METADATA_DROP) + list(DUPLICATE_FEATURE_DROP) + oh_cols + list(CODON_POS_COLS)
        df = df.drop(columns=[c for c in to_drop if c in df.columns])
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["gene_symbol"] = df["gene_symbol"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        g_stats = raw_df.groupby("gene_symbol")["is_pathogenic"].agg(["count", "mean"])
        g10 = g_stats[g_stats["count"] >= 10]
        purity_tbl = pd.DataFrame(
            {
                "n_genes": [len(g_stats), len(g10)],
                "single_class_genes": [
                    int(((g_stats["mean"] == 0) | (g_stats["mean"] == 1)).sum()),
                    int(((g10["mean"] == 0) | (g10["mean"] == 1)).sum()),
                ],
                "single_class_share": [
                    float(((g_stats["mean"] == 0) | (g_stats["mean"] == 1)).mean()),
                    float(((g10["mean"] == 0) | (g10["mean"] == 1)).mean()),
                ],
            },
            index=pd.Index(["all_genes", "genes_with_ge_10_variants"], name="subset"),
        )
        return [
            Decision(
                title="Grouped by gene_symbol to block strong ClinVar gene-prior leakage",
                why=(
                    "30.9% of genes with >=10 variants (and 73.7% of all genes) are 100% pathogenic or 100% benign "
                    "in ClinVar; gene-level blocking eliminates gene-prior memorization."
                ),
                evidence=purity_tbl,
            ),
        ]
