# Biomedical & Clinical Curation Policy for BioGAPs × TabArena/data-foundry

> **Status**: Active Policy (`datasets/_dev/biogaps/BIOMEDICAL_CURATION_POLICY.md` on `feat/biogaps-curation`; approved by the Wave 0 adversarial review panel).
> **Authority**: Subordinate to TabArena/data-foundry's Core Principles (`P1`–`P7`, `.claude/skills/knowledge-curation/references/principles.md`). All Data Foundry **Must** red lines remain 100% intact; this policy formalizes domain-specific biomedical thresholds, wide-omics engineering protocols, censoring/projection conventions, and non-standard task specifications (`BIO-*`) for transparent review by TabArena curators (`elyas`, `Lennart`, `Andrej`).

---

## 1. Zero-Compromise Data Foundry Red Lines (Never Weakened)

No biomedical adaptation may relax any validity **Must** rule under Principles `P1`–`P5` or `P6`/`P7` validity guards:

1. **Ethics (`SEL-1`)**: Strictly enforced. Zero controlled/gated/forbidden cohorts (`MIMIC-IV`, `eICU`, `HiRID`, `AmsterdamUMCdb`, `UKB-PPP`, `ARIC`, `deCODE`, `GDSC`, `AACR GENIE`, `GRAIL/CCGA`, `NHS-Galleri`, `GSE112679`, `SEA-AD`, `PRO-ACT`, `Liu 2019`, `MLOmics`, `Synthea`) exist in BioGAPs Tier A (`0` hits verified).
2. **Unsupervised Clustering Labels (`SEL-4`)**: Strictly enforced. Subtype targets defined purely by unsupervised clustering of the same input matrix (e.g., PAM50/NMF expression clusters, Capper methylation clusters without independent histopathology) are **never** accepted as supervised targets. Where BioGAPs provides independent **WHO pathology diagnoses** (`who_entity`, e.g. `ME1_GSE90496`, `ME1_GSE109379`, `ME1_GSE289137`, `ME1_GSE325845`, `ME1_GSE140686`), curators must explicitly document why independent WHO pathology resolves `SEL-4` (and still audit `USE-1` diagnostic clinical utility).
3. **Rule-Defined / Deterministic Labels (`SEL-5`, `CLEAN-6`)**: Strictly enforced. Targets computed by a deterministic rule or published formula from shipped inputs (`NEWS2`, rule-based EHR phenotypes, GSVA/ssGSEA pathway formulas, chromVAR motif deviations, epigenetic clock outputs) are **never** shipped as standard supervised ML benchmarks without stripping the defining inputs and proving real residual signal under `TP-2`.
4. **Retrospective / Already-Known Diagnoses (`SEL-7`)**: Strictly enforced. Cross-sectional self-reported "ever told you had X" survey targets (`CL3_CDC_BRFSS_SURVEY` `cvd_mi_chd`, cf. upstream `brfss_2023_chronic_conditions` and `cdc_diabetes_health_indicators`) or clinical severity scores recorded *at the time of sampling* (`SC2_COMBAT_COVID19` `Source` severity) **fail `SEL-7`** unless re-targeted to a genuine prospective future endpoint (e.g., 28-day mortality, linked 5-year mortality) or an independent diagnostic assay resolving an unknown clinical diagnosis (`USE-1`).
5. **Leakage (`LEAK-1`..`LEAK-44`)**: Strictly enforced.
   - Post-baseline clinical outcomes (`Survival`, `los_days`, `los_hours`, post-discharge codes, on-treatment biopsies, CRISPR `EffectSize`/`pValue`/`Significant`/`Score`) MUST be dropped (`LEAK-10`).
   - Realized follow-up durations and survey/design weights (`permth_exm`, `perwt_y2`, `survey_weight_adjusted`, `wtmec2yr`) are **never** model features (`LEAK-41`, `MET-16`).
   - Group keys and exact coarsenings of group keys (e.g., `ethnicity` constant per plate in `gse40279_methylation_age`, hospital/center prefixes confounded 1:1 with case/control status in `ME2_GSE89570`) MUST be dropped from `X` (`LEAK-33`).
   - Repeated patients/donors/scaffolds/genomic loci MUST be deduplicated (`USE-11`) or strictly group-blocked (`LEAK-17`, `SPLIT-24`, `SPLIT-29`).
   - Upstream global transforms (`LEAK-30`, e.g., pre-centered expression or array-level normalization) MUST be rebuilt from raw/per-sample counts where available (`PROV-13`) or declared with a `Potential leak, kept on purpose:` note if weak and unavoidable.
