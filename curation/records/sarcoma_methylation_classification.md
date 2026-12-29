---
unique_name: sarcoma_methylation_classification
name: 'Sarcoma classification by DNA methylation profiling: reference set (1,077) and validation set (428), GEO GSE140686'
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Many features
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
collections:
- BioGAPs
original_source: Other
year: '2020'
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
source_links:
- https://doi.org/10.1038/s41467-020-20603-4
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140686
- https://www.molecularsarcomapathology.org
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 3: the DKFZ sarcoma reference set behind the online sarcoma methylation classifier, 1,077 tumours from as many patients in 62 tumour and 3 control classes. It is very wide, and its classes were designated by clustering the same profiles, though 48 of the 62 tumour classes match one WHO entity.
- Source: Koelsche et al., "Sarcoma classification by DNA methylation profiling", Nature Communications 12:498 (2021) (https://doi.org/10.1038/s41467-020-20603-4, read on Europe PMC, PMC7819999). Data: GEO GSE140686 (submitted 2019-11-19, public 2020-03-01), "DNA methylation classification reference set (1077) and validation set (428) of 1505 sarcoma samples" on 450k (GPL13534) and EPIC (GPL21145) arrays; a processed matrix and a signal-intensity matrix per platform, plus the IDATs (`GSE140686_RAW.tar`). The GEO sample characteristics carry no class ("tissue: sarcoma", "material preparation: FFPE"); "Supplementary Data 1 indicates the IDAT file names for each case", with age, sex and location. After the paper's probe filters, 428,230 probes remain.
- Use case: a pathologist confirms or revises the type of a soft-tissue or bone tumour from its methylation profile at diagnosis. The authors run "a free upload service" at molecularsarcomapathology.org; in the validation cohort, of 59 cases where histology and a confident prediction disagreed, "The initial diagnosis was revised in favour of the predicted methylation class in 29/59 cases". Fit direct for the reference classes. Regime IID by patient ("All samples of the reference and validation set are from individual/different patients"); the contributing centres were not checked.
- Siblings and duplicates: `sarcoma` (`Yes`, TCGA, 201 patients, 4 classes) is the same task from another source, so its own record and no duplicate (PROV-4). `cns_tumor_methylation_classification` (`TBD -> Yes`, the same lab's CNS reference set) and `srbct_prediction` (the small-round-cell differential, by expression) are related tasks. No other record of GSE140686. External collections: not checked (web search budget used up).
- Better data: found as better data for `sarcoma` (the data-scouting run of 2026-10-30/31); no further search.
- Papers and pages: the Nature Communications paper; molecularsarcomapathology.org.
- Metric: the paper reports for cross-validation "an estimated error rate of 1.95% for raw scores and 0.65% for calibrated scores and a multi-class area under receiver operating characteristic curve of 0.99 and a Brier score of 0.05" (Results, "Development of the sarcoma classifier"): three metrics side by side, none named as the criterion, so the fallback `log_loss` (MET-5, MET-8; as for `cns_tumor_methylation_classification`). The calibrated-score cut-off of 0.9 decides whether a case gets a class at all, not which one, so MET-7 does not apply. Inputs none.
- Risks for /add-dataset: the classes come from "Unsupervised clustering, respecting the minimal number of seven cases per group": 48 "corresponded to distinct WHO entities (category 1)", 9 are subsets of a WHO entity (category 2), 3 combine entities (category 3) and 2 are novel entities (category 4). SEL-4 asks to re-target the category 2 and 4 classes to the WHO entity or drop them; the curator decides. The paper corrected material and array type with `removeBatchEffect` over all samples: if the GEO processed matrix carries this, rebuild from the IDATs per sample or note it (LEAK-30). A probe selection must not see the test rows (LEAK-31). Classes of 7 cases leave 1-2 per test fold (TP-5, TP-8). The 3 control classes are not tumours (USE-8). The labels join by IDAT name; where the validation set's labels are published was not found.
- Priority: gap + (multiclass thin, 24 accepted), use case + (the source runs the classifier for diagnosis), source + (Nature Communications, GEO), shape 0 (1,077 samples, one kind of feature, classes of 7), risk - (clustering-designated classes, batch correction, probe selection).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through better data for `sarcoma`.
- as published: 1,505 sarcoma samples, one per patient: reference set 1,077 cases in 62 tumour + 3 control methylation classes, validation set 428; Illumina 450k (GPL13534) and EPIC (GPL21145) arrays, IDATs plus ...; target: methylation class / sarcoma type of the tumour (the same quantity as sarcoma's reviewed histological type, across 62 soft-tissue and bone types instead of 4); access: open (GEO; labels in the paper's Supplementary Data 1).
- Why: same task as sarcoma (type a sarcoma from its omic profile; the record's own use case cites Koelsche et al. 2021 as the real use) with the same kind of features (per-sample methylation beta values) known at diagnosis; also covers the small-blue-round-cell differential (Ewing, rhabdomyosarcoma, CIC/BCOR, an SBRCT ...
- Adds: 5x the patients (1,077 against 201), all sarcoma types instead of 5 TCGA types, per-sample IDATs so no all-patient preprocessing (the sarcoma record's kept leak); risks: very wide (450k/850k probes, two array types), category-4 classes were defined from methylation clusters (label partly derived from the features), ...

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME1_GSE140686` (`1,505 x 408,768` intersected 450K/EPIC v1 probes, float32, `2.064 GiB`, `0.00%` NaN, beta in `[0.0, 1.0]`, SHA-256 `5f7a7337565d...`), combining Koelsche et al. 2021 reference (`1,077`) and validation (`428`) cohorts with Supplementary Data 1 labels joined (`101` `who_entity` classes including `28` `is_control_tissue` rows -> `USE-8` drop option). **Key wrinkles confirmed by inspection:** (1) **`SEL-4` residual circularity**: measured concordance `who_entity == capper_who_mapped_entity` is **`100.0%` (`1.000`)** across all 1,505 rows (`is_ambiguous_mapping = False` everywhere), meaning BioGAPs's `who_entity` remains 1:1 tied to Koelsche's methylation reference class (including category-2/4 cluster-designated classes; requires human `SEL-4` check). (2) **Severe `TP-8` long-tail**: across 101 classes (min=1, median=9.0, max=81), `22` are singletons, `25 < 3`, `27 < 5`, and `56 < 10` (`BIO-TP5` filtering `n >= 3` or sarcoma-family grouping needed for 3-fold CV). (3) **Cross-platform & material shift (`BIO-CC`)**: mixes `485` 450K + `1,020` EPIC v1 (`982` FFPE / `523` frozen) with marked class-by-array imbalance (e.g., Leiomyosarcoma `5` 450K vs `76` EPIC v1; Chordoma `33` vs `35`). (4) **Upstream preprocessing (`LEAK-30`)**: Koelsche's GEO processed betas reflect whole-cohort `removeBatchEffect` (IDAT rebuild per `PROV-13` remains the gold standard). Ultra-wide (`408,768` cols -> `BIO-WIDE` protocol).

## Review

**Outcome:** added. Koelsche et al. (2021) DKFZ sarcoma DNA methylation reference and validation cohorts (`GSE140686`) built under `datasets/_dev/biogaps/sarcoma_methylation_classification/dataset.py` with 1,449 sarcoma patients, 408,768 intersected 450K/EPIC v1 CpG probes, and 75 diagnostic entities; the AI recommends shipping it after curator sign-off on clustering-linked category-2/4 labels and rare-entity handling.

**Main points:** Accept the 1:1 mapping of Koelsche reference classes into `who_entity` despite category-2/4 clustering origins (issue 1), confirm dropping 28 control tissues and 25 ultra-rare entities (<3 cases) plus keeping the potential liposarcoma synonym pair unmerged (issue 2), and accept whole-cohort GEO batch-corrected betas vs an IDAT rebuild (issue 3)?

**Record judgment:** valid. Dropping 28 non-tumour control tissues and 25 unsplitable entities (<3 cases, 28 rows) preserves 98.1% of sarcoma tumours with strong two-family signal above shuffled labels, while surfacing a BioGAPs label-harmonization synonym pair (`Pleomorphic liposarcoma` vs `Liposarcoma (pleomorphic)`) and residual clustering-derived class structure.

**Issues for the curator:**

1. **Accept BioGAPs `who_entity` labels (100% concordant with Koelsche's methylation classes), or restrict to the 48 category-1 WHO-equivalent sarcoma entities?**

   * **Problem:**
     - BioGAPs maps all 1,505 rows with `who_entity == capper_who_mapped_entity` at 100% concordance, retaining Koelsche's category-2 subclasses and category-4 novel methylation-defined sarcoma classes alongside 48 category-1 WHO entities[^1].
     - Retaining category-2 and category-4 classes partially echoes unsupervised methylation clustering performed on the reference cohort[^2].
   * **Experiments:** Inside-training-fold top-500 variance probes across 3 folds (`log_loss`, lower is better; full-column scan across 408,768 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, 1,727 strong lineage CpGs with ANOVA eta-squared >= 0.70, and 557 probes with missingness gap >= 0.15 across 0.004% overall NaN):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 0.6269 (+/- 0.0485) | 5.0295 (+/- 0.0118) |
     | Regularized LightGBM | 1.3006 (+/- 0.0773) | 4.0169 (+/- 0.0071) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 75 retained sarcoma entities with `fit="approximate"` (implemented) | mirrors the routine DKFZ online sarcoma classifier (`n = 1,449`, 75 classes) | matches clinical molecularsarcomapathology.org scope; preserves 98.1% of tumours | retains category-2 and category-4 clustering-defined classes |
     | B | Restrict strictly to category-1 WHO-equivalent entities | filters out category-2/3/4 methylation-only classes using Koelsche Supplementary Data 1 | strictest separation from unsupervised clustering | requires re-joining supplementary category tables and drops clinically deployed subtypes |

   * **Recommendation:** A with explicit approximate-fit disclosure, or B if the curator requires strict exclusion of category-4 methylation-defined entities. **Decision:** A or B?

   [^1]: **SEL-4** (Must): labels defined solely by unsupervised clustering of the input features require curator review and re-targeting where independent pathology exists.
   [^2]: **USE-1**: routine clinical deployment of the online DKFZ sarcoma classifier motivates entity-level prediction, balanced against label circularity.

2. **Confirm dropping 28 non-tumour control tissues and 25 ultra-rare entities (<3 cases), and decide whether to merge the pleomorphic liposarcoma synonym pair?**

   * **Problem:**
     - Twenty-eight rows are non-tumour control tissues, and 25 of 100 sarcoma entities have only 1 or 2 patients (28 rows) that cannot be split across 3-fold cross-validation[^3].
     - The only two retained classes below 5 cases are `Pleomorphic liposarcoma` (`4`) and `Liposarcoma (pleomorphic)` (`3`), an apparent BioGAPs string-harmonization split between reference and validation cohorts[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop 28 controls and 25 entities (<3 cases), keeping the 2 rare labels unmerged (implemented) | retains 1,449 patients across 75 classes with zero empty folds | faithful to BioGAPs published labels; accepts only 2 classes below 5 rows | splits one apparent entity (`Pleomorphic liposarcoma`) across two strings |
     | B | Merge `Liposarcoma (pleomorphic)` into `Pleomorphic liposarcoma` (`n = 7`) | yields 1,449 patients across 74 classes with zero classes below 5 rows | fixes the harmonization split and eliminates the rare-class warning entirely | requires human verification against Koelsche Supplementary Data 1 |

   * **Recommendation:** B once verified against Koelsche Supplementary Data 1 (keeping A until human sign-off). **Decision:** A or B?

   [^3]: **USE-8** / **TP-8** / **BIO-TP5**: control tissues are excluded and classes with <3 cases are dropped to prevent empty 3-fold splits.
   [^4]: **CLEAN-12**: apparent label synonyms should be merged only after verifying identical underlying diagnostic meaning against source documentation.

3. **Accept the GEO processed betas (which reflect whole-cohort `removeBatchEffect`) and pooled 450K/EPIC v1 platforms, or rebuild per-sample betas from raw IDATs?**

   * **Problem:**
     - The GEO processed matrix combines 973 EPIC v1 and 476 450K arrays (951 FFPE and 498 frozen) with subtype-varying platform mix and upstream whole-cohort `removeBatchEffect` preprocessing[^5].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship the harmonized BioGAPs Parquet with preprocessing disclosed (implemented) | uses zero-copy Parquet (`408,768` intersected CpGs, 0.004% NaN) | immediately reproducible without multi-gigabyte IDAT processing | retains whole-cohort `removeBatchEffect` and 450K/EPIC subtype imbalance |
     | B | Rebuild per-sample betas from `GSE140686_RAW.tar` IDATs | eliminates cross-sample batch correction leakage | strictly per-sample preprocessing | heavy raw IDAT pipeline outside BioGAPs Tier-A Parquet |

   * **Recommendation:** A now with explicit disclosure, noting B as an upstream provenance upgrade. **Decision:** A or B?

   [^5]: **LEAK-30** / **PROV-13** / **BIO-CC**: upstream whole-cohort batch correction is declared when not rebuilt from raw per-sample IDATs.
