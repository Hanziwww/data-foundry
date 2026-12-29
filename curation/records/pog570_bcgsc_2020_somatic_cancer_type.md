---
unique_name: pog570_bcgsc_2020_somatic_cancer_type
name: BC Cancer POG570 Metastatic Pan-Cancer WGS Cohort (Pleasance et al., Nature Cancer 2020)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Too Small
- Selection Bias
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
year: '2020'
collection_period: 2012-2017
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s43018-020-0050-6
- https://www.cbioportal.org/study/summary?id=pog570_bcgsc_2020
- https://datahub.assets.cbioportal.org/pog570_bcgsc_2020.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 525 metastatic pan-cancer WGS tumors (BC Cancer POG570, mapped to 750-gene panel union with only 1.12% NaN) across 11 cancer families, but 4 classes have only 11–15 patients (`<15` `BIO-TP5` Tier 1 floor), making it better suited as an external metastatic shift cohort than a standalone benchmark.
- Source: Pleasance et al., "Pan-cancer analysis of advanced patient tumors reveals interactions between therapy and genomic landscapes", Nature Cancer 1:452-468 (2020; doi 10.1038/s43018-020-0050-6; cBioPortal `pog570_bcgsc_2020`, Open Academic Terms); BioGAPs `D1_POG570_BCGSC_2020` (`525` unique patients × `1,515` features [`17` all-NaN + `101` zero-var cols -> ~1,397 active mutation+CNA features], 11-class `harmonized_cancer_family` [Breast 148, GI 109, Lung 61, ..., Hepatobiliary 15, CNS 14, HeadAndNeck 12, Hematologic 11], `1.12%` NaN).
- Use case: metastatic cancer tissue-of-origin classification from WGS/panel-projected somatic profiles (`USE-1`); fit approximate (small tertiary metastatic referral cohort). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center `BCGSC_Canada`, 1 tumor/patient).
- Siblings and duplicates: zero patient overlap with MSK/TCGA/OrigiMed/CUPLR; clean external Canadian WGS metastatic comparator. External collections: BioGAPs (`D1_POG570_BCGSC_2020`).
- Better data: `cuplr_wgs_tissue_of_origin` (`n=7,043` WGS), `msk_met_2021_somatic_cancer_type` (`n=25,775`).
- Papers and pages: Pleasance et al. 2020 (Nature Cancer, PMID 35121966).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) **`Too Small` rare classes (`TP-8`, `BIO-TP5` Tier 2)**: `Hematologic` (11), `HeadAndNeck` (12), `CNS` (14) yield only `3–4` test patients per 3-fold split; (2) drop `17` all-NaN, `101` zero-var cols, constant `dna_panel_genes_measured`, `cancer_type`, and IDs (`CLEAN-5`, `LEAK-10`); open cBioPortal download.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (approx), source + (Nature Cancer 2020), shape 0 (n=525, 3 classes <15), risk - (rare classes <15, 101 zero-var cols) -> 2nd Tier priority 2.

## Review

**Outcome:** added. The BC Cancer POG570 metastatic WGS somatic-panel cohort (`525` patients x `1,363` complete features across `11` cancer families) is defined in `datasets/_dev/biogaps/pog570_bcgsc_2020_somatic_cancer_type/dataset.py` with 0 bundle errors; the AI recommends keeping it in 2nd Tier (or reserving it as an external shift cohort) because three rarest classes hold fewer than 15 patients.

**Main points:** Decide whether to ship this small metastatic cohort standalone with 3–4 test patients per fold in its rarest three classes or keep it in 2nd Tier as an external shift comparator (issue 1).

**Record judgment:** valid 2nd-Tier external metastatic WGS cohort (`0` patient overlap with MSK, TCGA, OrigiMed, or CUPLR; `0%` missing values), limited standalone by its three smallest classes (`Hematologic` 11, `HeadAndNeck` 12, `CNS` 14).

**Issues for the curator:**

1. **Ship POG570 standalone despite three classes with 3–4 test patients per fold?**

   * **Problem:**
     - Three of the 11 cancer families (`Hematologic` 11, `HeadAndNeck` 12, `CNS` 14) fall below 15 patients, yielding only 3–4 test patients per fold in 3-fold cross-validation[^1].
     - The task probe flags `few_minority` across those three classes even though tuned/regularized families clearly beat the dummy baseline on log loss[^2].
     - Larger patient-disjoint somatic cohorts (`cuplr_wgs_tissue_of_origin`, `msk_met_2021_somatic_cancer_type`, `tcga_pancan_mc3_somatic_cancer_type`) already cover all 11 families at much higher per-class sample size.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (30 splits) | 2.0641 | 0.500 | prior frequencies |
     | Random Forest (best untuned) | 1.5660 | 0.840 | beats dummy on 30/30 splits (skill +0.244) |
     | Linear (L2) | 1.6951 | 0.859 | skill +0.179 |
     | LightGBM (untuned) | 1.9588 | 0.862 | overconfident on small N; `probe leak` all-features 0.862, missingness 0% |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 11 classes in 2nd Tier (implemented) | retains all 525 patients intact in `datasets/_dev/biogaps/` as a 2nd-Tier / shift benchmark | preserves exact source taxonomy; clean 0% NaN Canadian WGS shift comparator | 3–4 test patients per fold in three rarest classes |
     | B | Promote to main benchmark as-is | ships all 11 classes despite `few_minority` | adds a Canadian metastatic WGS dataset | noisy per-class log loss on `Hematologic`, `HeadAndNeck`, `CNS` |
     | C | Drop the three classes under 15 patients | restricts to 8 classes (`n = 488`, min `Hepatobiliary` 15) | clears the 5-per-fold floor | alters published cohort taxonomy |

   * **Recommendation:** A, keeping POG570 intact as a 2nd-Tier external shift cohort while shipping the larger Tier-1 D1 benchmarks. **Decision:** A, B, or C?

   [^1]: **TP-5** / **TP-8** (Must / Should) and **BIO-TP5**: standalone Tier-1 biomedical cohorts require at least 15 patients in the rarest class (>= 5 per test fold in 3-fold CV); cohorts with 8–14 patients in a class sit in Tier 2 unless promoted by a curator.
   [^2]: **CLEAN-17** (Should): rare classes are kept rather than silently dropped unless mathematically unsplitable.

## Reference

@article{pleasance2020pan,
  title={Pan-cancer analysis of advanced patient tumors reveals interactions between therapy and genomic landscapes},
  author={Pleasance, Erin and Titmuss, Emma and Williamson, Laura and Kwan, Helen and Culibrk, Luka and Zhao, Eric Y and Dixon, Katherine and Fan, Kevin and Bowlby, Reanne and Jones, Martin R and others},
  journal={Nature Cancer},
  volume={1},
  pages={452--468},
  year={2020},
  doi={10.1038/s43018-020-0050-6}
}