6. **Provenance & Uniqueness (`PROV-1`..`PROV-18`)**: Strictly enforced. Always cite first publication (`PROV-8`/`PROV-9`, 4-digit year, balanced BibTeX), never duplicate an identical dataset (`PROV-4`/`PROV-6`, e.g., `ME1_EPIC_V2_FULL` -> `cns_tumor_methylation_antwerp_epicv2_duplicate`, `ME2_GSE97932` -> `cfdna_targeted_methylation_gse97923_duplicate`, `CL1_PHYSIONET_2019_HOSP_B` -> `sepsis_prediction_hospital_b_duplicate`), and preserve pre-existing human `checked_by` fields on all overlapping upstream records.
7. **License Neutrality (`EV-4`)**: Strictly enforced. Licensing, DUA attribution notices, or non-commercial clauses (`CC BY-NC-SA 4.0`, `NCHS DUA`, `IST-3 DUA`, `ODbL`, `GPL`) MUST be documented accurately in `Source(license=...)` and `curation_comments`, and are **never** a reason for a `No`, `TBD -> 2nd Tier`, or decision marker.
8. **Expert Cleaning & Honesty (`CLEAN-2`, `CLEAN-6`, `CLEAN-7`, `CLEAN-9`, `CLEAN-15`, `CLEAN-22`, `CLEAN-24`, `CLEAN-25`)**: Never pre-impute, pre-scale, or drop features solely for width (`CLEAN-22`); ship binary targets as `"No"`/`"Yes"` (`CLEAN-25`); ship canonical SMILES via `special_features = (Smiles(column="SMILES"),)` and drop precomputed descriptors (`CLEAN-24`) whenever SMILES are present; never forge human sign-off (`AI (UNVERIFIED)` remains until human review).

---

## 2. Formal Biomedical & Clinical Policy Rules (`BIO-*`)

### `BIO-TP5` — Small-N Clinical, Precision Oncology (ICB), and Rare-Disease Cohorts (adapts `TP-5`, `TP-8`)

**Context**: Standard TabArena `TP-5` retires datasets with only a handful of minority units per test fold (`parkinsons`: 8 healthy subjects, 2–3/fold; `splits_test_minority_few` warns below 10 binary minority rows/test fold; `probe task` flags `few_minority` below 5 minority rows/test fold). In translational biomedicine—especially pre-treatment immune checkpoint blockade (ICB) transcriptomics (`R1`), rare FFPE tumor methylomes (`ME1`), plasma cfMeDIP (`ME2`), and shotgun metagenomics (`MICROBIOME`)—prospective biopsy cohorts cost $15k–$100k+ per patient and intrinsically contain `N = 25–200` patients.

**Policy Tiers** (strictly respecting `TP-5` Must: zero silent exceptions):
- **Tier 1 — Standalone Stage-2 Eligible (`N >= 40` unique patients AND `N_min >= 15` minority patients)**:
  - Guarantees `>= 5` minority-class units per test fold under Data Foundry's repeated 3-fold CV (`20 repeats × 3 folds`, `SPLIT-33`), staying strictly above `probe task`'s `few_minority < 5` floor and above the retired `parkinsons` precedent (`8` healthy / `2–3` per fold).
  - May accept `splits_test_minority_few` (warning, `< 10` minority rows/test fold) in `accepted_check_warnings` **only** when `5 <= N_min_per_fold < 10`, with a concrete biomedical justification citing cohort acquisition reality, exact total/per-fold minority counts, and multi-family verification that tuned/regularized models beat shuffled labels (`TP-2`).
