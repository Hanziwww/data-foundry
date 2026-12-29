---
unique_name: delfi_lucas_lung_cancer_cfdna_2021
name: DELFI LUCAS Plasma cfDNA Fragmentomics Lung Cancer Detection Cohort (Mathios et al. 2021)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: Github
year: '2021'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41467-021-24994-w
- https://github.com/cancer-genomics/reproduce_lucas_wflow
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: flagship prospective liquid-biopsy cfDNA fragmentomics lung cancer detection cohort (Mathios et al. 2021 *Nat Commun*, DELFI / LUCAS, `n = 796` plasma draws from `792` unique patients x `985` GC-corrected fragmentomic features, `0%` NaN, compact `4.1 MB`), published with an explicit ML diagnostic classifier validated on an independent external cohort.
- Source: Mathios, Johansen, Cristiano et al., "Detection and characterization of lung cancer using cell-free DNA fragmentomes", *Nature Communications* 12(1):5060 (2021), https://doi.org/10.1038/s41467-021-24994-w (PMID 34417454); open reproducible workflow at https://github.com/cancer-genomics/reproduce_lucas_wflow. BioGAPs `ME2_DELFI_LUCAS_2021` harmonizes `796` plasma profiles (`792` unique `patient_id`s — **4 repeat-draw donors**) x `985` GC-corrected short/long fragmentation ratios & chromosomal-arm z-scores (`0.0041 GiB`, `0.00%` NaN, `0` all-NaN, `0` zero-variance, `row_sum_AUC = 0.517`, SHA-256 `5b14d0d76fe8...`): `175` lung/thoracic cancers (`22.0%` pos: 86 adenocarcinoma, 29 squamous, 15 lung metastases, 11 SCLC, 9 large-cell, etc.) vs `621` non-cancer (`534` healthy + `87` benign pulmonary nodules).
- Use case: non-invasive blood triage of high-risk individuals or pulmonary-nodule clinic referrals for low-dose CT / diagnostic bronchoscopy (`USE-1`, `BIO-CC`); LUCAS Denmark (`n=365`: `129` cancer / `87` benign / `149` non-cancer referrals) is a prospective diagnostic workup cohort, while the external `Validation_Cohort` (`n=431`: `46` cancer / `385` healthy, `0` benign) is a separate screening/case-control validation (`fit='approximate'` due to site prevalence shift & mixed control designs, `USE-8`). Collection: prospective & validation clinic cohorts accrued over time without per-sample dates in the harmonized feature table (`Samples: Over Time`, `Time: Lost`), with 4 patients having repeat draws (`Entities: Recur`); type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.groups` (`Grouped (NON-IID)` · `ForcedGroupedFromTemporal`) grouped strictly on `patient_id` (`792` unique donors) to eliminate repeat-draw leakage (`LEAK-17`, `SPLIT-24`). The two `collection_site` cohorts (`LUCAS_Denmark_Discovery` vs `Validation_Cohort`) are too few for grouped CV (`SPLIT-33`) but provide a natural BioGAPs OOD transfer pair (`LUCAS -> Validation`).
- Siblings and duplicates: `delfi_liver_cancer_cfdna_2023` (Foda 2023 HCC) and `delfi_ovarian_cancer_cfdna_2024` (Medina 2024 ovarian) share the 985-feature DELFI schema on distinct cancer cohorts (`0` cross-cohort donor overlap verified, `PROV-4`/`PROV-7`); `cancerseek_blood_cancer_detection` is a different assay/study.
- Better data: none in open cfDNA fragmentomics lung cancer detection.
- Papers and pages: Mathios et al. 2021 (above); GitHub `reproduce_lucas_wflow`.
- Metric: paper evaluates DELFI primarily by ROC-AUC (with sensitivity at fixed specificity operating points across stages) -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `MET-9`, `BIO-MET`).
- Risks for /add-dataset: (1) **Repeat-draw grouping (`LEAK-17`, `SPLIT-24`)**: 4 patients have 2 draws (`796` rows / `792` donors) -> MUST group on `patient_id` and drop `sample_id`/`patient_id`/`collection_site`/`tissue_of_origin`/`disease_state` from `X` (`LEAK-10`, `LEAK-33`); (2) **Site prevalence & control-composition shift (`Selection Bias`, `BIO-CC`)**: `LUCAS_Denmark_Discovery` has `35.3%` cancer (`87` benign controls) vs `Validation_Cohort` `10.7%` cancer (`0` benign controls) — check whether site-specific sequencing depth/fragmentation shift acts as a proxy (`Class-dependent Recording` probe); (3) **Omitted clinical covariates (`USE-4`/`USE-6`)**: smoking pack-years, age, CEA, and CT nodule status used in the paper's multimodal model are absent from the harmonized fragmentomics Parquet (fragmentome-only benchmark).
- Priority: gap 0, use case + (flagship prospective liquid biopsy with published ML model), source + (*Nat Commun*, reproducible GitHub), shape + (`796 x 985`, 0% NaN, compact), risk 0 (4 repeat donors easily grouped, site shift).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/delfi_lucas_lung_cancer_cfdna_2021/dataset.py` (796 draws from 792 unique patients x 985 DELFI fragmentomic features, grouped on `patient_id`); the AI recommends shipping it.

**Main points:** Keep the pooled discovery + validation cohort without clinical covariates?

**Record judgment:** valid. Flagship prospective plasma cfDNA fragmentomics lung cancer cohort with strong multi-family signal (Stage B ROC-AUC 0.870 linear, 0.874 LightGBM vs 0.46–0.53 shuffled; official task probe LightGBM 0.875 across 30 splits, zero flags).

**Issues for the curator:**

1. **Pool the LUCAS Denmark discovery and external validation cohorts in one fragmentome-only task?**

   * **Problem:**
     - The discovery cohort has 35.3% cancer including 87 benign pulmonary controls, whereas the validation cohort has 10.7% cancer against healthy controls only[^1].
     - Clinical covariates from the paper (age, smoking pack-years, CEA, CT nodule status) are absent from the harmonized fragmentomics table[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship pooled 796-row fragmentome table grouped by patient (implemented) | evaluates cfDNA fragmentomics across both cohorts with 4 repeat-draw donors blocked | larger sample size (175 cancers); zero repeat-donor leak; matches published fragmentome feature set | mixes benign-nodule and healthy-control recruitment regimes; omits clinical covariates |
     | B | Restrict to LUCAS Denmark discovery only (n=365) | keeps only prospective clinic referrals with benign controls | uniform prospective clinic population | halves sample size; loses external validation diversity |

   * **Recommendation:** A, with `fit="approximate"` documenting both control-mix shift and fragmentome-only inputs. **Decision:** A or B?

   [^1]: **USE-8** / **BIO-CC**: case-control prevalence enrichment and mixed control designs require `fit="approximate"` and explicit selection-bias disclosure.
   [^2]: **USE-4** / **USE-6**: omitted clinical covariates that a clinician would also have at the decision point must be stated in the fit reason.

## Reference

@article{mathios2021detection,
  title={Detection and characterization of lung cancer using cell-free DNA fragmentomes},
  author={Mathios, Dimitrios and Johansen, Julia S and Cristiano, Stephen and Medina, Jamie E and Phallen, Jillian and Larsen, Kristin R and Bruhm, Daniel C and Niknafs, Noushin and Ferreira, Leonardo and Adleff, Vilmos and others},
  journal={Nature Communications},
  volume={12},
  number={1},
  pages={5060},
  year={2021},
  doi={10.1038/s41467-021-24994-w}
}
