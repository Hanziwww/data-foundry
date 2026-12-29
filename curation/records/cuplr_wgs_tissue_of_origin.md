---
unique_name: cuplr_wgs_tissue_of_origin
name: CUPLR WGS feature table (Hartwig + PCAWG, Nguyen et al. 2022)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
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
year: '2022'
collection_period: Unknown
domain: medical & healthcare
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://pubmed.ncbi.nlm.nih.gov/35817764/
- https://doi.org/10.5281/zenodo.5939805
- https://doi.org/10.1038/s41467-022-31666-w
- https://github.com/UMCUGenetics/CUPLR
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> Yes`, priority 4: an open CC BY 4.0 table of 7,552 tumours x 4,131 genome-wide mutation features with the cancer type, published as the training data of a tissue-of-origin classifier for cancers of unknown primary.
- Source: Nguyen, Van Hoeck and Cuppen, "Machine learning-based tissue of origin classification for cancer of unknown primary diagnostics using genome-wide mutation features", Nature Communications (2022), https://doi.org/10.1038/s41467-022-31666-w (PMC9273599); data "The extracted features for each sample and used to develop CUPLR are available at 10.5281/zenodo.5939805" (Data availability). Zenodo record "CUPLR features, HMF and PCAWG samples" (2022-02-01, CC BY 4.0), one 29 MB file `HMF_PCAWG.cuplr_features.txt.gz` (downloaded as a preview): 7,552 rows x 4,132 columns: `response` (the cancer type) and 4,131 features (3,071 regional mutational density bins, 812 gene alterations, 82 chromosome-arm copy numbers, 79 mutational signatures, 46 fusions, 25 SV types, 9 viral insertions, mutational load, genome properties, gender). Rows: 4,901 HMF (Hartwig, metastatic) and 2,650 PCAWG (primary) samples; 48 cancer types, from Breast 1,083 to classes of 1-6, plus `Unknown` 148 (the CUP cases); 49 distinct values in all.
- Use case: a pathologist or molecular tumour board assigns the primary site of a cancer of unknown primary from the whole-genome sequencing already done for treatment (the paper: CUPLR "distinguishes 35 cancer (sub)types", ~90% recall and precision, applied to 141 Hartwig CUP patients). Fit direct; collection: patients enrolled over years (Hartwig CPCT-02, PCAWG member projects), no date in the release; the cancer type is the diagnosis known for the labelled patients; type Clinical Study (SPLIT-34 rule 5); the paper says 4,902 Hartwig samples came from 4,572 patients, so patients recur.
- Split: leaf L-FORCED.groups (Grouped · `ForcedGroupedFromTemporal`, by patient) because the use case meets later patients [CLI.meets], the rows carry no date [CLI.dated], and no order is checked [ORDER.order]; open: whether Hartwig's sample ids (HMF00xxxx, issued in sequence?) give a rebuilt order [ORDER.order], the patient key (an HMF id's letter suffix marks a patient's further samples: 304 HMF stems carry more than one sample in the preview), and whether the two cohorts make a place step (metastatic vs primary: two groups only).
- Siblings and duplicates: `aacr_genie_cancer_type_from_panel` (this run; targeted-panel mutations, 30-40k tumours, registration-only) and `tcga_pancancer_tumor_type` (draft PR 67; TCGA) are the same kind of task from other data (PROV-7: distinct sources); `treehouse_pediatric_tumor_type` is RNA-based. No duplicate. External collections: none found.
- Better data: GENIE (record `aacr_genie_cancer_type_from_panel`) has more tumours but panel features and no redistribution; not better for a WGS task. No larger open WGS table found (quick look: the CUPLR paper's data section and Zenodo).
- Papers and pages: the CUPLR paper and GitHub (code, figures); Jiao et al. 2020 (PCAWG tumour-type classifier) uses PCAWG alone.
- Metric: the paper reports recall, precision and top-2 recall per class and micro-averaged, by cross-validation and on a 10% held-out set (674 samples) (Results); several side by side, none named the criterion, so the fallback log loss (MET-5, MET-8). Inputs none.
- Risks for /add-dataset: drop `Unknown` (the CUP cases, no label) and decide the rare classes (48 types against the paper's 35 (sub)types: TP-5, TP-8); a patient's several samples must stay on one side (LEAK-17); HMF and PCAWG were called by different pipelines, so cohort and class are tied (metastatic vs primary; LEAK-13, `Class-dependent Recording` to check); `gender` is a direct class cue for breast, prostate, ovarian (fair input, the clinic knows it); PCAWG raw data is controlled, the features are open.
- Priority: gap + (multiclass is thin), use case + (CUP diagnostics, stated by the source), source + (paper, Zenodo, code), shape + (7,552 x 4,131, numeric and boolean, patients recur), risk - (cohort-tied pipelines, patient repeats).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- CUPLR WGS feature table (Hartwig + PCAWG, Nguyen et al. 2022): Cancer type / tissue of origin from genome-wide mutation features; multiclass; 6,756 tumours; access: open (CC BY 4.0 on Zenodo per the proposal; Zenodo id not given); the paper's use: Proposal only, no experiments: named as WGS comparison table for D1; remarks: Zenodo record not linked in the proposal; locate it from the CUPLR paper/GitHub.

**BioGAPs Audit Note (AI, 2026-12-29):** Mapped to BioGAPs `D1_CUPLR_WGS_ZENODO` (Track `D1`, `d1_cuplr_wgs.parquet`, `n=7,043` unique WGS tumor patients × `4,131` features [`3,051` float64 + `869` bool `gene.*` + `211` int64], `0%` NaN, `17` `harmonized_cancer_family` classes [min class `41` Mesothelium, max `1,080` Gastrointestinal] and `37` fine `cancer_type` classes across `HMF` [`4,393` metastatic] and `PCAWG` [`2,650` primary]). **Key resolution:** BioGAPs already fixed the `304` multi-tumor HMF patient duplicates (deduplicated from raw `7,552` down to `7,043` unique `patient_id` = `sample_id`, `0` patient duplicates!). **Wrinkles found for Stage 2:** (1) **`467` zero-variance feature columns** must be dropped in `_clean()` (`CLEAN-5`); (2) **`cohort` (`HMF` vs `PCAWG`) is heavily confounded with cancer family** (e.g. Mesothelium `41` HMF vs `0` PCAWG; Lung `555` HMF vs `88` PCAWG; Hematologic `27` HMF vs `271` PCAWG) — MUST drop `cohort`, `patient_id`, `sample_id`, and `cancer_type` (direct finer target leak, `LEAK-10`) from `X`; (3) note metastatic-vs-primary shift between HMF and PCAWG (`Class-dependent Recording` / domain shift check in Stage 2 probes); (4) `869` `gene.*` columns are `bool` dtype (convert cleanly in `_feature_types`); metric `log_loss` (`MET-11`).

## Review

**Outcome:** added. The CUPLR whole-genome somatic mutation tissue-of-origin cohort (`7,043` deduplicated HMF + PCAWG patients x `3,623` complete features across `17` cancer families) is defined in `datasets/_dev/biogaps/cuplr_wgs_tissue_of_origin/dataset.py` with 0 bundle errors and 0 task-probe flags; the AI recommends shipping it as the flagship Tier-1 WGS multiclass benchmark while documenting the Hartwig-vs-PCAWG domain shift.

**Main points:** Confirm pooling Hartwig (metastatic) and PCAWG (primary) under random stratified folds despite strong cross-cohort pipeline and class-prior shift (issue 1), and confirm dropping the 41 exact duplicate `chrom_arm.loss.*` columns plus retaining `gender.gender` and `fusion.TMPRSS2_ERG` (issue 2).

**Record judgment:** flagship Tier-1 17-class WGS benchmark (`7,043` unique patients after BioGAPs deduplicated the 304 multi-biopsy HMF patients so 1 tumour per patient ships on `L-PLACE.random` rather than `L-FORCED.groups`; `0.0%` missingness, `0.0%` exact copies, smallest test fold class = `13`, `0` task flags, strong spread across linear/tree families).

**Issues for the curator:**

1. **Pool Hartwig (metastatic) and PCAWG (primary) under random stratified folds despite measurable cohort shift?**

   * **Problem:**
     - Even with `cohort` dropped from the features, a 3-fold LightGBM classifier separates Hartwig metastatic tumours (`n = 4,393`) from PCAWG primary tumours (`n = 2,650`) at 0.9215 ROC-AUC due to stage and bioinformatics pipeline differences[^1].
     - Cancer-family priors differ sharply between cohorts (`Mesothelium` 41 HMF vs 0 PCAWG; `Lung` 555 vs 88; `Hematologic` 27 vs 271), so cross-cohort LightGBM transfer on the 16 shared classes degrades from 0.5416 log loss (IID fold 0) to 1.0383 (`PCAWG -> HMF`) and 1.8599 (`HMF -> PCAWG`)[^2].
     - Two cohorts are too few groups for grouped cross-validation, and holding PCAWG out removes `Mesothelium` completely from testing.
   * **Experiments:**

     | Evaluation / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (5 splits, 17 classes) | 2.6115 | 0.500 | prior frequencies |
     | Linear (L2, best untuned) | 0.3671 | 0.989 | beats dummy on 5/5 splits (skill +0.862); 0 task flags |
     | LightGBM (untuned) | 0.5027 | 0.987 | skill +0.808 |
     | Selected Linear (top 500) | 0.5997 | 0.983 | skill +0.774 |
     | Random Forest | 1.3016 | 0.957 | skill +0.502; spread +0.360 |
     | Single best feature (`gender.gender`) | 2.3973 | 0.601 | 5/5 splits; leak probe top single `mut_load.snv` 0.708 |
     | Cross-cohort check (16 shared, LightGBM): IID fold 0 | 0.5416 | 0.987 | accuracy 84.96%; HMF vs PCAWG from X = 0.9215 ROC-AUC |
     | Cross-cohort check (16 shared): Train PCAWG -> Test HMF | 1.0383 | 0.950 | accuracy 73.76% (stage + pipeline shift) |
     | Cross-cohort check (16 shared): Train HMF -> Test PCAWG | 1.8599 | 0.934 | accuracy 62.75% (strong prior + pipeline shift) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Pool HMF and PCAWG under random stratified folds with `cohort` dropped (implemented) | ships all 7,043 unique patients across 17 families on `L-PLACE.random` | matches published CUPLR training pool; preserves all 17 classes incl. `Mesothelium`; zero exact copies and strong family spread | random folds mix two pipelines whose cross-cohort log loss is worse by +0.50 to +1.32 |
     | B | Restrict to Hartwig metastatic tumours only (`n = 4,393`) | drops all 2,650 PCAWG primary tumours | eliminates primary-vs-metastatic and pipeline confounding | loses 37.6% of cohort and drops `Hematologic` to 27 and `Thyroid` to 23 |
     | C | Ship a single 2-fold HMF <-> PCAWG split | holds each consortium out | directly tests cross-pipeline shift | only 2 folds (off protocol), drops `Mesothelium`, and confounds shift with extreme prior mismatch |

   * **Recommendation:** A, pooling HMF and PCAWG as published while documenting the HMF <-> PCAWG shift in the group basis and fit reason. **Decision:** A, B, or C?

   [^1]: **LEAK-13** / **LEAK-33** (Must): cohort metadata is dropped from model inputs, and cross-pipeline recording differences are audited and quantified.
   [^2]: **SPLIT-33** / **SPLIT-35** (Should): two cohorts are too few for grouped CV, so random folds ship with `ForcedIIDFromGrouped` documenting the untested cross-pipeline step.

2. **Confirm dropping 41 duplicate `chrom_arm.loss.*` columns and keeping biological sex and `fusion.TMPRSS2_ERG`?**

   * **Problem:**
     - All 41 `chrom_arm.loss.*` columns in the published CUPLR matrix are bit-for-bit identical to their paired `chrom_arm.gain.*` columns (all values >= 1.0, range 1.0 to 12.67), so all 41 were dropped alongside 467 zero-variance columns[^1].
     - `fusion.TMPRSS2_ERG = 1` occurs in 290 of 588 Prostate tumours (100.0% Prostate) and `gender.gender` separates male-only Prostate from female-only Gynecologic tumours, both genuine diagnostic biology rather than leakage[^2].
     - The leak probe's `number format alone` score (`0.956`) is a zero-inflation artefact of 3,010 sparse floating-point RMD and signature columns (`0.0` vs nonzero decimal digits encoding presence/absence), while Probe 23 shared-unit lookup is clean (`0.0%` exact copies).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop 41 duplicate `chrom_arm.loss.*` + 467 constants; keep sex and `TMPRSS2_ERG` (implemented) | ships 3,623 clean complete features (`gender.gender` categorical, 584 binary alterations `int8`) | removes exact schema copies with zero information loss; preserves canonical clinical CUP features | retains `gender.gender` as a strong demographic prior for sex-specific organs |
     | B | Also drop `gender.gender` for a somatic-only benchmark | removes patient sex | forces classification purely from somatic alterations | withholds basic clinical information always known to a tumour board |

   * **Recommendation:** A, keeping `gender.gender` and `fusion.TMPRSS2_ERG` as standard clinical WGS inputs while dropping the 41 exact duplicate `chrom_arm.loss.*` columns. **Decision:** A or B?

   [^1]: **CLEAN-5** (Should): drop constant columns, all-missing columns, and exact copies of another column.
   [^2]: **USE-6** (Must): features genuinely known at the clinical prediction point (patient sex and somatic fusions) remain inputs; `dataset_pure_feature_value` for `TMPRSS2::ERG` is accepted with biological justification.