- **Tier 2 — Borderline Standalone / Pooled-LOCO Preferred (`25 <= N < 40` OR `8 <= N_min < 15`)**:
  - Examples: `R1_GSE78220` (`n=26`, `14+/12-`), `R1_GSE135222` (`n=27`, `8+/19-`), `R1_GSE165252` (`n=32`, `12+/20-`), `R1_GSE91061` (`n=49`, `10+/39-`).
  - Screened as `TBD -> 2nd Tier` with `Too Small` marker for standalone evaluation (since `N_min < 15` drops below `5` minority units/test fold in 3-fold CV).
  - **Recommended Stage-2 Path**: Pool harmonized cohorts sharing an identical assay & harmonized feature space (e.g., pooled `R1` pre-treatment ICB RNA-seq across harmonized HGNC genes, `N ~ 1,200` across cohorts) using `GroupedSplits(kind="leave_one_group_out")` (`cohort_id`) so every individual trial serves as an honest clinical external validation fold! Standalone `dataset.py` is **only** built if explicitly justified and surfaced as an open decision in `## Review` for `elyas` & `Lennart`.
- **Tier 3 — Individually Underpowered (`N < 25` OR `N_min < 8`)**:
  - Examples: `R1_GSE162137` (`n=14`), `R1_GSE126044` (`n=16`, `5+/11-`), `R1_SNYDER_2017_BLCA` (`n=21`).
  - **Cannot** pass standalone `TP-5` (`No` or `TBD -> 2nd Tier` with `Too Small` marker in Stage 1). MUST NOT be shipped as a standalone single-cohort `dataset.py` in Stage 2; may ONLY participate as a held-out fold inside a pooled multi-cohort LOCO benchmark (where the test fold has both classes) or be documented in `_nonstandard_*.md`.
- **Rare Multiclass Clinical Subtypes (`TP-8`, `CLEAN-17`)**: Follows Data Foundry's `TP-8` strictly. Dropping ultra-rare classes (`n < 3`) is permitted **only** when those classes are mathematically unsplitable across 3-fold CV and trigger the non-acceptable `splits_class_missing` error; every such drop (or higher-level WHO family aggregation under `TP-7`/`CLEAN-17`) MUST report exact pre/post class & row counts in `curation_comments` AND be surfaced as an explicit decision in `## Review`.

---

### `BIO-WIDE` — Ultra-Wide Omics (`p > 20,000` up to `918,565` Features) Memory & Probe Protocol (aligns with `CLEAN-22`)

**Context**: BioGAPs contains 69 modules with `p >= 20,000` (22 with `p >= 100,000`, peaking at `918,565` EPIC v2 CpG probes in `ME1_GSE325845`). Per `CLEAN-22` and Data Foundry's `gse40279_methylation_age` precedent (473,034 probes), **width is never a reason to drop biological features**. However, naive float64 loading and unguarded O(N·p) pairwise probes OOM-crash consumer/workstation RAM (as documented in Data Foundry's `checks_and_probes.md` on `gse40279_methylation_age`).

