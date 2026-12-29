---
unique_name: msk_impact_2017_somatic_cancer_type
name: MSK-IMPACT Clinical Sequencing Pan-Cancer Cohort (Zehir et al., Nat Med 2017)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Random (IID)
- Many features
- Many class
collections:
- BioGAPs
original_source: Other
year: '2017'
collection_period: 2014-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nm.4333
- https://www.cbioportal.org/study/summary?id=msk_impact_2017
- https://datahub.assets.cbioportal.org/msk_impact_2017.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 10,117 MSK-IMPACT patients across 19 harmonized cancer families (min class 18 Thymus) on IMPACT341/410, downgraded to 2nd Tier because 73% of its patients (`7,382`) are superseded inside the newer, 2.5× larger `msk_met_2021_somatic_cancer_type` (`PROV-6`).
- Source: Zehir et al., "Mutational landscape of metastatic cancer revealed from prospective clinical sequencing of 10,000 patients", Nature Medicine 23(6):703-713 (2017; doi 10.1038/nm.4333; cBioPortal `msk_impact_2017`, Open Academic Terms); BioGAPs `D1_MSK_IMPACT_2017` (`10,117` unique patients × `1,515` union-panel features [`681` all-NaN + `2` zero-var cols -> ~832 active features], 19-class `harmonized_cancer_family` [min `18` Thymus, max `1,644` Lung], `47.32%` NaN across union).
- Use case: targeted-panel tissue-of-origin classification across 19 cancer families (`USE-1`); fit approximate (`Selection Bias`, tertiary cancer center known primaries). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center MSK, 1 tumor/patient); 2 panel versions (`IMPACT410`: 7,461, `IMPACT341`: 2,656).
- Siblings and duplicates: **73% patient overlap (`7,382`) with `msk_met_2021_somatic_cancer_type`** and `4,261` with `msk_chord_2024_somatic_cancer_type` (`PROV-6` earlier release of the same MSK-IMPACT program, though retaining 4 extra rare families like Thymus/Adrenal absent from MSK-MET 2021). External collections: BioGAPs.
- Better data: `msk_met_2021_somatic_cancer_type` (`n=25,775`, newer IMPACT468, larger per-class counts).
- Papers and pages: Zehir et al. 2017 (Nat Med, PMID 28481359).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) `PROV-6` heavy patient overlap with MSK-MET 2021; (2) `681` union-padding all-NaN cols + `2` zero-var cols to drop (`CLEAN-5`); (3) panel-version missingness shift (`IMPACT341` vs `IMPACT410`: Breast `15.8%` vs `11.0%`, Gynecologic `8.6%` vs `4.7%` -> `Class-dependent Recording`, drop `seq_assay_id`/`gene_panel`/`dna_panel_genes_measured`/`cancer_type`/IDs); (4) smallest class `Thymus` n=18 (`6`/fold in 3-fold CV, clears `BIO-TP5` `>=15`).
- Priority: gap + (`Multiclass Classification` thin), use case 0 (approx), source + (Nat Med 2017), shape + (10,117 patients, 19 classes), risk - (73% overlap with newer MSK-MET 2021, 681 all-NaN cols, panel shift) -> 2nd Tier priority 2.

## Review

**Outcome:** added. The MSK-IMPACT 2017 cohort (`10,117` patients x `828` somatic panel features across `19` cancer families) is defined in `datasets/_dev/biogaps/msk_impact_2017_somatic_cancer_type/dataset.py` with 0 bundle errors and 0 task-probe flags; the AI recommends keeping it in 2nd Tier because 73% of its patients (`7,382`) overlap with the 2.5x larger `msk_met_2021_somatic_cancer_type`.

**Main points:** Decide whether to keep MSK-IMPACT 2017 in 2nd Tier due to heavy patient overlap with MSK-MET 2021 (issue 1), and confirm retaining natural IMPACT341/410 panel missingness un-imputed (issue 2).

**Record judgment:** valid 2nd-Tier clinical sequencing cohort (`0` task flags, smallest test fold class = `6`, Probe 23 shared-profile lookup gain `-0.0076`), superseded in size by `msk_met_2021_somatic_cancer_type` though retaining 4 extra families (`CNS`, `Hematologic`, `Adrenal`, `Thymus`).

**Issues for the curator:**

