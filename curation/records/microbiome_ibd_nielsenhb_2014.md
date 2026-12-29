---
unique_name: microbiome_ibd_nielsenhb_2014
name: Nielsen et al. 2014 MetaHIT Inflammatory Bowel Disease Gut Microbiome (curatedMetagenomicData v3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2014'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nbt.2939
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: inflammatory bowel disease vs healthy control classification from European MetaHIT stool metagenomes (Nielsen et al. 2014 Nat Biotechnol, BioGAPs `MICROBIOME_IBD_NIELSENHB_2014`, raw n=318: 82 IBD / 236 controls); **MAJOR `LEAK-14` COUNTRY CONFOUNDING DISCOVERED ON AUDIT** — all 177 Danish (`DNK`) subjects are healthy controls (0 IBD cases), whereas the Spanish (`ESP`) cohort holds 82 IBD cases and 59 controls; filtering to `country == "ESP"` (n=141) completely eliminates the massive age/BMI/geography confounding and rescues a valid Stage 2 cohort.
- Source: Nielsen, Almeida, Juncker et al., "Identification and assembly of genomes and genetic elements in complex metagenomic samples without using reference genomes", Nature Biotechnology 32:822-828 (2014, https://doi.org/10.1038/nbt.2939); Bioconductor `curatedMetagenomicData` v3 (`NielsenHB_2014`, Artistic-2.0). BioGAPs artifact: `318 x 1,092` (318/318 unique baseline subjects, 82 IBD / 236 controls, 1,081 MetaPhlAn3 species proportions summing to 1.0, 506 = 46.8% all-zero within-cohort columns, `IlluminaHiSeq`), spanning `DNK` (177 controls / 0 IBD) and `ESP` (59 controls / 82 IBD).
- Use case: stool metagenomic IBD screening/triage (`USE-1`, `BIO-CC`); fit approximate (established IBD hospital cases vs healthy controls, medication/diet effects, `Selection Bias`). Collection: MetaHIT European cohorts without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 sample/subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) after applying the `LEAK-14` filter to `country == "ESP"` (`n=141`: 82 IBD / 59 controls, single country) because `[CLI.meets]` later patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no. Cannot group by `country` on the unfiltered 318-row table because `DNK` has 0 cases (`splits_test_single_class`).
- Siblings and duplicates: paired cross-study IBD sibling of `microbiome_ibd_hmp2_2019`; overlaps `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData.
- Better data: `microbiome_ibd_hmp2_2019` (single-country US cohort with non-IBD GI symptomatic controls).
- Papers and pages: Nielsen et al. 2014 Nat Biotechnol; Pasolli et al. 2017 (`curatedMetagenomicData`).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`). Inputs: none.
- Risks for /add-dataset: **CRITICAL `LEAK-14` / `Class-dependent Recording` FIX**: on the unfiltered 318-row BioGAPs table, `country == "DNK"` is 177 controls / 0 IBD (100% control cohort from Denmark pooled with Spanish cases/controls!), driving severe demographic confounding (`age_years` inverted AUROC = 0.774 [52.1 vs 40.6 yr]; `bmi` inverted AUROC = 0.720 [28.1 vs 23.8]). Restricting strictly to `country == "ESP"` (`n=141`: 82 IBD / 59 controls, `BIO-TP5` Tier 1 eligible) eliminates BOTH country batch leakage AND demographic shift (`ESP` `age_years` mean 40.56 IBD vs 40.59 ctrl, AUROC = 0.516; `bmi` 23.84 vs 24.61, AUROC = 0.439)! Also strip `study_condition` (`LEAK-10`), `country`, IDs, and constant/zero-var species.
- Priority: gap 0, use case 0 (approximate), source + (Nat Biotechnol 2014 + Bioconductor), shape - (n=141 clean ESP subcohort after `LEAK-14` drop), risk - (severe `DNK` control-only cohort confounding in raw table; established IBD treatment confounding).

## Review

**Outcome:** added. Rescued Spanish MetaHIT IBD stool metagenomics definition (`datasets/_dev/biogaps/microbiome_ibd_nielsenhb_2014/dataset.py`, 141 Spanish subjects x 528 features, 0 errors, 0 unaccepted warnings) after filtering out 177 confounded Danish control-only rows.

**Main points:** Confirm the `country == "ESP"` subcohort filter (`n=318 -> 141`) that eliminates 100%-control Danish batch confounding and demographic imbalance.

**Record judgment:** valid `TBD -> 2nd Tier` cohort once restricted to Spain (`probe task` RF ROC AUC 0.762, LightGBM 0.721 vs dummy 0.500; zero leaks; top predictors are genuine IBD taxa such as *Gemmiger formicilis*).

**Issues for the curator:**

1. **Keep the Spanish-only (`country == "ESP"`, `n=141`) filter that drops 177 Danish control-only subjects?**

   * **Problem:**
     - In the raw 318-row BioGAPs table, all 177 Danish (`DNK`) participants are healthy controls with zero IBD cases, creating severe country and age/BMI confounding (`age_years` inverted AUROC 0.774, `bmi` 0.720)[^1].
     - Filtering strictly to `country == "ESP"` (`n=141`: 82 IBD / 59 controls) eliminates both geography confounding and demographic imbalance (`ESP` age AUROC 0.516, BMI 0.439) while keeping strong microbial signal (`RF` ROC AUC 0.762).
   * **Experiments:**

     | Subset | N (IBD / Ctrl) | Age AUROC | BMI AUROC | `probe task` RF / LGBM ROC AUC |
     |---|---|---|---|---|
     | Raw (`DNK` + `ESP`) | 318 (82 / 236) | 0.774 (inv) | 0.720 (inv) | Confounded by country |
     | Spanish only (`ESP`, implemented) | 141 (82 / 59) | 0.516 | 0.439 | 0.762 / 0.721 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `country == "ESP"` filter (implemented) | Ships 141 deconfounded Spanish participants | Completely removes country, age, and BMI recording shortcuts; genuine microbial signal | Smaller `n=141`; established IBD treatment confounding remains |
     | B | Retire as `No` | Excludes dataset due to raw table confounding | Conservative against established IBD treatment effects | Discards a cleanly deconfounded `n=141` cohort |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-14** (Must): class-dependent site/country recording where one country supplies exclusively controls must be removed or rejected.

## Reference

@article{nielsen2014identification,
  title={Identification and assembly of genomes and genetic elements in complex metagenomic samples without using reference genomes},
  author={Nielsen, H Bj{\o}rn and Almeida, Mathieu and Juncker, Agnieszka Sierakowska and Rasmussen, Simon and Li, Junhua and Sunagawa, Shinichi and Plichta, Damian R and Gautier, Laurent and Pedersen, Anders G and Le Chatelier, Emmanuelle and others},
  journal={Nature Biotechnology},
  volume={32},
  number={8},
  pages={822--828},
  year={2014},
  doi={10.1038/nbt.2939}
}