**Mandatory Protocol for `p > 20,000`**:
1. **Precision & Zero-Copy Loading**: Load raw BioGAPs wide parquets via `_biogaps_utils.load_biogaps_parquet(..., preserve_float32=True)` using PyArrow (`use_threads=False, pre_buffer=False`), avoiding `float32 -> float64` memory doubling wherever raw data is `float32` and preventing PyArrow multithreaded hangs on ultra-wide schemas. Never copy the 61 GiB `$BIOGAPS_ROOT/data/tier_a_public/` binaries; link zero-copy via `_biogaps_utils.ensure_warehouse_link()`.
2. **Bundle Checks (`dataset check`) & Fast Vectorized Wide Check (`p > 100,000`)**:
   - Data Foundry's `DEFAULT_HEAVY_CELL_BUDGET = 50_000_000` automatically skips O(N·p) duplicate-row/column and pure-value scans and emits `dataset_duplicates_skipped` / `dataset_pure_feature_value_skipped` (`info`). Curators may accept these info slugs in `accepted_check_warnings` **only after** verifying in `_clean()` / `_decisions()` that: (a) feature IDs are unique platform probe/gene identifiers, (b) row/sample/patient IDs are unique (no ungrouped replicates), and (c) the Stage-A wide scan below found zero leakage.
   - For ultra-wide matrices (`p > 100,000`, e.g., 450K/EPIC v1/EPIC v2 methylation arrays, 562k ATAC peaks, 756k cfMeDIP windows), upstream `checks/bundle.py::_check_dataset_columns_quality` and `checks/tables.py::_summary`/`_numeric_stats` loop column-by-column in pure Python (~20–45 min per array). `_biogaps_utils.fast_wide_dataset_check()` runs the **exact untouched** `ds.to_container()`, v2 checksum, splits, protocol checks, and official `README.md` (`data-foundry-report-v2`) renderer while temporarily vectorizing only those O(p) float-column loops in chunked NumPy (100%-column exact `all_missing`, `constant`, sentinel, `n_missing`, `pct_missing`, `count`, `mean`, `std`, `min`, `max`; exact `n_unique`/`examples` for all non-numeric columns and the top 200 sorted summary rows covering 100% of `MAX_TABLE_ROWS=60` rendered in `README.md`), leaving `src/data_foundry/` 100% untouched.
3. **Two-Stage Wide-Matrix Safe Probe Protocol** (implemented in `_biogaps_utils.py`):
   - **Stage A — Full-Column Zero-Sampling Leakage & Integrity Scan (ALL `p` columns, chunked 5,000 cols/batch)**:
     - Scans **100% of columns** without sampling (covering **binary, multiclass, and regression** targets!) for:
       1. Suspicious metadata/leak column names (`survival`, `los`, `recist`, `effectsize`, `pvalue`, `significant`, `shortcut`, `weight`, `perwt`, `wtmec`, `diagnosis`, `subtype`, `who`, `capper`, `methylation_class`, `outcome`, `mort`, `pfi`, `rfs`, `aki`, `sepsis`, `readmit`, `plate`, `batch`, `site`, `center`, `hospital`, `cohort`, `study`, `barcode`, `gsm`, `gse`, `score`, `label`, `target`).
       2. Exact/near-perfect single-feature target association: `|Pearson r| >= 0.85` for binary/regression AND vectorized multiclass ANOVA `eta^2 >= 0.70` for multiclass targets (zero blind spot on `ME1` 26–101 WHO classes!).
       3. Class-conditional missingness artifact (`max_c P(NaN | y=c) - min_c P(NaN | y=c) >= 0.15` across binary AND multiclass labels, `LEAK-10`/`LEAK-13`).
       4. All-NaN columns (`dataset_all_missing_column`) and zero-variance columns (`dataset_constant_column`) — dropped cleanly in `_clean()` under `CLEAN-5` (unless a deliberate cross-platform unmeasured block is documented with explicit accepted warning!).
       5. Numerical finiteness (`0` `±inf`) and assay domain bounds (e.g., methylation `beta in [0, 1]`).
       6. Global cross-sample scaling signature (`LEAK-30` probe 16: share of columns with `|mean| < 1e-3 & |std - 1| < 1e-2` or exact `[0, 1]` min-max).
   - **Stage B — Bounded-RAM Predictive & Group Probes**:
     - Run Data Foundry's official probes with honest random feature cap and thread caps:
       `OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 data-foundry probe leak/task/group <slug> --root datasets/_dev/biogaps --max-features 10000 --n-jobs 2`
       (never claiming a 10k-sampled number as a whole-table number, per `checks_and_probes.md`).
     - If random 10k subsampling on a 400k–918k feature table misses localized signal (`no_signal` or low skill), ALSO run `_biogaps_utils.wide_fold_honest_probe()` which fits **multiple families (regularized Ridge/LogisticRegression AND regularized LightGBM, `TP-2`)** on an **inside-training-fold-only** top-`K` variance selector (`K=2,000`) across the shipped splits (zero test leakage!) and compares both families against identical shuffled-label controls!

---

