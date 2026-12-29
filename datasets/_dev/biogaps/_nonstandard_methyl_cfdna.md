# Non-Standard Tasks, Survival Projections, and Excluded Modules — Methylation, cfDNA, cfChIP & Splicing (`ME1`, `ME2`, `PARKED_CFCHIP`, `PARKED_SPLICING_PSI`)

This document accompanies `BIOMEDICAL_CURATION_POLICY.md` and records every module in the `curator-methyl-cfdna` domain (`30` BioGAPs Tier-A modules across `4` tracks) that requires either a **fixed-horizon survival projection (`BIO-CENS`)**, a **cross-cohort OOD framing**, **reuse of an existing TabArena v0.2 definition**, **duplicate exclusion (`PROV-4`/`PROV-6`)**, or **honest non-inclusion (`not added;`)** due to unresolved Data Foundry **Must** validity barriers (`SEL-3`, `LEAK-14`, `LEAK-17`).

---

## 1. Portfolio Disposition Summary (`30` Owned Modules)

| Category | Count | Modules (BioGAPs ID -> Data Foundry Slug) | Stage 2 Action |
| :--- | :---: | :--- | :--- |
| **Standard v2 Curated (`ME1` + `ME2` + `PARKED_CFCHIP`)** | **22** | 11 `ME1` arrays + 9 `ME2` liquid biopsy + 2 `PARKED_CFCHIP` | Full `dataset.py` + `README.md` + `BIO-WIDE` Stage A & B probes under `datasets/_dev/biogaps/<slug>/` |
| **Fixed-Horizon Survival Projections (`BIO-CENS`)** | **2** | `PARKED_SPLICING_TCGA_PANCAN_2018` -> `tcga_splicing_psi`; `PARKED_SPLICING_AMLCG_GSE146173` -> `amlcg_splicing_psi_gse146173` | Full `dataset.py` projecting to 12-month binary endpoint (`pfi_12m_event` / `os_12m_event`) + native time-to-event spec below |
| **Reused Existing TabArena v0.2 (`EXISTS_IN_V0PT2`)** | **1** | `ME1_HANNUM_GSE40279` -> `gse40279_methylation_age` | **Not duplicated**; defers to human-verified `datasets/_dev/tabarena-v0pt2/gse40279_methylation_age/dataset.py` |
| **Rejected Duplicates (`No`, `PROV-4`/`PROV-6`)** | **2** | `ME1_EPIC_V2_FULL` -> `cns_tumor_methylation_antwerp_epicv2_duplicate`; `ME2_GSE97932` -> `cfdna_targeted_methylation_gse97923_duplicate` | **Not built**; rejected in Stage 1 (`priority: None`) |
| **Not Added — Blocked / OOD-Only (`not added;`)** | **3** | `ME2_GSE97923` -> `cfdna_targeted_methylation_gse97923`; `ME2_GSE163846` -> `aml_cfdna_5hmc_gse163846`; `ME1_CROSSNN_SEQ_GSE289246` -> `crossnn_seq_methylation_gse289246` | **Not built**; formal `not added;` `## Review` recorded in `curation/records/<slug>.md` with concrete remediation criteria below |

---

## 2. Native Right-Censored Time-to-Event Survival Specifications (`BIO-CENS`)

Data Foundry v2 natively evaluates `binary_classification`, `multiclass_classification`, and `regression`, not native right-censored `(time, event)` survival models (Concordance Index, Integrated Brier Score, or IPCW-weighted time-dependent AUC). Both `PARKED_SPLICING_PSI` modules are natively survival cohorts; we ship clean, leak-free **12-month fixed-horizon binary projections** under `BIO-CENS` while preserving the full native survival specifications here for future Data Foundry v3 survival support.

### 2.1 `PARKED_SPLICING_TCGA_PANCAN_2018` (`tcga_splicing_psi`)