1. **Keep MSK-IMPACT 2017 in 2nd Tier given 73% patient overlap with MSK-MET 2021?**

   * **Problem:**
     - Exactly 7,382 of the 10,117 patients (73.0%) appear in the newer, 2.5x larger `msk_met_2021_somatic_cancer_type` release (25,775 patients)[^1].
     - MSK-IMPACT 2017 covers 19 cancer families including 4 families absent from MSK-MET 2021 (`CNS` 655, `Hematologic` 186, `Adrenal` 26, `Thymus` 18), while MSK-MET 2021 adds `IMPACT468` and much larger sample sizes per class.
     - Shipping both in the same primary benchmark suite would double-count 7,382 Memorial Sloan Kettering patients.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (5 splits) | 2.6003 | 0.500 | prior frequencies |
     | LightGBM (best untuned) | 1.6192 | 0.893 | beats dummy on 5/5 splits (skill +0.377); 0 task flags |
     | Random Forest | 1.6234 | 0.890 | skill +0.376 |
     | Linear (L2) | 4.0836 | 0.825 | unregularized high-p multiclass overconfidence |
     | Single best feature | 2.4734 | 0.573 | `mut_TERT` (4x), `mut_APC` (1x) |
     | Leak probe (3 splits) | — | 0.889 | top single `dna_mut_panel_gene_rate` 0.653; Probe 23 lookup gain -0.0076 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in 2nd Tier while shipping MSK-MET 2021 as primary MSK cohort (implemented) | retains the clean definition in `datasets/_dev/biogaps/` without duplicating MSK patients in Tier 1 | prevents 73% patient duplication in Tier 1; preserves 19-class archive | does not ship CNS/Hematologic/Adrenal/Thymus in Tier 1 MSK |
     | B | Ship MSK-IMPACT 2017 instead of MSK-MET 2021 | promotes this 19-class release as the sole MSK benchmark | broader 19-class taxonomy | 2.5x smaller N; older IMPACT341/410 panels only |
     | C | Ship both releases together | includes both MSK cohorts in Tier 1 | covers both 19-class and 25k cohorts | double-counts 7,382 patients across benchmark tasks |

   * **Recommendation:** A, shipping `msk_met_2021_somatic_cancer_type` as the primary MSK representative and keeping `msk_impact_2017_somatic_cancer_type` in 2nd Tier. **Decision:** A, B, or C?

   [^1]: **PROV-6** (Should): when multiple releases of the same clinical programme overlap heavily in patients, ship the strongest single representative and park superseded releases in 2nd Tier.

2. **Keep IMPACT410-only genes with natural panel-era missingness un-imputed?**

   * **Problem:**
     - Genes added in IMPACT410 (n = 7,461) are structurally missing in IMPACT341 (n = 2,656), and cancer-family shares shift slightly between panels (Breast 15.8% vs 11.0%, Gynecologic 8.6% vs 4.7%)[^1].
     - Missingness indicators alone score 0.541 macro ROC-AUC in `probe leak` and reduce log loss by only 0.0161 over the dummy baseline (2.5843 vs 2.6004)[^2].
     - Dropping all 134 columns with any missing values yields nearly identical LightGBM log loss (1.3307 vs 1.3392 on fold 0) while removing 69 clinically assayed IMPACT410 genes.
   * **Experiments:**

     | Feature set / Probe | Features (`p`) | Log loss (fold 0) | Macro ROC-AUC |
     |---|---|---|---|
     | Dummy baseline | — | 2.6004 | 0.500 |
     | Missingness indicators only (all NaN masks) | 828 masks | 2.5843 | 0.534 (`probe leak` single mask max 0.541) |
     | Full cleaned panel (implemented) | 828 | 1.3392 | — |
     | Complete-only IMPACT341 core (no NaN cols) | 694 | 1.3307 | — |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 828 active features with natural missingness un-imputed (implemented) | retains IMPACT410 genes as published without imputation | respects no-imputation rule; missingness shortcut is minimal (0.0161 log loss) | minor class-dependent recording signal (0.541 AUC) |
     | B | Restrict to the 694 complete IMPACT341 core features | drops all 134 IMPACT410-only genes | zero missingness; removes panel-era indicator completely | discards 69 assayed IMPACT410 genes |

   * **Recommendation:** A, keeping natural panel missingness un-imputed since the missingness shortcut is negligible (0.6% of dummy log loss). **Decision:** A or B?

   [^1]: **LEAK-13** (Must): class-dependent recording differences across assay versions must be audited and quantified.
   [^2]: **CLEAN-2** (Must): natural missing values are left un-imputed for the benchmark pipeline.

## Reference

@article{zehir2017mutational,
  title={Mutational landscape of metastatic cancer revealed from prospective clinical sequencing of 10,000 patients},
  author={Zehir, Ahmet and Benayed, Ryma and Shah, Ronak H and Syed, Aijazuddin and Middha, Sumit and Kim, Hyunjae R and Srinivasan, Preethi and Gao, Jianjiong and Chakravarty, Debyani and Devlin, Sean M and others},
  journal={Nature Medicine},
  volume={23},
  number={6},
  pages={703--713},
  year={2017},
  doi={10.1038/nm.4333}
}