### `BIO-CC` — Diagnostic Case-Control & Multi-Cohort Molecular Studies (clarifies `SEL-7`, `USE-1`, `USE-8`, `LEAK-13..15`)

**Distinction**:
- **FAILS `SEL-7` (Reject / Re-target)**: Retrospective self-reported diagnoses collected in the same survey interview as the covariates (e.g., BRFSS "ever told you had MI/CHD"), or clinical severity assigned at blood draw (`COMBAT` `Source` severity).
- **PASSES `SEL-7` & `USE-1` (Valid Diagnostic Assay)**: Molecular/assay profiles (plasma cfDNA 5hmC/cfMeDIP/DELFI fragmentomics, stool shotgun metagenomics, plasma proteomics, FFPE tumor DNA methylation) used as a clinical diagnostic, triage, or tissue-of-origin assay where the label is established by an **independent clinical/pathological work-up** (colonoscopy/biopsy, integrated WHO neuropathology, imaging + biopsy), per `USE-1`'s amendment (`lung_adenocarcinoma_metastasis`, `cns_tumor_methylation_classification`, `sarcoma_methylation_classification`).

**Mandatory Requirements for Case-Control Diagnostic Cohorts**:
1. Mark `Selection Bias` in `decision_markers` whenever cases and controls were recruited separately or enriched far above screening prevalence (`selection.md`, "Selection bias").
2. Set `TaskSummary(fit="approximate")` unless the cohort's case/control mix matches the real clinical referral population (`USE-8`).
3. **Batch / Sequencer / Center Confounding Audit (`LEAK-13`, `LEAK-14`, `LEAK-15`)**: Explicitly test whether collection center, hospital, assay plate, array platform (`450K` vs `EPIC v1` vs `EPIC v2`), or sequencer (`NovaSeq 6000` vs `NovaSeq X Plus` in `ME2_GSE275598`) differs by class. Drop confounded metadata proxies (`LEAK-33`), group by site/plate/study whenever multiple sites exist (`UnseenGroup`), and disclose any irremovable class-by-platform confounding in `## Review` (`Class-dependent Recording`).

---

### `BIO-CENS` — Right-Censored Time-to-Event & Fixed-Horizon Projections (aligns with `LEAK-22..25`, `CLEAN-15`, `MET-15..16`)

Data Foundry v2 natively supports `binary_classification`, `multiclass_classification`, and `regression` (not native `(time, event)` Cox survival targets). BioGAPs includes `10` `fixed_horizon_censored` modules and `10` `survival_time_to_event` modules that already provide rigorously constructed fixed-horizon binary outcomes (`death_6m`, `mort_5yr`, `os_12m_event`, `os_36m_event`, `pfi_12m_event`, `rfs_5yr`, `event_2yr`).

**Mandatory Projection Rules**:
1. **Step 0 — Administrative Follow-Up Cutoff FIRST (`LEAK-24`, `SPLIT-9` — CRITICAL)**:
   - Whenever enrollment spans up to or past `T_end - H` (administrative follow-up cutoff minus horizon `H`), you **MUST FIRST filter rows to `enrollment_date <= T_end - H`** BEFORE dropping `<NA>` targets!
   - *Why*: On `CL3_NHANES_1999_2018_LMF` and `CL3_NHIS_LMF_MORTALITY` (2019 LMF administrative cutoff, `H = 5 yr`), naive `dropna(mort_5yr)` removes 100% of survivors enrolled in 2015–2018 while retaining 100% of early deaths (`mort_5yr = 1`), catastrophically corrupting 2015–2018 into a 100% death class! Cutting to `enrollment_year <= 2014` (`T_end - 5 yr`) first ensures complete potential 5-year follow-up for every retained participant.