- **Native Survival Target**: `(pfi_days, pfi_event)` — Progression-Free Interval (PFI) from Liu et al. (2018) *Cell* TCGA-CDR (`n = 8,616` total; `2,951` events, `5,658` right-censored, `7` missing event status; `46` missing `pfi_days`; median follow-up `579` days, range `0–11,217` days). Secondary native endpoints available in the raw Parquet: Overall Survival `(os_days, os_event)` and Disease-Specific Survival `(dss_days, dss_event)`.
- **Native Survival Metrics**: Uno's IPCW C-index (`c_index_ipcw`), Integrated Brier Score (`ibs`), and time-dependent ROC-AUC at `12m`, `24m`, and `60m` stratified or grouped by TCGA Tissue Source Site (`tss`, `686` hospitals).
- **Shipped Data Foundry v2 Projection (`datasets/_dev/biogaps/tcga_splicing_psi/dataset.py`)**:
  - Binary target: `pfi_12m_event` (`No` = progression-free past 365 days, `5,875` rows; `Yes` = progressed or died within 365 days, `1,417` rows [`19.43%`]).
  - Early-censored attrition (`LEAK-23`, `CLEAN-15`): `1,324` (`15.37%`) patients censored before 12 months (`pfi_12m_event` NaN) are **dropped**, never coded `"No"`. Because censoring attrition slightly exceeds `15%` and open-tier TCGA-CDR omits calendar diagnosis dates needed for `BIO-CENS` Step 0 (`enrollment_date <= T_end - H`), `task_summary.fit` is set to `"approximate"`.
  - All follow-up durations and competing/alternative survival indicators (`os_days`, `os_event`, `pfi_days`, `pfi_event`, `dss_days`, `dss_event`, `pfi_24m_event`, `os_12m_event`) are stripped (`LEAK-10`, `LEAK-41`).
  - Grouped by hospital `tss` (`633` uncensored tissue source sites of `686` raw, `UnseenGroup`, `L-PLACE.groups`; prefixed `"TSS_"` so valid TCGA hospital code `"NA"` [`TCGA-NA-*`, UCS] is never misparsed as missing).

### 2.2 `PARKED_SPLICING_AMLCG_GSE146173` (`amlcg_splicing_psi_gse146173`)

- **Native Survival Target**: `(os_days, os_event)` — Overall Survival in adult AML (`n = 240`; `144` deaths, `96` right-censored; median follow-up `656.5` days, range `19–2,646` days). Secondary native endpoints in raw Parquet: Event-Free Survival `(efs_days, efs_event)` and Relapse-Free Survival `(rfs_days, rfs_event)` (`87` rows missing RFS because patients never achieved complete remission).
- **Native Survival Metrics**: Harrell/Uno C-index and Integrated Brier Score across 12m/24m/36m horizons.
- **Shipped Data Foundry v2 Projection (`datasets/_dev/biogaps/amlcg_splicing_psi_gse146173/dataset.py`)**:
  - Binary target: `os_12m_event` (`No` = alive past 365 days, `150` rows; `Yes` = died within 365 days, `85` rows [`36.17%`]).
  - Early-censored attrition (`LEAK-23`, `CLEAN-15`): only **`5` (`2.08%`)** patients censored prior to 12 months are dropped, keeping censoring distortion minimal even without calendar trial-entry dates.
  - All follow-up durations and secondary outcomes (`os_days`, `os_event`, `efs_*`, `rfs_*`, `os_24m_event`, `censoring_status_*`) AND the outcome-selected trial indicator `study` (`AMLCG-1999` resistant-disease cohort = `85.7%` 12m mortality vs `AMLCG-2008` unselected = `27.5%`) are stripped (`LEAK-10`, `LEAK-13`, `LEAK-41`).
  - Open-tier provenance note: transparently substitutes for dbGaP-controlled BeatAML splicing BAMs (`SEL-1` compliant).

---

## 3. Excluded / Not-Added Modules (Forensic Rationale & Remediation Criteria)

### 3.1 `ME2_GSE97923` (`cfdna_targeted_methylation_gse97923`) — `not added;` (`SEL-3`, `USE-2`, `LEAK-14`, `LEAK-39`)

