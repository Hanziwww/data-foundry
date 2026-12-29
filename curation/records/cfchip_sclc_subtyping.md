---
unique_name: cfchip_sclc_subtyping
name: Plasma cell-free nucleosome / cfChIP, SCLC subtyping (Zenodo 13766909)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
domain: medical & healthcare
source_links:
- https://zenodo.org/records/13766909
- https://doi.org/10.1172/JCI202151
- https://github.com/Nir-Friedman-Lab/SCLC_cfChIPseq
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 2: H3K4me3 cfChIP-seq promoter signal of about 441 plasma samples (SCLC, other neuroendocrine carcinomas, NSCLC, colorectal cancer, healthy donors), released as an open gene x sample matrix; cancer type from a blood draw is a real liquid-biopsy task, but the per-sample labels are not in the Zenodo files and the subtype labels exist for only about 49-73 samples.
- Source: Zenodo 10.5281/zenodo.13766909 (2024-09-16, CC BY 4.0), Fialkoff and Friedman, Hebrew University: "Subtyping of Small Cell Lung Cancer using plasma cell-free nucleosomes", 442 plasma samples; files `GeneCounts.gz` (67.6 MB, genes x plasma samples, normalised promoter coverage) and `RNAcpm.gz` (tumour RNA-seq CPM). Paper: Fialkoff, Takahashi, Sharkia et al., "Plasma nucleosome profiling reports on tumor burden and molecular subtypes in small cell lung cancer", J Clin Invest 136(19):e202151 (2026-10-01), doi 10.1172/JCI202151 (preprint bioRxiv 2022.06.24.497386), NCI and Hebrew University. Data availability (JCI): source data in a "Supporting Data Values" workbook, matrices on Zenodo, plasma reads in EGA, tumour RNA-seq in dbGaP phs003628.v1.p1; per-patient information in Supplemental Table 1 (not opened).
- Use case: an oncologist infers an SCLC patient's tumour burden and transcription-factor subtype (ASCL1, NEUROD1, POU2F3, ATOH1) from plasma when a biopsy is not feasible, "a liquid biopsy for tumor burden, tumor state, and subtype, not a replacement for tissue pathology" (JCI abstract). Fit approximate: subtype labels come from the matched tumour's RNA at fixed CPM cut-offs (ASCL1 10, NEUROD1 60, POU2F3 40, ATOH1 4; Methods), for the samples with matched tumours only; the cancer-type label (SCLC, NEC, NSCLC, CRC, healthy) is cohort membership. Collection: trial patients sampled at several time points (SCLC patients gave 195 plasma samples), no date in the Zenodo files; type Clinical Study.
- Split: leaf [L-FORCED.groups] (Grouped · `ForcedGroupedFromTemporal`, the patient) because the use case meets later patients of the same centres [CLI.meets], no date per patient is released [CLI.dated] and no order can be rebuilt (Order and windows step → Forced step); open: whether Supplemental Table 1 gives the centre (NCI, Hadassah, NCC Japan, Northwestern) for a place split, and the time points per patient.
- Siblings and duplicates: `gse243474_cfdna_medip_profiles` (this run: Baca et al., Nat Med 2023, Freedman lab, DFCI; 966 cfChIP-seq, 301 MeDIP-seq and 272 LPWGS profiles from 433 people with 15 cancers) is a related plasma-epigenomics task from another lab, no duplicate; `cancerseek_blood_cancer_detection` (`TBD -> Yes`) a related liquid-biopsy task. External collections: none found.
- Better data: the GSE243474 series (record `gse243474_cfdna_medip_profiles`): more cfChIP profiles (966 against 442) and more cancer types, from 2023; the same kind of task (cancer type from plasma histone ChIP), not SCLC subtypes.
- Papers and pages: JCI 2026 (above); code https://github.com/Nir-Friedman-Lab/SCLC_cfChIPseq (`subtype_classifiers.R`, `classification_ROC.R`).
- Metric: the paper shows ROC curves for single-gene subtype calls in 49 plasma samples with SCLC score above 0.1 (Fig. 5B), no numeric AUC and no trained classifier ("bypassed the need for independent 'train test' validation sets"); none ranked, so the fallback `log_loss` for the cancer type or `roc_auc` for a binary subtype call (MET-5, MET-8).
- Risks for /add-dataset: labels must come from the JCI supplement or the Supporting Data Values workbook, matched to the matrix's sample names (unverified); several samples per patient (group by patient, SPLIT-24); controls collected apart from cases (`Selection Bias`, possible Class-dependent Recording by site and batch, LEAK-39); about 25,000 promoters against 442 samples; the subtype task has about 49-73 labelled samples (TP-5).
- Priority: gap + (multiclass is thin), use case 0 (stated by the source, approximate fit), source + (JCI paper, Zenodo, code), shape 0 (442 samples, repeated patients), risk - (labels not in the release; better data found).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Plasma cell-free nucleosome / cfChIP, SCLC subtyping (Zenodo 13766909): Parked: cancer type/subtype from plasma histone ChIP; ~25,000 promoters x 442 samples; access: open (CC BY 4.0); the paper's use: Proposal only, no experiments: parked candidate (strongest histone task found); remarks: Very wide, small n.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `PARKED_CFCHIP_ZENODO_13766909` (`441 x 25,075` H3K4me3 cfChIP-seq promoter profiles, float32, `0.047 GiB`, `0.00%` NaN, `73` zero-variance cols droppable via `CLEAN-5`, SHA-256 `b8deccf9ecaa...`). Directly resolves the upstream blocker that labels were missing from Zenodo: BioGAPs joined per-sample clinical metadata from Fialkoff et al. (JCI 2026, `10.1172/JCI202151`) Supplemental Table 1 onto `GeneCounts.gz` (`226` unique donors: `193` cancer [`93` SCLC, `46` NEC, `40` CRC, `14` NSCLC] vs `33` healthy controls; `392` cancer / `49` control rows = `88.9%` cancer). **TWO CRITICAL NEW WRINKLES DISCOVERED BY INSPECTION:** (1) **1:1 Missingness Confounding (`LEAK-13`/`LEAK-39`)**: `sex == 'unknown'` (`156/441` rows) matches `study_cohort == 'external_control_or_non_sclc'` (`100%` of all `49` controls + `93` CRC + `14` NSCLC), while `F` (`125`) and `M` (`160`) are **`100%` cancer** (0 controls)! `sex` and 100%-null `age_at_diagnosis` MUST be dropped in `_clean()`. (2) **Post-treatment serial draws (`LEAK-17`, `USE-3`, `SEL-7`)**: `timepoint` includes `Post-treatment` (`60`), `Disease-progression` (`39`), `Best-response` (`13`), `Ongoing-response` (`11`), `Natural-History` (`46`), alongside `Pre-treatment` (`116`) and `baseline_or_single` (`156`). Repeat serial draws MUST be grouped by `patient_id` (`SPLIT-24`), and mixing on-/post-treatment cancer draws against untreated healthy controls introduces treatment-signature confounding (`Selection Bias`, `BIO-CC`; consider flagging `Pre-treatment`/`baseline_or_single` sensitivity in `## Review`).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/cfchip_sclc_subtyping/dataset.py` (441 plasma H3K4me3 promoter profiles across 226 unique donors x 25,002 non-constant promoters, grouped on `patient_id`); the AI recommends reviewing whether on-/post-treatment serial draws should be excluded.

