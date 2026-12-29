# BioGAPs × TabArena/data-foundry — Portfolio Curation Summary

> **Branches**: `feat/biogaps-screening` (Stage 1 screening — `169` pure `curation/` files) -> `feat/biogaps-curation` (Stage 2 working copy under `datasets/_dev/biogaps/`)
> **Scope**: Exhaustive audit, reconciliation, screening, and v2 curation of all **168 BioGAPs Tier-A public biomedical modules** across **22 tracks** and **5 domain families** (`61.43 GiB` immutable Tier-A repository, linked zero-copy).
> **Sign-off Status**: All newly curated records carry `checked_by: [AI (UNVERIFIED)]`; all pre-existing human `checked_by` tags on overlapping upstream records are preserved verbatim. Human review by TabArena maintainers (`elyas`, `Lennart`, `Andrej`) is surfaced via **166** structured `## Review` sections (**191** open human-judgment items).

---

## 1. Executive Portfolio Accounting (`168 / 168` Modules)

Every single row in `biogaps_master_registry.csv` (`168` modules) was deterministically reconciled against all `2,736` upstream `curation/records/*.md` files and all `193` `datasets/_dev/tabarena-v0pt2/` definitions (`RECONCILIATION_MATRIX.json` / `.md`), with **zero missing modules, zero slug collisions, and zero duplicated upstream v0.2 definitions**.

### 1.1 Portfolio Disposition

| Disposition | Count | Share | Where It Lives |
| :--- | :---: | :---: | :--- |
| **Built & Verified in `datasets/_dev/biogaps/`** | **135** | 80.4% | `datasets/_dev/biogaps/<slug>/{dataset.py, README.md}` (`131` recommended to ship / `4` built with `recommended No` caveat) |
| **Reused Upstream `tabarena-v0pt2/` (Not Duplicated)** | **8** | 4.8% | `datasets/_dev/tabarena-v0pt2/<slug>/`; curation records reconciled with `BioGAPs` collection tag & parity audit |
| **Parked (`not added;` in Stage 2)** | **12** | 7.1% | `curation/records/<slug>.md` (`## Review` `not added;`) + full specs in `_nonstandard_<domain>.md` |
| **Rejected (`No` in Stage 1)** | **13** | 7.7% | `curation/records/<slug>.md` (`suggestion: No`, `priority: None`) — duplicates (`PROV-6`), `SEL-4`/`SEL-5`/`SEL-7` violations, or `BIO-TP5` Tier 3 (`N < 25` / `N_min < 8`) |
| **TOTAL** | **168** | **100.0%** | **100% reconciled (`8` `EXISTS_IN_V0PT2`, `46` `EXISTS_RECORD_ONLY`, `114` `NEW_CANDIDATE`)** |

### 1.2 Breakdown by Domain & Track

