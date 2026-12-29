---
report_format: data-foundry-report-v2
unique_name: mnp2_pediatric_cns_epic_methylation
container_format: 2
checksum: v2:aad8f3541e8e0d044250222ec367ead094db063d008eb4daa3fe9b1b4d578858
build: null
build_stale: false
data:
  n_rows: 1010
  n_features: 898918
  dtypes:
    category: 1
    float32: 898918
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
  reason: 'Stratified 3-fold cross-validation repeated 10 times over the 1,010 unique
    pediatric patients (leaf

    `L-FORCED.random`). Every retained WHO entity has at least 3 patients (at least
    1 per test fold); only two

    array platforms exist (EPIC v1 875 vs 450K 135), too few for grouped CV (SPLIT-33).'
  n_train:
    min: 673
    max: 674
  n_test:
    min: 336
    max: 337
bundle_checks:
  ok: true
  errors: []
  warnings: []
  infos: []
  accepted:
    dataset_duplicates_skipped: 907,908,190 cells exceed the 50,000,000-cell check
      budget due to full EPIC v1 + 450K union width (1,010 unique pediatric patients
      x 898,918 probes, CLEAN-22). All 1,010 `sample_id` GEO accessions and all 898,918
      probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero
      constant, and zero non-finite columns.
    dataset_pure_feature_value_skipped: 907,908,190 cells exceed the 50,000,000-cell
      check budget. Stage-A full-column zero-sampling scanning covered 100% of probes
      for multiclass ANOVA eta^2, platform missingness gaps, and beta bounds.
    splits_class_missing: Eight retained rare pediatric CNS tumour WHO entities have
      3 to 4 rows (`CNS Ewing family tumor`=4, `Glioblastoma, IDH-mutated`=4, `Medulloblastoma,
      NOS`=4, `Astroblastoma`=3, `Germ cell tumor`=3, `Subependymal giant cell astrocytoma`=3,
      `Chordoma`=3, `Anaplastic oligodendroglioma`=3), strictly above the 3-row 3-fold
      stratification floor (0 classes missing from any train or test fold). Under
      BIO-TP5/TP-8, 38 unsplitable entities (<3 cases, 44 rows) were dropped while
      preserving these 8 rare entities; two-family inside-fold top-500 Stage-B probes
      confirm strong signal (Linear log_loss 1.2858 vs 4.0667 shuffled; LightGBM 1.1994
      vs 3.0043 shuffled).
decisions:
- Drop 30 unresolved `Descriptive diagnosis` rows and 38 ultra-rare WHO entities (<3
  cases)
---

# mnp2_pediatric_cns_epic_methylation

> Generated from [`dataset.py`](dataset.py) by `dataset check` (or `build`). Do not edit this page: change `dataset.py` and re-run the check.

Multiclass classification of `who_entity`, scored with `log_loss` on IID splits. 1,010 rows and 898,918 features. Source: Other (2023).

Not built yet. The current definition gives checksum `v2:aad8f3541e8e0d044250222ec367ead094db063d008eb4daa3fe9b1b4d578858`.

## In brief

**Question.** Which pediatric WHO CNS tumour entity matches a newly diagnosed patient's FFPE DNA methylation profile?

**Use case.** A pediatric neuropathologist classifies a newly diagnosed CNS tumour from FFPE DNA methylation during prospective clinical workup across 41 pediatric CNS tumour entities.

**One row.** One unique pediatric patient (<=21 years) from the prospective MNP 2.0 study (Sturm et al. 2023, GSE215240): 1,010 tumours retained after dropping 30 unresolved diagnoses and 38 ultra-rare classes.

**Predicted.** The blinded reference neuropathology WHO CNS tumour entity across 41 retained pediatric classes.

**Known at prediction time.** Illumina EPIC v1 (875) and 450K (135) DNA methylation beta values (0 to 1) across 898,918 probes with 9.33% structural missingness on EPIC-only probes for 450K samples preserved.

**What the test data stands for.** Stratified 3-fold cross-validation repeated 10 times over unique pediatric patients; accrual date drift and multi-hospital transfer stay untested because GEO releases neither dates nor site IDs.

**Our changes to the source.** Dropped 30 non-definitive `Descriptive diagnosis` rows, dropped 38 unsplitable WHO entities (<3 cases, 44 rows), removed any all-NaN or constant probes, and dropped all technical and mapping metadata.

> **Use case fit: direct (the rows, features and split mirror the use case).** Prospective population-based pediatric CNS neuro-oncology cohort with independent blinded reference neuropathology WHO diagnoses matches the diagnostic use case directly; rare entities (<3 cases) and unresolved descriptive diagnoses are excluded, and 135/1,010 arrays are 450K with EPIC-only NaNs.

## Files in this folder

| file | what it is |
|---|---|
| [`dataset.py`](dataset.py) | The definition, and the only file edited by hand: metadata, reading and cleaning the raw files, feature types and splits. |
| [`README.md`](README.md) | This page, generated by `dataset check` and `dataset build`. |

