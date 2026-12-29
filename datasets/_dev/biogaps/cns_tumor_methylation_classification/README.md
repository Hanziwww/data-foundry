---
report_format: data-foundry-report-v2
unique_name: cns_tumor_methylation_classification
container_format: 2
checksum: v2:76de1b3e40fb3014dc49e9e02f029de1900cfb191ec3f187784048ce17de67a3
build: null
build_stale: false
data:
  n_rows: 2682
  n_features: 428799
  dtypes:
    category: 1
    float32: 428799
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
  reason: 'Stratified 3-fold cross-validation repeated 10 times over all 2,682 unique
    CNS tumour patients (leaf

    `L-FORCED.random`). Every one of the 61 retained WHO entities has at least 3 patients
    (at least 1 per test

    fold); prospective temporal and external hospital transfer are evaluated on sibling
    cohorts GSE109379,

    GSE215240, GSE289137, and GSE325845.'
  n_train:
    min: 1788
    max: 1788
  n_test:
    min: 894
    max: 894
bundle_checks:
  ok: true
  errors: []
  warnings: []
  infos: []
  accepted:
    dataset_duplicates_skipped: 1,150,041,600 cells exceed the 50,000,000-cell check
      budget due to full Illumina 450K reference width (2,682 unique tumour patients
      x 428,799 CpG probes, CLEAN-22). All 2,682 `sample_id` GEO accessions and all
      428,799 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN,
      zero constant, and zero non-finite columns.
    dataset_pure_feature_value_skipped: 1,150,041,600 cells exceed the 50,000,000-cell
      check budget. Stage-A full-column zero-sampling scanning covered 100% of probes
      for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity.
    splits_class_missing: Two retained rare CNS tumour entities have fewer than 5
      rows (`pediatric diffuse astrocytoma (unresolved status)`=3, `Anaplastic astrocytoma,
      IDH-wildtype`=3), strictly above the 3-row 3-fold stratification floor (0 classes
      missing from any train or test fold). All 61 CNS tumour WHO entities retained
      after dropping 119 control tissues have >=3 cases under BIO-TP5/TP-8; two-family
      inside-fold top-500 Stage-B probes confirm strong signal (Linear log_loss 0.2457
      vs 4.6962 shuffled; LightGBM 0.5563 vs 3.6634 shuffled).
    task_stratify_high_cardinality: '`stratify_on=''who_entity''` is the 61-class
      histopathological CNS tumour target itself. Stratifying on all 61 entities is
      strictly required so rare WHO entities (3 to 9 cases) appear in both train and
      test sides of every 3-fold split without triggering `splits_class_missing` errors.'
decisions:
- Target histopathological WHO entities and drop 119 non-tumour control tissues
---

# cns_tumor_methylation_classification

> Generated from [`dataset.py`](dataset.py) by `dataset check` (or `build`). Do not edit this page: change `dataset.py` and re-run the check.

Multiclass classification of `who_entity`, scored with `log_loss` on IID splits. 2,682 rows and 428,799 features. Source: Other (2018).

Not built yet. The current definition gives checksum `v2:76de1b3e40fb3014dc49e9e02f029de1900cfb191ec3f187784048ce17de67a3`.

## In brief

**Question.** Which WHO histopathological CNS tumour entity matches a patient's 450K DNA methylation profile?

**Use case.** A neuropathologist assigns a resected central nervous system tumour to a diagnostic WHO entity from its Illumina 450K methylation profile after surgery, mirroring the routine DKFZ clinical classifier.

**One row.** One unique patient's CNS tumour specimen from Capper et al. (2018) reference set GSE90496 (2,682 tumours retained across 61 WHO entities after dropping 119 non-tumour control tissue rows).

**Predicted.** The histopathological WHO CNS tumour entity across 61 retained tumour classes.

**Known at prediction time.** Illumina 450K DNA methylation beta values (0 to 1) at 428,799 CpG probes measured on FFPE (1,808) and frozen (874) resected CNS tumour tissue.

**What the test data stands for.** Stratified 3-fold cross-validation repeated 10 times over 2,682 unique patients; chronological accrual drift and external hospital transfer stay untested here (tested externally on GSE109379/GSE215240).

**Our changes to the source.** Retargeted from Capper's 91 clustering-derived methylation classes to 61 histopathological WHO tumour entities, dropped 119 non-tumour control tissue rows, and removed all classifier and technical metadata.

> **Use case fit: direct (the rows, features and split mirror the use case).** Directly mirrors the clinical DKFZ neuropathology classifier on 2,682 unique CNS tumours with histopathological WHO labels that separate from raw Capper clusters (67.5% raw agreement); minor residual reference-curation selection and FFPE/frozen mix remain.

## Files in this folder

| file | what it is |
|---|---|
| [`dataset.py`](dataset.py) | The definition, and the only file edited by hand: metadata, reading and cleaning the raw files, feature types and splits. |
| [`README.md`](README.md) | This page, generated by `dataset check` and `dataset build`. |

- The curation record, with the triage decision, its sources and the review: [`curation/records/cns_tumor_methylation_classification.md`](../../../../curation/records/cns_tumor_methylation_classification.md)
- The original source: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE90496>
- The collection this folder belongs to: [`biogaps/CHANGELOG.md`](../CHANGELOG.md)

