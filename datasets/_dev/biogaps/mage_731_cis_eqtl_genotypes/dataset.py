"""Curated dataset definition for `mage_731_cis_eqtl_genotypes` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import inspect_parquet_schema, load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "GERMLINE_MAGE_731_EQTL"
CANONICAL_TARGET = "y_expr_ERAP2"
DROP_META = [
    "sample_id",
    "pedigree_family_id",
    "cohort",
    "superpopulation",
    "population",
    "sex",
    "mage_sequencing_batch",
    "sra_accession",
    "is_geuvadis_donor_or_family_overlap",
]


class Mage731CisEqtlGenotypes(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a donor's lymphoblastoid ERAP2 gene expression level predicted from genome-wide autosomal SNP dosages?",
        use_case=(
            "A statistical geneticist builds genetically regulated gene-expression (TWAS / PrediXcan) models from "
            "germline genotypes to impute cis-regulated expression across globally diverse human ancestries."
        ),
        row=(
            "One multi-ancestry 1000 Genomes lymphoblastoid cell-line donor from the MAGE v1.0 consortium "
            "(Taylor et al., Nature 2024; 719 donors across 26 populations and 657 kinship clusters)."
        ),
        predicted=(
            "Normalized lymphoblastoid RNA-seq expression level of ERAP2 (y_expr_ERAP2, mean 6.13, SD 1.08), a "
            "classic cross-ancestry cis-eQTL benchmark gene projected from MAGE's 300-eGene panel."
        ),
        known=(
            "Target-agnostic physically thinned autosomal germline SNP genotype dosages (0, 1, or 2 alternate "
            "alleles across 23,086 GRCh38 loci, zero missing values)."
        ),
        split=(
            "Whole inferred kinship clusters (family_id) are held out so relatives never straddle train and test "
            "folds while testing sparse genetic signal recovery under global population structure."
        ),
        changes=(
            "Projects the 300-eGene multi-target MAGE matrix onto one canonical cis-eGene (ERAP2), omits the 299 "
            "sibling gene-expression targets and all ancestry/sequencing-batch metadata, and groups by family_id."
        ),
        fit="direct",
        fit_reason=(
            "Predicting cis-regulated LCL expression from germline genotypes directly models TWAS/GReX imputation; "
            "transfer to non-LCL primary human tissues remains approximate."
        ),
    )

    unique_name = "mage_731_cis_eqtl_genotypes"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41586-024-07708-2",
            license="CC BY 4.0 (Zenodo 10535719 / 18156285)",
            year="2024",
            bibtex="""
                @article{taylor2024sources,
                  title = {Sources of gene expression variation in a globally diverse human cohort},
                  author = {Taylor, Dylan J and Chhetri, Surya B and Tassia, Michael G and Biddanda, Arjun and Yan, Stephanie M and Wojcik, Genevieve L and Battle, Alexis and McCoy, Rajiv C},
                  journal = {Nature},
                  volume = {632},
                  pages = {1070--1077},
                  year = {2024},
                  doi = {10.1038/s41586-024-07708-2}
                }
            """,
        ),
    )
    data_tags = ()
    split_leaf = "L-EXP.item"
    time_basis = TimeBasis(
        "Timeless",
        (
            "Germline genotypes and baseline lymphoblastoid RNA-seq expression were profiled on a closed 1000 "
            "Genomes reference cohort without time series; kinship grouping prevents relative leakage across folds."
        ),
    )
    download_description = """
        Source file originates from MAGE v1.0 (Taylor et al., Nature 2024, Zenodo 10535719) joined to gnomAD v3.1.2
        GRCh38 genotypes (Zenodo 18156285) in BioGAPs Tier A (`GERMLINE_MAGE_731_EQTL`,
        `germline_mage_731_eqtl.parquet`, 719 donors x 23,086 SNPs x 300 eGenes). Link zero-copy into
        `local-data-warehouse/mage_731_cis_eqtl_genotypes/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `germline_mage_731_eqtl.parquet` from BioGAPs Tier A (`GERMLINE_MAGE_731_EQTL`, 719 multi-ancestry
        donors x 23,086 target-agnostic physically thinned GRCh38 autosomal SNPs x 300 `y_expr_*` cis-eGene targets).

        - Canonical single-eGene projection (`BIO-MULTI`, `CLEAN-18`): Data Foundry v2 expects one target column, so
          this definition projects onto `y_expr_ERAP2` (a canonical cross-ancestry cis-eQTL benchmark gene, SD=1.084,
          0 NaN, strongest single-SNP R^2=0.765 in MAGE), omitting all 299 sibling `y_expr_*` columns. The full
          300-eGene multi-target specification is preserved separately in the BioGAPs non-standard catalogue.
        - Kinship grouping (`LEAK-17`, leaf `L-EXP.item`): 719 donors belong to 657 `family_id` kinship clusters;
          grouping by `family_id` prevents related individuals from straddling folds. (Cross-ancestry 5-superpopulation
          transfer is an alternative split surfaced in review.)
        - Wide-omics protocol (`BIO-WIDE`, `CLEAN-22`): keeps all 23,086 genome-wide SNPs (p >> N = 719) without
          unsupervised or cis-window pruning so tabular models are tested on sparse signal recovery under population
          stratification; audited via Stage-A 100%-column scan and Stage-B two-family probes.
        - Dropped: `sample_id`, `pedigree_family_id`, `cohort`, `superpopulation`, `population`, `sex`,
          `mage_sequencing_batch` (17 technical batches), `sra_accession`, `is_geuvadis_donor_or_family_overlap`,
          and 299 sibling `y_expr_*` targets.
    """

    target = CANONICAL_TARGET
    problem_type = "regression"
    metric = Metric.fallback(
        reason=(
            "MAGE (Taylor et al. 2024) is a functional-genomics resource without a single ML benchmark loss, and "
            "TWAS literature reports R^2, Pearson r, and RMSE side by side; regression fallback `rmse` applies."
        ),
    )
    grouping = Grouping(
        on="family_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one inferred kinship cluster (`family_id`, 657 clusters across 719 donors) so genetically "
            "related individuals never straddle train and test folds."
        ),
    )
    splits_comment = (
        "Kinship-grouped splits prevent parent-offspring and sibling genotype leakage while testing sparse cis-eQTL "
        "recovery across 23,086 genome-wide SNPs."
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "253 pairs of physically distinct nearby autosomal SNPs exhibit sample-level perfect linkage "
            "disequilibrium (r^2 = 1.0) across the 719 MAGE donors; kept intact to preserve the harmonized "
            "23,086-SNP GRCh38 coordinate panel across MAGE, Geuvadis, and 1KGP+HGDP."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        schema = inspect_parquet_schema(raw_dir, BIOGAPS_ID)
        snp_cols = [c for c in schema["columns"] if c.startswith("snp_")]
        meta_cols = ["family_id", *DROP_META, self.target]
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=[*meta_cols, *snp_cols], preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 719, f"expected 719 MAGE donors, got {len(df)}"
        assert df["sample_id"].nunique() == len(df), "expected unique sample_id"
        assert df[self.target].notna().all(), "y_expr_ERAP2 must be complete"
        df[self.target] = df[self.target].astype(float)
        df = drop_columns(df, DROP_META)
        snp_cols = [c for c in df.columns if c.startswith("snp_")]
        const_snps = [c for c in snp_cols if df[c].nunique(dropna=True) <= 1]
        if const_snps:
            df = drop_columns(df, const_snps)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(string=["family_id"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del raw
        summary = pd.DataFrame(
            {
                "value": [
                    len(df),
                    int(df["family_id"].nunique()),
                    sum(c.startswith("snp_") for c in df.columns),
                    round(float(df[self.target].mean()), 3),
                    round(float(df[self.target].std()), 3),
                ]
            },
            index=[
                "MAGE donors",
                "unique kinship clusters (`family_id`)",
                "genome-wide autosomal SNPs",
                "ERAP2 mean expression",
                "ERAP2 expression SD",
            ],
        )
        return [
            Decision(
                "Project 300-eGene MAGE panel onto canonical cis-eGene ERAP2",
                "Ships `y_expr_ERAP2` (a classic cross-ancestry cis-eQTL) across all 23,086 SNPs grouped by "
                "`family_id`, omitting 299 sibling targets and 17 sequencing-batch labels.",
                evidence=summary,
            )
        ]
