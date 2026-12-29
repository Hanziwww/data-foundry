"""Curated dataset definition for `geuvadis_462_cis_eqtl_genotypes` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "GERMLINE_GEUVADIS_462_EQTL"
CANONICAL_TARGET = "y_expr_ERAP2"
DROP_META = [
    "sample_id",
    "pedigree_family_id",
    "cohort",
    "superpopulation",
    "population",
    "sex",
    "geuvadis_sequencing_lab",
    "ena_run",
    "is_mage_donor_or_family_overlap",
]


class Geuvadis462CisEqtlGenotypes(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a donor's lymphoblastoid ERAP2 gene expression level predicted from genome-wide autosomal SNP dosages in Geuvadis?",
        use_case=(
            "A statistical geneticist builds genetically regulated gene-expression (TWAS / PrediXcan) models from "
            "germline genotypes and compares cis-eQTL imputation across independent LCL RNA-seq cohorts."
        ),
        row=(
            "One 1000 Genomes lymphoblastoid cell-line donor from the Geuvadis E-GEUV-1 consortium (Lappalainen et "
            "al., Nature 2013; 443 EUR and YRI donors across 353 kinship clusters)."
        ),
        predicted=(
            "Normalized lymphoblastoid RNA-seq expression level of ERAP2 (y_expr_ERAP2, mean 5.88, SD 1.33), "
            "matching the canonical cis-eGene projection in MAGE."
        ),
        known=(
            "Target-agnostic physically thinned autosomal germline SNP genotype dosages (0, 1, or 2 alternate "
            "alleles across 23,065 polymorphic GRCh38 loci, zero missing values)."
        ),
        split=(
            "Whole inferred kinship clusters (family_id) are held out so related donors never straddle train and "
            "test folds."
        ),
        changes=(
            "Projects the 300-eGene multi-target Geuvadis matrix onto ERAP2, drops 21 zero-variance SNPs plus 299 "
            "sibling eGene targets and 7 sequencing-lab identifiers, and groups by family_id."
        ),
        fit="direct",
        fit_reason=(
            "Predicting cis-regulated LCL expression from germline genotypes directly models TWAS/GReX imputation, "
            "though Geuvadis is smaller and less ancestrally diverse than MAGE and shares 138 donors with MAGE."
        ),
    )

    unique_name = "geuvadis_462_cis_eqtl_genotypes"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nature12531",
            license="Open Access (EBI ArrayExpress E-GEUV-1; gnomAD GRCh38)",
            year="2013",
            bibtex="""
                @article{lappalainen2013transcriptome,
                  title = {Transcriptome and genome sequencing uncovers functional variation in humans},
                  author = {Lappalainen, Tuuli and Sammeth, Michael and Friedl{\\"a}nder, Marc R and 't Hoen, Peter A C and Monlong, Jean and Rivas, Manuel A and Gonz{\\`a}lez-Porta, Mar and Kurbatova, Natalja and Griebel, Thasso and Ferreira, Pedro G and others},
                  journal = {Nature},
                  volume = {501},
                  pages = {506--511},
                  year = {2013},
                  doi = {10.1038/nature12531}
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
        Source file originates from Geuvadis E-GEUV-1 (Lappalainen et al., Nature 2013) joined to gnomAD v3.1.2
        GRCh38 genotypes (Zenodo 18156285) in BioGAPs Tier A (`GERMLINE_GEUVADIS_462_EQTL`,
        `germline_geuvadis_462_eqtl.parquet`, 443 donors x 23,086 SNPs x 300 eGenes). Link zero-copy into
        `local-data-warehouse/geuvadis_462_cis_eqtl_genotypes/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `germline_geuvadis_462_eqtl.parquet` from BioGAPs Tier A (`GERMLINE_GEUVADIS_462_EQTL`, 443
        donors [354 EUR, 89 YRI] x 23,086 harmonized GRCh38 autosomal SNPs x 300 `y_expr_*` cis-eGene targets).

        - Canonical single-eGene projection (`BIO-MULTI`, `CLEAN-18`): matches `mage_731_cis_eqtl_genotypes` by
          projecting onto `y_expr_ERAP2` (SD=1.325, 0 NaN) and omitting the 299 sibling `y_expr_*` columns; the full
          300-eGene multi-target specification is preserved separately in the BioGAPs non-standard catalogue.
        - Zero-variance cleaning (`CLEAN-5`): drops 21 monomorphic (zero-variance) SNPs among these 443 donors,
          leaving 23,065 polymorphic autosomal SNPs (`0%` NaN).
        - Kinship grouping (`LEAK-17`, leaf `L-EXP.item`): 443 donors belong to 353 `family_id` kinship clusters;
          grouping by `family_id` keeps relatives on one side of every fold.
        - Companion overlap (`PROV-6`): 138/443 donors (31.2%) overlap `mage_731_cis_eqtl_genotypes` (flagged in
          `is_mage_donor_or_family_overlap`, dropped from `X` along with `geuvadis_sequencing_lab`, ancestry, sex,
          and IDs); surfaced in review as a secondary companion to MAGE.
    """

    target = CANONICAL_TARGET
    problem_type = "regression"
    metric = Metric.fallback(
        reason=(
            "Geuvadis (Lappalainen et al. 2013) is a functional-genomics resource without a fixed ML benchmark "
            "loss; regression fallback `rmse` matches `mage_731_cis_eqtl_genotypes`."
        ),
    )
    grouping = Grouping(
        on="family_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one inferred kinship cluster (`family_id`, 353 clusters across 443 donors) so related "
            "donors never span train and test folds."
        ),
    )
    splits_comment = (
        "Kinship-grouped splits prevent relative genotype leakage across folds while evaluating sparse cis-eQTL "
        "recovery across 23,065 genome-wide SNPs."
    )
    accepted_check_warnings = {
        "dataset_duplicate_columns": (
            "310 pairs of physically distinct nearby autosomal SNPs exhibit sample-level perfect linkage "
            "disequilibrium (r^2 = 1.0) across the 443 Geuvadis donors; kept intact to preserve the harmonized "
            "23k GRCh38 coordinate panel across MAGE, Geuvadis, and 1KGP+HGDP."
        ),
        "groups_not_clustered": (
            "Most clusters (290/353) are singleton unrelated donors, attenuating whole-table cluster variance, "
            "yet nearest-neighbor same-family rate is 14x chance (1.4% vs 0.1%); kinship grouping stays mandatory "
            "under LEAK-17 so the 63 multi-donor families never straddle folds."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        schema = inspect_parquet_schema(raw_dir, BIOGAPS_ID)
        snp_cols = [c for c in schema["columns"] if c.startswith("snp_")]
        meta_cols = ["family_id", *DROP_META, self.target]
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=[*meta_cols, *snp_cols], preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 443, f"expected 443 Geuvadis donors, got {len(df)}"
        assert df["sample_id"].nunique() == len(df), "expected unique sample_id"
        assert df[self.target].notna().all(), "y_expr_ERAP2 must be complete"
        df[self.target] = df[self.target].astype(float)
        df = drop_columns(df, DROP_META)
        snp_cols = [c for c in df.columns if c.startswith("snp_")]
        const_snps = [c for c in snp_cols if df[c].nunique(dropna=True) <= 1]
        assert len(const_snps) == 21, f"expected 21 zero-variance SNPs in Geuvadis, got {len(const_snps)}"
        return drop_columns(df, const_snps)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(string=["family_id"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        overlap_n = int(raw["is_mage_donor_or_family_overlap"].sum())
        summary = pd.DataFrame(
            {
                "value": [
                    len(df),
                    int(df["family_id"].nunique()),
                    overlap_n,
                    21,
                    sum(c.startswith("snp_") for c in df.columns),
                    round(float(df[self.target].mean()), 3),
                    round(float(df[self.target].std()), 3),
                ]
            },
            index=[
                "Geuvadis donors",
                "unique kinship clusters (`family_id`)",
                "donors/families overlapping MAGE",
                "zero-variance SNPs dropped",
                "polymorphic autosomal SNPs shipped",
                "ERAP2 mean expression",
                "ERAP2 expression SD",
            ],
        )
        return [
            Decision(
                "Project 300-eGene Geuvadis panel onto ERAP2 and drop 21 monomorphic SNPs",
                "Matches `mage_731_cis_eqtl_genotypes` on `y_expr_ERAP2`, drops 21 constant SNPs (`CLEAN-5`) and "
                "7 sequencing-lab batch identifiers, and groups by `family_id`.",
                evidence=summary,
            )
        ]
