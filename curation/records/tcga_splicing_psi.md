---
unique_name: tcga_splicing_psi
name: TCGA alternative splicing PSI (8,705 patients)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- 'Target: Unknown'
- Many features
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
collection_period: Unknown
domain: biology & life sciences
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://gdc.cancer.gov/about-data/publications/PanCanAtlas-Splicing-2018
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: TCGA PSI matrices over 8,705 patients published as a discovery resource; the page states no label, but one (cancer type, outcome) may be joinable.
- Split: leaf L-EXP.random (clinical-study-like, no date per row) because no time is recorded; open: which label, if any.
- Source: Kahles et al., "Comprehensive Analysis of Alternative Splicing Across Tumors from 8,705 Patients", Cancer Cell 34(2):211-224, 2018 (doi 10.1016/j.ccell.2018.07.001; TCGA PanCanAtlas, hosted by the NCI GDC); 8,705 patients of 32 TCGA cancer types plus GTEx normals; 39 open-access and 6 controlled-access files: PSI values for alternative 3' and 5' splice sites, exon skipping, intron retention and mutually exclusive exons, event counts, GFF3 coordinates, neojunctions, somatic variant matrices, association results, HLA types.
- Siblings and duplicates: `tcga_pancancer_tumor_type` (draft PR 67), `tcga_multiomics_pfi_survival`, `tcga_brca_tumor_vs_normal_rnaseq`, `tcga_atac_seq_tumours`: other TCGA tasks and blocks (PROV-7).
- Papers and pages: Kahles et al. 2018.
- Metric: none (no task).
- Fast reject refuted: a fast reject was proposed under `No Good Target / Scientific Discovery`, SEL-3 and refuted by the reject check, because: 'No target' rests on the screener's reading of the GDC page (https://gdc.cancer.gov/about-data/publications/PanCanAtlas-Splicing-2018), not the source's words; the PSI matrix over 8,705 patients is real and tabular, and a label (cancer type, outcome) may be joinable.
- Risks for /add-dataset: check for a sample-level label in or joinable to the download and for a published prediction task; otherwise retire under SEL-3 with the source's wording; overlap with `tcga_pancancer_tumor_type` and `tcga_multiomics_pfi_survival` (PROV-7); 6 files are controlled access.
- Priority: gap 0, use case -, source +, shape - (very wide, no target), risk - (no target).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- TCGA alternative splicing PSI (8,705 patients): Splicing PSI matrices as inputs; parked (no demand evidence); access: open; the paper's use: Proposal only, no experiments: parked candidate; remarks: No target defined by the proposal.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `PARKED_SPLICING_TCGA_PANCAN_2018` (`8,616` patients x `55,000` open-tier TCGA PanCanAtlas alternative-splicing PSI features in `[0.0, 1.0]`, float32, `0.537 GiB`, `0.04%` NaN, `24` zero-variance cols droppable under `CLEAN-5`, SHA-256 `e95b0327ca09...`). Directly resolves the upstream `SEL-3` "no label" concern by joining open-tier TCGA PanCanAtlas Clinical Data Resource (Liu et al. 2018 *Cell*) survival endpoints (`pfi_12m_event`, `os_12m_event`, `pfi_days`, `os_days`, `dss_days`) and `tss` (`686` tissue source sites) onto Kahles et al. 2018 open-tier PSI matrices (zero controlled-access files used, `SEL-1` clean). Under `BIO-CENS`, native survival projects cleanly to **12-month progression-free interval (`pfi_12m_event`)**: dropping `1,324` (`15.37%`) early-censored `<NA>` rows per `LEAK-23`/`CLEAN-15` yields analytic `n = 7,292` (`1,417` progressed [19.43%] / `5,875` progression-free; all 32 cancer types have >=1 event), grouped by hospital `tss` (`686` sites, `Grouped (NON-IID)`, `UnseenGroup`). **Wrinkles logged for Stage 2:** (1) Strip ALL time/event/competing survival columns (`os_event`, `os_days`, `pfi_event`, `pfi_days`, `dss_event`, `dss_days`, `pfi_24m_event`, `os_12m_event`) per `LEAK-10`/`LEAK-41`; (2) early censoring exceeds `15%` (`15.37%`) and open-tier TCGA-CDR lacks calendar enrollment/administrative-cutoff dates needed for `BIO-CENS` Step 0 (`LEAK-24`/`SPLIT-9`) -> `fit='approximate'` and native time-to-event survival framing noted (`BIO-CENS`); (3) includes `365` metastatic (`06`) + `9` recurrent (`02`) + `1` additional-primary (`05`) samples alongside `8,241` primary tumours (`01`); (4) literal `'NA'` strings (`2,634` rows) in `ajcc_stage` must be converted to proper NaN; (5) shares TCGA patient cohort with `tcga_multiomics_pfi_survival` / `tcga_pancancer_tumor_type` (distinct splicing PSI modality per `PROV-7`).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/tcga_splicing_psi/dataset.py` (7,292 unique TCGA patients across 633 tissue source sites x 54,958 splicing PSI + baseline clinical features, 12-month fixed-horizon PFI projection grouped by hospital `tss`); the AI recommends shipping it at 2nd Tier pending censoring and sample-type review.

