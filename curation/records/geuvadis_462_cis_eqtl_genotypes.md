---
unique_name: geuvadis_462_cis_eqtl_genotypes
name: Geuvadis E-GEUV-1 LCL Germline Genotype to 300-eGene Expression Benchmark (Lappalainen et al., Nature 2013)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Multi-target
- Many features
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2013'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/nature12531
- https://ftp.ebi.ac.uk/pub/databases/microarray/data/experiment/GEUV/E-GEUV-1/
- https://zenodo.org/records/18156285
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: 443 LCL donors (354 EUR, 89 YRI/AFR across 7 European sequencing labs) with 23,086 harmonized GRCh38 SNPs predicting 300 cis-eGenes, an older/smaller companion to `mage_731_cis_eqtl_genotypes` with 31% donor/family overlap (`138/443`) useful mainly as an external cross-study transfer benchmark.
- Source: Lappalainen et al., "Transcriptome and genome sequencing uncovers functional variation in humans", Nature 501:506-511 (2013; doi 10.1038/nature12531; EBI ArrayExpress `E-GEUV-1`, Open Access) joined to gnomAD v3.1.2 HGDP+1kGP GRCh38 genotypes (Zenodo `18156285`); BioGAPs `GERMLINE_GEUVADIS_462_EQTL` (`443` donors × `23,086` SNPs [`0%` NaN, `21` zero-var SNPs] -> `300` harmonized `y_expr_*` cis-eGenes; `353` unique `family_id` kinship clusters; `7` `geuvadis_sequencing_lab` batches).
- Use case: TWAS/PrediXcan cis-eGene expression prediction from germline SNPs and external cross-study transfer to/from MAGE; fit direct for LCL eQTL imputation (approximate for primary tissues). Collection `Samples: No Time Dimension`, `Entities: Recur` (`353` kinship clusters); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (kinship-blocked `family_id`, 353 groups; external MAGE transfer excludes all `138` overlapping donors/families).
- Siblings and duplicates: **31% donor/family overlap (`138/443`)** with newer, larger, 5-ancestry `mage_731_cis_eqtl_genotypes` (`GERMLINE_MAGE_731_EQTL`), though measured by an independent RNA-seq consortium 11 years earlier (`PROV-6`/`PROV-7` companion study). External collections: BioGAPs.
- Better data: `mage_731_cis_eqtl_genotypes` (`n=719`, 5 superpopulations, 26 populations, 2024).
- Papers and pages: Lappalainen et al. 2013 (Nature, PMID 24037378).
- Metric: `rmse` (`MET-5`/`MET-8` fallback, noting `pearsonr`/`r2`); inputs none.
- Risks for /add-dataset: (1) Multi-target 300 eGenes (`BIO-MULTI`) + ultra-wide `p=23,086 >> N=443` (`BIO-WIDE`); (2) **`21` zero-variance SNPs** to drop (`CLEAN-5`); (3) **7 sequencing-lab technical batches (`geuvadis_sequencing_lab`)** + EUR/YRI ancestry stratification -> drop all 10 metadata columns and check batch effects; (4) `138` donors overlap MAGE (`is_mage_donor_or_family_overlap`); open Tier-A.
- Priority: gap 0, use case + (TWAS imputation), source + (Nature 2013 / EBI), shape 0 (`Tiny Data` n=443, p=23k, 300 targets), risk - (superseded by MAGE, 31% donor overlap, 7 lab batches, multi-target) -> 2nd Tier priority 1.

## Review

**Outcome:** added. Built as a matching canonical cis-eGene projection (`y_expr_ERAP2`, n=443 x 23,065 polymorphic SNPs, kinship-grouped) at `datasets/_dev/biogaps/geuvadis_462_cis_eqtl_genotypes/dataset.py`; the AI recommends keeping it strictly as a 2nd-Tier companion to the newer, larger MAGE cohort.

**Main points:** Keep Geuvadis as a secondary companion to MAGE (31.2% donor overlap and `one_feature` ERAP2 structure) or park it solely as an external transfer set?

**Issues for the curator:**

1. **Keep standalone Geuvadis ERAP2 projection or defer entirely to `mage_731_cis_eqtl_genotypes`?**

   * **Problem:**
     - Geuvadis shares 138 of 443 donors (31.2%) with the newer, larger, five-ancestry MAGE cohort on the same 300 harmonized eGenes[^1].
     - Like MAGE, the `y_expr_ERAP2` projection triggers the `one_feature` flag (`snp_chr5_96896995_A_G` alone scores RMSE 0.609 vs full LightGBM 0.637 and dense linear 1.299)[^2].
   * **Experiments:**

     | Evaluation | Model | Kinship-Grouped RMSE |
     |---|---|---|
     | Task probe (2,000 of 23,065 SNPs, seed 0) | Dummy | 1.326 |
     | Task probe (2,000 of 23,065 SNPs, seed 0) | Linear | 1.299 |
     | Task probe (2,000 of 23,065 SNPs, seed 0) | Selected linear | 1.278 |
     | Task probe (2,000 of 23,065 SNPs, seed 0) | Random Forest | 1.223 |
     | Task probe (2,000 of 23,065 SNPs, seed 0) | LightGBM | 0.637 |
     | Task probe (2,000 of 23,065 SNPs, seed 0) | Single SNP (`snp_chr5_96896995_A_G`) | 0.609 |
     | Full-matrix Stage B (top-2,000 train-var of 23,065) | Linear (shuffled 1.436) | 1.171 |
     | Full-matrix Stage B (top-2,000 train-var of 23,065) | LightGBM (shuffled 1.361) | 0.991 |

     Full 23,065-SNP Stage-A scan confirms zero all-NaN, zero constant (after dropping 21 monomorphic SNPs), and zero global scaling; group probe split gap is -0.007 (best LightGBM R^2 0.767).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as 2nd-Tier MAGE companion (implemented) | Ships 443 donors x 23,065 SNPs predicting `y_expr_ERAP2`, grouped by `family_id` | Enables reproducible cross-study eQTL transfer pairing with MAGE; 0 bundle errors | Smaller (n=443), narrower ancestry (EUR+YRI), 31.2% donor overlap with MAGE, `one_feature` flag |
     | B | Defer to MAGE as standalone benchmark | Retains Geuvadis only in the non-standard cross-study eQTL transfer spec | Eliminates partial donor overlap between standalone TabArena datasets | Loses standalone Geuvadis reproducibility folder |

   * **Recommendation:** B if deduplicating standalone LCL eQTL cohorts (keeping MAGE), or A for full BioGAPs parity. **Decision:** A or B?

   [^1]: **PROV-6**: 138 of 443 Geuvadis donors/families also appear in MAGE (2024), which profiles 719 donors across 5 superpopulations.
   [^2]: **TP-4**: ERAP2 expression is driven primarily by a single chromosome-5 cis-splicing LD block, triggering `one_feature` once discovered among 23,065 SNPs.

## Reference

@article{lappalainen2013transcriptome,
  title={Transcriptome and genome sequencing uncovers functional variation in humans},
  author={Lappalainen, Tuuli and Sammeth, Michael and Friedl{\"a}nder, Marc R and 't Hoen, Peter A C and Monlong, Jean and Rivas, Manuel A and Gonz{\`a}lez-Porta, Mar and Kurbatova, Natalja and Griebel, Thasso and Ferreira, Pedro G and others},
  journal={Nature},
  volume={501},
  pages={506--511},
  year={2013},
  doi={10.1038/nature12531}
}