## Rebuild

`dataset.py` reads its raw files from `local-data-warehouse/cns_tumor_methylation_classification/`. To get them:

```text
Harmonized BioGAPs Tier-A Parquet (`me1_gse90496.parquet`, 4.549 GiB, SHA-256 `efaf5c4a46a0...`), assembled
from NCBI GEO `GSE90496` reference cohort betas and Capper et al. (2018) histopathological metadata
(`https://doi.org/10.1038/nature26000`). Link zero-copy into
`local-data-warehouse/cns_tumor_methylation_classification/` via `_biogaps_utils.ensure_warehouse_link()`.
```

Then, from the repository root:

```bash
.venv/bin/python -m data_foundry.curation.cli dataset check datasets/_dev/biogaps/cns_tumor_methylation_classification   # pipeline and checks, no UUID; rewrites this page
.venv/bin/python -m data_foundry.curation.cli dataset build datasets/_dev/biogaps/cns_tumor_methylation_classification   # also saves the container and records its UUID
```

Only curators run `build`, when the dataset ships.

## Dataset and task

| field | value |
|---|---|
| source | Other: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE90496 |
| year | 2018 |
| domain | medical & healthcare |
| license | None stated by the GEO series; NCBI GEO public data disclaimer governs access (https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html) |
| data_tags | IID, ForcedIIDFromTemporal |
| reference | capper2018dna |
| rows x columns | 2,682 x 428,800 |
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
| reason | Capper et al. (2018) evaluate misclassification error, multiclass ROC-AUC, and multiclass Brier score side by side with a 0.9 calibrated-score reject cutoff (MET-5, MET-7, MET-8, MET-11, BIO-MET); multiclass fallback `log_loss` scores calibrated class probabilities. |

<details>
<summary>Feature types: 1 categorical, 0 string, 0 datetime</summary>

- categorical (1): `who_entity`
- string (0): none
- datetime (0): none

</details>

<details>
<summary>BibTeX</summary>

```bibtex
@article{capper2018dna,
  title={DNA methylation-based classification of central nervous system tumours},
  author={Capper, David and Jones, David T W and Sill, Martin and Hovestadt, Volker and
          Schrimpf, Daniel and Sturm, Dominik and Koelsche, Christian and Sahm, Felix and
          Chavez, Lukas and Reuss, David E and others},
  journal={Nature},
  volume={555},
  number={7697},
  pages={469--474},
  year={2018},
  doi={10.1038/nature26000}
}
```

</details>

## Sample rows

The first 5 of 2,682 rows of the final frame (random rows: the frame is shuffled); 12 of 428,800 columns, the target first. Cells are cut at 40 characters.

| who_entity | cg00000957 | cg00001583 | cg00002028 | cg00002719 | cg00002837 | cg00003202 | cg00003287 | cg00004121 | cg00007036 | cg00007898 | cg00008004 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Medulloblastoma, non-WNT/non-SHH | 0.805254 | 0.0286727 | 0.0461357 | 5.52633e-05 | 0.765681 | 0.0138465 | 0.740334 | 0.582007 | 0.97558 | 0.0180514 | 0.0839016 |
| Embryonal tumor with multilayered roset… | 0.775782 | 0.0389083 | 0.122712 | 0.0191398 | 0.105778 | 0.0328548 | 0.0976441 | 0.453751 | 0.952262 | 0.0266686 | 0.133705 |
| Ependymoma | 0.812728 | 0.0337196 | 0.0501373 | 5.85838e-05 | 0.812701 | 0.0237424 | 0.150018 | 0.593414 | 0.973638 | 0.0163915 | 0.0481283 |
| Medulloblastoma, SHH-activated | 0.840264 | 0.307196 | 0.0311421 | 0.00316806 | 0.847895 | 0.0081954 | 0.74345 | 0.652498 | 0.970395 | 0.00671376 | 0.0952605 |
| Choroid plexus papilloma | 0.825194 | 0.105385 | 0.0632484 | 0.005571 | 0.181266 | 0.0198194 | 0.29766 | 0.56454 | 0.945871 | 0.0424747 | 0.110369 |

## Curation notes

We start from BioGAPs Tier-A `ME1_GSE90496` (2,801 unique patients x 428,799 Illumina 450K CpG beta probes
plus 12 metadata columns; 1,878 FFPE and 923 frozen; 0% missingness; 2,682 tumours + 119 control tissues).

- Histopathological WHO target (resolving SEL-4): rather than targeting `capper_class` (91 unsupervised
  methylation clustering classes), this definition targets `who_entity` mapped from Capper et al. (2018)
  histopathological diagnoses. Across the raw 2,801 rows, `who_entity == capper_who_mapped_entity` holds for
  67.5% overall (97.4% on the 2,059 non-ambiguous rows, with 742 rows carrying `is_ambiguous_mapping == True`
  across category-2/3/4 mappings), substantively separating the label from raw methylation cluster IDs while
  noting that reference-cohort selection itself curated canonical specimens.
- Non-tumour control removal (USE-8): dropped the 119 rows marked `is_control_tissue == True` (which also
  contained all 4 singleton non-tumour labels). Remarkably, after dropping controls, every single one of the
  61 retained CNS tumour WHO entities has `n >= 3` patients (min 3, max 372; 0 tumour classes dropped for
  `< 3` cases; 11 entities have 3 to 9 cases), preserving all 2,682 tumour patients!
- Features: all 428,799 float32 Illumina 450K CpG beta probes (`cg*`) in `[0, 1]` with 0% missingness, 0
  all-NaN, and 0 zero-variance columns (CLEAN-22, CLEAN-5).
- Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
  `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
  `ffpe_status`, `cohort_split_role`). Note `ffpe_status` (1,808 FFPE vs 874 frozen) is withheld from `X`
  (`LEAK-33`) and audited for preparation-by-subtype imbalance.