2. **Censoring Hygiene (`LEAK-23`, `LEAK-24`, `CLEAN-15`)**:
   - After Step 0, any remaining subject lost to follow-up *before* horizon `H` (`follow_up_time < H` and `event == 0`) has an **unknown** horizon outcome (`<NA>`). **NEVER** code early-censored subjects as `"No"`.
   - Drop remaining `<NA>` target rows in `_clean()` (`CLEAN-15`), and document in `curation_comments` + `_decisions()`: total raw rows, rows excluded by administrative cutoff (Step 0), lost-to-follow-up `<NA>` rows dropped (count & %), resulting analytic `N`, and pre/post event rate.
   - If non-administrative early censoring exceeds `15%` of the eligible cohort (e.g., `CL2_GBSG2_TRIAL` 40.8%, `CL2_AIDS_CD4_LONGITUDINAL` 55.3%, `MO1_TCGA_GDC_CDR` 16.5%), flag the censoring attrition explicitly in `fit_reason` (`fit="approximate"`) and in the record's `## Review` (noting that full IPCW / time-to-event survival modeling is tracked as a Data Foundry v3 capability gap!).
3. **Zero Follow-Up Time Leakage (`LEAK-10`, `LEAK-41`)**:
   - Strip **all** time-to-event / follow-up / censoring indicator / post-landmark columns (`time`, `futime`, `os_time`, `pfi_time`, `permth_exm`, `dtime`, `cens`, `event`, `vital_status`, `days_to_death`, `days_to_last_followup`) from `X`.
