---
unique_name: gse42861_rheumatoid_arthritis_methylation
name: GEO-GSE42861-Methylation-RA (Rheumatoid Arthritis DNA Methylation)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Many features
- 'Samples: Over Time'
- 'Time: Lost'
- Clinical Study
collections:
- TabBench-Bio
- BioGAPs
original_source: Other
year: '2013'
domain: medical & healthcare
problem_type: Binary Classification
source_links:
- https://doi.org/10.1038/nbt.2487
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE42861
- https://arxiv.org/abs/2609.07441
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-11-25):** `TBD -> 2nd Tier`, priority 1: incident, untreated ACPA-positive rheumatoid arthritis against healthy matched controls from 450K blood methylation (Liu et al. 2013); a real diagnosis, but published for association, against healthy controls rather than other arthritis, with cases and controls run on different dates.
- Source: Liu, Aryee, Padyukov et al., "Epigenome-wide association data implicate DNA methylation as an intermediary of genetic risk in rheumatoid arthritis", Nat Biotechnol 31(2):142-147, 2013 (https://doi.org/10.1038/nbt.2487, read on PMC3598632); data GEO GSE42861, public 2013-01-21. As published (series matrix, re-read 2026-11-25): 689 peripheral-blood-leukocyte samples (354 RA, 335 normal), every one "extracted and purified from PBLs using Qiagen DNeasy Kit" (one protocol for both classes), with `disease state`, `age`, `gender` and `smoking status`; a processed matrix, methylated and unmethylated signal matrices, and IDATs whose names carry the BeadChip barcode (72 chips).
- Use case: a rheumatologist at a patient's first visit deciding whether the arthritis is RA; the cases fit that moment ("Cases were recruited at the first visit to a rheumatology clinic before initiation of treatment", Results), but the controls are healthy people "matched by sex, age, smoking status and residence area", not patients with other arthritis, and every case is ACPA positive, so the serology that decides the diagnosis today already defines the cases; fit approximate at best (USE-8). Collection: incident cases and population controls of the Swedish EIRA case-control study, recruited over time with no date per sample (`Samples: Over Time`, `Time: Lost`); the diagnosis exists with the blood draw (no target tag); one sample per person. Type Clinical Study.
- Split: leaf L-FORCED.random (Random · `ForcedIIDFromTemporal`) because [CLI.meets] is a clinic's later patients, [CLI.dated] is no, [ORDER.order] finds no recruitment order (the chip barcodes order the lab run), [FORCED.test] can measure nothing, [FORCED.reason] and [FORCED.risk] are a person's (answered no), and [FORCED.groups] has no repeated unit or period; open: whether the chip or the scan date in the IDATs should group as a batch key, given the run-date imbalance below.
- Siblings and duplicates: no other RA methylation record; GSE207605 re-analyses it with `gse40279_methylation_age` and `gse147221_schizophrenia_methylation`. External collections: TabBench-Bio (Table 4).
- Better data: none found (quick look; the 2026-10-31 run searched no further).
- Papers and pages: Liu et al. 2013 (above); GEO lists a second paper on the series (PubMed 29921915), not read.
- Metric: none found: an association and mediation study with no classifier (read on PMC3598632), so the fallback `roc_auc` (MET-1, MET-8). Inputs none.
- Risks for /add-dataset: "there was an imbalance between the number of cases and controls run per date", and assay date moved overall methylation (Discussion): a recording route linked to the label, to probe with the chip and scan date from the IDATs (LEAK-15, LEAK-39; `Class-dependent Recording` if confirmed; unlike `gse147221_schizophrenia_methylation`, sample type and extraction are the same for both classes); cases from clinics against population controls (`Selection Bias`, USE-8); the processed matrix normalised over all samples (LEAK-30, weak; IDATs allow a per-sample rebuild, PROV-13); 485k probes, no subset chosen on the target (CLEAN-22, LEAK-31).
- Priority: gap 0 (medical not thin, binary not thin), use case 0 (approximate: healthy controls, ACPA already decides), source + (paper and GEO), shape 0 (689 rows), risk - (cases and controls run on different dates).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through the benchmark TabBench-Bio (https://arxiv.org/abs/2609.07441).
- as published: 689 x 30,000 (of 485,577 probes; 30,000 complete probes picked by probe-ID hash); target: disease state (354 RA / 335 normal).
- Why: Rheumatoid arthritis vs control from peripheral-blood leukocyte 450K methylation beta values
- Notes: Liu et al. 2013.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME1_LIU_RA_GSE42861` (`689 x 485,577` full Illumina 450K beta probes, float32, `1.150 GiB`, `0.00%` NaN, beta in `[0.0, 0.9983]`, SHA-256 `00d5b9fdb84f...`; `354` RA / `335` healthy controls, 51.4% pos). Improves on TabBench-Bio's arbitrary 30k hash subset by shipping all `485,577` probes (`CLEAN-22`). Covariates confirm tight case-control matching on `age_years` (mean 51.1 RA vs 52.8 ctrl) and `sex` (71.5% F vs 71.3% F), with modest smoking shift (`current`: 31.4% RA vs 26.6% ctrl; 2 nulls in controls). **Upstream critiques fully confirmed:** (1) **`Class-dependent Recording` (`LEAK-15`/`LEAK-39`)**: Liu et al. 2013 reported case/control imbalance by assay run date, and the BioGAPs Parquet does **not** retain BeadChip barcode or IDAT `scan_date` metadata (so batch-grouped splits cannot be built from the Parquet alone without revisiting GEO IDATs); (2) **`Selection Bias` & `USE-8`/`USE-2` (`BIO-CC`)**: healthy population controls rather than non-RA inflammatory arthritis, and ACPA+ serology already defines cases; (3) whole-cohort processed normalization (`LEAK-30`, IDAT rebuild per `PROV-13` preferred). Ultra-wide (`485,577` cols -> `BIO-WIDE`).

## Review

**Outcome:** added. Swedish EIRA incident untreated rheumatoid arthritis whole-blood 450K cohort (`GSE42861`, Liu et al. 2013) built under `datasets/_dev/biogaps/gse42861_rheumatoid_arthritis_methylation/dataset.py` with 689 unique adults, 485,580 features (all 485,577 450K probes plus matched age, sex, and smoking status), and decoded binary target `target_binary` (`354` RA / `335` controls); the AI recommends keeping it as a 2nd-tier dataset due to reported assay run-date imbalance and healthy-control design.

**Main points:** Accept the Parquet-based IID split despite missing BeadChip/IDAT assay run dates (issue 1), and weigh 2nd-tier retention given healthy population controls and ACPA-positive case definition (issue 2)?

**Record judgment:** valid. Shipping all 485,577 probes improves over arbitrary 30k-probe benchmark cuts, full-column scanning found zero missingness or single-probe leaks, and matched covariates carry near-chance univariate AUCs (`0.47` to `0.54`), but Liu et al.'s documented assay run-date imbalance cannot be blocked without raw GEO IDATs.

**Issues for the curator:**

1. **Keep the BioGAPs Parquet with IID splits, or rebuild from GEO raw IDATs to extract assay run dates and remove whole-cohort normalization?**

   * **Problem:**
     - The original study (Liu 2013) reported an imbalance between RA cases and controls processed per assay date that shifted overall methylation levels[^1].
     - The harmonized Parquet omits BeadChip barcodes and IDAT scan dates, preventing batch-grouped splits and leaving whole-cohort GEO normalization intact[^2].
   * **Experiments:** Inside-training-fold top-2,000 variance probes across 6 splits (`roc_auc`, higher is better; full-column scan verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 high-correlation, and 0 missingness-gap columns; univariate covariate AUCs: `age_years` 0.5359, `sex` 0.4724, `smoking_status` 0.5044):

     | Model family | Real ROC AUC | Shuffled ROC AUC |
     |---|---|---|
     | Regularized Logistic Regression | 0.7718 (+/- 0.0235) | 0.5167 (+/- 0.0096) |
     | Regularized LightGBM | 0.8440 (+/- 0.0239) | 0.5308 (+/- 0.0259) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship full 485,577-probe Parquet on IID splits as 2nd tier (implemented) | retains all 689 subjects and matched demographics with assay-date caveat documented | zero-copy reproducible build; avoids arbitrary 30k probe truncation | assay run-date imbalance may inflate apparent methylation AUROC |
     | B | Rebuild per-sample betas and scan dates from raw GEO IDATs | parses 689 raw IDAT pairs to extract chip/date batch keys | directly tests run-date confounding and removes cross-sample normalization | heavy raw IDAT pipeline outside the BioGAPs Tier-A Parquet |

   * **Recommendation:** A for 2nd-tier inclusion now, upgrading to B if promoted to Tier 1. **Decision:** A or B?

   [^1]: **LEAK-15** / **LEAK-39**: class-imbalanced laboratory run dates can inject batch signal (`Class-dependent Recording`) into high-dimensional arrays.
   [^2]: **LEAK-30** / **PROV-13**: processed GEO matrices reflect whole-cohort normalization whereas raw IDATs permit per-sample beta reconstruction and scan-date extraction.

2. **Keep as a 2nd-tier biomedical benchmark despite healthy population controls and ACPA-positive case definition?**

   * **Problem:**
     - Although cases were recruited untreated at first rheumatology visit, controls are healthy population volunteers rather than patients with non-RA inflammatory arthritis[^3].
     - Every case is ACPA-positive, meaning standard serology already identifies these patients clinically (`fit="approximate"`)[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as 2nd-tier dataset with `fit="approximate"` (implemented) | preserves incident untreated RA methylome benchmark with full covariates and probes | strong untreated autoimmune EWAS cohort with tightly matched demographics | healthy controls and ACPA+ inclusion limit clinical diagnostic realism |
     | B | Retire (`No`) | excludes GSE42861 from the benchmark | avoids healthy-control and run-date bias | loses a widely cited incident autoimmune 450K benchmark |

   * **Recommendation:** A, keeping 2nd-tier status with `Selection Bias` and run-date risk disclosed. **Decision:** A or B?

   [^3]: **USE-8** / **BIO-CC**: healthy population controls versus clinic cases create `Selection Bias` relative to differential diagnosis.
   [^4]: **USE-2**: standard ACPA serology already resolves the case definition clinically.