- Limitations: Capper's reference cohort excluded diagnostically ambiguous tumours during reference building
  (`Selection Bias` relative to prospective GSE109379), and deposited betas reflect whole-cohort normalization
  and FFPE/frozen batch adjustment (`LEAK-30`).
- Time basis: ForcedIIDFromTemporal: multi-centre CNS reference tumours accrued over years prior to 2018, but GEO GSE90496 releases no per-patient resection date or contributing hospital key; chronological drift and inter-hospital shift stay untested within GSE90496 (evaluated externally on prospective GSE109379 and MNP 2.0 GSE215240).

## Splits

Repeated 3-fold cross-validation over the rows, stratified on `who_entity`: 10 repeat(s) x 3 folds, 30 splits, the repeats set by the 2,682 rows (SPLIT-33).

Stratified 3-fold cross-validation repeated 10 times over all 2,682 unique CNS tumour patients (leaf
`L-FORCED.random`). Every one of the 61 retained WHO entities has at least 3 patients (at least 1 per test
fold); prospective temporal and external hospital transfer are evaluated on sibling cohorts GSE109379,
GSE215240, GSE289137, and GSE325845.

10 repeat(s) x 3 fold(s) with seed 4267; train 1,788 rows, test 894 rows.

A score counts only from a model fitted on each split's training rows: every row ships with its label, so a model fitted once on all rows has seen the test rows it is scored on.

<details>
<summary>Show all 30 splits</summary>

| repeat | fold | n_train | n_test |
|---|---|---|---|
| 0 | 0 | 1788 | 894 |
| 0 | 1 | 1788 | 894 |
| 0 | 2 | 1788 | 894 |
| 1 | 0 | 1788 | 894 |
| 1 | 1 | 1788 | 894 |
| 1 | 2 | 1788 | 894 |
| 2 | 0 | 1788 | 894 |
| 2 | 1 | 1788 | 894 |
| 2 | 2 | 1788 | 894 |
| 3 | 0 | 1788 | 894 |
| 3 | 1 | 1788 | 894 |
| 3 | 2 | 1788 | 894 |
| 4 | 0 | 1788 | 894 |
| 4 | 1 | 1788 | 894 |
| 4 | 2 | 1788 | 894 |
| 5 | 0 | 1788 | 894 |
| 5 | 1 | 1788 | 894 |
| 5 | 2 | 1788 | 894 |
| 6 | 0 | 1788 | 894 |
| 6 | 1 | 1788 | 894 |
| 6 | 2 | 1788 | 894 |
| 7 | 0 | 1788 | 894 |
| 7 | 1 | 1788 | 894 |
| 7 | 2 | 1788 | 894 |
| 8 | 0 | 1788 | 894 |
| 8 | 1 | 1788 | 894 |
| 8 | 2 | 1788 | 894 |
| 9 | 0 | 1788 | 894 |
| 9 | 1 | 1788 | 894 |
| 9 | 2 | 1788 | 894 |

</details>

## Decisions

### 1. Target histopathological WHO entities and drop 119 non-tumour control tissues

Targeting `who_entity` instead of `capper_class` addresses SEL-4 unsupervised-clustering circularity, while dropping 119 control tissues (USE-8) removes all 4 singleton labels and retains all 2,682 CNS tumours across 61 WHO entities (all with >=3 cases).

| metric | value |
|---|---|
| raw GSE90496 reference patients | 2801 |
| dropped non-tumour control tissues | 119 |
| tumour WHO entities | 61 |
| dropped ultra-rare entities (<3 samples) | 0 |
| dropped rows from ultra-rare entities | 0 |
| final retained CNS tumour patients | 2682 |
| final WHO entities | 61 |
| smallest retained class count | 3 |
| largest retained class count | 372 |
| retained classes with <10 samples | 11 |
| retained 450K CpG probes | 428799 |

## Bundle checks