4. **Competing Events (`LEAK-22`)**: Competing deaths from other causes within horizon `H` remain `"No"` (never dropped on future competing events, following Data Foundry's Framingham precedent).
5. **Survey & Design Weights (`MET-15`, `MET-16`, `LEAK-41`)**: Complex survey weights (`survey_weight_adjusted`, `wtmec2yr`, `perwt_y2`, `psu`, `strata`) are **never** features. Either drop them (unweighted individual clinical risk prediction) or, when the use case is a national population estimate, declare one weight strictly as `ScoringColumn(role="weight", used_by=<metric_name>, fit=True)` (when the metric reads `weight`) OR `ScoringColumn(role="weight", used_by="training", fit=True)` (when training-only under `MET-16`, avoiding `task_sample_weight_not_metric_weight`), and block CV folds on `strata`/`psu`.

---

### `BIO-MULTI` & `BIO-DISTILL` — Multi-Target, Cross-Modality, Multi-Block, and Isolated Distillation Modules

| Category | BioGAPs Modules | Stage 1 Screening (`curation/records/`) | Stage 2 Curation (`datasets/_dev/biogaps/`) |
| :--- | :---: | :--- | :--- |
| **Multi-target (`multi_target_regression`)** | 5 (`COMP_CHEMBL_KINASE_MULTI`, `COMP_SIDER_MULTITASK`, `COMP_TOX21_MULTITASK`, `GERMLINE_*_EQTL`) | Tag `Multi-target`; screen source & clinical/toxicology decision honestly. | Full multi-target spec in `_nonstandard_*.md`. Optional canonical single-target projection (or DF parent/child family) clearly labeled as a projection (`CLEAN-18` removes `Multi-target` only on single-target child). |
| **Cross-modality (`cross_modality_prediction`)** | 10 (`PR2` × 5, `SC1` × 5 `.h5ad`) | Screen honestly against `USE-1`/`SEL-3` (e.g., proteogenomics/CITE-seq imputation vs concrete clinical/cell-annotation decision). | Full cross-modality spec in `_nonstandard_*.md`. Optional clean donor-blocked / patient-blocked single-target projection (e.g., actionable clinical biomarker protein in `PR2` or donor-blocked cell-type/surface-marker in `SC1` without OOM). |
| **Multi-block patient omics (`MO1`)** | 7 (`MO1_*`) | Screen primary survival/classification task & multi-block availability (`M_G3` missing blocks). | Build primary aligned baseline table (clinical + primary RNA/omics block, zero post-baseline leakage) as verified `dataset.py`; document auxiliary blocks/shards (e.g., 20 TCGA 450K methylation shards) in `curation_comments` & `_nonstandard_rna_proteomics.md`. |
| **Isolated Distillation Teachers (`DISTILLATION`)** | 6 (`CHROMVAR`, `EPIGENETIC_CLOCKS`, `GSVA_SSGSEA`, `HRDETECT_PILOT`, `KSEA_BENCHMARKIN`, `MEPS_RULE_PHENOTYPES`) | **STRICT ANTI-CIRCULARITY (`BIO-DISTILL`)**: Never mix teacher outputs into observed tasks. Distinguish deterministic formula targets (`SEL-5` -> `No` / `TBD -> 2nd Tier`: `MEPS_RULE_PHENOTYPES`, `GSVA_SSGSEA`, `CHROMVAR`) from modules that also ship **independent biological ground truth** (`HRDETECT_PILOT` independent `brca_biallelic_status` excluding Davies560/CHORD train; `KSEA_BENCHMARKIN` experimental perturbation direction). | Document all 6 in `_nonstandard_genomics_chem.md` with explicit anti-circularity isolation rules (BioGAPs Rules 1–5). Build verified `dataset.py` **only** where an independent non-circular biological target exists (explicitly omitting all teacher scores from `X` and `y`!). |

---

### `BIO-MET` — Biomedical Metric Selection (strictly compliant with `MET-1`..`MET-18`)

- **Respect `MET-9` (McDermott et al. 2024)**: Class imbalance alone is **not** a blanket reason to replace `roc_auc` with `average_precision`.
- Declare `average_precision` (`Metric.source` or `Metric.from_context`) **only** when BOTH hold: (1) the source paper/benchmark explicitly evaluates PR-AUC/AUPRC as its primary criterion, AND (2) the actor acts on top-ranked hits under extreme rarity (`< 5%` positive rate), such as `CH1` CRISPRi enhancer-gene screens (`0.47%–4.55%` positives, ENCODE-rE2G / Gschwind et al. 2026).
- **Within-Group Ranking (`MET-18`)**: For multi-protein or multi-assay deep mutational scanning (DMS) regression datasets where the actor ranks variants *within* a single protein or assay rather than across unrelated proteins (`SEQ_PROTEINGYM_CLINICAL_DMS`, `SEQ_PROTEINGYM_INDELS_DMS`, `SEQ_MAVEDB_HUMAN_MULTIASSAY`), apply `MET-18` (following Data Foundry's `protein_model_quality_rf_pcp` and `huesken_sirna_efficacy` precedents): evaluate `mean_group_pearsonr` (or Spearman-equivalent `mean_group_pearsonr` stand-in with `ScoringColumn(role="group")` on `protein_id`/`assay_id`) rather than pooled `rmse`, and report between-group target variance share!
- For binary clinical/diagnostic classification without a unique source metric, declare `Metric.fallback` (`roc_auc`); for multiclass diagnosis/cancer typing, declare `Metric.fallback` (`log_loss`, `MET-11`); for continuous clinical/molecular regression without within-group ranking, declare `Metric.source`/`Metric.from_context` (e.g. `mae` for epigenetic age clocks per `gse40279_methylation_age`) or `Metric.fallback` (`rmse`).

---

### `BIO-MOL` — Molecule & Drug-Screen Modules (`CLEAN-24`, `SPLIT-31`)

- Whenever a BioGAPs `COMPOUND_DESCRIPTORS` parquet contains a SMILES column alongside precomputed RDKit/Morgan descriptors, **follow `CLEAN-24` strictly**: canonicalize via `canonical_smiles()`, declare `special_features = (Smiles(column="SMILES"),)`, drop precomputed structure descriptors, deduplicate by 2D structure/InChIKey (`LEAK-19`/`LEAK-20`), and group by Bemis-Murcko scaffolds (`scaffold_groups`, `SPLIT-31`).
- Where an upstream `datasets/_dev/tabarena-v0pt2/` definition already builds the exact same dataset (`nci_aids_antiviral_screen`, `astrazeneca_chembl_logd74`), **do not duplicate** in `datasets/_dev/biogaps/`—reconcile the curation record and note exact parity/differences instead.
- For cell-line × drug pair screens (`PARKED_DRUG_RESPONSE`: `CTRPv2`, `PRISM` primary/secondary), audit bivariate grouping (`cell_line` vs `compound` cold-start split per `USE-10`/`SPLIT-3`) and document the choice explicitly in `splits_comment` and `## Review`.
