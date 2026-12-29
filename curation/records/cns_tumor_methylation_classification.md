---
unique_name: cns_tumor_methylation_classification
name: DNA methylation-based classification of human central nervous system tumors [reference set], GEO GSE90496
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
year: '2018'
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
source_links:
- https://doi.org/10.1038/nature26000
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE90496
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 3: the DKFZ reference set behind the CNS tumour methylation classifier used in routine neuropathology, 2,801 samples in 91 classes. It is wide (450k probes, 9.2 GB of beta values), and part of its classes were defined by clustering the same profiles.
- Source: Capper et al., "DNA methylation-based classification of central nervous system tumours", Nature 555:469-474 (2018) (https://doi.org/10.1038/nature26000, read on PMC6093218). The data is GEO GSE90496 "[reference set]" (submitted 2016-11-25, public 2018-01-14), a sub-series of GSE109381, which also holds the prospective validation set; read 2026-10-31. As published: 2,801 Illumina 450k profiles ("from n=2801 patients"), a 9.2 GB matrix of beta values (`GSE90496_beta.txt.gz`), 23 GB of IDATs and a class description file. The label is the sample characteristic "methylation class": 82 tumour classes and 9 control classes, at least eight cases per group.
- Use case: a neuropathologist assigns a CNS tumour to a diagnostic class from its methylation profile after surgery. The authors offer "a free online classifier tool" and apply it "in a routine diagnostic setting", "resulting in a change of diagnosis in up to 12% of prospective cases" (abstract). Fit direct. Regime IID over patients (one sample each; the contributing centres were not checked).
- Siblings and duplicates: `sarcoma` (`Yes`, TCGA, 201 patients) is a related task; its use case cites the same lab's sarcoma classifier. `sarcoma_methylation_classification` (a new record of this run, Koelsche et al. 2021) applies the same method to sarcomas, a different task (PROV-7). `glioblastoma` (`No`, SEL-4) and `lgg_low_grade_glioma` (`No`) are TCGA cuts. No record of GSE90496 or GSE109381 existed before this run. External collections: not checked (web search budget used up).
- Better data: found next to `sarcoma` (a related task, the data-scouting run of 2026-10-30/31); no further search.
- Papers and pages: the Nature paper. Maros et al. (Nature Protocols 2020) compare classifiers on this set (not read here).
- Metric: Capper et al. assessed the cross-validated classifier "by the misclassification error, multiclass area under the curve (AUC) and the multiclass Brier score" (Methods, "Classifier performance measures"). These are three metrics side by side, none named as the criterion, so the fallback `log_loss` (MET-5, MET-8). The paper's calibrated-score threshold of 0.9 decides whether a sample gets a class at all, not which class, so MET-7 does not apply. Inputs none.
- Risks for /add-dataset: the label comes partly from unsupervised clustering. "All histopathological entities and variants were analysed by unsupervised clustering"; of the 82 tumour classes, "Twenty-nine of these were equivalent to a single WHO entity (category 1), 29 represented subclasses within a WHO entity (category 2)", and 11 cut across WHO boundaries (category 4). SEL-4 then calls for re-targeting to the WHO entity or to the eight methylation class families, or for keeping only the classes the clinic diagnoses; the curator decides. The 485k probes in a 9.2 GB file need a probe selection that must not see the test rows (LEAK-31). The smallest classes have about 8 samples, 2-3 per test fold (TP-5, TP-8). The control tissue classes are not tumours: keep or drop them (USE-8).
- Priority: gap + (multiclass is thin, 24 accepted), use case + (the source runs it in routine diagnostics), source + (Nature paper, GEO), shape 0 (2,801 samples, but one kind of feature and classes of about 8), risk - (clustering-defined classes, probe selection).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through a related task next to `sarcoma`.
- as published: 2,801 patients (2,682 tumours in 82 CNS tumour classes plus controls), Illumina 450k array per sample; the methylation class is a GEO sample characteristic; target: CNS tumour methylation class (multiclass); access: open (GEO).
- Why: the strongest public methylation-classification task: a real diagnostic tool in routine use, a documented label per sample, 14x the units of sarcoma; no record for it (glioblastoma, lgg_low_grade_glioma are MLOmics/TCGA cuts)
- Adds: a second wide-omics multiclass task at scale; risks as for the sarcoma reference set (some classes defined by methylation clustering, 450k probes wide)

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME1_GSE90496` (`2,801 x 428,799` 450K beta probes, float32, `4.549 GiB`, `0.00%` NaN, beta in `[3e-6, 0.9997]`, SHA-256 `efaf5c4a46a0...`). Directly addresses the upstream `SEL-4` unsupervised-clustering critique: instead of targeting `capper_class` (91 methylation clustering classes), BioGAPs targets independent histopathological **`who_entity`** (66 WHO entities mapped from Capper et al. 2018 histopathology metadata) and ships explicit audit flags `is_ambiguous_mapping` (`742` rows: 332 combines-entities, 322 combines-grades, 88 not-in-WHO) and `is_control_tissue` (`119` non-tumour controls -> optional drop under `USE-8`). Measured concordance `who_entity == capper_who_mapped_entity` is `67.5%` overall (`97.4%` on the 2,059 non-ambiguous rows), confirming genuine separation from raw cluster IDs. Remaining wrinkles confirmed for Stage 2: multiclass long-tail (`66` classes: min=1, median=20.5, max=375; `4` singletons, `6 < 5`, `15 < 10` -> requires `TP-8`/`BIO-TP5` rare-class thresholding `n >= 3` or WHO-family aggregation so 3-fold CV avoids `splits_class_missing`), FFPE/frozen mix (`1,878` FFPE / `923` frozen), and ultra-wide matrix (`428,799` probes -> `BIO-WIDE` float32 + zero-sampling leak scan + fold-honest probe, `CLEAN-22`).

## Review

**Outcome:** added. Capper et al. (2018) DKFZ CNS tumour reference set (`GSE90496`) built under `datasets/_dev/biogaps/cns_tumor_methylation_classification/dataset.py` with 2,682 unique tumour patients, 428,799 Illumina 450K CpG probes, and 61 histopathological WHO CNS entities after dropping 119 non-tumour control tissues; the AI recommends shipping it as the flagship wide-omics multiclass benchmark paired externally with prospective GSE109379 and MNP 2.0 GSE215240.

**Main points:** Confirm targeting histopathological `who_entity` (61 tumour classes) rather than Capper's 91 methylation clustering classes (issue 1), and confirm dropping the 119 non-tumour control tissues while keeping the 2 three-sample entities including the unresolved pediatric astrocytoma label (issue 2)?

**Record judgment:** valid. Retargeting to histopathological `who_entity` substantially resolves the unsupervised-clustering concern (`67.5%` overall agreement with mapped Capper classes), dropping 119 non-tumour controls removes all 4 singleton labels so every single tumour entity has at least 3 patients, and full-column scanning found zero missingness, zero constant columns, and overwhelming two-family signal above shuffled labels.

**Issues for the curator:**

1. **Target BioGAPs histopathological `who_entity` (61 tumour classes) rather than Capper's 91 clustering-derived `capper_class` labels?**

   * **Problem:**
     - Capper's original 82 tumour methylation classes were designated partly by unsupervised clustering of the same 450K profiles, with 29 category-2 subclasses and 11 category-4 classes cutting across WHO entities[^1].
     - Retargeting to histopathological `who_entity` separates the target from raw clustering IDs (`67.5%` overall raw concordance, with 742 rows carrying ambiguous category-2/3/4 mappings), though the reference cohort still curated canonical specimens[^2].
   * **Experiments:** Inside-training-fold top-500 variance probes across 3 folds (`log_loss`, lower is better; full-column scan across all 428,799 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, 0% missingness, 0 missingness-gap columns, 0 global z-scoring, and 11,245 strong lineage CpGs with ANOVA eta-squared >= 0.70):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 0.2457 (+/- 0.0292) | 4.6962 (+/- 0.0414) |
     | Regularized LightGBM | 0.5563 (+/- 0.0404) | 3.6634 (+/- 0.0220) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Target histopathological `who_entity` across 61 tumour entities (implemented) | uses independent pathology entities mapped from Capper Supplementary metadata (`n = 2,682`) | resolves unsupervised-clustering circularity cleanly; aligns with GSE109379 and MNP 2.0 | reference cohort still excludes diagnostically ambiguous biopsies |
     | B | Target the original 82 tumour `capper_class` methylation classes | reproduces Capper's exact clustering-derived classifier labels | matches the published web classifier taxonomy directly | fails the unsupervised-clustering prohibition on category-2 and category-4 classes |

   * **Recommendation:** A, targeting histopathological `who_entity`. **Decision:** A or B?

   [^1]: **SEL-4** (Must): supervised benchmark targets must not be defined purely by unsupervised clustering of the input features.
   [^2]: **USE-1**: histopathological WHO neuropathology diagnosis is the independent clinical target evaluated in routine surgical pathology.

2. **Confirm dropping 119 non-tumour control tissues and keeping the two 3-case entities (`pediatric diffuse astrocytoma (unresolved status)` and `Anaplastic astrocytoma, IDH-wildtype`)?**

   * **Problem:**
     - One hundred nineteen rows represent 9 non-tumour control tissue classes (containing all 4 singleton labels) rather than CNS tumours[^3].
     - Dropping controls leaves 100% of tumour patients (`2,682`) across 61 entities with zero entities below 3 cases, leaving only two 3-case entities (`Anaplastic astrocytoma, IDH-wildtype` and `pediatric diffuse astrocytoma (unresolved status)`) below 5 cases[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop 119 controls and keep all 61 tumour entities (`n >= 3`) (implemented) | retains 2,682/2,682 (100%) CNS tumours with zero empty folds | preserves every tumour patient; only 2 rare classes trigger the <5 warning | keeps 3 rows labeled `pediatric diffuse astrocytoma (unresolved status)` |
     | B | Also drop the 2 three-case entities (6 rows) | retains 2,676 tumours across 59 entities (min class size = 5) | removes both the unresolved-status label and the rare-class warning | discards 6 reference tumour cases |

   * **Recommendation:** A, or B if the curator prefers dropping the 3 unresolved-status rows alongside the <5 warning. **Decision:** A or B?

   [^3]: **USE-8**: non-tumour reference control tissues are not diagnostic tumour classes and are dropped cleanly.
   [^4]: **TP-8** / **BIO-TP5**: all 61 tumour entities satisfy `n >= 3` for 3-fold CV; the two 3-case classes are accepted with measured two-family signal.