0 error(s), 0 warning(s), 0 info (29 checks run, plus the dataset's own checks).


Accepted on purpose:

- `dataset_duplicates_skipped`: 1,150,041,600 cells exceed the 50,000,000-cell check budget due to full Illumina 450K reference width (2,682 unique tumour patients x 428,799 CpG probes, CLEAN-22). All 2,682 `sample_id` GEO accessions and all 428,799 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and zero non-finite columns.
- `dataset_pure_feature_value_skipped`: 1,150,041,600 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling scanning covered 100% of probes for multiclass ANOVA eta^2, missingness gaps, and beta-range integrity.
- `splits_class_missing`: Two retained rare CNS tumour entities have fewer than 5 rows (`pediatric diffuse astrocytoma (unresolved status)`=3, `Anaplastic astrocytoma, IDH-wildtype`=3), strictly above the 3-row 3-fold stratification floor (0 classes missing from any train or test fold). All 61 CNS tumour WHO entities retained after dropping 119 control tissues have >=3 cases under BIO-TP5/TP-8; two-family inside-fold top-500 Stage-B probes confirm strong signal (Linear log_loss 0.2457 vs 4.6962 shuffled; LightGBM 0.5563 vs 3.6634 shuffled).
- `task_stratify_high_cardinality`: `stratify_on='who_entity'` is the 61-class histopathological CNS tumour target itself. Stratifying on all 61 entities is strictly required so rare WHO entities (3 to 9 cases) appear in both train and test sides of every 3-fold split without triggering `splits_class_missing` errors.

## Data checks

### Feature summary

<details>
<summary>Show the table (428,800 rows)</summary>

| index | dtype | n_missing | pct_missing | n_unique | examples |
|---|---|---|---|---|---|
| who_entity | category | 0 | 0 | 61 | Glioblastoma, IDH-wildtype, Medulloblastoma, non-WNT/non-SHH, Ependymoma, Piloc… |
| cg00000957 | float32 | 0 | 0 | 2681 | 0.8754, 0.8053, 0.7758, 0.8127, 0.8403, 0.8252, 0.8275, 0.8616, 0.8973, 0.6307 |
| cg00001583 | float32 | 0 | 0 | 2682 | 0.0287, 0.0389, 0.0337, 0.3072, 0.1054, 0.0171, 0.2104, 0.032, 0.2447, 0.4859 |
| cg00002028 | float32 | 0 | 0 | 2682 | 0.0461, 0.1227, 0.0501, 0.0311, 0.0632, 0.025, 0.117, 0.0364, 0.0461, 0.1223 |
| cg00002719 | float32 | 0 | 0 | 2682 | 0.0001, 0.0191, 0.0001, 0.0032, 0.0056, 0.0025, 0.0125, 0.01, 0.0001, 0.0243 |
| cg00002837 | float32 | 0 | 0 | 2682 | 0.7657, 0.1058, 0.8127, 0.8479, 0.1813, 0.6962, 0.6584, 0.581, 0.9027, 0.6782 |
| cg00003202 | float32 | 0 | 0 | 2682 | 0.0138, 0.0329, 0.0237, 0.0082, 0.0198, 0.0159, 0.0416, 0.0109, 0.0366, 0.0338 |
| cg00003287 | float32 | 0 | 0 | 2682 | 0.7403, 0.0976, 0.15, 0.7435, 0.2977, 0.7527, 0.4677, 0.4835, 0.6831, 0.2395 |
| cg00004121 | float32 | 0 | 0 | 2681 | 0.5746, 0.582, 0.4538, 0.5934, 0.6525, 0.5645, 0.5401, 0.5508, 0.6723, 0.6611 |
| cg00007036 | float32 | 0 | 0 | 2678 | 0.9421, 0.9463, 0.9551, 0.9748, 0.9756, 0.9523, 0.9736, 0.9704, 0.9459, 0.9504 |
| cg00007898 | float32 | 0 | 0 | 2682 | 0.0181, 0.0267, 0.0164, 0.0067, 0.0425, 0.0201, 0.0401, 0.0117, 0.0212, 0.0287 |
| cg00008004 | float32 | 0 | 0 | 2679 | 0.0823, 0.0808, 0.0843, 0.0839, 0.1337, 0.0481, 0.0953, 0.1104, 0.0527, 0.104 |
| cg00008647 | float32 | 0 | 0 | 2681 | 0.0918, 0.0782, 0.1028, 0.0901, 0.0853, 0.0699, 0.0531, 0.128, 0.0641, 0.0624 |
| cg00009292 | float32 | 0 | 0 | 2680 | 0.1001, 0.1194, 0.1168, 0.2126, 0.1081, 0.4758, 0.1143, 0.0855, 0.132, 0.0928 |
| cg00009916 | float32 | 0 | 0 | 2681 | 0.0191, 0.012, 0.0455, 0.0118, 0.0004, 0.024, 0.0043, 0.0234, 0.0145, 0.025 |
| cg00011717 | float32 | 0 | 0 | 2681 | 0.8498, 0.9075, 0.8124, 0.9122, 0.9156, 0.8653, 0.8627, 0.8173, 0.8984, 0.7346 |
| cg00014168 | float32 | 0 | 0 | 2682 | 0.3913, 0.782, 0.7385, 0.6937, 0.4245, 0.2443, 0.7301, 0.829, 0.3149, 0.7228 |
| cg00015930 | float32 | 0 | 0 | 2681 | 0.9617, 0.9506, 0.8791, 0.9827, 0.9865, 0.9764, 0.9899, 0.9543, 0.9833, 0.9606 |
| cg00016238 | float32 | 0 | 0 | 2679 | 0.9645, 0.8842, 0.9349, 0.877, 0.9105, 0.9678, 0.9515, 0.925, 0.5255, 0.8906 |
| cg00017221 | float32 | 0 | 0 | 2682 | 0.5684, 0.7895, 0.0243, 0.7418, 0.0706, 0.2693, 0.0682, 0.8035, 0.585, 0.5026 |
| cg00017437 | float32 | 0 | 0 | 2682 | 0.036, 0.9491, 0.7164, 0.0226, 0.0421, 0.013, 0.0676, 0.7911, 0.0221, 0.6434 |
| cg00021123 | float32 | 0 | 0 | 2682 | 0.7126, 0.4921, 0.7442, 0.598, 0.7197, 0.3946, 0.5905, 0.7307, 0.4051, 0.8261 |
| cg00021576 | float32 | 0 | 0 | 2682 | 0.0373, 0.0757, 0.0409, 0.0331, 0.0464, 0.0319, 0.0404, 0.0151, 0.0375, 0.0719 |
| cg00021933 | float32 | 0 | 0 | 2677 | 0.926, 0.9331, 0.9463, 0.9411, 0.9549, 0.9523, 0.9343, 0.9754, 0.9456, 0.9129 |
| cg00026222 | float32 | 0 | 0 | 2682 | 0.1351, 0.0909, 0.0636, 0.6071, 0.0759, 0.0674, 0.087, 0.0463, 0.0569, 0.0506 |
| cg00027570 | float32 | 0 | 0 | 2682 | 0.807, 0.6407, 0.5487, 0.8661, 0.8509, 0.8197, 0.5623, 0.6222, 0.7157, 0.4883 |
| cg00030466 | float32 | 0 | 0 | 2674 | 0.9913, 0.9963, 0.9932, 0.9884, 0.9912, 0.9941, 0.9947, 0.99, 0.9973, 0.9667 |
| cg00031063 | float32 | 0 | 0 | 2681 | 0.9237, 0.9078, 0.7255, 0.9351, 0.9034, 0.8058, 0.9057, 0.8733, 0.8929, 0.7589 |
| cg00031456 | float32 | 0 | 0 | 2681 | 0.0165, 0.0519, 0.0163, 0.0128, 0.0504, 0.0156, 0.0063, 0.0203, 0.0108, 0.0158 |
| cg00033127 | float32 | 0 | 0 | 2682 | 0.0439, 0.0846, 0.0477, 0.0142, 0.0449, 0.0235, 0.0864, 0.0234, 0.0432, 0.0576 |
| cg00034101 | float32 | 0 | 0 | 2682 | 0.5831, 0.4675, 0.6081, 0.2472, 0.3402, 0.8405, 0.7028, 0.8904, 0.8096, 0.5399 |
| cg00034416 | float32 | 0 | 0 | 2682 | 0.015, 0.0373, 0.0144, 0.0112, 0.0175, 0.0073, 0.0428, 0.0075, 0.0008, 0.0395 |
| cg00035237 | float32 | 0 | 0 | 2682 | 0.0257, 0.0743, 0.0255, 0.0268, 0.0331, 0.0138, 0.0422, 0.0228, 0.0531, 0.039 |
| cg00035249 | float32 | 0 | 0 | 2682 | 0.048, 0.062, 0.0219, 0.0114, 0.0249, 0.0097, 0.0235, 0.0202, 0.0323, 0.0135 |
| cg00036263 | float32 | 0 | 0 | 2679 | 0.8675, 0.9421, 0.9312, 0.9405, 0.9097, 0.9415, 0.9526, 0.9405, 0.9518, 0.8782 |
| cg00038675 | float32 | 0 | 0 | 2682 | 0.5878, 0.1134, 0.8879, 0.4764, 0.7526, 0.5711, 0.6323, 0.8792, 0.1201, 0.6413 |
| cg00040367 | float32 | 0 | 0 | 2682 | 0.0148, 0.0246, 0.0121, 0.026, 0.0259, 0.0219, 0.0376, 0.0115, 0.0186, 0.0328 |
| cg00040446 | float32 | 0 | 0 | 2682 | 0.2007, 0.0696, 0.1338, 0.1963, 0.1474, 0.1514, 0.1065, 0.071, 0.0749, 0.0601 |
| cg00042144 | float32 | 0 | 0 | 2682 | 0.0168, 0.0111, 0.0206, 0.003, 0.0174, 0.0083, 0.0154, 0.0065, 0.0219, 0.0305 |
| cg00042254 | float32 | 0 | 0 | 2681 | 0.754, 0.8944, 0.7747, 0.8225, 0.8631, 0.8312, 0.9125, 0.79, 0.8405, 0.8346 |
| cg00042356 | float32 | 0 | 0 | 2681 | 0.0161, 0.0154, 0.0074, 0.0059, 0.0179, 0.0118, 0.0077, 0.0185, 0.0038, 0.0179 |
| cg00043324 | float32 | 0 | 0 | 2681 | 0.9517, 0.9347, 0.9237, 0.9721, 0.9525, 0.94, 0.9643, 0.8997, 0.963, 0.7874 |
| cg00044463 | float32 | 0 | 0 | 2681 | 0.009, 0.032, 0.0198, 0.0907, 0.0202, 0.0451, 0.0414, 0.0002, 0.0254, 0.0002 |
| cg00044796 | float32 | 0 | 0 | 2682 | 0.5613, 0.1374, 0.0475, 0.679, 0.0624, 0.3651, 0.0449, 0.4669, 0.9106, 0.7583 |
| cg00046018 | float32 | 0 | 0 | 2682 | 0.0632, 0.0363, 0.0341, 0.0583, 0.0329, 0.0172, 0.0468, 0.0167, 0.0199, 0.0301 |
| cg00046625 | float32 | 0 | 0 | 2682 | 0.0205, 0.0168, 0.0122, 0.0241, 0.0209, 0.0103, 0.0182, 0.0129, 0.0211, 0.0117 |
| cg00049400 | float32 | 0 | 0 | 2679 | 0.9748, 0.9653, 0.9828, 0.9407, 0.9683, 0.9465, 0.9716, 0.9659, 0.9835, 0.9663 |
| cg00049718 | float32 | 0 | 0 | 2682 | 0.0054, 0.0218, 0.0067, 0.0019, 0.0149, 0.0076, 0.011, 0.0087, 0.0492, 0.0126 |
| cg00052482 | float32 | 0 | 0 | 2682 | 0.0238, 0.8721, 0.9648, 0.9661, 0.9292, 0.2166, 0.8914, 0.9172, 0.646, 0.9197 |
| cg00052626 | float32 | 0 | 0 | 2682 | 0.0, 0.0684, 0.029, 0.0026, 0.0184, 0.0042, 0.0424, 0.0281, 0.0221, 0.0431 |
| cg00055434 | float32 | 0 | 0 | 2681 | 0.9399, 0.9627, 0.1902, 0.9556, 0.8399, 0.9258, 0.9203, 0.746, 0.7405, 0.5359 |
| cg00058299 | float32 | 0 | 0 | 2681 | 0.1203, 0.1599, 0.2315, 0.1524, 0.16, 0.1267, 0.1109, 0.1909, 0.084, 0.1418 |
| cg00060374 | float32 | 0 | 0 | 2682 | 0.4622, 0.931, 0.5725, 0.2634, 0.4086, 0.1096, 0.7336, 0.9382, 0.0779, 0.8809 |
| cg00061769 | float32 | 0 | 0 | 2682 | 0.1404, 0.0203, 0.0597, 0.1289, 0.0618, 0.0664, 0.0496, 0.034, 0.0394, 0.0462 |
| cg00062020 | float32 | 0 | 0 | 2682 | 0.7308, 0.7843, 0.7555, 0.9582, 0.7987, 0.9229, 0.8485, 0.8987, 0.8294, 0.8957 |
| cg00063077 | float32 | 0 | 0 | 2682 | 0.0184, 0.0378, 0.0049, 0.0092, 0.0232, 0.0035, 0.0233, 0.0107, 0.0245, 0.0325 |
| cg00064255 | float32 | 0 | 0 | 2682 | 0.9622, 0.0041, 0.0752, 0.9509, 0.0331, 0.9754, 0.0765, 0.93, 0.9052, 0.0642 |
| cg00065215 | float32 | 0 | 0 | 2682 | 0.0284, 0.0163, 0.032, 0.0301, 0.0196, 0.0018, 0.0448, 0.0102, 0.006, 0.0634 |
| cg00066499 | float32 | 0 | 0 | 2682 | 0.0044, 0.0169, 0.0191, 0.0125, 0.012, 0.005, 0.0051, 0.0059, 0.0144, 0.0254 |
| cg00066671 | float32 | 0 | 0 | 2682 | 0.0394, 0.0145, 0.0316, 0.066, 0.0642, 0.0376, 0.0442, 0.0149, 0.031, 0.0211 |

(428,740 more rows not shown)

</details>

### Target distribution

<details>
<summary>Show the table (61 rows)</summary>

| who_entity | count | pct |
|---|---|---|
| Glioblastoma, IDH-wildtype | 372 | 13.87 |
| Medulloblastoma, non-WNT/non-SHH | 215 | 8.02 |
| Ependymoma | 214 | 7.98 |
| Pilocytic astrocytoma | 166 | 6.19 |
| Medulloblastoma, SHH-activated | 136 | 5.07 |
| Astrocytoma, IDH-mutant | 123 | 4.59 |
| Atypical teratoid/rhabdoid tumor | 112 | 4.18 |
| Meningioma | 92 | 3.43 |
| Oligodendroglioma, IDH-mutant and 1p/19q-codeleted | 81 | 3.02 |
| Diffuse midline glioma, H3 K27-altered | 78 | 2.91 |
| CNS embryonal tumor, NOS | 71 | 2.65 |
| Supratentorial ependymoma, ZFTA/RELA fusion-positive | 70 | 2.61 |
| Dysembryoplastic neuroepithelial tumor | 52 | 1.94 |
| Subependymoma | 46 | 1.72 |
| Embryonal tumor with multilayered rosettes | 43 | 1.6 |
| Esthesioneuroblastoma | 39 | 1.45 |
| Medulloblastoma, WNT-activated | 39 | 1.45 |
| Pleomorphic xanthoastrocytoma | 35 | 1.3 |
| Pineoblastoma | 34 | 1.27 |
| Atypical choroid plexus papilloma | 31 | 1.16 |
| Papillary tumor of the pineal region | 30 | 1.12 |
| Ganglioglioma | 29 | 1.08 |
| Choroid plexus carcinoma | 28 | 1.04 |
| Adamantinomatous craniopharyngioma | 25 | 0.93 |
| Hemangioblastoma | 25 | 0.93 |
| Choroid plexus papilloma | 24 | 0.89 |
| Schwannoma | 23 | 0.86 |
| Myxopapillary ependymoma | 22 | 0.82 |
| Retinoblastoma | 22 | 0.82 |
| Central neurocytoma | 21 | 0.78 |
| Pituitary adenoma, gonadotropin-producing | 21 | 0.78 |
| Subependymal giant cell astrocytoma | 21 | 0.78 |
| Papillary craniopharyngioma | 20 | 0.75 |
| Pituitary adenoma, densely granulated somatotroph | 20 | 0.75 |
| Paraganglioma | 19 | 0.71 |
| Anaplastic pilocytic astrocytoma | 18 | 0.67 |
| Pituitary adenoma, ACTH-producing | 18 | 0.67 |
| Pituitary adenoma, sparsely granulated somatotroph | 18 | 0.67 |
| Solitary fibrous tumor | 16 | 0.6 |
| Melanocytoma | 15 | 0.56 |
| Ewing sarcoma | 14 | 0.52 |
| Diffuse large B-cell lymphoma of the CNS | 13 | 0.48 |
| Pineal parenchymal tumor of intermediate differentiation | 13 | 0.48 |
| Angiocentric glioma | 12 | 0.45 |
| Chordoid glioma | 12 | 0.45 |
| Melanoma | 12 | 0.45 |
| Pituicytoma | 11 | 0.41 |
| Cerebellar liponeurocytoma | 10 | 0.37 |
| Granular cell tumor | 10 | 0.37 |
| Pituitary adenoma, TSH-producing | 10 | 0.37 |
| Astroblastoma | 9 | 0.34 |
| Chordoma | 9 | 0.34 |
| Rosette-forming glioneuronal tumor | 9 | 0.34 |
| Desmoplastic infantile astrocytoma and ganglioglioma | 8 | 0.3 |
| Diffuse leptomeningeal glioneuronal tumor | 8 | 0.3 |
| Melanotic schwannoma | 8 | 0.3 |
| Pituitary adenoma, prolactin-producing | 8 | 0.3 |
| Plasmacytoma | 8 | 0.3 |
| Spindle cell oncocytoma | 8 | 0.3 |
| Anaplastic astrocytoma, IDH-wildtype | 3 | 0.11 |

(1 more rows not shown)

</details>

### Numeric features

<details>
<summary>Show the table (428,799 rows)</summary>

| index | count | mean | std | min | max |
|---|---|---|---|---|---|
| cg00000957 | 2682 | 0.831176 | 0.0784612 | 0.400002 | 0.953688 |
| cg00001583 | 2682 | 0.185307 | 0.214435 | 4.95903e-05 | 0.989459 |
| cg00002028 | 2682 | 0.0844292 | 0.0393652 | 0.000295561 | 0.32042 |
| cg00002719 | 2682 | 0.0175698 | 0.0561183 | 2.64242e-05 | 0.895701 |
| cg00002837 | 2682 | 0.587743 | 0.212449 | 0.0502643 | 0.950965 |
| cg00003202 | 2682 | 0.0323919 | 0.0257211 | 1.2501e-05 | 0.259903 |
| cg00003287 | 2682 | 0.409321 | 0.242206 | 0.0113427 | 0.950432 |
| cg00004121 | 2682 | 0.581873 | 0.0754509 | 0.158289 | 0.895235 |
| cg00007036 | 2682 | 0.94902 | 0.0265709 | 0.373638 | 0.99835 |
| cg00007898 | 2682 | 0.030951 | 0.0243156 | 2.50992e-05 | 0.283697 |
| cg00008004 | 2682 | 0.106369 | 0.0484742 | 0.000117539 | 0.376815 |
| cg00008647 | 2682 | 0.106473 | 0.0661449 | 0.0193785 | 0.728808 |
| cg00009292 | 2682 | 0.250129 | 0.224713 | 0.0079805 | 0.996223 |
| cg00009916 | 2682 | 0.0238177 | 0.0456519 | 1.46484e-05 | 0.919885 |
| cg00011717 | 2682 | 0.848192 | 0.0757489 | 0.393256 | 0.983206 |
| cg00014168 | 2682 | 0.613606 | 0.200549 | 8.35518e-05 | 0.957461 |
| cg00015930 | 2682 | 0.924139 | 0.132197 | 0.0480796 | 0.997589 |
| cg00016238 | 2682 | 0.88276 | 0.131048 | 0.142551 | 0.992245 |
| cg00017221 | 2682 | 0.324927 | 0.275031 | 3.75755e-05 | 0.990149 |
| cg00017437 | 2682 | 0.174385 | 0.231742 | 3.9891e-05 | 0.963237 |
| cg00021123 | 2682 | 0.649685 | 0.166722 | 0.094469 | 0.975448 |
| cg00021576 | 2682 | 0.0444087 | 0.0222111 | 9.35127e-05 | 0.305517 |
| cg00021933 | 2682 | 0.911245 | 0.0564524 | 0.244197 | 0.996992 |
| cg00026222 | 2682 | 0.141598 | 0.158805 | 0.00537603 | 0.902202 |
| cg00027570 | 2682 | 0.649798 | 0.136173 | 0.116734 | 0.924021 |
| cg00030466 | 2682 | 0.923158 | 0.166983 | 0.0161917 | 0.998628 |
| cg00031063 | 2682 | 0.819293 | 0.147829 | 0.100667 | 0.971273 |
| cg00031456 | 2682 | 0.0182676 | 0.0130038 | 1.89768e-05 | 0.168868 |
| cg00033127 | 2682 | 0.0598178 | 0.0575571 | 0.000103456 | 0.898016 |
| cg00034101 | 2682 | 0.502884 | 0.20164 | 0.0544701 | 0.945563 |
| cg00034416 | 2682 | 0.028922 | 0.0221393 | 1.9113e-05 | 0.309044 |
| cg00035237 | 2682 | 0.0468578 | 0.0535928 | 5.97789e-05 | 0.716536 |
| cg00035249 | 2682 | 0.0244234 | 0.0143371 | 2.45713e-05 | 0.141927 |
| cg00036263 | 2682 | 0.910027 | 0.0590384 | 0.200004 | 0.998656 |
| cg00038675 | 2682 | 0.538941 | 0.198396 | 0.0410105 | 0.976066 |
| cg00040367 | 2682 | 0.0274121 | 0.0125473 | 2.9451e-05 | 0.360473 |
| cg00040446 | 2682 | 0.127701 | 0.0393181 | 0.000166324 | 0.329619 |
| cg00042144 | 2682 | 0.0268352 | 0.0435233 | 1.86396e-05 | 0.809019 |
| cg00042254 | 2682 | 0.795318 | 0.0768058 | 0.261843 | 0.969245 |
| cg00042356 | 2682 | 0.015999 | 0.0107913 | 2.8802e-05 | 0.202125 |
| cg00043324 | 2682 | 0.92022 | 0.0482409 | 0.490484 | 0.995435 |
| cg00044463 | 2682 | 0.0520093 | 0.0682651 | 0.000106373 | 0.739374 |
| cg00044796 | 2682 | 0.273918 | 0.273299 | 4.52763e-05 | 0.990971 |
| cg00046018 | 2682 | 0.0405027 | 0.0191128 | 3.97861e-05 | 0.214347 |
| cg00046625 | 2682 | 0.0266965 | 0.0424092 | 2.81687e-05 | 0.812 |
| cg00049400 | 2682 | 0.926997 | 0.146565 | 0.0185608 | 0.998157 |
| cg00049718 | 2682 | 0.0149174 | 0.0137443 | 2.8721e-05 | 0.176475 |
| cg00052482 | 2682 | 0.728262 | 0.298141 | 0.000216921 | 0.991565 |
| cg00052626 | 2682 | 0.0360959 | 0.0336802 | 2.97951e-05 | 0.298838 |
| cg00055434 | 2682 | 0.821759 | 0.152552 | 0.00293688 | 0.991124 |
| cg00058299 | 2682 | 0.165565 | 0.0383022 | 0.000188016 | 0.699899 |
| cg00060374 | 2682 | 0.514024 | 0.259979 | 0.0218738 | 0.994617 |
| cg00061769 | 2682 | 0.0603038 | 0.0359598 | 9.04073e-05 | 0.403443 |
| cg00062020 | 2682 | 0.819702 | 0.174001 | 0.0152542 | 0.989908 |
| cg00063077 | 2682 | 0.0208059 | 0.0183863 | 3.43403e-05 | 0.212701 |
| cg00064255 | 2682 | 0.416206 | 0.353149 | 7.74474e-05 | 0.994976 |
| cg00065215 | 2682 | 0.0664716 | 0.109206 | 4.85147e-05 | 0.912946 |
| cg00066499 | 2682 | 0.0186862 | 0.0319883 | 1.2051e-05 | 0.666276 |
| cg00066671 | 2682 | 0.0575478 | 0.0462964 | 5.69358e-05 | 0.851935 |
| cg00068377 | 2682 | 0.962156 | 0.0979428 | 0.109592 | 0.997984 |

(428,739 more rows not shown)

</details>

### Categorical features

| column | rank | value | count | pct |
|---|---|---|---|---|
| who_entity | 1 | Glioblastoma, IDH-wildtype | 372 | 13.87 |
| who_entity | 2 | Medulloblastoma, non-WNT/non-SHH | 215 | 8.02 |
| who_entity | 3 | Ependymoma | 214 | 7.98 |
| who_entity | 4 | Pilocytic astrocytoma | 166 | 6.19 |
| who_entity | 5 | Medulloblastoma, SHH-activated | 136 | 5.07 |

## Build

Not built yet. `dataset build` saves the container to the warehouse and records its UUID, checksum and provenance here.
