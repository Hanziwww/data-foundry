---
unique_name: cns_tumor_methylation_charite_epic
name: Charité CNS tumour methylation, EPIC v1 and v2 (GSE289137)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2025'
collection_period: Unknown
domain: medical & healthcare
problem_type: Multiclass Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE289137
- https://doi.org/10.1038/s43018-025-00976-5
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 3: 687 Charité CNS tumours on EPIC v1/v2 arrays with a WHO diagnosis per sample; a real diagnostic task, but small for its 52 classes and in practice the external test site of the reference set already recorded (`cns_tumor_methylation_classification`).
- Source: GEO GSE289137 (submitted 2025-02-10, public 2025-02-24), deposited with Yuan, Euskirchen et al., "crossNN is an explainable framework for cross-platform DNA methylation-based classification of tumors", Nature Cancer 6:1283-1294 (2025), https://doi.org/10.1038/s43018-025-00976-5 (PMC12296554). As published: `GSE289137_BetaValues.csv.gz` plus IDATs; two series matrices (previewed): GPL23976 (EPIC v1, 555 samples, 52 `tumor type` values: astrocytoma IDH-mutant 120, oligodendroglioma 84, glioblastoma IDH-wt 52, meningioma 44, ...) and GPL33022 (EPIC v2, 132 samples, 34 values), with age, sex and beadchip name. The label is a WHO diagnosis text, not the Capper methylation class.
- Use case: a neuropathologist classifies a brain tumour from its methylation profile at diagnosis ("DNA methylation-based classification of brain tumors has emerged as a powerful and indispensable diagnostic technique", GEO summary); the paper uses the cohort as cross-platform validation of a classifier trained on the Heidelberg reference set (GSE90496). Fit direct for a model applied at another hospital; collection: diagnostic cases of one centre that arrived over years, no date in the release, one sample per tumour as far as the matrix shows; type Clinical Study (SPLIT-34 rule 5).
- Split: leaf L-PLACE.random (Random · `ForcedIIDFromGrouped`, one place) because the use case meets another hospital [CLI.meets] and the data holds one centre [PLACE.several]; open: whether patients recur (no patient id in the matrix) [PLACE.units], and whether the curator would rather use the set as the external test site of `cns_tumor_methylation_classification` (train Heidelberg, test Charité), which needs a map from the WHO diagnoses to the Capper classes.
- Siblings and duplicates: `cns_tumor_methylation_classification` (GSE90496, `TBD -> Yes` on main, `Yes` in draft PR 67) is the same task on the reference set; `cns_tumor_methylation_antwerp_epicv2` (GSE325845, 205 FFPE, this run) and `cns_tumor_methylation_prospective_validation` (GSE109379) are the other validation sets; `sarcoma_methylation_classification` a related task. No duplicate by provenance (another centre, other samples). External collections: none found.
- Better data: the reference set itself (2,801 patients, 91 classes; record `cns_tumor_methylation_classification`); the crossNN pan-cancer reference (8,382 cases) has no single public deposit found.
- Papers and pages: the crossNN paper; Capper et al., Nature 2018 (the reference classifier).
- Metric: the paper reports accuracy, precision, sensitivity and AUC at the methylation-class and class-family level, with calibrated-score cutoffs (above 0.4 for arrays) deciding whether a call is made (Results; Table 1); several side by side, none the one criterion, so the fallback log loss (MET-5, MET-8); the cutoff is a reject option, not a class threshold (MET-7 does not apply). Inputs none.
- Risks for /add-dataset: 52 classes in the 555 EPIC v1 rows, 42 of them under 10 samples, and 64 distinct diagnosis texts over both chips (TP-5, TP-8); EPIC v1 and v2 have different probe sets, to be intersected; the WHO 2021 integrated diagnosis can itself rest on a methylation-classifier call for some types, so the label may partly echo the features (USE-5, check per class); ~850k probes need a fold-internal selection (LEAK-31).
- Priority: gap + (multiclass is thin), use case + (routine diagnostic classification, stated by the source), source + (Nature Cancer paper, GEO), shape 0 (687 rows, tiny classes), risk - (better data for the task: the reference set).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Charité CNS tumour methylation, EPIC v1 and v2 (GSE289137): ME1 external test: WHO diagnosis from EPIC v1/v2 beta values; 555 EPIC v1 + 132 EPIC v2 samples; access: open (GEO); the paper's use: Proposal only, no experiments: external cross-platform test for ME1; remarks: Labels are WHO diagnoses, need a class-to-diagnosis map to the Capper classes.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME1_GSE289137` (`687 x 426,357` intersected EPIC v1/v2 beta probes, float32, `1.138 GiB`, `3.27%` natural NaN, beta in `[0.0, 1.0]`, SHA-256 `a3ad6564a986...`; `555` EPIC v1 + `132` EPIC v2, all FFPE). BioGAPs harmonizes the 64 raw WHO diagnosis strings into `53` `who_entity` classes (`who == capper_mapped = 1.000`, external WHO-only). **Wrinkles confirmed by inspection:** (1) **56 all-NaN feature columns** present in the Parquet -> must be dropped in Stage 2 `_clean()` under `CLEAN-5`. (2) **Severe `TP-8`/`BIO-TP5` long-tail**: across 53 classes (min=1, median=4.0, max=147), `11` are singletons, `19 < 3`, `30 < 5`, and `40 < 10`, preventing unmodified 3-fold CV without rare-class thresholding (`n >= 3`) or WHO-family target. (3) **WHO 2021 integrated-diagnosis circularity (`USE-5`/`SEL-5`)**: routine Charite diagnoses can incorporate Heidelberg/crossNN methylation classifier output for methylation-defined entities. (4) **Array-version mix**: `555` EPIC v1 vs `132` EPIC v2 (top classes span both, e.g., Astrocytoma IDH-mut 120/27, GBM 52/18, Meningioma 56/27). Best role in BioGAPs is cross-platform OOD external validation for `ME1_GSE90496`, with Stage 2 standalone requiring `CLEAN-5` + `BIO-TP5` rare-class handling + `BIO-WIDE` protocol.

