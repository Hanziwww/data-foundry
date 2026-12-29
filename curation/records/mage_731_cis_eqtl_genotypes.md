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

## Review

**Outcome:** added. Built as a canonical single-eGene projection (`y_expr_ERAP2`, n=719 x 23,086 SNPs, kinship-grouped) at `datasets/_dev/biogaps/mage_731_cis_eqtl_genotypes/dataset.py`; probes reveal that ERAP2 is dominated by one strong cis-splicing SNP (`one_feature` flag), creating a striking sparse-discovery vs polygenic-projection trade-off.

**Main points:** Keep `y_expr_ERAP2` as a needle-in-a-haystack sparse eQTL test (where dense linear models fail while trees recover the causal locus) or re-project onto a more polygenic eGene?

**Issues for the curator:**

1. **Keep canonical cis-eGene `y_expr_ERAP2` (`one_feature` flag) or select a multi-locus polygenic eGene?**

   * **Problem:**
     - Projecting the 300-eGene MAGE panel onto `y_expr_ERAP2` tests sparse signal recovery across 23,086 genome-wide SNPs with only 719 donors[^1].
     - Because ERAP2 expression is largely controlled by one cis-splicing LD block (`snp_chr5_96896995_A_G`, r=-0.875), single-feature LightGBM matches full LightGBM on the 2,000-SNP probe sample while dense linear models degrade sharply (`one_feature` flag)[^2].
   * **Experiments:**

     | Evaluation | Model | Kinship-Grouped RMSE |
     |---|---|---|
     | Task probe (2,000 of 23,086 SNPs, seed 0) | Dummy | 1.084 |
     | Task probe (2,000 of 23,086 SNPs, seed 0) | Selected linear | 1.309 |
     | Task probe (2,000 of 23,086 SNPs, seed 0) | Random Forest | 0.966 |
     | Task probe (2,000 of 23,086 SNPs, seed 0) | Linear | 0.966 |
     | Task probe (2,000 of 23,086 SNPs, seed 0) | LightGBM | 0.474 |
     | Task probe (2,000 of 23,086 SNPs, seed 0) | Single SNP (`snp_chr5_96896995_A_G`) | 0.451 |
     | Full-matrix Stage B (top-2,000 train-var of 23,086) | Linear (shuffled 1.226) | 1.110 |
     | Full-matrix Stage B (top-2,000 train-var of 23,086) | LightGBM (shuffled 1.092) | 0.955 |

     Full 23,086-SNP Stage-A scan confirms all 4 `|r|>=0.85` features are genuine `chr5:96.89-96.93 Mb` ERAP2 cis-eQTL SNPs with zero metadata leakage; group probe split gap is +0.009 (best LightGBM R^2 0.807).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `y_expr_ERAP2` projection (implemented) | Ships 719 donors x 23,086 SNPs predicting ERAP2 expression, grouped by `family_id` | Strong contrast between sparse tree feature selection (RMSE 0.474) and dense linear collapse (0.966); matches Geuvadis sibling | Triggers `one_feature` flag once a model locates the primary cis-eQTL SNP; full 300-eGene task sits in non-standard spec |
     | B | Re-project onto a moderate-heritability polygenic eGene | Picks an eGene with several contributing cis-SNPs rather than one dominant locus | Avoids the `one_feature` ceiling | Lower overall signal-to-noise at N=719 across 23,086 SNPs |
     | C | Group by `superpopulation` (5-fold LOGO) | Evaluates cross-ancestry portability across 5 continental ancestries | Directly tests TWAS cross-ancestry transfer | Only 5 groups (each 100-200 donors) and leaves `y_expr_ERAP2` single-locus structure unchanged |

   * **Recommendation:** A for 2nd-Tier BioGAPs parity (highlighting sparse high-dimensional feature recovery), with full 300-eGene multi-target evaluation preserved separately. **Decision:** A, B, or C?

   [^1]: **CLEAN-18** and **CLEAN-22**: single-target projection drops 299 sibling eGenes while keeping all 23,086 genome-wide SNPs intact.
   [^2]: **TP-4**: tasks where one feature alone matches the full model require curator judgment on whether discovering that feature among 23,086 covariates constitutes meaningful tabular modeling.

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
