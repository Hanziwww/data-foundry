---
unique_name: cns_tumor_methylation_antwerp_epicv2
name: Antwerp FFPE CNS tumour methylation, EPIC v2 (GSE325845)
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
year: '2026'
collection_period: Unknown
domain: medical & healthcare
problem_type: Multiclass Classification
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE325845
- https://doi.org/10.1111/bpa.70137
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 3: 205 FFPE CNS tumours of Antwerp University Hospital on EPIC v2 arrays with an integrated WHO CNS5 diagnosis per sample; a real diagnostic task, but small and dominated by two classes (glioblastoma 74, meningioma 65), and in practice another external test site of the reference set already recorded (`cns_tumor_methylation_classification`).
- Source: GEO GSE325845 (submitted 2026-03-24), deposited with Dahnoun, van Kempen, Koljenović, Op de Beeck, Menovsky, Feyen, Ahmed, Sieben and Zwaenepoel, "Clinical evaluation of the CrossNN DNA methylation classifier for central nervous system tumors", Brain Pathol (2026-09-02, online ahead of print), doi 10.1111/bpa.70137 (PMC13537830). As published: `GSE325845_merged_bval2.txt.gz` (beta values) plus IDATs; 205 samples (202 primary CNS tumours, 3 control tissues), sample characteristic `disease` with 25 values: glioblastoma IDH-wildtype 74, meningioma 65, pilocytic astrocytoma 9, oligodendroglioma 8, myxopapillary ependymoma 7, and 20 more of 1-6 samples each.
- Use case: a neuropathologist classifies a CNS tumour from its methylation profile in "routine CNS tumor diagnostics" (abstract); the paper compares the CrossNN and Heidelberg classifiers against the integrated WHO CNS5 diagnosis on "a retrospective cohort" and an independent prospective cohort of 41 (not in this series). Fit direct for a model trained elsewhere and applied here; collection: diagnostic cases of one centre over years, no date in the release; type Clinical Study.
- Split: leaf [L-PLACE.random] (Random · `ForcedIIDFromGrouped`, one place) because the use case meets another hospital [CLI.meets] and the data holds one centre [PLACE.several]; open: whether patients recur [PLACE.units], and whether the curator would rather use the set as an external test site of `cns_tumor_methylation_classification` (train Heidelberg, test Antwerp), which needs a map from the WHO diagnoses to the Capper classes.
- Siblings and duplicates: `cns_tumor_methylation_classification` (GSE90496, `TBD -> Yes` on main, in draft PR 67) is the same task on the reference set; `cns_tumor_methylation_charite_epic` (GSE289137, 687 samples, `TBD -> 2nd Tier`, this run) and `cns_tumor_methylation_prospective_validation` (GSE109379) are the other validation sets; no duplicate by provenance (another centre, other samples). External collections: none found.
- Better data: the reference set (2,801 patients, 91 classes; record `cns_tumor_methylation_classification`) and the Charité set (687 samples; record `cns_tumor_methylation_charite_epic`).
- Papers and pages: Dahnoun et al. 2026 (above); Capper et al., Nature 2018 (the reference classifier); Yuan et al., Nature Cancer 2025 (crossNN).
- Metric: the paper reports the share of cases classified correctly ("CrossNN correctly classified 88.8% of cases") and concordance with the Heidelberg classifier, an evaluation of fixed classifiers, not a ranked metric for training; so the fallback `log_loss` (MET-5, MET-8).
- Risks for /add-dataset: 25 classes in 205 rows, 20 of them under 7 samples (TP-5, TP-8; a coarser label such as tumour family may be needed); the integrated WHO CNS5 diagnosis can itself rest on a methylation-classifier call, so the label may partly echo the features (USE-5, SEL-5, check per class); about 930,000 EPIC v2 probes need a fold-internal selection (LEAK-31).
- Priority: gap + (multiclass is thin), use case + (routine diagnostic classification, stated by the source), source + (Brain Pathology paper, GEO), shape 0 (205 rows, two dominant classes), risk - (better data for the task: the reference and Charité sets).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Antwerp FFPE CNS tumour methylation, EPIC v2 (GSE325845): ME1 external test: WHO diagnosis from EPIC v2; 205 FFPE samples; access: open (GEO); the paper's use: Proposal only, no experiments: external cross-platform test for ME1; remarks: Small; external validation set rather than a standalone task.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME1_GSE325845` (`205 x 918,565` full EPIC v2 beta probes, float32, `0.856 GiB`, `0.1385%` NaN, `0` all-NaN, `19` zero-variance columns to drop under `CLEAN-5`, beta in `[0.0, 1.0]`, SHA-256 `e04487e25017...`; 202 primary FFPE CNS tumours + 3 control tissues across 26 harmonized `who_entity` classes). **CRITICAL DUPLICATE CATCH (`PROV-4`/`PROV-6`):** BioGAPs also ships `ME1_EPIC_V2_FULL` (`cns_tumor_methylation_antwerp_epicv2_duplicate`), verified 100% identical to `ME1_GSE325845` across all 205 `sample_id`s in identical row order (`GSM9615439..`) and all `918,565` EPIC v2 probes (`set_diff = 0`, `max_abs_diff = 0.0`, identical `0.8559 GiB` size; only `dataset_id` and `cohort_split_role` differ). `ME1_EPIC_V2_FULL` is rejected as `No` (`Duplicate`). **Wrinkles confirmed:** extreme `TP-8`/`BIO-TP5` long-tail (min=1, median=2.0, max=74; `12` singletons, `18 < 3`, `20 < 5`, `23 < 10`; glioblastoma `74` + meningioma `65` = `67.8%` of cohort), WHO CNS5 integrated-diagnosis circularity (`USE-5`/`SEL-5`), 3 non-tumour controls (`USE-8`), and extreme width (`918,565` cols, `p/N = 4,481` -> `BIO-WIDE` float32 protocol strictly required).