**Main points:** Keep all 441 serial draws grouped by patient, or restrict to untreated baseline/pre-treatment draws?

**Record judgment:** valid 2nd Tier candidate after stripping critical leaky metadata (`sex`, `age_at_diagnosis`, `study_cohort`, `timepoint`). Donor-grouped signal is very strong (Stage B ROC-AUC 0.992 linear, 0.982 LightGBM vs 0.48–0.59 shuffled).

**Issues for the curator:**

1. **Keep all 441 serial draws grouped by patient, or filter out the 123 on-/post-treatment cancer draws?**

   * **Problem:**
     - All 49 healthy controls sit in `baseline_or_single` (untreated), whereas 123 of the 392 cancer rows were collected at `Post-treatment` (60), `Disease-progression` (39), `Best-response` (13), or `Ongoing-response` (11)[^1].
     - Cytotoxic chemotherapy and immunotherapy alter circulating nucleosome profiles, potentially inflating cancer-vs-healthy separation beyond untreated diagnostic reality[^1].
     - Leaky cohort metadata (`sex == 'unknown'` for 100% of controls, 100%-null `age_at_diagnosis`, `study_cohort`, and `timepoint`) have already been dropped[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 441 draws grouped by `patient_id` (implemented) | retains all 226 donors and blocks longitudinal leakage via patient grouping | preserves full Zenodo cohort (226 donors, 33 healthy -> 11/fold); matches published sample matrix | includes 123 on-/post-treatment cancer draws against untreated controls |
     | B | Restrict to `Pre-treatment` + `baseline_or_single` + `Natural-History` (n=318) | removes the 123 explicitly on-/post-treatment draws | cleaner untreated diagnostic comparison | drops 28% of rows; still mixes separate external control and SCLC cohorts |

   * **Recommendation:** B if prioritizing untreated diagnostic realism, or A (as implemented) if matching the full Zenodo release under `fit="approximate"`. **Decision:** A or B?

   [^1]: **USE-3** / **SEL-7** / **BIO-CC**: on-treatment patient samples compared against untreated controls introduce treatment-signature confounding.
   [^2]: **LEAK-13** / **LEAK-39** (Must): covariates whose missingness or values map one-to-one to control cohort membership must be dropped.