## Review

**Outcome:** added. Charite Berlin FFPE CNS tumour EPIC v1/v2 cohort (`GSE289137`, Yuan, Euskirchen et al. 2025) built under `datasets/_dev/biogaps/cns_tumor_methylation_charite_epic/dataset.py` with 660 tumours (533 EPIC v1 and 127 EPIC v2), 426,301 non-empty CpG probes, and 34 WHO CNS entities; the AI recommends keeping it as a 2nd-tier standalone task and cross-platform external validation cohort for GSE90496.

**Main points:** Keep the standalone 34-class task (`n >= 3`, 11 rare classes accepted) or use solely as external validation for GSE90496 (issue 1), and address EPIC v1/v2 platform-driven missingness across 70,371 probes (issue 2)?

**Record judgment:** valid. Dropping 56 all-NaN probes and 19 unsplitable WHO entities (<3 cases, 27 rows) produces a clean 426,301-probe table with strong two-family signal above shuffled controls, while exposing major EPIC v1/v2 cross-platform missingness variation across subtypes.

**Issues for the curator:**

1. **Keep the rare-class filter at 3 cases per WHO entity (`n = 660`, 34 classes), or tighten to 5 or restrict to external validation?**

   * **Problem:**
     - Nineteen of 53 raw WHO entities have only 1 or 2 cases (27 rows total) and cannot be stratified across 3-fold cross-validation[^1].
     - Eleven retained entities have 3 to 4 cases (triggering the rare-class warning despite zero empty folds), and routine WHO 2021 integrated diagnoses can incorporate methylation classifier outputs[^2].
   * **Experiments:** Inside-training-fold top-500 variance probes across 3 folds (`log_loss`, lower is better; full-column scan across 426,301 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, and 22,951 strong lineage CpGs with ANOVA eta-squared >= 0.70):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 0.4436 (+/- 0.0077) | 3.3047 (+/- 0.0957) |
     | Regularized LightGBM | 0.8502 (+/- 0.0215) | 2.8442 (+/- 0.0521) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop entities with <3 cases and accept the 11 rare classes (implemented) | retains 660/687 (96.1%) tumours across 34 WHO entities | preserves every splittable diagnosis; strong two-family skill | 11 rare classes hold only 1 to 2 samples per test fold |
     | B | Drop entities with <5 cases | retains 623 tumours across 23 WHO entities | removes the rare-class warning | discards 11 clinically real rare CNS tumour entities |
     | C | Reserve solely as external EPIC v1/v2 validation for GSE90496 | evaluates reference models cross-platform without standalone CV | matches the crossNN paper's primary use | requires cross-cohort entity harmonization |

   * **Recommendation:** A as a 2nd-tier standalone definition paired with C for cross-platform external evaluation. **Decision:** A, B, or C?

   [^1]: **TP-8** / **BIO-TP5**: classes with <3 rows cannot populate 3-fold CV and are dropped transparently; rare 3-to-4-row classes are accepted with measured multi-family skill.
   [^2]: **USE-5** / **SEL-5**: integrated WHO 2021 neuropathology diagnoses may partly reflect Heidelberg or crossNN methylation classifier calls.

2. **Keep all 426,301 probes with 3.26% cross-platform missingness, or restrict to probes complete on both EPIC v1 and EPIC v2?**

   * **Problem:**
     - Pooling 533 EPIC v1 and 127 EPIC v2 arrays leaves 3.26% natural NaN, and full-column scanning found 70,371 probes with a class-conditional missingness gap >= 0.15 (up to 1.00 across small subtypes)[^3].
     - Missingness patterns on platform-specific probes let missingness-aware tree models infer array version even though `array_version` is dropped from features[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop only the 56 all-NaN probes and preserve natural 3.26% NaN (implemented) | retains all 426,301 intersected probes un-imputed | preserves full biological array coverage without arbitrary filtering | missingness on 70,371 probes reflects EPIC v1 vs EPIC v2 platform mix |
     | B | Restrict strictly to probes measured on both EPIC v1 and EPIC v2 (<1% platform gap) | drops platform-specific missingness columns | eliminates array-version missingness shortcutting | removes tens of thousands of valid EPIC v1 CpG probes |

   * **Recommendation:** A with explicit platform-missingness disclosure, or B if the curator wants strictly platform-invariant standalone features. **Decision:** A or B?

   [^3]: **LEAK-13** / **BIO-CC**: pooling two array versions creates platform-dependent missingness when tumour entity mix differs across EPIC v1 and EPIC v2.
   [^4]: **CLEAN-2** / **CLEAN-5**: only all-NaN (56) and constant columns are dropped in `_clean()`, leaving natural partial missingness un-imputed.