**Main points:** Accept 15.37% early-censoring attrition on 12-month PFI and keeping non-primary tumour specimens (`sample_type_code`)?

**Record judgment:** valid wide survival projection resolving upstream lack of target via open-tier TCGA-CDR 12-month PFI endpoints grouped cleanly by contributing hospital (`tss`), with verified multi-family signal (Stage B ROC-AUC 0.647 linear, 0.736 LightGBM vs 0.48–0.50 shuffled; 0 Stage-A leaks across all 54,958 features).

**Issues for the curator:**

1. **Accept 15.37% early-censoring attrition under the 12-month PFI fixed-horizon projection?**

   * **Problem:**
     - Dropping 1,324 patients censored prior to 12 months removes 15.37% of the raw 8,616-patient splicing cohort, slightly above the 15% approximate-fit threshold[^1].
     - Open-tier TCGA-CDR omits calendar diagnosis and administrative-cutoff dates needed to separate late enrollment from loss to follow-up[^1].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship 12-month PFI binary projection grouped by `tss` with `fit="approximate"` (implemented) | drops 1,324 censored rows cleanly (`n=7,292`, 19.43% progressed) and strips all survival times | large multi-hospital oncology splicing benchmark (633 sites); zero follow-up time leakage | 15.37% censoring attrition; fixed horizon loses post-12m timing |
     | B | Hold until native right-censored survival support ships | defers TCGA splicing until native `(time, event)` tasks are supported | zero censoring drop | excludes a flagship 7,292-patient multi-cancer splicing benchmark |

   * **Recommendation:** A, documenting native time-to-event survival alongside the fixed-horizon projection. **Decision:** A or B?

2. **Retain metastatic (`06`) and recurrent (`02`) specimens alongside primary tumours (`01`)?**

   * **Problem:**
     - The analytic cohort includes 342 metastatic (`06`), 9 recurrent (`02`), and 1 additional-primary (`05`) specimens alongside 6,940 primary tumours (`01`), with `sample_type_code` kept as a baseline feature[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all specimen types with `sample_type_code` explicit (implemented) | retains all 7,292 uncensored TCGA PanCanAtlas splicing patients | matches full Kahles et al. 2018 PanCanAtlas cohort (including SKCM metastases) | mixes initial primary diagnosis with metastatic/recurrent biopsies |
     | B | Restrict to primary tumours only (`sample_type_code == '01'`, n=6,940) | drops 352 metastatic/recurrent rows | uniform primary-resection prediction point | removes most TCGA melanoma (SKCM) cases which are predominantly metastatic |

   * **Recommendation:** A, preserving full 32-cancer PanCanAtlas coverage. **Decision:** A or B?

   [^1]: **BIO-CENS** / **LEAK-23** / **LEAK-24** / **CLEAN-15**: early-censored subjects must never be coded event-free; attrition >15% without administrative cutoff dates requires `fit="approximate"`.
   [^2]: **USE-3** / **USE-8**: specimen stage at biopsy should match the stated prediction point or be flagged explicitly.