- **Why not built**: Standalone `ME2_GSE97923` contains `773` colon cancer (COAD) serum ctDNA samples and **`0` non-cancer controls** (`n_classes = 1`, `positive_rate = 1.0`, zero clinical outcomes -> impossible to define a valid supervised binary or prognostic task under `SEL-3`). Combining `ME2_GSE97923` (`773` COAD) with `ME2_GSE97932` (`654` LUNC) yields a 2-class cancer-only COAD-vs-LUNC table where the class label is **1:1 confounded with the separate GEO series deposits** (`Class-dependent Recording`, `LEAK-14`, `LEAK-39`), has weak standalone clinical decision utility (`USE-2`), carries `25–30%` natural missingness + `12–19` all-NaN columns + `12` Excel-date-corrupted probe names (`cpg_Oct_65`, `cpg_Nov_62`, `cpg_Jan_24`, etc., `PROV-12`), and has no linked peer-reviewed publication (`PROV-8`).
- **Remediation required to ship**: Obtain matched non-cancer serum controls or patient survival/staging outcomes from the UCSD authors (Kang Zhang Lab) processed through the same targeted bisulfite pipeline, and repair the 12 Excel-mangled CpG locus names from raw primer coordinates.

### 3.2 `ME2_GSE163846` (`aml_cfdna_5hmc_gse163846`) — `not added;` (`LEAK-17`, `LEAK-14`, `LEAK-39`)

- **Why not built**: Direct Parquet inspection uncovered **two compounding Must-level defects**:
  1. **Broken longitudinal repeat-patient linkage (`LEAK-17`, `Entities: Recur`)**: Official GEO `GSE163846` summary explicitly states the study profiled `239` plasma draws from **`103` AML patients** and `81` non-cancer controls. Yet BioGAPs `ME2_GSE163846` contains **`122` AML rows** (`+ 42` controls = `164` rows) with `patient_id.nunique() == 164` (`0` grouped repeat donors!). Forensic parsing of `patient_id` prefixes shows `BL` (`44` AML / `42` ctrl), `L` (`33` AML / `0` ctrl), and `3B` (`45` AML / `0` ctrl), with **`16` colliding numeric IDs** between `BL` AML rows and `L` AML rows. Splitting all 164 rows without true donor IDs leaks repeat AML patients across train and test folds (`LEAK-17`).
  2. **Severe technical library-depth confounding (`LEAK-14`, `LEAK-39`)**: Unlike BioGAPs's CPM-normalized 5hmC modules (`GSE202988`, `GSE246110`, `row_sum_AUC = 0.502–0.524`), `ME2_GSE163846` stores raw unnormalized counts whose total library size strongly separates AML from controls: median `6.54M` reads in AML vs `9.36M` in controls (**univariate `row_sum` AUROC = `0.762`** overall; still **`0.703`** even inside the `BL` prefix alone!). It also carries `19,979` (`34.8%`) zero-variance columns.
- **Remediation required to ship**: Re-parse true patient identifiers and baseline vs post-treatment/relapse timepoints from the original Shao et al. (2022) *Sci Rep* clinical supplement and GEO GSM characteristics, deduplicate or group strictly on verified patient IDs (`LEAK-17`), restrict to pre-treatment baseline draws (`USE-3`), and apply strictly per-sample CPM normalization.

### 3.3 `ME1_CROSSNN_SEQ_GSE289246` (`crossnn_seq_methylation_gse289246`) — `not added;` (Cross-Technology OOD Stress Test Only; `LEAK-14`, `TP-5`, `TP-8`)