| Domain Owner | Tracks Covered | Total | Built (`biogaps/`) | Reused (`v0pt2/`) | Parked (`not added;`) | Rejected (`No`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Clinical Records** (`curator-clinical`) | `CL1` (7), `CL2` (10), `CL3` (4), `EHR_CODES_TIMELINES` (3) | **24** | **18** | 4 | 0 | 2 |
| **Methylation, cfDNA, cfChIP & Splicing** (`curator-methyl-cfdna`) | `ME1` (14), `ME2` (12), `PARKED_CFCHIP` (2), `PARKED_SPLICING_PSI` (2) | **30** | **24** | 1 | 3 | 2 |
| **RNA, Proteomics & Multi-Omics** (`curator-rna-proteomics`) | `R1` (17), `PR1` (9), `PR2` (5), `MO1` (7) | **38** | **28** | 0 | 5 | 5 |
| **Single-Cell & Microbiome** (`curator-sc-microbiome`) | `SC1` (5), `SC2` (11), `MICROBIOME` (16) | **32** | **29** | 0 | 2 | 1 |
| **Genomics, Regulatory & Chemistry** (`curator-genomics-chem`) | `D1` (9), `GERMLINE_GENOTYPES` (3), `COMPOUND_DESCRIPTORS` (9), `PARKED_DRUG_RESPONSE` (3), `CH1` (7), `SEQ_VARIANTS` (7), `DISTILLATION` (6) | **44** | **36** | 3 | 2 | 3 |
| **TOTAL** | **22 tracks** | **168** | **135** | **8** | **12** | **13** |

### 1.3 Stage-1 Triage Distribution (All `168` Curation Records)

- **Suggestions**: `7` `Yes` (existing human-verified upstream records), `55` `TBD -> Yes`, `93` `TBD -> 2nd Tier`, `13` `No`.
- **Top Decision Markers**: `Selection Bias` (`54`), `Class-dependent Recording` (`16`), `Needs extensive data wrangling` (`14`), `Too Small` (`13`), `No Good Target / Scientific Discovery` (`9`), `Outdated` (`6`), `Duplicate` (`4`), `Data Quality Issue` (`1`), `Not Representative` (`1`).

---

## 2. Interactive Review Portal, Catalog & Reference Figures

- **Interactive Review Portal (GitHub Pages)**: <https://hanziwww.github.io/data-foundry/>
  - Focused batch review pages: [Batch 1 Clinical](https://hanziwww.github.io/data-foundry/review/clinical.html) (24 modules, start here) · [Batch 2 Genomics & Chem](https://hanziwww.github.io/data-foundry/review/genomics_chem.html) (44) · [Batch 3 Single-Cell & Microbiome](https://hanziwww.github.io/data-foundry/review/sc_microbiome.html) (32) · [Batch 4 RNA & Proteomics](https://hanziwww.github.io/data-foundry/review/rna_proteomics.html) (38) · [Batch 5 Methylation & cfDNA](https://hanziwww.github.io/data-foundry/review/methyl_cfdna.html) (30) · [All 166 Reviewed Modules](https://hanziwww.github.io/data-foundry/review/all.html)
  - [Full Static Curation Dashboard (`2,850` records)](https://hanziwww.github.io/data-foundry/dashboard/index.html)
- **Flat 168-Dataset Context Catalog**: [`BIOGAPS_CATALOG.csv`](BIOGAPS_CATALOG.csv) (every module's clinical/biological question, cleaned `N x p`, split regime, metric, open review issues, and links).
- **Minimalist Reference Figures** (zero external dependencies, 300–600 PPI `.png` + editable vector `.svg`):
  - Editorial 5-family × 19-subfamily inclusion survey (`_generate_inclusion_survey.py`, live Europe PMC + curated `N`/`p`/split/review indicators): [`fig0_task_family_inclusion_survey.svg`](figures/fig0_task_family_inclusion_survey.svg) / [`.png`](figures/fig0_task_family_inclusion_survey.png)
  - `N` vs `p` landscape across all `143` curated v2 datasets (`_generate_figures.py`): [`fig1_n_vs_p_landscape.png`](figures/fig1_n_vs_p_landscape.png) / [`.svg`](figures/fig1_n_vs_p_landscape.svg)
  - 22-track portfolio disposition, split regimes & problem types: [`fig2_portfolio_disposition.png`](figures/fig2_portfolio_disposition.png) / [`.svg`](figures/fig2_portfolio_disposition.svg)
  - Pre- vs post-cleaning sanitization deltas & open review items by batch: [`fig3_sanitization_deltas.png`](figures/fig3_sanitization_deltas.png) / [`.svg`](figures/fig3_sanitization_deltas.svg)

---

## 3. Technical Profile of the `135` Built BioGAPs Definitions (`datasets/_dev/biogaps/`)

All **135 / 135** definitions pass Data Foundry v2 bundle checks with **`0` errors, `0` unaccepted warnings, and `0` unused `accepted_check_warnings`**, pass `ruff check` and `ruff format --check` (`rc=0`), and match their generated `README.md` (`data-foundry-report-v2`) v2 checksums cleanly.

| Dimension | Breakdown Across `135` Built Datasets |
| :--- | :--- |
| **Total Curated Rows** | **`1,920,969`** rows (`min` `40` in `prince_2022_paad_icb_response` to `max` `257,318` in `nhis_2006_2015_mortality_lmf`) |
| **Feature Width** | Up to **`918,544`** features (`cns_tumor_methylation_antwerp_epicv2`); **`46`** datasets with `>= 20,000` features (`BIO-WIDE`); **`12`** datasets with `>= 100,000` features (450K/EPIC arrays, 562k ATAC peaks, 756k cfMeDIP windows) |
| **Problem Types** | `97` `binary_classification` · `20` `regression` · `18` `multiclass_classification` |
| **Split Regimes** | `71` `iid` (with explicit `TimeBasis`/`GroupBasis` declarations) · `57` `grouped_non_iid` (`patient_id`, `hospital_id`, `tss`, `center_id`, `study`, `pool`, `family_id`, `scaffold_id`, `gene_id`, `uniprot_id`, `plate`, `tmt_plex_prot`, `cohort`) · `7` `temporal_non_iid` |
| **Metrics Declared** | `91` `roc_auc` · `18` `log_loss` · `15` `rmse` · `6` `average_precision` (`CH1` CRISPRi screens, `< 5%` pos) · `3` `mae` (epigenetic/scRNA age clocks) · `1` `rmsle` (`meps_total_healthcare_expenditure`) · `1` `mean_group_pearsonr` (`mavedb_human_multiassay_variants`, `MET-18`) |
| **Metric Origins** | `15` `source` · `5` `context` · `115` `fallback` |
| **Special Features** | `10` datasets ship raw canonical `SMILES` via `Smiles(column="SMILES")` (`7` `COMPOUND_DESCRIPTORS` + `3` `PARKED_DRUG_RESPONSE`, stripping `1,092` / `178` precomputed fingerprints per `CLEAN-24`) |
| **Most Common Accepted Warnings/Infos** | `dataset_duplicate_columns` (`32` — biological paralogs / perfect-LD SNPs / sparse locus ties), `groups_test_groups_few` (`30`), `splits_test_minority_few` (`20`), `dataset_duplicates_skipped` (`18`), `dataset_pure_feature_value_skipped` (`15`), `groups_largest_share_high` (`14`), `dataset_pure_feature_value` (`9`), `splits_class_missing` (`7`), `splits_dimensions_off_protocol` (`7`), `dataset_duplicate_rows` (`7`), `dataset_row_order_leaks_target` (`7`) |

---

## 4. Application of `BIOMEDICAL_CURATION_POLICY.md` (`BIO-*`) & Quality Verification

All Data Foundry **Must** rules (`SEL-1`, `SEL-4`, `SEL-5`, `SEL-7`, `LEAK-1..44`, `PROV-1..18`, `EV-4`, `CLEAN-2..25`, `MET-1..18`) were held at zero compromise while applying the panel-approved biomedical extensions:

1. **Zero-Copy Storage & Memory-Safe Wide Omics (`BIO-WIDE`)**:
   - All `61.43 GiB` of Tier-A binaries remain untouched in immutable `$BIOGAPS_ROOT/data/tier_a_public/` and are linked zero-copy into `local-data-warehouse/<slug>/_biogaps_src` (`_biogaps_utils.ensure_warehouse_link()`), writing `.raw_manifest.json` strictly inside `local-data-warehouse/`.
   - Single-threaded non-prebuffered PyArrow loading (`use_threads=False, pre_buffer=False, preserve_float32=True`) eliminates Windows PyArrow hangs on `918,577`-column EPIC v2 Parquets (`39.4s` vs `>180s` hang).
   - **Stage A (100%-column zero-sampling leak scan)** ran across every wide dataset (`binary`, `multiclass` ANOVA `eta²`, and `regression`), exposing major upstream findings (e.g., `446,465`-probe 450K-vs-EPIC missingness gaps in MNP 2.0, `70,371`-probe EPIC v1/v2 gaps in Charite, `5,058` per-cancer-called peaks in TCGA ATAC).
   - **Stage B (two-family inside-training-fold top-K probe + shuffled controls)** complemented official CLI `probe leak/task/group` (`--max-features 10000 --n-jobs 2`), avoiding OOM and proving genuine predictive signal across both Linear and LightGBM families.
   - **Parity-Verified Fast Wide Check (`_biogaps_utils.fast_wide_dataset_check`)**: Temporarily vectorizes O(p) float-column loops in `bundle._check_dataset_columns_quality` and `tables._summary`/`_numeric_stats` via chunked NumPy without editing `src/data_foundry/`. Verified on `ventham_ibd_methylation_gse87648` (`379 × 460,401`): **`99.68s` vs `1,354s` (`13.6×` speedup)**, **100% identical v2 checksum**, **100% identical bundle-check slugs**, and identical top-60 `README.md` tables.
2. **Fixed-Horizon Administrative Cutoff Hygiene (`BIO-CENS`)**:
   - Step 0 (`enrollment_date <= T_end - H` BEFORE dropping `<NA>` targets) eliminated catastrophic `91.6%–100.0%` censoring-by-cycle death leaks on `nhanes_1999_2018_mortality_lmf` (`<= 2014`), `nhis_2006_2015_mortality_lmf` (`<= 2014`), `target_gdc_pediatric_survival_multiomics` (`<= 2014`), and `tcga_multiomics_pfi_survival` (`<= 2012`).
   - High-censoring primary horizons on `CL2` clinical trials were transparently switched to low-censoring endpoints (`gbsg2`: `40.8% -> 9.18%` via `rfs_2yr`; `aids_ddi_ddc`: `55.3% -> 0.25%` via `mort_6m_post_lm`; `pbcseq`: `16.55% -> 9.66%` via `composite_5yr_post_landmark`).
3. **Small-N Precision Oncology Policy (`BIO-TP5`)**:
   - Enforced `N >= 40` AND `N_min >= 15` (`>= 5` minority units/test fold in 3-fold CV) as the Tier-1 standalone bar across `R1` ICB cohorts (`8` built standalone; `5` Tier-2 parked and `4` Tier-3 rejected standalone, paired with a full 16-cohort pooled `N=1,210` LOCO specification in `_nonstandard_rna_proteomics.md`).
4. **Strict Anti-Circularity Distillation Isolation (`BIO-DISTILL`)**:
   - Excluded all 3 deterministic formula-only modules (`CHROMVAR`, `GSVA_SSGSEA`, `MEPS_RULE_PHENOTYPES`), parked relational `KSEA_BENCHMARKIN` (0 non-teacher raw features in eval parquet), and built `biogaps_distill_hrdetect_brca` (`495 × 25`) and `biogaps_distill_epigenetic_clocks` (`3,530 × 22,822`, 6 non-Horvath GEO cohorts LOGO) with **100% of teacher columns stripped**.
5. **End-to-End Verification Gates**:
   - **Independent technical verification (`verifier-checks`)**: All `135/135` built definitions verified with live checksum parity, `0` errors, `0` unaccepted warnings, `0` forbidden internal/local-path references; representative end-to-end container build round-trips (`save -> verify_saved_container -> CuratedContainer.load().verify() -> Task.from_container() -> task.check() -> Split(0,0) smoke fit`) passed across all 5 biomedical families (clinical grouped, temporal/censored, wide omics `30,601` features, microbiome grouped, molecule `SMILES`, imbalanced CRISPRi `average_precision`, and ultra-wide ME1 array).
   - **Adversarial scientific review panel (`verifier-panel`)**: All 5/5 domains (`168/168` modules) independently audited across Claim Auditor, Column Auditor, Split Auditor, Domain Practitioner, and Review Editor personas (`[panel-wave2-all-approved]`).
   - **Repository & dashboard gates**: `data-foundry-curation validate` (`2,850` records, exit 0), `review_page.py check` (exit 0, `0` warnings), `data-foundry-curation build-site site` (clean static site build), `pytest` (`129/129` record/collection/review/path/reference tests passing).

---

## 5. Non-Built, Reused, and `recommended No` Modules (Full Transparency Ledger)

### 5.1 Reused Upstream `datasets/_dev/tabarena-v0pt2/` Definitions (`8` Modules — Not Duplicated)

| BioGAPs ID | Track | Upstream `unique_name` (`v2_path`) | Key Parity / Upgrade Note |
| :--- | :--- | :--- | :--- |
| `CL1_DIABETES_130_HOSPITALS` | `CL1` | `diabetes_130_us` | Upstream deduplicates to first stay (`71,518` patients) & strips hospice/death discharges |
| `CL1_PHYSIONET_2019_HOSP_A` | `CL1` | `sepsis_prediction` (`sepsis_prediction_1m`) | Upstream pools Hospitals A+B hourly (`1M` patient-grouped rows) |
| `CL2_IST_STROKE_RCT` | `CL2` | `international_stroke_trial_outcome` | Upstream builds cleanly from raw IST CSV (`19,285`, country-grouped) |
| `CL2_SUPPORT2_MULTICENTER` | `CL2` | `2_month_survival_rate_prediction` | Upstream parses raw Vanderbilt `support2.csv` cleanly (avoids BioGAPs P0 Phase-II 4,782-row column-shift corruption!) |
| `COMP_HIV_MOLECULENET` | `COMPOUND_DESCRIPTORS` | `nci_aids_antiviral_screen` | Upstream builds from primary NCI DTP SD files (`42,682`, raw `SMILES`) |
| `COMP_TDC_LIPOPHILICITY` | `COMPOUND_DESCRIPTORS` | `astrazeneca_chembl_logd74` | Upstream builds from primary ChEMBL `CHEMBL3301363` (`4,190`, raw `SMILES`) |
| `ME1_HANNUM_GSE40279` | `ME1` | `gse40279_methylation_age` | Upstream restores `430,448` KNN-imputed cells to NaN from BeadStudio, drops plate-coarsened `ethnicity`, groups by `9` plates |
| `SEQ_SPLICE_UCI_TABARENA` | `SEQ_VARIANTS` | `splice` | Upstream curates raw 60-bp primate splice table cleanly |

### 5.2 Built Datasets Flagged `recommended No` for Curator Disposition (`4` Modules)

| BioGAPs ID | Data Foundry `unique_name` | Empirical Reason Surfaced in `## Review` |
| :--- | :--- | :--- |
| `PR1_GSE136435_PSORIASIS_OLINK` | `kim_psoriasis_olink_gse136435` | `Unpredictable` (`probe task` `no_signal`, LGBM `0.506`, beats dummy `43%`); pools oppositely-signed Tofacitinib & Etanercept arms (`r = -0.276`) at Day-1 baseline |
| `R1_BRAUN_2020_RCC` | `braun_2020_rcc_nivolumab_response` | `Unpredictable` standalone (L2 `0.45–0.47`, LGB `0.48`, RF `0.521 ± 0.094`); recommended strictly as a held-out fold in pooled multi-cohort R1 LOCO |
| `R1_GSE93157` | `prat_pancancer_nanostring_icb_gse93157` | `Unpredictable` (`probe task` `no_signal, unstable`, Linear beats dummy `30%`, RF `0.457`) across 65 pooled 4-cancer NanoString biopsies |
| `SEQ_CLINVAR_NONCODING_REGULATORY` | `clinvar_noncoding_regulatory_variants` | `Trivial` / `Selection Bias` on full set (`6,039/6,091 = 99.15%` canonical ±1/±2 splice rows are pathogenic, `1-feat 0.9822` vs LGBM `0.9868`); Option B non-canonical slice (`n=49,085`) retains `0.9030` AUROC |

### 5.3 Parked Modules (`not added;` — `12` Modules)

- **`R1` Tier-2 Small-N (`5`, reserve for pooled 16-cohort LOCO)**: `gse91061_melanoma_nivolumab_response`, `kim_2018_gastric_pembrolizumab_prjeb25780`, `van_den_ende_eac_atezolizumab_gse165252`, `jung_nsclc_icb_gse135222`, `gse78220_melanoma_antipd1_response`.
- **`SC1` Ultra-Wide Sparse Multiome `.h5ad` (`2`, awaits v3 sparse multi-output API)**: `neurips2021_bmmc_multiome_atac_gex` (`3.7–32.3 GiB` dense), `anderson_2023_brain_multiome_gse214979` (`15.4–63.5 GiB` dense).
- **`ME1`/`ME2` Blocked or OOD-Only (`3`)**: `crossnn_seq_methylation_gse289246` (`71.45%` NaN + MinION/PromethION/WGBS class confounding, OOD-only), `aml_cfdna_5hmc_gse163846` (broken longitudinal `patient_id` linkage `LEAK-17` + `0.762` raw depth AUC), `cfdna_targeted_methylation_gse97923` (`n_classes=1` standalone `SEL-3` / deposit-confounded paired `LEAK-14`).
- **`CH1` Unsplittable Single-Locus (`1`)**: `nasser_2021_immune_crispri_e2g` (`96.1%` rows on `chr10`, `89.2%` on `PPIF`; external cross-cell-state transfer only).
- **`DISTILLATION` Relational Graph (`1`)**: `biogaps_distill_ksea_benchmarkin` (`0` non-teacher columns in eval parquet; requires phosphosite-to-OmniPath relational graph assembly).

### 5.4 Rejected Modules (`No` — `13` Modules)

- **Exact / Subset Duplicates (`3`, `PROV-6`)**: `sepsis_prediction_hospital_b_duplicate`, `cns_tumor_methylation_antwerp_epicv2_duplicate` (`ME1_EPIC_V2_FULL == ME1_GSE325845` byte/value-identical), `cfdna_targeted_methylation_gse97923_duplicate`.
- **Retrospective / Congenital Known-Diagnosis Red Line (`2`, `SEL-7`)**: `brfss_2019_2021_cvd_survey`, `htp_trisome_down_syndrome_olink`.
- **Deterministic Formula Teachers (`3`, `SEL-5` / `BIO-DISTILL`)**: `biogaps_distill_chromvar_motifs`, `biogaps_distill_gsva_ssgsea_pathways`, `biogaps_distill_meps_rule_phenotypes`.
- **Fatal Study/Chemistry Confounding + Composite Unrelated Pathologies (`1`, `LEAK-14`/`SEL-3`/`TP-5`)**: `hca_kidney_atlas_donor_pseudobulk` (only `13` donors in mixed studies).
- **`BIO-TP5` Tier-3 Individually Underpowered (`4`, `N < 25` or `N_min < 8`)**: `van_allen_2015_melanoma_ipilimumab` (`N_min=7`), `snyder_2017_urothelial_atezolizumab` (`N=21`), `cho_nsclc_antipd1_gse126044` (`N=16`), `phillips_ctcl_pembrolizumab_gse162137` (`N=14`).

---

## 6. Data Foundry v3 Capability Gaps Surfaced by Biomedical Benchmarks

Detailed technical specifications for all non-standard tasks live in the five domain companion reports (`_nonstandard_clinical.md`, `_nonstandard_methyl_cfdna.md`, `_nonstandard_rna_proteomics.md`, `_nonstandard_sc_microbiome.md`, `_nonstandard_genomics_chem.md`). Five recurring Data Foundry platform gaps emerged:

1. **Native Right-Censored Time-to-Event & Competing-Risks Survival (`17+` modules across `CL2`, `CL3`, `MO1`, `PARKED_SPLICING_PSI`)**: Composite `(time, event)` targets, fold-local Kaplan-Meier IPCW C-index (`uno_c_index`), Integrated IPCW Brier Score, and Fine-Gray competing risks (e.g., liver transplant vs death in `pbcseq`).
2. **Sparse Multi-Output & Cross-Modality Containers (`15` modules across `SC1`, `PR2`, `COMPOUND_DESCRIPTORS`, `GERMLINE_GENOTYPES`)**: Native `scipy.sparse` / AnnData storage (avoiding `15–63 GiB` dense blowups on `SC1` Multiome) and masked multi-target / multi-label scoring (`27` SIDER SOCs, `12` Tox21 pathways, `8` kinases, `300` eGenes, `15k–141k` CPTAC proteins/phosphosites).
3. **Two-Axis Bipartite / Double-Cold-Start Splits (`4` modules: `PARKED_DRUG_RESPONSE`, `CH1_IGVF_GERSBACH_MHC`)**: Simultaneous holdout along two entity axes (`patient_id × scaffold_id` or `gene_id × element_id`) plus drug-centered within-compound metrics.
4. **Native Multi-Block & Zero-Shot Cross-Cohort Transfer (`MO1` 6-block TCGA/TARGET, `R1` 16-cohort LOCO, `ME1` 450K -> EPIC -> Nanopore transfer)**: Missing-modality blocks (`M_G3`) and multi-dataset train/external-test pairing.
5. **Vectorized Wide-Table Checks in Core `data_foundry.checks`**: Promoting the chunked NumPy vectorization in `_biogaps_utils.fast_wide_dataset_check()` into core `checks/bundle.py` and `checks/tables.py` cuts `dataset check` on `450k–918k`-column omics matrices from `22–45 min` to `~1.5 min` with identical checksums and findings.

---

## 7. Open Human-Judgment Decisions Ready for TabArena Maintainers

Across all **166** BioGAPs records carrying `## Review` sections (**191** open issues, passing `review_page.py check` with `0` warnings), the primary cross-cutting human decisions queued for `elyas`, `Lennart`, and `Andrej` are:
1. **Cross-release / sibling overlaps (`PROV-6`)**: `MSK-MET 2021` vs `MSK-CHORD 2024` (`52.2%` overlap) vs `MSK-IMPACT 2017` (`73.0%` overlap); `pbcseq` vs `cirrhosis_patient_survival_prediction`; `meps_total_healthcare_expenditure` vs `meps_icd10_rx_timelines_utilization`; `microbiome_crc_*` individual studies vs pooled `microbiome_crc_metacyc_pathways` / `phlame_colorectal_cancer_metagenome`; `encode_re2g` vs `gasperini_2019` (`44,786` shared K562 BED pairs).
2. **Tier-1 vs 2nd-Tier dispositions**: Whether to ship the `4` `recommended No` datasets (`kim_psoriasis`, `braun_2020`, `prat`, `clinvar_noncoding` full vs non-canonical Option B) and small-N Tier-2 cohorts (`pog570`, `met500`, `broad_dfci` `N_min=11–13`; `biogaps_distill_hrdetect_brca` 9-patient fold Option B).
3. **Projections vs native v3 deferral**: Confirming canonical single-target projections on `PR2` (`5` proteogenomics biomarkers), `SC1` (`3` CITE-seq `ADT -> gex_CD74`), `COMPOUND` (`JAK2`, `hepatobiliary_disorders`, `nr_ahr`), and `GERMLINE` (`y_expr_ERAP2`), plus `MET-18` continuous Option B on `proteingym_v13_indels_dms`.
4. **Irremovable cohort/platform caveats (`BIO-CC` / `LEAK-30`)**: Accepting whole-cohort normalized GEO matrices (`sinai_covid_olink`, `tcga_atac_seq_tumours`, `ME1` processed arrays) and multi-platform missingness gaps (`mnp2`, `charite_epic`) with documented `fit="approximate"` disclosures.
