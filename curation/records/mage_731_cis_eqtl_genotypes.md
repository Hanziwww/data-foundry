---
unique_name: mage_731_cis_eqtl_genotypes
name: MAGE Multi-Ancestry LCL Germline Genotype to 300-eGene Expression Benchmark (Taylor et al., Nature 2024)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Multi-target
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41586-024-07708-2
- https://zenodo.org/records/10535719
- https://zenodo.org/records/18156285
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 719 multi-ancestry 1000 Genomes LCL donors (26 populations, 5 superpopulations) with 23,086 target-agnostic GRCh38 autosomal SNPs predicting 300 cis-eGene expression levels — a high-value TWAS/PrediXcan cross-ancestry portability benchmark requiring `BIO-MULTI` & `BIO-WIDE` projection for Data Foundry v2.
- Source: Taylor et al., "Sources of gene expression variation in a globally diverse human cohort" (MAGE v1.0), Nature 632:1070-1077 (2024; doi 10.1038/s41586-024-07708-2; Zenodo `10535719`, CC BY 4.0) joined to gnomAD v3.1.2 HGDP+1kGP GRCh38 genotypes (Koenig et al., Genome Research 2024; Zenodo `18156285`, CC BY 4.0); BioGAPs `GERMLINE_MAGE_731_EQTL` (`719` donors × `23,086` `int8` SNP dosages [`0%` NaN, `0` zero-var, physical-distance thinned with ZERO eQTL p-value peeking!] -> `300` `y_expr_*` cis-eGene expression targets; `657` unique `family_id` kinship clusters; median single-SNP max R² = `0.141`, top eGenes `y_expr_SAXO2` R²=`0.845`, `y_expr_XRRA1` R²=`0.777`, `y_expr_ERAP2` R²=`0.765`).
- Use case: a statistical geneticist builds genetically regulated gene-expression (GReX / TWAS / PrediXcan) imputation models from germline SNP genotypes that generalize across human ancestries; fit direct for LCL cis-expression imputation (approximate for primary tissues). Collection `Samples: No Time Dimension`, `Entities: Recur` (`657` kinship clusters across `719` donors); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (group by `family_id` kinship cluster so relatives never span train/test, or by `superpopulation` [5 groups] for cross-ancestry portability transfer!).
- Siblings and duplicates: `geuvadis_462_cis_eqtl_genotypes` (`GERMLINE_GEUVADIS_462_EQTL`) is an independent 2013 LCL RNA-seq study sharing `104/719` donors/families (`is_geuvadis_donor_or_family_overlap`) on the same 300 harmonized eGenes; `gnomad_hgdp_1kg_genotypes` (`GERMLINE_1KGP_HGDP_ANCESTRY`) shares underlying 1KGP genotypes for a distinct ancestry task (`PROV-7`). External collections: BioGAPs.
- Better data: none found among open Tier-A globally diverse multi-ancestry eQTL cohorts (GTEx v8 individual genotypes are dbGaP Tier-C controlled).
- Papers and pages: Taylor et al. 2024 (Nature, PMID 39020168); Koenig et al. 2024 (Genome Res).
- Metric: `rmse` (`MET-5`/`MET-8` fallback on single-eGene regression, noting TWAS literature also reports `pearsonr` / `r2`); inputs none.
- Risks for /add-dataset: (1) **Multi-target (`300` `y_expr_*` targets, `BIO-MULTI`)**: preserve the full 300-eGene multi-target specification separately and consider a canonical single-eGene projection (e.g., `y_expr_ERAP2` [classic trans-ancestry cis-eQTL, SD=1.08, max SNP R²=0.765] or `y_expr_SAXO2` [R²=0.845], dropping the other 299 `y_expr_*` columns!); (2) **Ultra-wide `p=23,086 >> N=719` (`BIO-WIDE`)**: apply two-stage wide-matrix probe protocol (note `cis_gene_snp_map.parquet` identifies each gene's cis-window SNPs, while full 23,086 genome-wide panel tests sparse signal recovery under population stratification!); (3) **Population stratification & batch confounding**: drop `sample_id`, `family_id`, `pedigree_family_id`, `cohort`, `superpopulation`, `population`, `sex`, `mage_sequencing_batch` (17 batches!), `sra_accession`, `is_geuvadis_donor_or_family_overlap` (`LEAK-33`); open CC BY 4.0.
- Priority: gap 0, use case + (multi-ancestry TWAS/GReX imputation), source + (Nature 2024 + Zenodo CC BY 4.0), shape 0 (n=719, p=23,086, 300 targets), risk - (multi-target projection, extreme p>>N, ancestry stratification) -> 2nd Tier priority 2.

## Reference

@article{taylor2024sources,
  title={Sources of gene expression variation in a globally diverse human cohort},
  author={Taylor, Dylan J and Chhetri, Surya B and Tassia, Michael G and Biddanda, Arjun and Yan, Stephanie M and Wojcik, Genevieve L and Battle, Alexis and McCoy, Rajiv C},
  journal={Nature},
  volume={632},
  pages={1070--1077},
  year={2024},
  doi={10.1038/s41586-024-07708-2}
}