- **Why not built standalone**: `ME1_CROSSNN_SEQ_GSE289246` (`n = 139` frozen tumours x `428,799` 450K-mapped CpGs across `28` mixed CNS + pan-cancer WHO entities, `71.45%` natural NaN, `6` all-NaN cols, `23,576` zero-variance cols) was designed by Yuan et al. (2025 *Nat Cancer*) strictly as a **zero-shot cross-technology external test cohort** for classifiers trained on array reference sets (`ME1_GSE90496`). As a standalone supervised benchmark:
  1. Dropping strictly unsplitable `< 3` classes (`18/28` classes) leaves only `115` rows across `10` classes, four of which (`Melanoma`, `SCLC`, `Schwannoma`, `Diffuse midline glioma`) have only `3` samples each (`1`/test fold under 3-fold CV, failing `TP-5`/`TP-8`).
  2. **Near-1:1 sequencing-platform-by-class confounding (`LEAK-14`, `LEAK-39`)**: across the three technologies (`MinION` 68, `PromethION` 49, `WGBS` 22), `NSCLC` (`11/11`), `Melanoma` (`3/3`), `SCLC` (`3/3`), `Schwannoma` (`3/3`), and `Meningioma` (`15/16`) come almost exclusively from low-pass `MinION`, while `Glioblastoma` (`8` MinION / `22` PromethION / `18` WGBS) and `Astrocytoma` (`2` / `9` / `4`) dominate `PromethION`/`WGBS`. Because coverage/missingness patterns differ drastically across MinION vs PromethION vs WGBS (`71.45%` global NaN), standalone CV largely predicts sequencing platform rather than tumour biology.
- **Intended benchmark role**: Retain strictly as an **external OOD transfer evaluation set** for models trained on `cns_tumor_methylation_classification` (`ME1_GSE90496`) over overlapping CNS WHO entities.

### 3.4 Rejected Duplicates & Reused TabArena v0.2 Modules

- **`ME1_EPIC_V2_FULL` (`cns_tumor_methylation_antwerp_epicv2_duplicate`)**: Rejected (`No`, `Duplicate`, `PROV-4`/`PROV-6`). Verified 100% identical to `ME1_GSE325845` (`cns_tumor_methylation_antwerp_epicv2`) across all `205` `sample_id`s in identical row order and all `918,565` EPIC v2 CpG probes (`max_abs_diff = 0.0`, identical `0.8559 GiB` size; only `dataset_id` and `cohort_split_role` metadata differ).
- **`ME2_GSE97932` (`cfdna_targeted_methylation_gse97923_duplicate`)**: Rejected (`No`, `Duplicate`, `No Good Target / Scientific Discovery`, `PROV-6`, `SEL-3`). Single-class `654/654` LUNC; paired COAD+LUNC scope already covered by `cfdna_targeted_methylation_gse97923`.
- **`ME1_HANNUM_GSE40279` (`gse40279_methylation_age`)**: Reuses existing human-verified `datasets/_dev/tabarena-v0pt2/gse40279_methylation_age/dataset.py` (which is strictly cleaner than BioGAPs's Parquet because it restores `430,448` KNN-imputed cells to NaN from BeadStudio signal intensities per `PROV-13`, drops plate-coarsened `ethnicity` per `LEAK-33`, and groups by all `9` assay plates).

---

## 4. Multi-Cohort Cross-Platform Transfer Protocol (`ME1` CNS Family & `ME2` DELFI Family)

While our 11 `ME1` arrays and 3 `ME2` DELFI cohorts ship as verified standalone single-dataset benchmarks under Data Foundry v2, BioGAPs additionally defines **zero-shot cross-cohort / cross-platform transfer tasks** that Data Foundry v2's single-container schema does not natively express:
1. **ME1 CNS Methylation Array-to-Array & Array-to-Sequencing Transfer**: Train on `cns_tumor_methylation_classification` (`ME1_GSE90496`, 450K) -> evaluate on harmonized overlapping `who_entity` labels in `cns_tumor_methylation_capper_val_gse109379` (450K prospective pre-methylation pathology), `cns_tumor_methylation_charite_epic` (EPIC v1/v2), `cns_tumor_methylation_antwerp_epicv2` (EPIC v2), `mnp2_pediatric_cns_epic_methylation` (pediatric EPIC/450K), and `crossnn_seq_methylation_gse289246` (Nanopore/WGBS).
2. **ME2 DELFI Pan-Cohort / Leave-One-Site-Out Transfer**: All 3 DELFI modules (`LUCAS_2021`, `LIVER_2023`, `OVARIAN_2024`) share the exact `985`-feature schema with `0` cross-cohort donor overlap, enabling pooled leave-one-site-out (`6` geographic sites) or leave-one-cancer-out evaluation in future multi-cohort benchmark extensions.
