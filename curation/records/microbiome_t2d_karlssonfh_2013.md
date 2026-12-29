---
unique_name: microbiome_t2d_karlssonfh_2013
name: Karlsson et al. 2013 European Women Type 2 Diabetes Gut Microbiome (curatedMetagenomicData v3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Not Representative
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
year: '2013'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nature12198
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: type 2 diabetes vs normal glucose control classification from stool shotgun metagenomes of 96 70-year-old European/Swedish women (Karlsson et al. 2013 Nature, BioGAPs `MICROBIOME_T2D_KARLSSONFH_2013`, 53 T2D / 43 controls); well age-matched by design (all ages 68-71), but narrow demographic scope (`100%` female, 84/96 Sweden -> `Not Representative`), weak clinical decision fit vs HbA1c (`USE-2`/`SEL-7` doubt), and established **metformin confounding** (Forslund et al. 2015 Nature).
- Source: Karlsson, Tremaroli, Nookaew et al., "Gut metagenome in European women with normal, impaired and diabetic glucose control", Nature 498:99-103 (2013, https://doi.org/10.1038/nature12198); Bioconductor `curatedMetagenomicData` v3 (`KarlssonFH_2013`, Artistic-2.0). BioGAPs artifact: `96 x 1,092` (96/96 unique female subjects after dropping IGT intermediate group: 53 T2D / 43 controls, 1,081 MetaPhlAn3 species proportions summing strictly to 1.0, 643 = 59.5% all-zero within-cohort columns, 438 active species, `IlluminaHiSeq`, 84 `SWE` + 12 across 8 other European countries).
- Use case: metabolic gut-microbiome T2D discrimination (`USE-1` weak / approximate: HbA1c diagnoses T2D directly; established T2D cases carry metformin treatment confounding per Forslund et al. 2015 Nature, https://doi.org/10.1038/nature15766; narrow cohort of 68-71 yr European women -> `Not Representative`, `Selection Bias`). Collection: Swedish elderly women cohort without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 sample/subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because `[CLI.meets]` later patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (1 sample/subject; 84/96 from Sweden and 6 countries with 1-2 subjects cannot form country groups).
- Siblings and duplicates: paired cross-study T2D sibling of `microbiome_t2d_qinj_2012`; overlaps `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData, MetAML.
- Better data: `microbiome_t2d_qinj_2012` (n=344, both sexes, wider age range).
- Papers and pages: Karlsson et al. 2013 Nature; Forslund et al. 2015 Nature; Pasolli et al. 2016/2017.
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; Karlsson 2013 and MetAML report AUROC). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), constant `sex=female` (`CLEAN-5`), IDs, single-study constants, tiny sparse `country` levels (6 single-class/singleton countries), and 643 all-zero species (`CLEAN-5`); `bmi` shifts with T2D (AUROC = 0.664, mean 28.4 vs 25.8); unrecorded metformin treatment confounding (`SEL-7`); small n=96 (`BIO-TP5` Tier 1 eligible: 43 controls, ~14/fold).
- Priority: gap 0, use case 0 (weak clinical fit + metformin confounding), source + (Nature 2013 + Bioconductor), shape - (n=96, 100% 70yo women), risk - (metformin confounding, `Not Representative`, larger sibling `microbiome_t2d_qinj_2012`).

## Review

**Outcome:** added. European postmenopausal women T2D stool metagenomics definition (`datasets/_dev/biogaps/microbiome_t2d_karlssonfh_2013/dataset.py`, 96 subjects x 440 features, 0 errors, 0 warnings); recommended to weigh `TBD -> 2nd Tier` vs `No` given metformin confounding and narrow 68-71-year-old women sampling.

**Main points:** Weigh narrow demographic scope (100% 68-71-year-old European women), unrecorded metformin confounding, and HbA1c clinical availability.

**Record judgment:** `TBD -> 2nd Tier` with strong epidemiological caveats (`probe task` RF ROC AUC 0.761, LightGBM 0.715, Linear 0.618 vs dummy 0.500; zero bundle warnings after dropping constant `sex` and sparse `country`).

**Issues for the curator:**

1. **Keep `microbiome_t2d_karlssonfh_2013` as `2nd Tier` or retire on metformin confounding and narrow population scope?**

   * **Problem:**
     - All 96 subjects are 68-71-year-old European women (constant `sex` dropped), limiting generalizability, while HbA1c/glucose diagnose T2D directly[^1].
     - Forslund et al. 2015 (*Nature*) showed substantial unrecorded metformin medication confounding in this exact cohort alongside case-control BMI imbalance (`bmi` AUROC 0.674)[^2].
   * **Experiments:**

     | Probe | Dummy | Linear | RandomForest | LightGBM | Top single feature |
     |---|---|---|---|---|---|
     | `probe task` / `leak` (30 splits, ROC AUC) | 0.500 | 0.618 | 0.761 | 0.715 | `sp_Alistipes_shahii` (0.732) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as `2nd Tier` (implemented) | Ships 96 subjects (438 active species + `age_years`, `bmi`, 0 warnings) | Cleanly formatted paired T2D cohort for cross-study transfer with Qin 2012 | Narrow 68-71yo female sample; unrecorded metformin confounding |
     | B | Retire as `No` | Excludes cohort | Avoids narrow population and treatment confounding | Loses European T2D transfer cohort |

   * **Recommendation:** A (parked in `2nd Tier` for human verdict). **Decision:** A or B?

   [^1]: **SEL-7** / **USE-8** (Must/Should): narrow demographic slice and routine clinical HbA1c availability reduce clinical deployment fit.
   [^2]: **USE-8** (Should): unrecorded metformin therapy confounds microbial signatures in established T2D cohorts.

## Reference

@article{karlsson2013gut,
  title={Gut metagenome in European women with normal, impaired and diabetic glucose control},
  author={Karlsson, Fredrik H and Tremaroli, Valentina and Nookaew, Intawat and Bergstr{\"o}m, G{\"o}ran and Behre, Carl Johan and Fagerberg, Bj{\"o}rn and Nielsen, Jens and B{\"a}ckhed, Fredrik},
  journal={Nature},
  volume={498},
  number={7452},
  pages={99--103},
  year={2013},
  doi={10.1038/nature12198}
}