- The curation record, with the triage decision, its sources and the review: [`curation/records/mnp2_pediatric_cns_epic_methylation.md`](../../../../curation/records/mnp2_pediatric_cns_epic_methylation.md)
- The original source: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE215240>
- The collection this folder belongs to: [`biogaps/CHANGELOG.md`](../CHANGELOG.md)

## Rebuild

`dataset.py` reads its raw files from `local-data-warehouse/mnp2_pediatric_cns_epic_methylation/`. To get them:

```text
Harmonized BioGAPs Tier-A Parquet (`me1_cns_epic_external.parquet`, 3.024 GiB, SHA-256 `11a1813ed5d9...`),
assembled from NCBI GEO `GSE215240` (Sturm et al. 2023, *Nature Medicine*,
`https://doi.org/10.1038/s41591-023-02255-1`) after removing 40 Sentrix IDs overlapping GSE90496/GSE109379.
Link zero-copy into `local-data-warehouse/mnp2_pediatric_cns_epic_methylation/` via
`_biogaps_utils.ensure_warehouse_link()`.
```

Then, from the repository root:

```bash
.venv/bin/python -m data_foundry.curation.cli dataset check datasets/_dev/biogaps/mnp2_pediatric_cns_epic_methylation   # pipeline and checks, no UUID; rewrites this page
.venv/bin/python -m data_foundry.curation.cli dataset build datasets/_dev/biogaps/mnp2_pediatric_cns_epic_methylation   # also saves the container and records its UUID
```

Only curators run `build`, when the dataset ships.

## Dataset and task

| field | value |
|---|---|
| source | Other: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE215240 |
| year | 2023 |
| domain | medical & healthcare |
| license | None stated by the GEO series; NCBI GEO public data disclaimer governs access (https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html) |
| data_tags | IID, ForcedIIDFromTemporal |
| reference | sturm2023multiomic |
| rows x columns | 1,010 x 898,919 |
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
| reason | Sturm et al. (2023) evaluate diagnostic concordance and clinical reclassification across integrated workflows rather than fixing a single ranked training loss (MET-5, MET-8, MET-11, BIO-MET); multiclass fallback `log_loss` scores calibrated class probabilities. |

<details>
<summary>Feature types: 1 categorical, 0 string, 0 datetime</summary>

- categorical (1): `who_entity`
- string (0): none
- datetime (0): none

</details>

<details>
<summary>BibTeX</summary>

```bibtex
@article{sturm2023multiomic,
  title={Multiomic neuropathology improves diagnostic accuracy in pediatric neuro-oncology},
  author={Sturm, Dominik and Capper, David and Andreiuolo, Felipe and Gessi, Marco and
          K{\"o}lsche, Christian and Reinhardt, Annekathrin and Sievers, Philipp and
          Wefers, Annika K and Ebrahimi, Azadeh and Suwala, Abigail K and others},
  journal={Nature Medicine},
  volume={29},
  number={4},
  pages={917--926},
  year={2023},
  doi={10.1038/s41591-023-02255-1}
}
```

</details>

## Sample rows

The first 5 of 1,010 rows of the final frame (random rows: the frame is shuffled); 12 of 898,919 columns, the target first. Cells are cut at 40 characters.

| who_entity | cg18478105 | cg09835024 | cg14361672 | cg01763666 | cg12950382 | cg02115394 | cg25813447 | cg07779434 | cg13417420 | cg12480843 | cg26724186 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Germinoma | 0.0292856 | 0.0504467 | 0.188925 | 0.227517 | 0.115604 | 0.0545732 | 0.0300537 | 0.0458069 | 0.0465224 | 0.0431256 | 0.425473 |
| Ependymoma | 0.0261045 | 0.0154632 | 0.776893 | 0.885208 | 0.903656 | 0.0813649 | 0.455909 | 0.433745 | 0.26363 | 0.0137707 | 0.914883 |
| Atypical meningioma, WHO grade II | 0.0388058 | 0.0426276 | 0.616308 | 0.919922 | 0.718112 | 0.0912049 | 0.296024 | 0.280994 | 0.103601 | 0.0316002 | 0.918815 |
| Medulloblastoma, non-WNT/non-SHH | 0.0324059 | 0.0261843 | 0.802476 | 0.763673 | 0.921454 | 0.0804705 | 0.00577771 | 0.0411705 | 0.0560287 | 0.0176573 | 0.923131 |
| Dysembryoplastic neuroepithelial tumor | 0.0475181 | 0.0339034 | 0.731543 | 0.888751 | 0.896624 | 0.106454 | 0.432059 | 0.404357 | 0.015908 | 0.0846451 | 0.935431 |

## Curation notes

We start from BioGAPs Tier-A `ME1_CNS_EPIC_EXTERNAL` (1,084 unique prospective pediatric FFPE CNS tumour
patients x 898,918 Illumina EPIC v1/450K beta probes plus 12 metadata columns; 937 EPIC v1 and 147 450K;
0 control tissues; 40 Sentrix IDs overlapping GSE90496/GSE109379 already stripped).

- Independent pathology target (resolving SEL-4): `who_entity` originates from prospective blinded reference
  neuropathology in MNP 2.0 rather than unsupervised methylation clustering.
- Unresolved diagnosis removal (CLEAN-15, USE-1): dropped 30 rows labelled literally `"Descriptive diagnosis"`
  (non-definitive histology with no settled WHO entity), leaving 1,054 cases across 79 WHO entities.
- Rare-class filtering (TP-8, BIO-TP5): 38 of 79 definitive WHO entities have fewer than 3 patients (32
  singletons and 6 pairs; 44 rows total) and cannot be stratified across 3-fold CV (`splits_class_missing`).
  Dropping classes with `n < 3` retains 1,010 pediatric patients (875 EPIC v1, 135 450K) across 41 WHO
  entities (counts 3 to 259; 19 classes have 3 to 9 cases).
- Features & structural platform NaNs (CLEAN-2, CLEAN-22, BIO-CC): retains all non-empty, non-constant float32
  probes across the EPIC v1 + 450K union (895,827 `cg` + 3,091 `ch` prior to dynamic constant-column cleanup),
  preserving ~9% structural NaN where EPIC-only probes are unmeasured on the 135 450K arrays. Because
  missingness on EPIC-only probes encodes `array_version == 450K`, any subtype-by-platform imbalance creates
  class-conditional missingness patterns audited explicitly in Stage A and `## Review` (`LEAK-13`).
- Dropped: all 11 non-feature metadata columns (`sample_id`, `dataset_id`, `who_entity_raw`, `capper_class`,
  `capper_who_mapped_entity`, `mapping_status`, `is_ambiguous_mapping`, `is_control_tissue`, `array_version`,
  `ffpe_status`, `cohort_split_role`).
- Time basis: ForcedIIDFromTemporal: prospective MNP 2.0 pediatric CNS tumours were enrolled over time across multiple centres, but GEO GSE215240 releases no per-patient enrollment date or hospital identifier; temporal drift and site transfer stay untested.

## Splits

Repeated 3-fold cross-validation over the rows, stratified on `who_entity`: 10 repeat(s) x 3 folds, 30 splits, the repeats set by the 1,010 rows (SPLIT-33).

Stratified 3-fold cross-validation repeated 10 times over the 1,010 unique pediatric patients (leaf
`L-FORCED.random`). Every retained WHO entity has at least 3 patients (at least 1 per test fold); only two
array platforms exist (EPIC v1 875 vs 450K 135), too few for grouped CV (SPLIT-33).

10 repeat(s) x 3 fold(s) with seed 4267; train 673 to 674 rows, test 336 to 337 rows.

A score counts only from a model fitted on each split's training rows: every row ships with its label, so a model fitted once on all rows has seen the test rows it is scored on.

<details>
<summary>Show all 30 splits</summary>

| repeat | fold | n_train | n_test |
|---|---|---|---|
| 0 | 0 | 673 | 337 |
| 0 | 1 | 673 | 337 |
| 0 | 2 | 674 | 336 |
| 1 | 0 | 673 | 337 |
| 1 | 1 | 673 | 337 |
| 1 | 2 | 674 | 336 |
| 2 | 0 | 673 | 337 |
| 2 | 1 | 673 | 337 |
| 2 | 2 | 674 | 336 |
| 3 | 0 | 673 | 337 |
| 3 | 1 | 673 | 337 |
| 3 | 2 | 674 | 336 |
| 4 | 0 | 673 | 337 |
| 4 | 1 | 673 | 337 |
| 4 | 2 | 674 | 336 |
| 5 | 0 | 673 | 337 |
| 5 | 1 | 673 | 337 |
| 5 | 2 | 674 | 336 |
| 6 | 0 | 673 | 337 |
| 6 | 1 | 673 | 337 |
| 6 | 2 | 674 | 336 |
| 7 | 0 | 673 | 337 |
| 7 | 1 | 673 | 337 |
| 7 | 2 | 674 | 336 |
| 8 | 0 | 673 | 337 |
| 8 | 1 | 673 | 337 |
| 8 | 2 | 674 | 336 |
| 9 | 0 | 673 | 337 |
| 9 | 1 | 673 | 337 |
| 9 | 2 | 674 | 336 |

</details>

## Decisions

### 1. Drop 30 unresolved `Descriptive diagnosis` rows and 38 ultra-rare WHO entities (<3 cases)

30 rows lack a definitive WHO entity (`Descriptive diagnosis`, CLEAN-15, USE-1) and 38 rare entities have 1 to 2 cases that cannot be stratified across 3-fold CV (TP-8, BIO-TP5). Retaining 41 definitive entities preserves 1,010/1,054 (95.8%) resolved pediatric tumours.

| metric | value |
|---|---|
| raw MNP 2.0 pediatric patients | 1084 |
| dropped unresolved `Descriptive diagnosis` rows | 30 |
| resolved WHO entities | 79 |
| dropped ultra-rare entities (<3 samples) | 38 |
| dropped rows from ultra-rare entities | 44 |
| final retained pediatric patients | 1010 |
| final WHO entities | 41 |
| smallest retained class count | 3 |
| largest retained class count | 259 |
| retained classes with <10 samples | 19 |
| dropped all-NaN or zero-variance probes | 0 |
| retained EPIC/450K methylation probes | 898918 |

## Bundle checks

0 error(s), 0 warning(s), 0 info (29 checks run, plus the dataset's own checks).


Accepted on purpose:

- `dataset_duplicates_skipped`: 907,908,190 cells exceed the 50,000,000-cell check budget due to full EPIC v1 + 450K union width (1,010 unique pediatric patients x 898,918 probes, CLEAN-22). All 1,010 `sample_id` GEO accessions and all 898,918 probe IDs are unique; Stage-A full-column scanning verified zero all-NaN, zero constant, and zero non-finite columns.
- `dataset_pure_feature_value_skipped`: 907,908,190 cells exceed the 50,000,000-cell check budget. Stage-A full-column zero-sampling scanning covered 100% of probes for multiclass ANOVA eta^2, platform missingness gaps, and beta bounds.
- `splits_class_missing`: Eight retained rare pediatric CNS tumour WHO entities have 3 to 4 rows (`CNS Ewing family tumor`=4, `Glioblastoma, IDH-mutated`=4, `Medulloblastoma, NOS`=4, `Astroblastoma`=3, `Germ cell tumor`=3, `Subependymal giant cell astrocytoma`=3, `Chordoma`=3, `Anaplastic oligodendroglioma`=3), strictly above the 3-row 3-fold stratification floor (0 classes missing from any train or test fold). Under BIO-TP5/TP-8, 38 unsplitable entities (<3 cases, 44 rows) were dropped while preserving these 8 rare entities; two-family inside-fold top-500 Stage-B probes confirm strong signal (Linear log_loss 1.2858 vs 4.0667 shuffled; LightGBM 1.1994 vs 3.0043 shuffled).

## Data checks

### Feature summary

<details>
<summary>Show the table (898,919 rows)</summary>

| index | dtype | n_missing | pct_missing | n_unique | examples |
|---|---|---|---|---|---|
| who_entity | category | 0 | 0 | 41 | Pilocytic astrocytoma, Medulloblastoma, non-WNT/non-SHH, Ependymoma, Gangliogli… |
| cg00050873 | float32 | 875 | 86.63 | 128 | 0.0, 0.6998, 0.736, 0.2502, 0.4351, 0.6465, 0.7787, 0.7118, 0.5309, 0.7944 |
| cg03443143 | float32 | 875 | 86.63 | 134 | 0.0, 0.7577, 0.6125, 0.4621, 0.4681, 0.5389, 0.6714, 0.9064, 0.7609, 0.5682 |
| cg04840163 | float32 | 875 | 86.63 | 117 | 0.0, 0.1239, 0.2183, 0.2007, 0.1781, 0.393, 0.1506, 0.1542, 0.1173, 0.0844 |
| cg04964672 | float32 | 875 | 86.63 | 135 | 0.8944, 0.7224, 0.5703, 0.7217, 0.5843, 0.8557, 0.9102, 0.8508, 0.9155, 0.2819 |
| cg05213048 | float32 | 875 | 86.63 | 135 | 0.4841, 0.9796, 0.6186, 0.5249, 0.8197, 0.8281, 0.5681, 0.7902, 0.8286, 0.5886 |
| cg05890011 | float32 | 875 | 86.63 | 99 | 0.0, 0.0021, 0.1286, 0.1116, 0.0076, 0.0348, 0.0152, 0.0164, 0.0172, 0.3218 |
| cg08921682 | float32 | 875 | 86.63 | 124 | 0.0, 0.8341, 0.5527, 0.3365, 0.2092, 0.0861, 0.8558, 0.8548, 0.6446, 0.8285 |
| cg09856092 | float32 | 875 | 86.63 | 129 | 0.0, 0.0107, 0.5692, 0.3906, 0.0099, 0.1334, 0.0227, 0.0154, 0.0091, 0.0122 |
| cg10698069 | float32 | 875 | 86.63 | 114 | 0.0, 0.0182, 0.4159, 0.0031, 0.5004, 0.0242, 0.0093, 0.016, 0.3958, 0.0005 |
| cg14466580 | float32 | 875 | 86.63 | 133 | 0.0, 0.6362, 0.0886, 0.0678, 0.4387, 0.0231, 0.5863, 0.9724, 0.7506, 0.8143 |
| cg18077436 | float32 | 875 | 86.63 | 133 | 0.0, 0.0455, 0.4853, 0.0377, 0.0188, 0.4022, 0.115, 0.0196, 0.0248, 0.0278 |
| cg25518695 | float32 | 875 | 86.63 | 110 | 0.0, 0.1146, 0.1456, 0.3962, 0.1697, 0.2371, 0.1364, 0.1012, 0.0719, 0.0658 |
| cg26058907 | float32 | 875 | 86.63 | 135 | 0.9728, 0.676, 0.7551, 0.2222, 0.5522, 0.9513, 0.9716, 0.9203, 0.9645, 0.8113 |
| cg00026186 | float32 | 875 | 86.63 | 133 | 0.0, 0.0109, 0.273, 0.4627, 0.0184, 0.5261, 0.0111, 0.009, 0.0138, 0.0154 |
| cg00140085 | float32 | 875 | 86.63 | 135 | 0.0526, 0.1932, 0.3283, 0.0339, 0.2966, 0.1814, 0.0344, 0.0497, 0.0473, 0.3622 |
| cg00427681 | float32 | 875 | 86.63 | 135 | 0.3722, 0.2607, 0.39, 0.2408, 0.3652, 0.5981, 0.133, 0.1894, 0.5275, 0.103 |
| cg00666173 | float32 | 875 | 86.63 | 135 | 0.0429, 0.1585, 0.5348, 0.074, 0.5412, 0.0402, 0.0639, 0.0501, 0.0264, 0.575 |
| cg00668426 | float32 | 875 | 86.63 | 135 | 0.0445, 0.4449, 0.3536, 0.0618, 0.4708, 0.0884, 0.0926, 0.0688, 0.0561, 0.162 |
| cg00685925 | float32 | 875 | 86.63 | 135 | 0.0584, 0.5042, 0.4213, 0.0854, 0.4562, 0.0633, 0.0815, 0.0954, 0.0569, 0.3699 |
| cg00739467 | float32 | 875 | 86.63 | 135 | 0.12, 0.2907, 0.5114, 0.1131, 0.2985, 0.1038, 0.0839, 0.0627, 0.0505, 0.4478 |
| cg00824273 | float32 | 875 | 86.63 | 135 | 0.8375, 0.7765, 0.517, 0.7657, 0.6258, 0.772, 0.8277, 0.7524, 0.8493, 0.5876 |
| cg00907920 | float32 | 875 | 86.63 | 135 | 0.9595, 0.9638, 0.9581, 0.9536, 0.9597, 0.9702, 0.975, 0.9519, 0.9402, 0.925 |
| cg00968771 | float32 | 875 | 86.63 | 135 | 0.1692, 0.6216, 0.4776, 0.2396, 0.5891, 0.1686, 0.1731, 0.1491, 0.1347, 0.2866 |
| cg00996177 | float32 | 875 | 86.63 | 135 | 0.0996, 0.2798, 0.4186, 0.0869, 0.498, 0.0706, 0.0676, 0.1453, 0.0522, 0.4955 |
| cg01055931 | float32 | 875 | 86.63 | 135 | 0.8824, 0.9714, 0.6739, 0.9108, 0.8286, 0.8953, 0.9282, 0.8776, 0.8802, 0.5947 |
| cg01120006 | float32 | 875 | 86.63 | 135 | 0.0538, 0.5322, 0.4154, 0.1052, 0.2954, 0.0943, 0.0505, 0.0897, 0.0404, 0.1397 |
| cg01120894 | float32 | 875 | 86.63 | 135 | 0.031, 0.3379, 0.4888, 0.0553, 0.4666, 0.0911, 0.0221, 0.0361, 0.0209, 0.5262 |
| cg01215761 | float32 | 875 | 86.63 | 135 | 0.0484, 0.1585, 0.3213, 0.036, 0.3334, 0.0412, 0.04, 0.0325, 0.0185, 0.3441 |
| cg01364818 | float32 | 875 | 86.63 | 135 | 0.0467, 0.4957, 0.4549, 0.0547, 0.4167, 0.05, 0.0489, 0.0597, 0.0175, 0.219 |
| cg01370077 | float32 | 875 | 86.63 | 135 | 0.0153, 0.3196, 0.5191, 0.0082, 0.556, 0.0291, 0.0, 0.0174, 0.0171, 0.4967 |
| cg01397290 | float32 | 875 | 86.63 | 135 | 0.0258, 0.0566, 0.4427, 0.0217, 0.1757, 0.0221, 0.0015, 0.0139, 0.0106, 0.3513 |
| cg01411845 | float32 | 875 | 86.63 | 135 | 0.0903, 0.0336, 0.0914, 0.0532, 0.0861, 0.0736, 0.0614, 0.0817, 0.0606, 0.0897 |
| cg01757402 | float32 | 875 | 86.63 | 135 | 0.0619, 0.0453, 0.2219, 0.0531, 0.2854, 0.1078, 0.0354, 0.0701, 0.1302, 0.1087 |
| cg01761453 | float32 | 875 | 86.63 | 135 | 0.8488, 0.7614, 0.5236, 0.4139, 0.548, 0.8021, 0.8541, 0.7127, 0.7494, 0.2228 |
| cg01814235 | float32 | 875 | 86.63 | 135 | 0.6564, 0.5429, 0.7136, 0.8794, 0.6924, 0.9172, 0.9238, 0.5742, 0.9007, 0.6168 |
| cg01850541 | float32 | 875 | 86.63 | 135 | 0.0666, 0.0177, 0.3765, 0.0809, 0.2356, 0.0502, 0.0634, 0.0762, 0.018, 0.1515 |
| cg01915804 | float32 | 875 | 86.63 | 135 | 0.001, 0.6331, 0.4847, 0.0158, 0.4523, 0.0315, 0.0459, 0.0628, 0.0167, 0.2907 |
| cg01992935 | float32 | 875 | 86.63 | 135 | 0.1409, 0.0912, 0.516, 0.1106, 0.6185, 0.0562, 0.2046, 0.1407, 0.02, 0.6156 |
| cg02004156 | float32 | 875 | 86.63 | 135 | 0.0664, 0.0669, 0.3701, 0.0569, 0.4705, 0.0829, 0.0971, 0.0747, 0.0635, 0.2104 |
| cg02062238 | float32 | 875 | 86.63 | 135 | 0.0303, 0.4837, 0.3803, 0.0135, 0.1862, 0.0425, 0.0475, 0.0199, 0.0167, 0.1709 |
| cg02064569 | float32 | 875 | 86.63 | 135 | 0.5979, 0.6305, 0.7582, 0.7178, 0.6874, 0.8711, 0.7698, 0.3695, 0.8688, 0.3595 |
| cg02151779 | float32 | 875 | 86.63 | 135 | 0.7581, 0.507, 0.4403, 0.8828, 0.6882, 0.7658, 0.0544, 0.2479, 0.8034, 0.4132 |
| cg02223323 | float32 | 875 | 86.63 | 135 | 0.0638, 0.1705, 0.2718, 0.0657, 0.2998, 0.0674, 0.0446, 0.0741, 0.0584, 0.4522 |
| cg02276461 | float32 | 875 | 86.63 | 135 | 0.6954, 0.334, 0.4908, 0.1332, 0.581, 0.1305, 0.1218, 0.1852, 0.0915, 0.53 |
| cg02337670 | float32 | 875 | 86.63 | 135 | 0.0153, 0.1924, 0.4644, 0.0207, 0.4616, 0.0372, 0.0136, 0.042, 0.0533, 0.4132 |
| cg02393514 | float32 | 875 | 86.63 | 135 | 0.2007, 0.1283, 0.2558, 0.3639, 0.1269, 0.2395, 0.1084, 0.1094, 0.2593, 0.1565 |
| cg02533866 | float32 | 875 | 86.63 | 135 | 0.0285, 0.2693, 0.4076, 0.019, 0.2296, 0.0339, 0.0341, 0.0363, 0.0256, 0.3648 |
| cg02540826 | float32 | 875 | 86.63 | 135 | 0.0654, 0.5796, 0.4458, 0.0582, 0.5397, 0.0501, 0.0401, 0.0956, 0.0472, 0.4804 |
| cg02714202 | float32 | 875 | 86.63 | 135 | 0.1048, 0.557, 0.3692, 0.1294, 0.4078, 0.1407, 0.1016, 0.1112, 0.1008, 0.1917 |
| cg02772106 | float32 | 875 | 86.63 | 135 | 0.5021, 0.1381, 0.5266, 0.1541, 0.74, 0.2126, 0.0919, 0.1948, 0.094, 0.2668 |
| cg02817946 | float32 | 875 | 86.63 | 135 | 0.1275, 0.1282, 0.1244, 0.1579, 0.1591, 0.1885, 0.1518, 0.1771, 0.0966, 0.0891 |
| cg02909397 | float32 | 875 | 86.63 | 135 | 0.0809, 0.1437, 0.3132, 0.0263, 0.3004, 0.0463, 0.1066, 0.0702, 0.0201, 0.3177 |
| cg02929371 | float32 | 875 | 86.63 | 135 | 0.0621, 0.071, 0.1557, 0.0425, 0.0938, 0.0349, 0.0477, 0.0491, 0.0455, 0.0272 |
| cg02936290 | float32 | 875 | 86.63 | 135 | 0.2289, 0.3373, 0.4779, 0.2905, 0.4418, 0.3312, 0.3745, 0.3002, 0.162, 0.4162 |
| cg02971392 | float32 | 875 | 86.63 | 135 | 0.9461, 0.9759, 0.9136, 0.9472, 0.9154, 0.9393, 0.9452, 0.9579, 0.9641, 0.6748 |
| cg02997061 | float32 | 875 | 86.63 | 135 | 0.0702, 0.0692, 0.3113, 0.1194, 0.1006, 0.1064, 0.0971, 0.1005, 0.0816, 0.1089 |
| cg03055372 | float32 | 875 | 86.63 | 135 | 0.0575, 0.4032, 0.3593, 0.1059, 0.1438, 0.1837, 0.0909, 0.072, 0.0778, 0.1036 |
| cg03140487 | float32 | 875 | 86.63 | 135 | 0.1625, 0.1572, 0.2792, 0.5698, 0.3529, 0.7493, 0.1862, 0.201, 0.788, 0.242 |
| cg03323437 | float32 | 875 | 86.63 | 135 | 0.073, 0.4185, 0.4961, 0.078, 0.5399, 0.1835, 0.1143, 0.1386, 0.0707, 0.3376 |

(898,859 more rows not shown)

</details>

### Target distribution

<details>
<summary>Show the table (41 rows)</summary>

| who_entity | count | pct |
|---|---|---|
| Pilocytic astrocytoma | 259 | 25.64 |
| Medulloblastoma, non-WNT/non-SHH | 126 | 12.48 |
| Ependymoma | 93 | 9.21 |
| Ganglioglioma | 67 | 6.63 |
| Glioblastoma | 62 | 6.14 |
| Medulloblastoma, SHH-activated | 36 | 3.56 |
| Anaplastic astrocytoma | 35 | 3.47 |
| Diffuse midline glioma, H3 K27-altered | 35 | 3.47 |
| Medulloblastoma, WNT-activated | 20 | 1.98 |
| Dysembryoplastic neuroepithelial tumor | 19 | 1.88 |
| Embryonal tumor with multilayered rosettes | 19 | 1.88 |
| Atypical teratoid/rhabdoid tumor | 17 | 1.68 |
| Pleomorphic xanthoastrocytoma | 15 | 1.49 |
| Adamantinomatous craniopharyngioma | 13 | 1.29 |
| Atypical choroid plexus papilloma | 13 | 1.29 |
| Ependymoma, ZFTA fusion-positive | 13 | 1.29 |
| Non-neoplastic tissue | 13 | 1.29 |
| Schwannoma | 13 | 1.29 |
| Anaplastic pilocytic astrocytoma | 11 | 1.09 |
| Germinoma | 11 | 1.09 |
| Myxopapillary ependymoma (MPE) | 11 | 1.09 |
| Pineoblastoma | 11 | 1.09 |
| Meningioma, WHO grade I | 9 | 0.89 |
| Atypical meningioma, WHO grade II | 8 | 0.79 |
| CNS sarcoma | 7 | 0.69 |
| Choroid plexus papilloma | 7 | 0.69 |
| Low-grade astrocytoma, NOS | 7 | 0.69 |
| Anaplastic astrocytoma, IDH-mutated | 6 | 0.59 |
| CNS Neuroblastoma | 6 | 0.59 |
| Diffuse astrocytoma | 6 | 0.59 |
| CNS tumor with BCOR internal tandem duplication | 5 | 0.5 |
| Desmoplastic infantile ganglioglioma/astrocytoma | 5 | 0.5 |
| Rosette-forming glioneuronal tumor (RGNT) | 5 | 0.5 |
| CNS Ewing family tumor | 4 | 0.4 |
| Glioblastoma, IDH-mutated | 4 | 0.4 |
| Medulloblastoma, NOS | 4 | 0.4 |
| Anaplastic oligodendroglioma | 3 | 0.3 |
| Astroblastoma | 3 | 0.3 |
| Chordoma | 3 | 0.3 |
| Germ cell tumor | 3 | 0.3 |
| Subependymal giant cell astrocytoma | 3 | 0.3 |

</details>

### Numeric features

<details>
<summary>Show the table (898,918 rows)</summary>

| index | count | mean | std | min | max |
|---|---|---|---|---|---|
| cg18478105 | 1010 | 0.0455418 | 0.0232934 | 0.00549905 | 0.272221 |
| cg09835024 | 1010 | 0.0432819 | 0.0433885 | 0 | 0.494398 |
| cg14361672 | 1010 | 0.70689 | 0.150449 | 0.058195 | 0.939893 |
| cg01763666 | 1010 | 0.856194 | 0.0909671 | 0.178664 | 0.960516 |
| cg12950382 | 1010 | 0.887629 | 0.0740864 | 0.115604 | 0.989684 |
| cg02115394 | 1010 | 0.0900211 | 0.0283911 | 0.0173682 | 0.311554 |
| cg25813447 | 1010 | 0.153423 | 0.169965 | 0 | 0.804383 |
| cg07779434 | 1010 | 0.160814 | 0.143105 | 0.0101482 | 0.538333 |
| cg13417420 | 1010 | 0.125622 | 0.195361 | 0 | 0.914441 |
| cg12480843 | 1010 | 0.0475737 | 0.0399112 | 0 | 0.221464 |
| cg26724186 | 1010 | 0.923147 | 0.0347332 | 0.425473 | 0.977116 |
| cg24133276 | 1010 | 0.0746445 | 0.0303833 | 0.0205864 | 0.272504 |
| cg00617867 | 1010 | 0.889365 | 0.0834172 | 0.283182 | 0.991676 |
| cg13773083 | 1010 | 0.285656 | 0.080687 | 0.134715 | 0.876979 |
| cg17236668 | 1010 | 0.899396 | 0.0724753 | 0.335101 | 0.98641 |
| cg19607165 | 1010 | 0.199891 | 0.159612 | 0.033908 | 0.881057 |
| cg11073926 | 1010 | 0.16998 | 0.038807 | 0.060633 | 0.427988 |
| cg08770523 | 1010 | 0.0161927 | 0.0354046 | 0 | 0.720747 |
| cg08795713 | 875 | 0.840805 | 0.154051 | 0.171039 | 0.973256 |
| cg24040570 | 1010 | 0.0220663 | 0.0128702 | 0 | 0.123915 |
| cg24652288 | 875 | 0.714121 | 0.0966607 | 0.176037 | 0.898465 |
| cg15998406 | 1010 | 0.264087 | 0.16861 | 0.00977019 | 0.982279 |
| cg11890956 | 1010 | 0.0213432 | 0.0150762 | 0 | 0.157214 |
| cg09387925 | 875 | 0.0191684 | 0.0105953 | 0 | 0.0683805 |
| cg01675618 | 875 | 0.0345914 | 0.0169872 | 0 | 0.134061 |
| cg11947782 | 1010 | 0.931469 | 0.0834269 | 0.3481 | 0.994683 |
| cg11945228 | 1010 | 0.0225032 | 0.017845 | 0 | 0.177466 |
| cg14361409 | 1010 | 0.0387889 | 0.0725963 | 0 | 0.673981 |
| cg00376553 | 1010 | 0.487642 | 0.209098 | 0 | 0.925922 |
| cg12898275 | 1010 | 0.026001 | 0.0331158 | 0 | 0.804151 |
| cg21650422 | 1010 | 0.0113805 | 0.00723357 | 0 | 0.077538 |
| cg19453472 | 1010 | 0.82812 | 0.156799 | 0 | 0.979087 |
| cg24176744 | 1010 | 0.0167587 | 0.0121733 | 0 | 0.143857 |
| cg08360726 | 1010 | 0.209752 | 0.231297 | 0.00586264 | 0.904597 |
| cg00072839 | 1010 | 0.0552607 | 0.0703163 | 0 | 0.790112 |
| cg07469408 | 1010 | 0.0290915 | 0.0200911 | 0 | 0.413641 |
| cg08730728 | 1010 | 0.0315739 | 0.0225349 | 0 | 0.44032 |
| cg05738196 | 1010 | 0.0197185 | 0.0576096 | 0 | 0.848962 |
| cg25261995 | 875 | 0.0364131 | 0.0160874 | 0 | 0.141404 |
| cg22782271 | 1010 | 0.0831924 | 0.0272389 | 0.023085 | 0.355316 |
| cg26846647 | 1010 | 0.02805 | 0.0247766 | 0 | 0.13149 |
| cg25294651 | 1010 | 0.710774 | 0.0491699 | 0.408581 | 0.827565 |
| cg24568647 | 1010 | 0.0946624 | 0.0380628 | 0.0177554 | 0.553545 |
| cg01415275 | 1010 | 0.0223244 | 0.0149998 | 0 | 0.173218 |
| cg00172270 | 1010 | 0.0167711 | 0.00974045 | 0 | 0.0855603 |
| cg27548741 | 1010 | 0.892414 | 0.0746832 | 0.388677 | 0.976978 |
| cg09659208 | 1010 | 0.944764 | 0.0589071 | 0.139373 | 0.995061 |
| cg19568003 | 1010 | 0.672155 | 0.112807 | 0.209641 | 0.876393 |
| cg11385013 | 1010 | 0.105368 | 0.0460216 | 0.0266014 | 0.512216 |
| cg14324440 | 875 | 0.0104112 | 0.00905481 | 0 | 0.0943187 |
| cg11564042 | 1010 | 0.17204 | 0.0371515 | 0.0465106 | 0.64158 |
| cg09955683 | 1010 | 0.0784304 | 0.0335363 | 0.0147749 | 0.313274 |
| cg15972572 | 1010 | 0.832064 | 0.173794 | 0.0411274 | 0.9727 |
| cg14482569 | 1010 | 0.71825 | 0.202105 | 0.0654592 | 0.981643 |
| cg11780785 | 875 | 0.516845 | 0.268972 | 0.0439492 | 0.950336 |
| cg15347924 | 1010 | 0.88281 | 0.0758689 | 0.157152 | 0.985004 |
| cg03970319 | 1010 | 0.0827777 | 0.079664 | 0.00280554 | 0.889829 |
| cg16692836 | 875 | 0.0820013 | 0.0263208 | 0.0281915 | 0.244368 |
| cg17505155 | 1010 | 0.364732 | 0.16991 | 0.0578917 | 0.836997 |
| cg15034345 | 1010 | 0.0660527 | 0.0385779 | 0.0131428 | 0.800922 |

(898,858 more rows not shown)

</details>

### Categorical features

| column | rank | value | count | pct |
|---|---|---|---|---|
| who_entity | 1 | Pilocytic astrocytoma | 259 | 25.64 |
| who_entity | 2 | Medulloblastoma, non-WNT/non-SHH | 126 | 12.48 |
| who_entity | 3 | Ependymoma | 93 | 9.21 |
| who_entity | 4 | Ganglioglioma | 67 | 6.63 |
| who_entity | 5 | Glioblastoma | 62 | 6.14 |

## Build

Not built yet. `dataset build` saves the container to the warehouse and records its UUID, checksum and provenance here.
