---
report_format: data-foundry-report-v2
unique_name: sarcoma_methylation_classification
container_format: 2
checksum: v2:c333da49e9165361ea2160a56cef14a27abc3fd0e87805ff2a485a7342550c94
build: null
build_stale: false
data:
  n_rows: 1449
  n_features: 408768
  dtypes:
    category: 1
    float32: 408768
  n_test_dataset_rows: null
task:
  target: who_entity
  problem_type: multiclass_classification
  metric: log_loss
  metric_origin: fallback
  scoring_columns: null
  split_regime: iid
  stratify_on: who_entity
  time_on: null
  group_on: null
  group_labels: null
  group_time_on: null
  grouping: null
splits:
  n_repeats: 10
  n_folds: 3
  random_state: 4267
  time_horizon: null
  time_horizon_unit: null
  time_gap: null
  time_gap_unit: null
  reason: 'Stratified 3-fold cross-validation repeated 10 times over the 1,449 unique
    sarcoma patients (leaf

    `L-FORCED.random`). Every retained entity has at least 3 patients (at least 1
    per test fold); only two array

    versions (450K, EPIC v1) and two study cohorts (reference, validation) exist,
    too few for grouped CV

    (SPLIT-33).'
  n_train:
    min: 966
    max: 966
  n_test:
    min: 483
    max: 483
bundle_checks:
  ok: true
  errors: []
  warnings: []
  infos: []
  accepted:
    dataset_duplicates_skipped: 592,306,281 cells exceed the 50,000,000-cell check
      budget due to intersected 450K/EPIC v1 width (1,449 unique sarcoma patients
      x 408,768 CpG probes, CLEAN-22). All 1,449 `sample_id` GEO accessions and all
      408,768 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN,
      zero constant, and zero non-finite columns.
    dataset_pure_feature_value_skipped: 592,306,281 cells exceed the 50,000,000-cell
      check budget. Stage-A full-column zero-sampling scanning covered 100% of probes
      for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity.
    splits_class_missing: Two retained rare sarcoma entities have 3 to 4 rows (`Pleomorphic
      liposarcoma`=4, `Liposarcoma (pleomorphic)`=3), strictly above the 3-row 3-fold
      stratification floor (0 classes missing from any train or test fold). Under
      BIO-TP5/TP-8, 25 unsplitable entities (<3 cases, 28 rows) were dropped; the
      potential synonym pair between reference and validation labels is kept unmerged
      and surfaced in the record review; two-family inside-fold top-500 Stage-B probes
      confirm strong signal (Linear log_loss 0.6269 vs 5.0295 shuffled; LightGBM 1.3006
      vs 4.0169 shuffled).
    task_stratify_high_cardinality: '`stratify_on=''who_entity''` is the 75-class
      sarcoma diagnostic target itself. Stratifying on all 75 entities is strictly
      required so every retained rare entity (3 to 9 cases) appears in both train
      and test sides of every 3-fold split without triggering `splits_class_missing`
      errors.'
decisions:
- Drop 28 control tissues and 25 ultra-rare sarcoma entities (<3 cases)
---

# sarcoma_methylation_classification

> Generated from [`dataset.py`](dataset.py) by `dataset check` (or `build`). Do not edit this page: change `dataset.py` and re-run the check.

Multiclass classification of `who_entity`, scored with `log_loss` on IID splits. 1,449 rows and 408,768 features. Source: Other (2020).

Not built yet. The current definition gives checksum `v2:c333da49e9165361ea2160a56cef14a27abc3fd0e87805ff2a485a7342550c94`.

## In brief

**Question.** Which sarcoma diagnostic entity matches a soft-tissue or bone tumour's DNA methylation profile?

**Use case.** A surgical pathologist confirms or revises the subtype diagnosis of a soft-tissue or bone tumour from its DNA methylation profile during routine workup, mirroring the DKFZ online sarcoma classifier.

**One row.** One unique patient's sarcoma specimen from Koelsche et al. (2021) GEO GSE140686 (1,449 tumours retained across 75 entities after removing 28 control tissues and 25 rare entities with <3 cases).

**Predicted.** The sarcoma diagnostic entity across 75 retained soft-tissue and bone tumour classes.

**Known at prediction time.** Intersected Illumina 450K and EPIC v1 DNA methylation beta values (0 to 1) at 408,768 CpG probes from FFPE (951) and frozen (498) sarcoma specimens.

**What the test data stands for.** Stratified 3-fold cross-validation repeated 10 times over unique patients; chronological accrual drift and cross-hospital/cross-platform transfer stay untested.

**Our changes to the source.** Dropped 28 non-tumour control tissue rows, dropped 25 unsplitable entities with fewer than 3 cases (28 rows), and removed all classifier-class, platform, FFPE, and split-role metadata columns.

> **Use case fit: approximate (a stand-in with a known gap).** Directly mirrors the routine diagnostic sarcoma methylation classifier, but BioGAPs `who_entity` aligns 1:1 with Koelsche et al.'s clustering-derived reference classes (residual unsupervised-label concern), GEO betas underwent whole-cohort batch correction, and 450K/EPIC v1 platforms vary across subtypes.

## Files in this folder

