---
unique_name: biogaps_distill_hrdetect_brca
name: BioGAPs Isolated Distillation + Independent BRCA1/2 Biallelic HRD Evaluation (Davies 2017 / SCAN-B / CHORD)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Non-IID (Grouped)
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2017'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/nm.4292
- https://doi.org/10.1038/s41467-020-19406-4
- https://doi.org/10.1038/s41591-019-0582-4
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: isolated BioGAPs HRDetect distillation module (`SEL-5` excludes predicting `hrdetect_teacher_score`), BUT uniquely ships an **independent observed genetic ground-truth label `brca_biallelic_status`** (`76/495 = 15.4%` in the 5-cohort panel/WES evaluation set, strictly excluding Davies 2017's 560 training tumors!) plus `chord_pancancer_independent_wgs` (`3,523` non-training WGS tumors, `60` BRCA biallelic), enabling a non-circular PARP-inhibitor HRD projection.
- Source: Davies et al., "HRDetect is a predictor of BRCA1 and BRCA2 deficiency based on mutational signatures", Nature Medicine 23:517-525 (2017; doi 10.1038/nm.4292), Staaf et al., Nature Medicine 25:1526-1533 (2019; SCAN-B TNBC, doi 10.1038/s41591-019-0582-4), and Nguyen et al. (CHORD, Nat Commun 11:5584, 2020; doi 10.1038/s41467-020-19406-4, CC BY 4.0); BioGAPs `DISTILLATION/HRDETECT_PILOT` (`hrdetect_pilot_independent_eval.parquet`: `495` independent patients × `58` panel/WES mutational features [`22.81%` NaN, `2` zero-var cols] across `5` cohorts [`SCAN_B_TNBC` 237, `DAVIES2017_PANCREATIC_VAL96` 96, `DAVIES2017_BREAST_VAL80` 80, `DAVIES2017_OVARIAN_VAL73` 73, `DAVIES2017_NEOADJUVANT_PRE` 9]; observed `brca_biallelic_status`: `76` pos [`15.35%`] / `419` neg; `hr_gene_biallelic_or_meth_status`: `139` pos [`28.08%`]; `0` teacher-training samples verified).
- Use case: a precision-oncology tumor board predicts biallelic BRCA1/2 homologous recombination deficiency (`brca_biallelic_status`) from targeted panel/WES somatic mutational signatures to select patients for PARP-inhibitor or platinum chemotherapy when full WGS + germline/methylation testing is unavailable (`USE-1`, `BIO-DISTILL`); fit approximate (5 heterogeneous retrospective validation cohorts with `22.8%` block missingness across panel vs WES features). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` Grouped · `UnseenGroup` (leave-cohort-out across the 5 independent cohorts, or stratified patient-level CV noting `DAVIES2017_NEOADJUVANT_PRE` has only `n=9` -> check positives per cohort in Stage 2).
- Siblings and duplicates: strictly isolated under BioGAPs `DISTILLATION` Anti-Circularity Rules 1–5; `chord_pancancer_independent_wgs.parquet` shares HMF+PCAWG WGS tumors with `cuplr_wgs_tissue_of_origin` for a distinct HRD target (`PROV-7`). External collections: BioGAPs (`HRDETECT_PILOT` / `TEACHER_HRDETECT`).
- Better data: none open at Tier-A for pan-cancer panel/WES somatic HRD with biallelic BRCA ground truth.
- Papers and pages: Davies et al. 2017 (Nat Med); Staaf et al. 2019 (Nat Med); Nguyen et al. 2020 (CHORD, Nat Commun).
- Metric: `roc_auc` on `brca_biallelic_status` (`MET-5`, Davies 2017 & CHORD rank BRCA1/2 deficiency detection by AUROC/AUPRC); inputs none.
- Risks for /add-dataset: (1) **STRICT ANTI-CIRCULARITY (`BIO-DISTILL`, `SEL-5`)**: NEVER predict `hrdetect_teacher_score` or `hrdetect_teacher_binary_0_7` as a Data Foundry target, and NEVER allow `hrdetect_*`, `hr_gene_biallelic_or_meth_status`, `brca_gene`, `brca_monoallelic`, `treatment_*`, `include_act_analysis`, `scanb_*` (post-baseline survival/treatment outcomes!) into `X` (`LEAK-10`)! (2) **Cohort-dependent feature missingness (`LEAK-13`)**: `22.8%` overall NaN (`69.1%` max col NaN) arises because `panel_*` vs `wes_*` features differ across cohorts -> audit class-conditional missingness in Stage 2 probes! (3) Drop `2` zero-var cols (`CLEAN-5`) and verify `is_teacher_training_sample == False` on 100% of rows; (4) `n=495` (`76` pos, `Tiny Data`); open CC BY 4.0 / academic.
- Priority: gap 0, use case + (PARP-inhibitor HRD clinical decision on independent biallelic BRCA), source + (Nat Med 2017/2019 + CHORD), shape 0 (`Tiny Data` n=495, 5 cohorts), risk - (isolated distillation module requiring strict teacher-column stripping, 22.8% cohort-dependent NaN) -> 2nd Tier priority 2.

## Review

**Outcome:** added. Built as a strictly non-circular independent-ground-truth projection (`brca_biallelic_status`, n=495 across 5 non-training cohorts, zero HRDetect teacher columns) at `datasets/_dev/biogaps/biogaps_distill_hrdetect_brca/dataset.py`; the AI recommends keeping it in 2nd Tier and deciding whether to drop the 9-patient neoadjuvant fold.

**Main points:** Retain all five leave-one-cohort-out studies (including 9-patient `DAVIES2017_NEOADJUVANT_PRE` with 2 positives) or restrict to the four well-powered cohorts (n=486, >=5 positives per fold)?

**Issues for the curator:**

1. **Keep the 9-patient `DAVIES2017_NEOADJUVANT_PRE` cohort in leave-one-cohort-out CV?**

   * **Problem:**
     - Stripping all 20 teacher/outcome columns and 18 SCAN-B-only columns yields a clean 25-feature non-circular HRD benchmark with strong cross-cohort ROC-AUC[^1].
     - One of the five published validation cohorts (`DAVIES2017_NEOADJUVANT_PRE`) contains only 9 patients (2 positives) and lacks `wes_e_1`, causing `few_minority` and `unstable` task-probe flags[^2].
   * **Experiments:**

     | Model | 5-Cohort LOGO ROC-AUC |
     |---|---|
     | Dummy | 0.500 |
     | Linear | 0.801 |
     | Single feature (wes_del_mh_prop / wes_e_3) | 0.816 |
     | Random Forest | 0.918 |
     | LightGBM | 0.936 |

     Leak probe confirms COSMIC signature 3 (`wes_e_3`, a genuine biological HRD mutational signature) is the top predictor; group probe split gap is -0.003 (best across groups LightGBM 0.829 across all 5 cohorts).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 5 non-training cohorts (implemented) | Retains all 495 independent validation patients in 5-fold LOGO | Preserves 100% of BioGAPs's published non-training evaluation table; strong LGBM ROC-AUC (0.936) | 9-patient fold has only 2 positives, triggering `few_minority` and `unstable` flags |
     | B | Drop `DAVIES2017_NEOADJUVANT_PRE` (4-cohort LOGO) | Ships 486 patients across 4 cohorts (5, 7, 30, 32 positives) | Every test fold meets the >=5-positive floor and removes the `wes_e_1` fold missingness | Drops 9 published patients and leaves 4 LOGO folds |

   * **Recommendation:** B if strict >=5 positives per test fold is enforced; A if preserving all 495 published patients takes priority. **Decision:** A or B?

   [^1]: **SEL-5** and **LEAK-10**: all HRDetect teacher scores and post-baseline survival/treatment columns are excluded so only independent genetic `brca_biallelic_status` is predicted from somatic mutational signatures.
   [^2]: **TP-5**: binary test folds with fewer than 5 minority rows flag `few_minority` in the task probe and raise fold-to-fold variance.

## Reference

@article{davies2017hrdetect,
  title={HRDetect is a predictor of BRCA1 and BRCA2 deficiency based on mutational signatures},
  author={Davies, Helen and Glodzik, Dominik and Morganella, Sandro and Yates, Lucy R and Staaf, Johan and Zou, Xueqing and Ramakrishna, Manasa and Martin, Sancha and Boyault, Sandrine and Sieuwerts, Anieta M and Simpson, Peter T and King, Tari A and Raine, Keiran and Eyfjord, Jorunn Erla and Kong, Gu and Borg, {\AA}ke and Birney, Ewan and Stunnenberg, Hendrik G and van de Vijver, Marc and B{\o}rresen-Dale, Anne-Lise and Martens, John W M and Span, Paul N and Lakhani, Sunil R and Vincent-Salomon, Anne and Sotiriou, Christos and Tutt, Andrew and Thompson, Alastair M and Van Laere, Steven and Richardson, Andrea L and Viari, Alain and Campbell, Peter J and Stratton, Michael R and Nik-Zainal, Serena},
  journal={Nature Medicine},
  volume={23},
  pages={517--525},
  year={2017},
  doi={10.1038/nm.4292}
}