## Review

**Outcome:** added. Antwerp University Hospital FFPE CNS tumour EPIC v2 cohort (`GSE325845`, Dahnoun et al. 2026) built under `datasets/_dev/biogaps/cns_tumor_methylation_antwerp_epicv2/dataset.py` with 178 tumours, 918,544 non-constant EPIC v2 beta probes, and 7 retained WHO CNS5 entities; the AI recommends keeping it as a 2nd-tier standalone task and primary EPIC v2 external test cohort for GSE90496.

**Main points:** Keep the standalone 7-class task (`n = 178`) or reserve it strictly as an external test cohort for GSE90496 (issue 1), and weigh WHO CNS5 integrated-diagnosis circularity and probe missingness gaps (issue 2)?

**Record judgment:** valid. Dropping 3 control tissues, 18 unsplitable entities (<3 cases), and 21 constant/all-NaN probes yields a clean 918,544-probe table with strong two-family signal above shuffled labels, though 78.1% of retained rows fall into glioblastoma (74) and meningioma (65).

**Issues for the curator:**

1. **Ship as a standalone 7-class benchmark (`n = 178`), or use solely as an external EPIC v2 test set for GSE90496?**

   * **Problem:**
     - Dropping 3 non-tumour control tissues and 18 unsplitable WHO entities (<3 cases, 24 rows) leaves 178 tumours across 7 classes, with one rare class of 4 cases (`Diffuse midline glioma, H3 K27-altered`)[^1].
     - Glioblastoma (`74`) and meningioma (`65`) account for 78.1% of retained specimens, and `p / N` exceeds 5,100 (`918,544` probes on 178 tumours)[^2].
   * **Experiments:** Inside-training-fold top-1,000 variance probes across 3 folds (`log_loss`, lower is better; Stage-A scan across all 918,544 probes found 0 all-NaN, 0 constant, 0 out-of-beta, and 21,564 lineage CpGs with ANOVA eta-squared >= 0.70):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 0.2471 (+/- 0.0160) | 1.9164 (+/- 0.0910) |
     | Regularized LightGBM | 0.4104 (+/- 0.0211) | 1.5359 (+/- 0.0658) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep standalone 7-class definition (`n = 178`, `n >= 3`) (implemented) | retains all 7 splittable Antwerp WHO entities and all 918,544 EPIC v2 probes | tests ultra-wide EPIC v2 modeling directly; strong two-family signal | small sample size dominated by two tumour types; single hospital |
     | B | Keep as 2nd-tier / external OOD test set only | pairs Antwerp exclusively with reference cohort `cns_tumor_methylation_classification` | mirrors the paper's exact external cross-platform validation | requires cross-array probe intersection and class mapping |

   * **Recommendation:** B for primary benchmarking (keeping A as a 2nd-tier EPIC v2 standalone definition). **Decision:** A or B?

   [^1]: **USE-8** / **TP-8** / **BIO-TP5**: non-tumour control tissues are excluded and classes with <3 samples are dropped to prevent empty folds; the single 4-case class is accepted under rare-class rules.
   [^2]: **CLEAN-5** / **CLEAN-22**: 21 zero-variance/all-NaN probes are dropped while keeping all 918,544 informative EPIC v2 probes.

2. **How should the curator weigh WHO CNS5 integrated-diagnosis circularity and 1,783 subtype-skewed probe missingness gaps?**

   * **Problem:**
     - Routine WHO CNS5 integrated diagnoses can incorporate DNA methylation classifier outputs for methylation-defined entities, creating partial feature-to-label circularity[^3].
     - Full-column scanning found 1,783 probes with a class-conditional missingness gap >= 0.15 across classes with >=5 cases (maximum gap 0.7662 on `cg11853366`), reflecting FFPE detection-failure variation across small subtypes[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 918,544 probes with natural 0.098% NaN and `fit="approximate"` (implemented) | preserves natural FFPE missingness and documents integrated-diagnosis circularity | avoids arbitrary probe filtering or imputation | 1,783 probes show subtype-varying missingness in small classes |
     | B | Drop the 1,783 probes with missingness gap >= 0.15 | removes probes whose failure rate varies across subtypes | eliminates potential missingness-pattern shortcuts | drops <0.2% of probes using target-aware screening unless restricted to fold-internal logic |

   * **Recommendation:** A, retaining natural missingness with explicit approximate-fit documentation and 2nd-tier priority. **Decision:** A or B?

   [^3]: **USE-5** / **SEL-5**: integrated pathology targets partially informed by methylation classifiers must be audited and disclosed.
   [^4]: **CLEAN-2** / **LEAK-13**: natural partial NaNs stay un-imputed, while class-varying missingness gaps are audited across 100% of columns.