| file | what it is |
|---|---|
| [`dataset.py`](dataset.py) | The definition, and the only file edited by hand: metadata, reading and cleaning the raw files, feature types and splits. |
| [`README.md`](README.md) | This page, generated by `dataset check` and `dataset build`. |

- The curation record, with the triage decision, its sources and the review: [`curation/records/sarcoma_methylation_classification.md`](../../../../curation/records/sarcoma_methylation_classification.md)
- The original source: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140686>
- The collection this folder belongs to: [`biogaps/CHANGELOG.md`](../CHANGELOG.md)

## Rebuild

`dataset.py` reads its raw files from `local-data-warehouse/sarcoma_methylation_classification/`. To get them:

```text
Harmonized BioGAPs Tier-A Parquet (`me1_gse140686.parquet`, 2.064 GiB, SHA-256 `5f7a7337565d...`), combining
the Koelsche et al. (2021) reference (1,077) and validation (428) cohorts from NCBI GEO `GSE140686` with
Supplementary Data 1 labels (`https://doi.org/10.1038/s41467-020-20603-4`). Link zero-copy into
`local-data-warehouse/sarcoma_methylation_classification/` via `_biogaps_utils.ensure_warehouse_link()`.
```

Then, from the repository root:

```bash
.venv/bin/python -m data_foundry.curation.cli dataset check datasets/_dev/biogaps/sarcoma_methylation_classification   # pipeline and checks, no UUID; rewrites this page
.venv/bin/python -m data_foundry.curation.cli dataset build datasets/_dev/biogaps/sarcoma_methylation_classification   # also saves the container and records its UUID
```

Only curators run `build`, when the dataset ships.

## Dataset and task

| field | value |
|---|---|
| source | Other: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE140686 |
| year | 2020 |
| domain | medical & healthcare |
| license | None stated by the GEO series; NCBI GEO public data disclaimer governs access (https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html) |
| data_tags | IID, ForcedIIDFromTemporal |
| reference | koelsche2021sarcoma |
| rows x columns | 1,449 x 408,769 |
| task.target | who_entity |
| task.problem_type | multiclass_classification |
| task.metric | log_loss |
| task.split_regime | iid |
| task.stratify_on | who_entity |

**Metric**

| field | value |
|---|---|
| name | `log_loss` (standard; takes proba; lower is better) |
| origin | fallback: the default for the problem type: the source defines no metric the task would use in practice |
| definition | mean of -log p(true class) |
| reason | Koelsche et al. (2021) report cross-validated error rate, multiclass ROC-AUC, and Brier score side by side with a 0.9 calibrated-score reject cutoff (MET-5, MET-7, MET-8, MET-11, BIO-MET); multiclass fallback `log_loss` scores calibrated probabilities. |

<details>
<summary>Feature types: 1 categorical, 0 string, 0 datetime</summary>

- categorical (1): `who_entity`
- string (0): none
- datetime (0): none

</details>

<details>
<summary>BibTeX</summary>

```bibtex
@article{koelsche2021sarcoma,
  title={Sarcoma classification by DNA methylation profiling},
  author={Koelsche, Christian and Schrimpf, Daniel and Stichel, Damian and Sill, Martin and
          Sahm, Felix and Reuss, David E and Blattner, Mirjam and Worst, Barbara and
          Heilig, Christoph E and Beck, Katja and others},
  journal={Nature Communications},
  volume={12},
  pages={498},
  year={2021},
  doi={10.1038/s41467-020-20603-4}
}
```

</details>

## Sample rows

The first 5 of 1,449 rows of the final frame (random rows: the frame is shuffled); 12 of 408,769 columns, the target first. Cells are cut at 40 characters.

| who_entity | cg00000029 | cg00000109 | cg00000165 | cg00000236 | cg00000289 | cg00000292 | cg00000321 | cg00000363 | cg00000622 | cg00000658 | cg00000714 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Inflammatory myofibroblastic tumor | 0.184342 | 0.871898 | 0.11039 | 0.842478 | 0.989676 | 0.789525 | 0.367789 | 0.438594 | 0.0250303 | 0.723101 | 0.145267 |
| Lipoma | 0.190262 | 0.791449 | 0.150301 | 0.780732 | 0.846552 | 0.533442 | 0.230167 | 0.205309 | 0.0142185 | 0.769838 | 0.161428 |
| Chondroblastoma | 0.087979 | 0.939106 | 0.13881 | 0.872235 | 0.903545 | 0.334544 | 0.161659 | 0.140383 | 0.00770268 | 0.733534 | 0.0934046 |
| Chondrosarcoma | 0.618536 | 0.555793 | 0.563806 | 0.889282 | 0.969395 | 0.321009 | 0.448794 | 0.29201 | 0.0123547 | 0.787761 | 0.127786 |
| Squamous cell carcinoma (cutaneous) | 0.279183 | 0.900047 | 0.271818 | 0.776447 | 1 | 0.73642 | 0.457153 | 0.440113 | 0.0569335 | 0.741131 | 0.170071 |

## Curation notes

We start from BioGAPs Tier-A `ME1_GSE140686` (1,505 unique sarcoma/control patients x 408,768 intersected
Illumina 450K/EPIC v1 CpG beta probes plus 12 metadata columns; 1,077 reference + 428 validation; 1,020 EPIC
v1 + 485 450K; 982 FFPE + 523 frozen; 0% missingness).

- Non-tumour control removal (USE-8): dropped the 28 rows marked `is_control_tissue == True`, leaving 1,477
  sarcoma tumours across 100 `who_entity` classes.
- Rare-class filtering (TP-8, BIO-TP5): 25 of 100 tumour classes have fewer than 3 cases (22 singletons and
  3 pairs; 28 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`). Dropping classes
  with `n < 3` retains 1,449 patients (973 EPIC v1, 476 450K; 951 FFPE, 498 frozen) across 75 sarcoma entities
  (counts 3 to 81; 31 classes have 3 to 9 cases).
