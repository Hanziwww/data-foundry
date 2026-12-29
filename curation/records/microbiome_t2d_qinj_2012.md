---
unique_name: microbiome_t2d_qinj_2012
name: Qin et al. 2012 Chinese Type 2 Diabetes Gut Microbiome (curatedMetagenomicData v3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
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
year: '2012'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nature11450
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: type 2 diabetes vs healthy control classification from Chinese stool shotgun metagenomes (Qin et al. 2012 Nature, n=344: 170 T2D / 174 controls, BioGAPs `MICROBIOME_T2D_QINJ_2012`); landmark MGWAS cohort with clean single-country sampling, but weak clinical decision fit (`USE-2`/`SEL-7` doubt: HbA1c/fasting glucose diagnose T2D directly) and well-documented post-diagnosis **metformin medication confounding** (Forslund et al. 2015 Nature) plus substantial age imbalance (`age_years` AUROC = 0.734).
- Source: Qin, Li, Cai et al., "A metagenome-wide association study of gut microbiota in type 2 diabetes", Nature 490:55-60 (2012, https://doi.org/10.1038/nature11450); Bioconductor `curatedMetagenomicData` v3 (`QinJ_2012`, Artistic-2.0). BioGAPs artifact: `344 x 1,092` (344/344 unique subjects, 170 T2D / 174 controls, 1,081 MetaPhlAn3 species proportions summing strictly to 1.0, 433 = 40.1% all-zero within-cohort columns, `CHN`, `IlluminaHiSeq`).
- Use case: metabolic biomarker / T2D gut-dysbiosis discrimination (`USE-1` weak / approximate: clinically, T2D is diagnosed by inexpensive blood glucose/HbA1c tests rather than stool metagenomics, and most cases are already diagnosed and medicated — `SEL-7` & treatment-confounding caveat; Forslund et al. 2015 Nature, https://doi.org/10.1038/nature15766, demonstrated that much of the apparent T2D microbiome signature in QinJ_2012 and KarlssonFH_2013 is driven by metformin treatment, which is not released per row here). Collection: Chinese hospital case-control cohort without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 sample/subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because `[CLI.meets]` later patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (1 sample/subject, single country `CHN`).
- Siblings and duplicates: paired cross-study T2D sibling of `microbiome_t2d_karlssonfh_2013`; overlaps `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData, MetAML.
- Better data: medication-stratified / treatment-naive incident T2D cohorts (Forslund et al. 2015 re-analysis) are scientifically cleaner but lack a larger single open TabArena-ready release.
- Papers and pages: Qin et al. 2012 Nature; Forslund et al. 2015 Nature (metformin confounding); Pasolli et al. 2016 (MetAML) & 2017 (`curatedMetagenomicData`).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; MetAML reports AUROC). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs, single-study constants, and 433 all-zero species (`CLEAN-5`); strong case-control age confounding (`age_years` alone AUROC = 0.734, T2D mean 53.5 vs control 41.7 yr; `Selection Bias`); unrecorded metformin exposure (post-diagnosis medication confounding, `SEL-7` / `## Review` open issue for human curators).
- Priority: gap 0, use case 0 (weak clinical decision vs HbA1c; approximate), source + (Nature 2012 + Bioconductor), shape 0 (n=344, balanced), risk - (metformin treatment confounding, age AUROC 0.734).

## Review

**Outcome:** added. Chinese Type 2 Diabetes stool metagenomics definition (`datasets/_dev/biogaps/microbiome_t2d_qinj_2012/dataset.py`, 344 subjects x 651 features, 0 errors, 0 warnings); recommended to weigh `TBD -> 2nd Tier` vs `No` due to unrecorded metformin confounding (Forslund et al. 2015) and HbA1c clinical availability.

**Main points:** Weigh unrecorded post-diagnosis metformin medication confounding and case-control age imbalance (`age_years` AUROC 0.734).

**Record judgment:** `TBD -> 2nd Tier` with serious domain caveat. Multi-family signal is solid (`probe task` LightGBM ROC AUC 0.782, RF 0.765, Linear 0.652 vs dummy 0.500; zero bundle warnings), but clinical diagnosis uses HbA1c/glucose and Forslund et al. 2015 showed strong metformin confounding.

**Issues for the curator:**

1. **Keep `microbiome_t2d_qinj_2012` as `2nd Tier` or retire due to metformin confounding and HbA1c diagnostic availability?**

   * **Problem:**
     - Type 2 diabetes is diagnosed clinically by routine HbA1c or fasting blood glucose rather than stool metagenomics, and most cases are already diagnosed and medicated[^1].
     - Forslund et al. 2015 (*Nature*) demonstrated that much of the gut-microbiome T2D signature in Qin 2012 reflects unrecorded metformin exposure rather than untreated disease, compounded by an 11.8-year age gap (`age_years` alone AUROC 0.734)[^2].
   * **Experiments:**

     | Probe | Dummy | Linear | RandomForest | LightGBM | Single feature (`age_years`) |
     |---|---|---|---|---|---|
     | `probe task` / `leak` (30 splits, ROC AUC) | 0.500 | 0.652 | 0.765 | 0.782 | 0.674 (probe fold) / 0.734 (full) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as `2nd Tier` (implemented) | Ships 344 balanced Chinese subjects with metformin/age caveats documented | Well-known benchmark cohort (`n=344`, 0 bundle warnings, strong signal) | Unrecorded metformin confounding and weak clinical utility vs HbA1c |
     | B | Drop `age_years` / `bmi` / `sex` | Evaluates microbiome-only signal | Removes direct age shortcut | Metformin confounding in microbial taxa remains |
     | C | Retire as `No` | Excludes cohort on retrospective treatment confounding | Strictly enforces clinical utility and treatment-naive diagnosis | Removes T2D from microbiome coverage |

   * **Recommendation:** A (parked in `2nd Tier` for human verdict between A and C). **Decision:** A, B, or C?

   [^1]: **SEL-7** / **USE-1** (Must): tasks whose target is already known or settled by a cheap routine assay require careful justification.
   [^2]: **USE-8** (Should): unrecorded post-diagnosis medication and recruitment age shift constitute major confounding.

## Reference

@article{qin2012metagenome,
  title={A metagenome-wide association study of gut microbiota in type 2 diabetes},
  author={Qin, Junjie and Li, Yingrui and Cai, Zhiming and Li, Shenghui and Zhu, Jianfeng and Zhang, Fan and Liang, Suisha and Zhang, Wenwei and Guan, Yuanlin and Shen, Dongqian and others},
  journal={Nature},
  volume={490},
  number={7418},
  pages={55--60},
  year={2012},
  doi={10.1038/nature11450}
}