- Features: 408,768 float32 CpG beta probes (`cg*`) in `[0, 1]` with 0% missingness, 0 all-NaN, and 0
  zero-variance columns after filtering (CLEAN-22, CLEAN-5).
- Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
  `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
  `ffpe_status`, `cohort_split_role`).
- Residual caveats (SEL-4, LEAK-30, BIO-CC): (1) `who_entity == capper_who_mapped_entity` holds for 100.0%
  of rows because BioGAPs maps Koelsche et al.'s reference classes (48 category-1 WHO entities plus 9
  category-2 subclasses, 3 category-3 combined, and 2 category-4 methylation-defined entities) 1:1 into
  `who_entity`; (2) Koelsche et al. applied whole-cohort `removeBatchEffect` for material/array type on the
  deposited processed betas (rebuilding per-sample betas from GEO IDATs per `PROV-13` remains an open
  upgrade); (3) array version (450K vs EPIC v1) and preparation (FFPE vs frozen) vary substantially across
  sarcoma entities.
- Time basis: ForcedIIDFromTemporal: multi-centre sarcoma diagnostic specimens accrued over time across reference and validation cohorts, but GEO GSE140686 releases no per-patient resection date or contributing hospital key; temporal drift and site transfer stay untested.

## Splits

Repeated 3-fold cross-validation over the rows, stratified on `who_entity`: 10 repeat(s) x 3 folds, 30 splits, the repeats set by the 1,449 rows (SPLIT-33).

Stratified 3-fold cross-validation repeated 10 times over the 1,449 unique sarcoma patients (leaf
`L-FORCED.random`). Every retained entity has at least 3 patients (at least 1 per test fold); only two array
versions (450K, EPIC v1) and two study cohorts (reference, validation) exist, too few for grouped CV
(SPLIT-33).

10 repeat(s) x 3 fold(s) with seed 4267; train 966 rows, test 483 rows.

A score counts only from a model fitted on each split's training rows: every row ships with its label, so a model fitted once on all rows has seen the test rows it is scored on.

<details>
<summary>Show all 30 splits</summary>

| repeat | fold | n_train | n_test |
|---|---|---|---|
| 0 | 0 | 966 | 483 |
| 0 | 1 | 966 | 483 |
| 0 | 2 | 966 | 483 |
| 1 | 0 | 966 | 483 |
| 1 | 1 | 966 | 483 |
| 1 | 2 | 966 | 483 |
| 2 | 0 | 966 | 483 |
| 2 | 1 | 966 | 483 |
| 2 | 2 | 966 | 483 |
| 3 | 0 | 966 | 483 |
| 3 | 1 | 966 | 483 |
| 3 | 2 | 966 | 483 |
| 4 | 0 | 966 | 483 |
| 4 | 1 | 966 | 483 |
| 4 | 2 | 966 | 483 |
| 5 | 0 | 966 | 483 |
| 5 | 1 | 966 | 483 |
| 5 | 2 | 966 | 483 |
| 6 | 0 | 966 | 483 |
| 6 | 1 | 966 | 483 |
| 6 | 2 | 966 | 483 |
| 7 | 0 | 966 | 483 |
| 7 | 1 | 966 | 483 |
| 7 | 2 | 966 | 483 |
| 8 | 0 | 966 | 483 |
| 8 | 1 | 966 | 483 |
| 8 | 2 | 966 | 483 |
| 9 | 0 | 966 | 483 |
| 9 | 1 | 966 | 483 |
| 9 | 2 | 966 | 483 |

</details>

## Decisions

### 1. Drop 28 control tissues and 25 ultra-rare sarcoma entities (<3 cases)

Control tissues are non-tumour references (USE-8), and 25 sarcoma entities have 1 to 2 samples that cannot be stratified across 3-fold CV (TP-8, BIO-TP5). Retaining 75 entities with >=3 cases preserves 1,449/1,477 (98.1%) sarcoma tumours.

| metric | value |
|---|---|
| raw GSE140686 patients (reference + validation) | 1505 |
| dropped non-tumour control tissues | 28 |
| raw sarcoma WHO entities | 100 |
| dropped ultra-rare entities (<3 samples) | 25 |
| dropped rows from ultra-rare entities | 28 |
| final retained sarcoma patients | 1449 |
| final sarcoma entities | 75 |
| smallest retained class count | 3 |
| largest retained class count | 81 |
| retained classes with <10 samples | 31 |
| retained 450K/EPIC v1 CpG probes | 408768 |

## Bundle checks

0 error(s), 0 warning(s), 0 info (29 checks run, plus the dataset's own checks).


Accepted on purpose:

- `dataset_duplicates_skipped`: 592,306,281 cells exceed the 50,000,000-cell check budget due to intersected 450K/EPIC v1 width (1,449 unique sarcoma patients x 408,768 CpG probes, CLEAN-22). All 1,449 `sample_id` GEO accessions and all 408,768 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and zero non-finite columns.
- `dataset_pure_feature_value_skipped`: 592,306,281 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling scanning covered 100% of probes for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity.
- `splits_class_missing`: Two retained rare sarcoma entities have 3 to 4 rows (`Pleomorphic liposarcoma`=4, `Liposarcoma (pleomorphic)`=3), strictly above the 3-row 3-fold stratification floor (0 classes missing from any train or test fold). Under BIO-TP5/TP-8, 25 unsplitable entities (<3 cases, 28 rows) were dropped; the potential synonym pair between reference and validation labels is kept unmerged and surfaced in the record review; two-family inside-fold top-500 Stage-B probes confirm strong signal (Linear log_loss 0.6269 vs 5.0295 shuffled; LightGBM 1.3006 vs 4.0169 shuffled).
- `task_stratify_high_cardinality`: `stratify_on='who_entity'` is the 75-class sarcoma diagnostic target itself. Stratifying on all 75 entities is strictly required so every retained rare entity (3 to 9 cases) appears in both train and test sides of every 3-fold split without triggering `splits_class_missing` errors.

## Data checks

### Feature summary

<details>
<summary>Show the table (408,769 rows)</summary>

| index | dtype | n_missing | pct_missing | n_unique | examples |
|---|---|---|---|---|---|
| who_entity | category | 0 | 0 | 75 | Leiomyosarcoma, Ewing sarcoma, Osteosarcoma (high-grade), Chondrosarcoma, Chord… |
| cg06180910 | float32 | 710 | 49 | 738 | 0.0, 0.7698, 0.7868, 0.7621, 0.8247, 0.8826, 0.9081, 0.1612, 0.4241, 0.8185 |
| cg01014399 | float32 | 639 | 44.1 | 810 | 0.474, 0.3238, 0.6657, 0.5327, 0.743, 0.7611, 0.6882, 0.622, 0.5863, 0.5501 |
| cg01550828 | float32 | 384 | 26.5 | 1065 | 0.5506, 0.6221, 0.8118, 0.5303, 0.5738, 0.2912, 0.7521, 0.3247, 0.6452, 0.3888 |
| cg14282222 | float32 | 276 | 19.05 | 1173 | 0.046, 0.0657, 0.0617, 0.0563, 0.1126, 0.0888, 0.0726, 0.0522, 0.0946, 0.0767 |
| cg26199493 | float32 | 263 | 18.15 | 1182 | 0.0, 0.1397, 0.0477, 0.0761, 0.1099, 0.0485, 0.2109, 0.068, 0.0446, 0.0711 |
| cg04004561 | float32 | 219 | 15.11 | 1229 | 1.0, 0.4279, 0.3482, 0.7751, 0.8266, 0.9574, 0.7695, 0.6613, 0.5771, 0.8454 |
| cg10681804 | float32 | 212 | 14.63 | 1237 | 0.9063, 0.4323, 0.3485, 0.4578, 0.1604, 0.8914, 0.4236, 0.8859, 0.8915, 0.9392 |
| cg13246026 | float32 | 206 | 14.22 | 1243 | 0.6404, 0.3595, 0.3835, 0.3847, 0.2707, 0.668, 0.4146, 0.6831, 0.2941, 0.6535 |
| cg19611612 | float32 | 141 | 9.73 | 1308 | 0.6027, 0.3029, 0.4493, 0.3352, 0.5734, 0.6516, 0.6614, 0.3213, 0.3793, 0.5975 |
| cg14481689 | float32 | 124 | 8.56 | 1325 | 0.9096, 0.8471, 0.8338, 0.9058, 0.8561, 0.9236, 0.842, 0.892, 0.8681, 0.8306 |
| cg24793052 | float32 | 120 | 8.28 | 1329 | 0.1588, 0.1442, 0.1167, 0.1155, 0.2272, 0.1434, 0.1891, 0.1804, 0.0801, 0.2038 |
| cg10576280 | float32 | 114 | 7.87 | 1334 | 0.0, 0.8536, 0.8484, 0.9042, 0.5795, 0.9307, 0.9331, 0.0909, 0.092, 0.9309 |
| cg10721782 | float32 | 94 | 6.49 | 1355 | 0.1623, 0.143, 0.396, 0.2201, 0.064, 0.1168, 0.0798, 0.0801, 0.0848, 0.0984 |
| cg05677133 | float32 | 90 | 6.21 | 1359 | 0.8274, 0.8253, 0.9313, 0.8821, 0.6176, 0.8642, 0.9179, 0.8655, 0.8904, 0.8723 |
| cg06716730 | float32 | 90 | 6.21 | 1359 | 0.551, 0.2444, 0.0942, 0.3076, 0.3138, 0.6243, 0.4674, 0.2699, 0.2341, 0.5297 |
| cg26275662 | float32 | 90 | 6.21 | 1352 | 1.0, 0.0, 0.469, 0.4585, 0.5894, 0.6362, 0.7305, 0.5277, 0.6576, 0.3254 |
| cg24778160 | float32 | 89 | 6.14 | 1360 | 0.8579, 0.8098, 0.8301, 0.5344, 0.902, 0.7439, 0.7792, 0.7203, 0.6663, 0.6515 |
| cg23037871 | float32 | 78 | 5.38 | 1371 | 0.814, 0.817, 0.8077, 0.4069, 0.7312, 0.4315, 0.8903, 0.5382, 0.5416, 0.7611 |
| cg11724562 | float32 | 60 | 4.14 | 1387 | 0.9092, 0.9278, 0.9063, 0.9365, 0.9033, 0.8334, 0.9149, 0.8437, 0.9214, 0.9155 |
| cg14546062 | float32 | 60 | 4.14 | 1389 | 0.8851, 0.8511, 0.8527, 0.8545, 0.8731, 0.7532, 0.8536, 0.8434, 0.8062, 0.8834 |
| cg23903723 | float32 | 59 | 4.07 | 1165 | 0.0, 1.0, 0.8475, 0.2422, 0.1414, 0.532, 0.1894, 0.4317, 0.1834, 0.8332 |
| cg16802592 | float32 | 58 | 4 | 1391 | 0.0868, 0.3738, 0.1685, 0.3926, 0.1094, 0.0579, 0.585, 0.744, 0.7472, 0.4937 |
| cg15465342 | float32 | 56 | 3.86 | 1393 | 0.3029, 0.259, 0.3967, 0.347, 0.3824, 0.5281, 0.4698, 0.2933, 0.2302, 0.226 |
| cg23873200 | float32 | 55 | 3.8 | 1393 | 0.8312, 0.86, 0.8225, 0.8246, 0.8297, 0.8957, 0.7054, 0.8623, 0.783, 0.8085 |
| cg24146518 | float32 | 55 | 3.8 | 1394 | 0.1518, 0.3054, 0.0878, 0.4022, 0.182, 0.3507, 0.612, 0.2837, 0.5025, 0.5845 |
| cg26870126 | float32 | 53 | 3.66 | 1396 | 0.1343, 0.2001, 0.1004, 0.1475, 0.2356, 0.4368, 0.6715, 0.1687, 0.4659, 0.6228 |
| cg14908122 | float32 | 52 | 3.59 | 1397 | 0.916, 0.8792, 0.8914, 0.9083, 0.9227, 0.8877, 0.9256, 0.9216, 0.9075, 0.9285 |
| cg16700025 | float32 | 52 | 3.59 | 1397 | 0.8748, 0.8814, 0.8941, 0.9125, 0.8076, 0.8946, 0.863, 0.9019, 0.8705, 0.8919 |
| cg18504511 | float32 | 52 | 3.59 | 1396 | 1.0, 0.8425, 0.8537, 0.8356, 0.7015, 0.8434, 0.6709, 0.7821, 0.7908, 0.6585 |
| cg00941588 | float32 | 49 | 3.38 | 1400 | 0.4447, 0.4967, 0.2393, 0.3833, 0.5344, 0.337, 0.3085, 0.4416, 0.4946, 0.3312 |
| cg23464271 | float32 | 49 | 3.38 | 1400 | 0.8925, 0.6834, 0.9244, 0.8189, 0.7294, 0.8198, 0.9327, 0.898, 0.3252, 0.8973 |
| cg06960024 | float32 | 48 | 3.31 | 1401 | 0.5483, 0.643, 0.3102, 0.7217, 0.4914, 0.6476, 0.4224, 0.515, 0.7876, 0.6442 |
| cg16541385 | float32 | 48 | 3.31 | 1401 | 0.1276, 0.163, 0.1017, 0.0598, 0.1018, 0.0965, 0.1285, 0.1054, 0.079, 0.1066 |
| cg16429499 | float32 | 47 | 3.24 | 1402 | 0.477, 0.7993, 0.5638, 0.6214, 0.7698, 0.8912, 0.7494, 0.748, 0.7777, 0.7862 |
| cg21370869 | float32 | 47 | 3.24 | 1402 | 0.1075, 0.1345, 0.112, 0.1064, 0.1193, 0.1001, 0.1051, 0.1225, 0.1017, 0.1026 |
| cg27165415 | float32 | 46 | 3.17 | 1403 | 0.792, 0.7851, 0.6934, 0.8401, 0.6776, 0.8206, 0.738, 0.8091, 0.8297, 0.8009 |
| cg21132649 | float32 | 45 | 3.11 | 1404 | 0.0628, 0.0979, 0.0566, 0.0411, 0.0923, 0.0473, 0.0501, 0.0304, 0.0413, 0.0632 |
| cg01899540 | float32 | 44 | 3.04 | 1403 | 0.9016, 0.8524, 0.8128, 0.8786, 0.6217, 0.8693, 0.8686, 0.8647, 0.8568, 0.8926 |
| cg05624478 | float32 | 44 | 3.04 | 1405 | 0.1293, 0.1205, 0.1018, 0.0801, 0.1476, 0.0986, 0.1046, 0.0958, 0.0824, 0.1156 |
| cg05668342 | float32 | 43 | 2.97 | 1406 | 0.2574, 0.1814, 0.1661, 0.1708, 0.486, 0.1247, 0.3532, 0.1736, 0.7681, 0.3081 |
| cg10342890 | float32 | 43 | 2.97 | 1405 | 0.8523, 0.8502, 0.8516, 0.6682, 0.8316, 0.8436, 0.7031, 0.9025, 0.5693, 0.8387 |
| cg14097171 | float32 | 43 | 2.97 | 1406 | 0.0741, 0.0462, 0.0455, 0.0385, 0.0818, 0.0481, 0.0814, 0.0365, 0.0882, 0.0512 |
| cg18859776 | float32 | 43 | 2.97 | 1406 | 0.7919, 0.7489, 0.8903, 0.6997, 0.6957, 0.7144, 0.6668, 0.8226, 0.8944, 0.6725 |
| cg19137818 | float32 | 43 | 2.97 | 1406 | 0.1521, 0.2542, 0.1438, 0.4733, 0.1762, 0.1039, 0.1509, 0.1764, 0.436, 0.1388 |
| cg19738233 | float32 | 43 | 2.97 | 1184 | 1.0, 0.0, 0.9554, 0.948, 0.7802, 0.9448, 0.983, 0.9369, 0.8207, 0.9512 |
| cg20382601 | float32 | 43 | 2.97 | 1393 | 1.0, 0.8878, 0.8988, 0.6222, 0.9247, 0.9615, 0.9495, 0.9562, 0.9487, 0.7495 |
| cg26043460 | float32 | 43 | 2.97 | 1406 | 0.6683, 0.7452, 0.511, 0.3857, 0.8527, 0.1742, 0.8547, 0.3457, 0.3973, 0.8489 |
| cg22157494 | float32 | 42 | 2.9 | 1407 | 0.5202, 0.3933, 0.3173, 0.2948, 0.629, 0.3812, 0.7384, 0.3401, 0.8249, 0.44 |
| cg16122912 | float32 | 41 | 2.83 | 1408 | 0.8153, 0.8993, 0.8833, 0.901, 0.8991, 0.9012, 0.9173, 0.8937, 0.8926, 0.9026 |
| cg00030508 | float32 | 40 | 2.76 | 1409 | 0.0764, 0.1353, 0.0255, 0.1432, 0.1559, 0.1119, 0.1769, 0.1112, 0.1601, 0.1269 |
| cg10500653 | float32 | 39 | 2.69 | 1410 | 0.5636, 0.2723, 0.3461, 0.2717, 0.3422, 0.3243, 0.3596, 0.2877, 0.2488, 0.1567 |
| cg11076994 | float32 | 39 | 2.69 | 1410 | 0.1526, 0.089, 0.1106, 0.3498, 0.1297, 0.0706, 0.1075, 0.0683, 0.5191, 0.0523 |
| cg12367543 | float32 | 39 | 2.69 | 1410 | 0.6445, 0.8262, 0.7246, 0.4848, 0.7374, 0.8558, 0.7517, 0.6201, 0.218, 0.8415 |
| cg17130251 | float32 | 39 | 2.69 | 1410 | 0.3878, 0.1855, 0.1328, 0.1497, 0.302, 0.0494, 0.3721, 0.211, 0.5773, 0.0977 |
| cg11902934 | float32 | 38 | 2.62 | 1410 | 0.8981, 0.8711, 0.7765, 0.8865, 0.861, 0.9417, 0.8138, 0.9045, 0.7611, 0.8643 |
| cg19561561 | float32 | 38 | 2.62 | 1408 | 0.9112, 0.8705, 0.8964, 0.8566, 0.8935, 0.4685, 0.8702, 0.7787, 0.9321, 0.8569 |
| cg22274117 | float32 | 38 | 2.62 | 1411 | 0.0851, 0.0678, 0.0713, 0.054, 0.1137, 0.4355, 0.1006, 0.0437, 0.4591, 0.0876 |
| cg04936932 | float32 | 37 | 2.55 | 1411 | 0.7006, 0.7357, 0.6742, 0.7921, 0.7803, 0.7273, 0.7518, 0.7103, 0.7583, 0.781 |
| cg00394712 | float32 | 36 | 2.48 | 1410 | 0.0, 0.0598, 0.0659, 0.0514, 0.1209, 0.0746, 0.0869, 0.0946, 0.0552, 0.0766 |

(408,709 more rows not shown)

</details>

### Target distribution

<details>
<summary>Show the table (75 rows)</summary>

| who_entity | count | pct |
|---|---|---|
| Leiomyosarcoma | 81 | 5.59 |
| Ewing sarcoma | 79 | 5.45 |
| Osteosarcoma (high-grade) | 79 | 5.45 |
| Chondrosarcoma | 72 | 4.97 |
| Chordoma | 68 | 4.69 |
| Rhabdomyosarcoma (alveolar) | 61 | 4.21 |
| Synovial sarcoma | 58 | 4 |
| Gastrointestinal stromal tumor | 53 | 3.66 |
| Angiosarcoma | 46 | 3.17 |
| Rhabdomyosarcoma (embryonal) | 45 | 3.11 |
| Dermatofibrosarcoma protuberans | 40 | 2.76 |
| Sarcoma, NOS | 40 | 2.76 |
| Desmoplastic small round cell tumor | 38 | 2.62 |
| Malignant peripheral nerve sheath tumor | 37 | 2.55 |
| Myxoid liposarcoma | 31 | 2.14 |
| Solitary fibrous tumor | 30 | 2.07 |
| Schwannoma | 29 | 2 |
| Alveolar soft part sarcoma | 23 | 1.59 |
| Undifferentiated sarcoma | 19 | 1.31 |
| Malignant rhabdoid tumor | 17 | 1.17 |
| Endometrial stromal sarcoma (low-grade) | 16 | 1.1 |
| Epithelioid sarcoma | 15 | 1.04 |
| Desmoid-type fibromatosis | 14 | 0.97 |
| Infantile fibrosarcoma | 14 | 0.97 |
| Undifferentiated pleomorphic sarcoma | 14 | 0.97 |
| Ossifying fibromyxoid tumor | 13 | 0.9 |
| Osteosarcoma | 13 | 0.9 |
| Fibrous dysplasia | 12 | 0.83 |
| Liposarcoma | 12 | 0.83 |
| Melanoma | 12 | 0.83 |
| Chondrosarcoma (mesenchymal) | 11 | 0.76 |
| Clear cell sarcoma (kidney) | 11 | 0.76 |
| Extraskeletal myxoid chondrosarcoma | 11 | 0.76 |
| Langerhans cell histiocytosis | 11 | 0.76 |
| Sarcoma not otherwise specified | 11 | 0.76 |
| Small blue round cell tumor with CIC alteration | 11 | 0.76 |
| Chondroblastoma | 10 | 0.69 |
| Epithelioid haemangioendothelioma | 10 | 0.69 |
| Giant cell tumor of bone | 10 | 0.69 |
| Lipoma | 10 | 0.69 |
| Myxofibrosarcoma | 10 | 0.69 |
| Nodular fasciitis | 10 | 0.69 |
| Squamous cell carcinoma (cutaneous) | 10 | 0.69 |
| Well-differentiated liposarcoma | 10 | 0.69 |
| Angioleiomyoma | 9 | 0.62 |
| Angiomatoid fibrous histiocytoma | 9 | 0.62 |
| Dedifferentiated liposarcoma | 9 | 0.62 |
| Endometrial stromal sarcoma (high-grade) | 9 | 0.62 |
| Inflammatory myofibroblastic tumor | 9 | 0.62 |
| Low-grade fibromyxoid sarcoma | 9 | 0.62 |
| Neurofibroma | 9 | 0.62 |
| Pleomorphic dermal sarcoma | 9 | 0.62 |
| Chordoma (de-differentiated) | 8 | 0.55 |
| Kaposi sarcoma | 8 | 0.55 |
| Liposarcoma (dedifferentiated) | 8 | 0.55 |
| Myositis ossificans | 8 | 0.55 |
| Rhabdoid tumor | 8 | 0.55 |
| Small blue round cell tumor with BCOR alteration | 8 | 0.55 |
| Chondrosarcoma (clear cell) | 7 | 0.48 |
| Clear cell sarcoma (soft tissue) | 7 | 0.48 |

(15 more rows not shown)

</details>

### Numeric features

<details>
<summary>Show the table (408,768 rows)</summary>

| index | count | mean | std | min | max |
|---|---|---|---|---|---|
| cg00000029 | 1449 | 0.375071 | 0.211186 | 0 | 0.932966 |
| cg00000109 | 1449 | 0.837281 | 0.10267 | 0.182489 | 1 |
| cg00000165 | 1449 | 0.313858 | 0.237829 | 0.00915194 | 0.957327 |
| cg00000236 | 1449 | 0.783863 | 0.110821 | 0.133711 | 0.946892 |
| cg00000289 | 1449 | 0.843891 | 0.114564 | 0.284388 | 1 |
| cg00000292 | 1449 | 0.539186 | 0.193824 | 0.075388 | 0.927276 |
| cg00000321 | 1449 | 0.38781 | 0.201405 | 0.0390941 | 0.90103 |
| cg00000363 | 1449 | 0.266052 | 0.179617 | 0.0626474 | 0.890687 |
| cg00000622 | 1449 | 0.0250186 | 0.0242806 | 0 | 0.2942 |
| cg00000658 | 1449 | 0.759784 | 0.0353957 | 0.590094 | 0.860769 |
| cg00000714 | 1449 | 0.133235 | 0.0462932 | 0.0452176 | 0.425863 |
| cg00000721 | 1449 | 0.868036 | 0.134642 | 0.116496 | 0.991592 |
| cg00000734 | 1449 | 0.115182 | 0.0361686 | 0.0413371 | 0.265294 |
| cg00000769 | 1449 | 0.0400912 | 0.0294165 | 0 | 0.14898 |
| cg00000884 | 1449 | 0.803152 | 0.0792088 | 0.281371 | 0.944763 |
| cg00000905 | 1449 | 0.0771214 | 0.0241561 | 0.0207797 | 0.262631 |
| cg00000924 | 1449 | 0.5073 | 0.150947 | 0.05633 | 0.867686 |
| cg00000948 | 1449 | 0.87285 | 0.0557621 | 0.306717 | 0.972907 |
| cg00001099 | 1449 | 0.758895 | 0.177337 | 0.0862968 | 0.993109 |
| cg00001245 | 1449 | 0.0310055 | 0.0255704 | 0 | 0.226497 |
| cg00001249 | 1449 | 0.599859 | 0.204371 | 0.0647331 | 0.934354 |
| cg00001269 | 1449 | 0.736536 | 0.170476 | 0.107756 | 0.934722 |
| cg00001364 | 1449 | 0.619023 | 0.219309 | 0.0611784 | 0.922619 |
| cg00001446 | 1449 | 0.746381 | 0.124043 | 0.194461 | 0.929885 |
| cg00001534 | 1449 | 0.85667 | 0.10151 | 0.157072 | 0.984575 |
| cg00001582 | 1449 | 0.0723844 | 0.0143859 | 0.0306097 | 0.136827 |
| cg00001583 | 1449 | 0.174893 | 0.182796 | 0.000335946 | 0.92199 |
| cg00001594 | 1449 | 0.0460292 | 0.0308084 | 0 | 0.215472 |
| cg00001687 | 1449 | 0.92135 | 0.16825 | 0.124043 | 1 |
| cg00001747 | 1449 | 0.119635 | 0.183467 | 0 | 0.985749 |
| cg00001791 | 1449 | 0.775964 | 0.151279 | 0.101994 | 1 |
| cg00001793 | 1449 | 0.846812 | 0.142881 | 0.0545183 | 1 |
| cg00001809 | 1449 | 0.665415 | 0.148033 | 0.186684 | 0.907635 |
| cg00001854 | 1449 | 0.891222 | 0.0608372 | 0.363304 | 1 |
| cg00001874 | 1449 | 0.493862 | 0.190263 | 0.0804787 | 1 |
| cg00001930 | 1449 | 0.734805 | 0.160847 | 0.0905623 | 0.947416 |
| cg00002028 | 1449 | 0.119233 | 0.0657557 | 0 | 0.476233 |
| cg00002033 | 1449 | 0.385856 | 0.251351 | 0.0258372 | 1 |
| cg00002080 | 1442 | 0.697538 | 0.120963 | 0.150928 | 0.86677 |
| cg00002116 | 1449 | 0.0167974 | 0.0155377 | 0 | 0.146163 |
| cg00002145 | 1449 | 0.776335 | 0.0884787 | 0.248945 | 0.926679 |
| cg00002190 | 1449 | 0.803126 | 0.088923 | 0.311464 | 0.974249 |
| cg00002224 | 1449 | 0.210259 | 0.116315 | 0.0422411 | 0.78609 |
| cg00002236 | 1449 | 0.0697999 | 0.018807 | 0.0255205 | 0.198983 |
| cg00002406 | 1449 | 0.0495785 | 0.0194613 | 0.0171594 | 0.196261 |
| cg00002426 | 1449 | 0.48605 | 0.203314 | 0.0514387 | 0.941028 |
| cg00002449 | 1449 | 0.762104 | 0.131976 | 0.151975 | 0.96254 |
| cg00002464 | 1449 | 0.126516 | 0.0681432 | 0.0438016 | 0.802959 |
| cg00002473 | 1449 | 0.866252 | 0.119516 | 0.177344 | 1 |
| cg00002490 | 1449 | 0.0637096 | 0.0205202 | 0.0176417 | 0.171099 |
| cg00002531 | 1449 | 0.876527 | 0.0443573 | 0.373538 | 0.953017 |
| cg00002591 | 1449 | 0.851018 | 0.0731384 | 0.252231 | 0.94968 |
| cg00002593 | 1449 | 0.58432 | 0.221363 | 0.0892784 | 0.954954 |
| cg00002597 | 1449 | 0.810639 | 0.140037 | 0.0827271 | 1 |
| cg00002646 | 1449 | 0.675607 | 0.212522 | 0.0862501 | 0.988588 |
| cg00002660 | 1449 | 0.0717262 | 0.0295227 | 0.0170317 | 0.401489 |
| cg00002719 | 1449 | 0.0544083 | 0.130876 | 0 | 0.977044 |
| cg00002769 | 1449 | 0.752538 | 0.122571 | 0.156412 | 0.930296 |
| cg00002808 | 1449 | 0.839035 | 0.0886594 | 0.215692 | 0.95866 |
| cg00002809 | 1449 | 0.818384 | 0.0749822 | 0.293077 | 0.953297 |

(408,708 more rows not shown)

</details>

### Categorical features

| column | rank | value | count | pct |
|---|---|---|---|---|
| who_entity | 1 | Leiomyosarcoma | 81 | 5.59 |
| who_entity | 2 | Ewing sarcoma | 79 | 5.45 |
| who_entity | 3 | Osteosarcoma (high-grade) | 79 | 5.45 |
| who_entity | 4 | Chondrosarcoma | 72 | 4.97 |
| who_entity | 5 | Chordoma | 68 | 4.69 |

## Build

Not built yet. `dataset build` saves the container to the warehouse and records its UUID, checksum and provenance here.
