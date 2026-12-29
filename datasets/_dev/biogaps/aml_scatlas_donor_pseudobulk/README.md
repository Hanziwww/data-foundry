---
report_format: data-foundry-report-v2
unique_name: aml_scatlas_donor_pseudobulk
container_format: 2
checksum: v2:54a65c9aaa941769aef52acea8edb0c0cb1ecee7931984bc797d8ee14b25b452
build: null
build_stale: false
data:
  n_rows: 96
  n_features: 19656
  dtypes:
    category: 2
    float32: 19642
    float64: 14
  n_test_dataset_rows: null
task:
  target: eln_adverse_vs_favourable_binary
  problem_type: binary_classification
  metric: roc_auc
  metric_origin: fallback
  scoring_columns: null
  split_regime: grouped_non_iid
  stratify_on: eln_adverse_vs_favourable_binary
  time_on: null
  group_on: study
  group_labels: per_sample
  group_time_on: null
  grouping:
    prediction_unit: row
    aggregation: null
    context: none
    n_groups: 7
    test_groups_per_fold:
      min: 1
      max: 1
splits:
  n_repeats: 1
  n_folds: 7
  random_state: 4267
  time_horizon: null
  time_horizon_unit: null
  time_gap: null
  time_gap_unit: null
  reason: 'Leave-one-study-out grouped CV across the 7 multi-class AML studies (`n=96`:
    50 adverse / 46 favourable),

    leaf `L-PLACE.groups`. Retaining only studies with both ELN classes eliminates
    7 single-class studies

    (17 rows, including 0 adverse / 9 favourable `10x 3'' v2` `jiang_2020`), guaranteeing
    valid ROC AUC in every held-out study fold.'
  n_train:
    min: 63
    max: 92
  n_test:
    min: 4
    max: 33
bundle_checks:
  ok: true
  errors: []
  warnings: []
  infos: []
  accepted:
    dataset_duplicate_columns: 8 rare singleton/doubleton Ensembl gene pairs share
      identical minimal UMI detection across 1-2 of 96 donors; all are distinct Ensembl
      genes retained under CLEAN-22.
    groups_test_groups_few: '7 clinical AML studies are every constituent study in
      AML scAtlas containing both ELN adverse and favourable patients. `probe group`
      confirms strong cross-study transfer (2,000-gene random sample: Linear ROC AUC
      0.794, RF 0.744, LightGBM 0.716; full-gene Stage-B Linear 0.959 vs shuffled
      0.495).'
    groups_largest_share_high: The largest study (`lasry_2022`, n=33/96 = 34.4%, 22
      adverse / 11 favourable) is a real published AML single-cell cohort, not a catch-all
      value.
    splits_test_minority_few: 'Under leave-one-study-out across 7 real clinical studies,
      individual smaller studies contain 1-8 minority patients (`n=96` overall: 50
      adverse / 46 favourable, clearing BIO-TP5 Tier 1 N_min>=15). Multi-family models
      beat dummy on 100% of splits (`probe task` Linear 0.872; Stage-B Linear 0.959).'
decisions:
- Switched target to clinical `eln_adverse_vs_favourable_binary` across 7 mixed-class
  studies (n=96) with study LOGO
---

# aml_scatlas_donor_pseudobulk

> Generated from [`dataset.py`](dataset.py) by `dataset check` (or `build`). Do not edit this page: change `dataset.py` and re-run the check.

Binary classification of `eln_adverse_vs_favourable_binary`, scored with `roc_auc` on grouped splits by `study`. 96 rows and 19,656 features. Source: Other (2025).

Not built yet. The current definition gives checksum `v2:54a65c9aaa941769aef52acea8edb0c0cb1ecee7931984bc797d8ee14b25b452`.

## In brief

**Question.** Does a newly diagnosed AML patient belong to the ELN adverse-risk group rather than ELN favourable-risk based on bone marrow scRNA-seq pseudobulk?

**Use case.** A hematology oncology team evaluates bone-marrow single-cell transcriptional risk signatures to stratify AML patients into ELN adverse vs favourable risk across unseen clinical centers to guide treatment intensity.

**One row.** One AML patient's bone marrow scRNA-seq pseudobulk profile with known ELN adverse or favourable risk from a multi-class study (96 unique AML patients across 7 mixed-class studies; one row per patient).

**Predicted.** Whether the AML patient is classified as ELN adverse risk ("Yes") vs ELN favourable risk ("No").

**Known at prediction time.** Per-donor log1p-CPM normalized pseudobulk expression across active Ensembl genes (`pb_ENSG*`) and 14 bone marrow cell-type proportions (`comp_*`).

**What the test data stands for.** Leave-one-study-out grouped CV across all 7 clinical AML studies containing both ELN adverse and favourable patients, ensuring every held-out study evaluates unseen-center transfer on both classes.

**Our changes to the source.** We target `eln_adverse_vs_favourable_binary` on the 7 studies containing both classes (n=96: 50 adverse / 46 favourable, dropping 17 rows from 7 single-class studies including `10x 3' v2`-confounded `jiang_2020`), apply per-donor log1p(CPM) normalization, drop secondary targets and `shortcut_meta_*`, and decode to No/Yes.

> **Use case fit: approximate (a stand-in with a known gap).** Clinically, ELN risk is assigned by cytogenetics and targeted DNA sequencing rather than scRNA alone; restricting to the 7 mixed-class studies drops single-class cohorts (including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`), leaving `n=96` across 7 studies with residual assay heterogeneity.

## Files in this folder

| file | what it is |
|---|---|
| [`dataset.py`](dataset.py) | The definition, and the only file edited by hand: metadata, reading and cleaning the raw files, feature types and splits. |
| [`README.md`](README.md) | This page, generated by `dataset check` and `dataset build`. |

- The curation record, with the triage decision, its sources and the review: [`curation/records/aml_scatlas_donor_pseudobulk.md`](../../../../curation/records/aml_scatlas_donor_pseudobulk.md)
- The original source: <https://doi.org/10.7554/eLife.104978>
- A copy (CZ CELLxGENE Discover AML scAtlas (via BioGAPs SC2_AML_SCATLAS)): <https://datasets.cellxgene.cziscience.com/be1f3ced-6b8f-47b0-a3e2-7edc8d466abd.h5ad>
- The collection this folder belongs to: [`biogaps/CHANGELOG.md`](../CHANGELOG.md)

## Rebuild

`dataset.py` reads its raw files from `local-data-warehouse/aml_scatlas_donor_pseudobulk/`. To get them:

```text
CZ CELLxGENE Discover AML scAtlas donor-level pseudobulk curated as BioGAPs `SC2_AML_SCATLAS`.
Link locally via `_biogaps_utils.ensure_warehouse_link("aml_scatlas_donor_pseudobulk", "SC2_AML_SCATLAS")`.
```

Then, from the repository root:

```bash
.venv/bin/python -m data_foundry.curation.cli dataset check datasets/_dev/biogaps/aml_scatlas_donor_pseudobulk   # pipeline and checks, no UUID; rewrites this page
.venv/bin/python -m data_foundry.curation.cli dataset build datasets/_dev/biogaps/aml_scatlas_donor_pseudobulk   # also saves the container and records its UUID
```

Only curators run `build`, when the dataset ships.

## Dataset and task

| field | value |
|---|---|
| source | Other: https://doi.org/10.7554/eLife.104978 |
| year | 2025 |
| domain | medical & healthcare |
| license | CC BY 4.0 (CZ CELLxGENE Discover) |
| data_tags | Non-IID, Grouped, UnseenGroup |
| reference | whittle2025amlscatlas |
| copy: CZ CELLxGENE Discover AML scAtlas (via BioGAPs SC2_AML_SCATLAS) | Other (2025): https://datasets.cellxgene.cziscience.com/be1f3ced-6b8f-47b0-a3e2-7edc8d466abd.h5ad; license: CC BY 4.0 |
| rows x columns | 96 x 19,658 |
| task.target | eln_adverse_vs_favourable_binary |
| task.problem_type | binary_classification |
| task.metric | roc_auc |
| task.split_regime | grouped_non_iid |
| task.stratify_on | eln_adverse_vs_favourable_binary |
| task.group_on | study |
| task.group_labels | per_sample |

**Metric**

| field | value |
|---|---|
| name | `roc_auc` (standard; takes proba; higher is better) |
| origin | fallback: the default for the problem type: the source defines no metric the task would use in practice |
| definition | area under the ROC curve |
| reason | The AML scAtlas eLife publication does not define a single competition metric for ELN risk prediction; ROC AUC is the binary fallback. |

<details>
<summary>Feature types: 2 categorical, 0 string, 0 datetime</summary>

- categorical (2): `study`, `eln_adverse_vs_favourable_binary`
- string (0): none
- datetime (0): none

</details>

<details>
<summary>BibTeX</summary>

```bibtex
@article{whittle2025amlscatlas,
  title={Single-cell atlas of AML reveals age-related gene regulatory networks in t(8;21) AML},
  author={Whittle, J and others},
  journal={eLife},
  year={2025},
  doi={10.7554/eLife.104978}
}
```

</details>

## Sample rows

The first 5 of 96 rows of the final frame (random rows: the frame is shuffled); 12 of 19,658 columns, the target first. Cells are cut at 40 characters.

| eln_adverse_vs_favourable_binary | comp_B_cell | comp_T_cell | comp_common_myeloid_progenitor | comp_conventional_dendritic_cell | comp_erythroid_lineage_cell | comp_granulocyte_monocyte_progenitor_ce… | comp_hematopoietic_stem_cell | comp_megakaryocyte_erythroid_progenitor… | comp_monocyte | comp_natural_killer_cell | comp_plasma_cell |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Yes | 0.000191461 | 0.00325483 | 0.0183802 | 0.0254643 | 0.0423128 | 0.00229753 | 0.57668 | 0.201608 | 0.000191461 | 0.125215 | 0 |
| No | 0.181853 | 0.263058 | 0.0308807 | 0.000381243 | 0.00114373 | 0.00381243 | 0.0148685 | 0.0121998 | 0.0884483 | 0.402974 | 0 |
| Yes | 0.0162602 | 0.0380278 | 0.0233412 | 0.181484 | 0.000786782 | 0.0600577 | 0.500131 | 0.0013113 | 0.0857592 | 0.0104904 | 0.000262261 |
| No | 0.0229471 | 0.125534 | 0.00922385 | 0.000449944 | 0.00134983 | 0.0193476 | 0.0371204 | 0.0683915 | 0.697863 | 0.0116985 | 0.000449944 |
| Yes | 0 | 0.101266 | 0.0379747 | 0 | 0.0126582 | 0 | 0.835443 | 0.0126582 | 0 | 0 | 0 |

## Curation notes

We start from BioGAPs Tier-A `SC2_AML_SCATLAS` (`207` bone marrow donors x `21,614` columns across 20 studies).

- Target choice & mixed-study filtering (`LEAK-14`/`LEAK-15` fix): BioGAPs's default `disease_binary` (159 AML vs
  48 normal) is severely confounded by study and assay (36/48 = 75% of controls sit in 4 healthy-only studies,
  12 studies are 100% AML, and `10x 5'`/`Smart-seq2`/`SORT-seq` are 100% AML). Switching to the shipped clinical
  risk target `eln_adverse_vs_favourable_binary` yields `113` AML patients (`54` adverse / `59` favourable across
  14 studies, dropping 48 healthy and 46 intermediate/unclassified AML donors). Seven of those 14 studies (`17`
  donors, including `jiang_2020` with `0` adverse / `9` favourable on `10x 3' v2`) are 100% single-class;
  restricting to the `7` studies containing both ELN classes yields `n=96` (`50` adverse / `46` favourable) for
  clean leave-one-study-out transfer.
- Features: active `pb_ENSG*` transformed via strictly per-donor row-wise `log1p(CPM)` (removing raw-UMI
  library-size differences) + `14` `comp_*` bone marrow proportions (`LEAK-27` note).
- Dropped: all `shortcut_meta_*` covariates (keeping `study` solely as the group key), `n_cells_donor`,
  `age_group_cohort`, `disease_status`, `disease_binary`, `disease_severity`, IDs, and zero-variance genes.
- Time basis: UnseenGroup: the use case transfers AML molecular risk stratification to patients profiled at unseen clinical studies, not to a later calendar period; individual sample dates are not shipped.

## Splits

Leave one group out: one repeat of 7 folds, fold i testing the i-th group of `study` (beneyto-calabuig-2023, lasry_2022, mumme_2023, naldini_2023, van_galen_2019, velten_2021, zhang_2023) and training on all the others.

Leave-one-study-out grouped CV across the 7 multi-class AML studies (`n=96`: 50 adverse / 46 favourable),
leaf `L-PLACE.groups`. Retaining only studies with both ELN classes eliminates 7 single-class studies
(17 rows, including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`), guaranteeing valid ROC AUC in every held-out study fold.

1 repeat(s) x 7 fold(s) with seed 4267; train 63 to 92 rows, test 4 to 33 rows.

A score counts only from a model fitted on each split's training rows: every row ships with its label, so a model fitted once on all rows has seen the test rows it is scored on.

| repeat | fold | n_train | n_test |
|---|---|---|---|
| 0 | 0 | 80 | 16 |
| 0 | 1 | 63 | 33 |
| 0 | 2 | 82 | 14 |
| 0 | 3 | 88 | 8 |
| 0 | 4 | 86 | 10 |
| 0 | 5 | 92 | 4 |
| 0 | 6 | 85 | 11 |

## Group structure

One group is a published constituent AML study (`shortcut_meta_study`, 7 studies containing both ELN
adverse and ELN favourable donors: 4 to 33 patients per study). Whole studies are held out via
leave-one-study-out CV so every test fold evaluates unseen-center generalization across both classes.

| field | value |
|---|---|
| group column | `study` |
| labels | per_sample |
| order inside a group | none |
| prediction unit | row |
| known about a group when predicting | none |

| statistic | value |
|---|---|
| groups | 7 |
| rows per group (min / median / max) | 4 / 11.0 / 33 |
| largest group | 34.4% of the rows |
| test groups per fold | 1 |
| groups of two or more rows with a single label | 0.0% |
| nearest neighbour in the same group | 77.1% of the rows (chance: 19.1%) |
| label variance explained by the group | 0.12 (shuffled groups: 0.01) |

The nearest neighbour is computed on the standardised numeric features of a sample of up to 20,000 rows; chance is the share expected if the groups were unrelated to the features. The model-based diagnostics run with `data-foundry probe group`.

## Decisions

### 1. Switched target to clinical `eln_adverse_vs_favourable_binary` across 7 mixed-class studies (n=96) with study LOGO

Default `disease_binary` has 75% of controls (36/48) in 4 healthy-only studies (`LEAK-14`/`15`). Of the 113 AML patients with ELN adverse/favourable labels across 14 studies, 7 studies (17 donors, including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`) are single-class; retaining the 7 mixed-class studies (`n=96`: 50 adverse / 46 favourable) enables leak-free leave-one-study-out transfer with valid ROC AUC in every fold.

| shortcut_meta_study | rows | adverse | favourable | kept_in_logo |
|---|---|---|---|---|
| beneyto-calabuig-2023 | 16 | 8 | 8 | True |
| jiang_2020 | 9 | 0 | 9 | False |
| johnston_2020 | 1 | 1 | 0 | False |
| lasry_2022 | 33 | 22 | 11 | True |
| li_2022 | 1 | 1 | 0 | False |
| mumme_2023 | 14 | 7 | 7 | True |
| naldini_2023 | 8 | 3 | 5 | True |
| pei_2020 | 1 | 1 | 0 | False |
| petti_2019 | 1 | 1 | 0 | False |
| stetson_2021 | 2 | 0 | 2 | False |
| van_galen_2019 | 10 | 7 | 3 | True |
| velten_2021 | 4 | 1 | 3 | True |
| zhai_2022 | 2 | 0 | 2 | False |
| zhang_2023 | 11 | 2 | 9 | True |

## Bundle checks

0 error(s), 0 warning(s), 0 info (29 checks run, plus the dataset's own checks).


Accepted on purpose:

- `dataset_duplicate_columns`: 8 rare singleton/doubleton Ensembl gene pairs share identical minimal UMI detection across 1-2 of 96 donors; all are distinct Ensembl genes retained under CLEAN-22.
- `groups_test_groups_few`: 7 clinical AML studies are every constituent study in AML scAtlas containing both ELN adverse and favourable patients. `probe group` confirms strong cross-study transfer (2,000-gene random sample: Linear ROC AUC 0.794, RF 0.744, LightGBM 0.716; full-gene Stage-B Linear 0.959 vs shuffled 0.495).
- `groups_largest_share_high`: The largest study (`lasry_2022`, n=33/96 = 34.4%, 22 adverse / 11 favourable) is a real published AML single-cell cohort, not a catch-all value.
- `splits_test_minority_few`: Under leave-one-study-out across 7 real clinical studies, individual smaller studies contain 1-8 minority patients (`n=96` overall: 50 adverse / 46 favourable, clearing BIO-TP5 Tier 1 N_min>=15). Multi-family models beat dummy on 100% of splits (`probe task` Linear 0.872; Stage-B Linear 0.959).

## Data checks

### Feature summary

<details>
<summary>Show the table (19,658 rows)</summary>

| index | dtype | n_missing | pct_missing | n_unique | examples |
|---|---|---|---|---|---|
| eln_adverse_vs_favourable_binary | category | 0 | 0 | 2 | Yes, No |
| study | category | 0 | 0 | 7 | lasry_2022, beneyto-calabuig-2023, mumme_2023, zhang_2023, van_galen_2019, nald… |
| pb_ENSG00000121410 | float32 | 0 | 0 | 96 | 3.8569, 3.3314, 3.5074, 3.7238, 4.422, 3.6607, 3.679, 3.6287, 2.7667, 3.9307 |
| pb_ENSG00000268895 | float32 | 0 | 0 | 93 | 0.0, 1.2097, 1.6823, 0.9204, 1.7192, 1.9954, 1.5883, 0.5405, 1.6758, 1.324 |
| pb_ENSG00000148584 | float32 | 0 | 0 | 18 | 0.0, 0.3587, 0.8775, 0.0181, 0.0426, 0.3553, 0.0383, 0.0094, 0.0106, 0.0163 |
| pb_ENSG00000175899 | float32 | 0 | 0 | 90 | 0.0, 0.6542, 2.4322, 1.8553, 0.4884, 1.1403, 1.081, 0.398, 0.1509, 0.5957 |
| pb_ENSG00000245105 | float32 | 0 | 0 | 92 | 0.0, 2.3886, 2.7113, 1.4688, 1.9797, 3.1992, 2.0014, 0.398, 0.2697, 0.8575 |
| pb_ENSG00000166535 | float32 | 0 | 0 | 55 | 0.0, 0.0994, 0.2665, 0.4991, 0.2412, 0.5116, 0.2401, 0.0252, 0.0552, 2.007 |
| pb_ENSG00000256661 | float32 | 0 | 0 | 24 | 0.0, 0.0343, 0.0269, 0.2401, 0.0808, 0.0094, 0.0733, 0.0673, 0.0383, 0.0211 |
| pb_ENSG00000256069 | float32 | 0 | 0 | 8 | 0.0, 0.6785, 0.7044, 1.2002, 0.6169, 0.208, 0.4671, 0.5979 |
| pb_ENSG00000128274 | float32 | 0 | 0 | 86 | 0.0, 0.9832, 1.1833, 0.2953, 0.0787, 0.3488, 0.6819, 4.0323, 2.6016, 1.0435 |
| pb_ENSG00000081760 | float32 | 0 | 0 | 95 | 0.0, 2.3156, 2.4142, 2.3193, 1.3513, 1.8173, 1.435, 1.3694, 2.2344, 2.2422 |
| pb_ENSG00000114771 | float32 | 0 | 0 | 14 | 0.0, 0.0557, 0.0269, 0.4765, 0.0215, 0.0978, 0.0106, 0.0671, 0.3101, 0.1309 |
| pb_ENSG00000109576 | float32 | 0 | 0 | 83 | 0.0, 0.8359, 0.097, 0.9204, 0.4884, 2.0612, 0.0531, 0.1895, 1.4866, 0.5593 |
| pb_ENSG00000103591 | float32 | 0 | 0 | 96 | 2.4521, 3.1699, 3.1404, 2.4253, 3.0711, 3.188, 3.056, 3.1354, 3.1555, 2.6791 |
| pb_ENSG00000115977 | float32 | 0 | 0 | 96 | 4.7329, 4.7017, 3.7451, 4.5906, 2.6886, 4.4571, 5.1111, 4.1445, 3.8211, 4.972 |
| pb_ENSG00000087884 | float32 | 0 | 0 | 96 | 3.7477, 1.8714, 3.168, 2.8517, 2.0612, 4.029, 2.7298, 3.3455, 3.0494, 2.6016 |
| pb_ENSG00000127837 | float32 | 0 | 0 | 96 | 3.6329, 2.8382, 4.0634, 3.3019, 3.0711, 3.9123, 3.3539, 3.7846, 3.7653, 2.9108 |
| pb_ENSG00000129673 | float32 | 0 | 0 | 66 | 0.0, 0.0835, 0.097, 0.3587, 0.1084, 0.0787, 0.1303, 0.398, 0.0321, 0.2401 |
| pb_ENSG00000131043 | float32 | 0 | 0 | 96 | 2.2913, 2.7181, 2.9565, 2.2302, 0.0, 2.4038, 2.2716, 2.8964, 2.3635, 2.6411 |
| pb_ENSG00000205002 | float32 | 0 | 0 | 64 | 0.0, 0.1305, 0.4768, 1.4933, 0.0557, 0.0787, 0.0672, 0.398, 0.2388, 0.0909 |
| pb_ENSG00000124608 | float32 | 0 | 0 | 96 | 1.7774, 2.6413, 2.6878, 1.5761, 2.0612, 2.3712, 1.6959, 2.4218, 1.5402, 1.7725 |
| pb_ENSG00000266967 | float32 | 0 | 0 | 96 | 2.5076, 3.6364, 3.4644, 2.4938, 2.0612, 3.442, 3.2435, 3.2554, 3.8468, 2.9399 |
| pb_ENSG00000157426 | float32 | 0 | 0 | 96 | 3.0718, 3.2944, 3.4196, 3.1667, 2.6886, 3.4964, 2.7522, 3.2741, 1.9863, 2.9255 |
| pb_ENSG00000149313 | float32 | 0 | 0 | 96 | 3.5275, 3.8634, 4.0217, 3.6814, 4.422, 4.0596, 3.385, 4.3722, 3.347, 3.111 |
| pb_ENSG00000008311 | float32 | 0 | 0 | 91 | 0.0, 0.8207, 1.887, 0.8764, 0.0557, 3.5632, 0.5979, 1.1271, 0.2445, 2.4018 |
| pb_ENSG00000215458 | float32 | 0 | 0 | 92 | 0.0, 0.286, 1.1436, 1.3642, 1.5399, 0.6977, 1.5298, 1.9954, 0.2316, 1.1542 |
| pb_ENSG00000181409 | float32 | 0 | 0 | 92 | 0.0, 0.6985, 0.6504, 0.2804, 1.2743, 2.0612, 1.301, 1.3304, 0.6819, 0.5018 |
| pb_ENSG00000281376 | float32 | 0 | 0 | 89 | 0.0, 0.1899, 0.3416, 1.2158, 0.2517, 0.2624, 0.1895, 1.773, 0.5499, 0.6521 |
| pb_ENSG00000183044 | float32 | 0 | 0 | 95 | 0.0, 2.0514, 2.634, 1.5173, 2.4354, 2.1076, 2.2276, 0.398, 1.0668, 2.1518 |
| pb_ENSG00000165029 | float32 | 0 | 0 | 96 | 1.9961, 3.4737, 2.9338, 1.3364, 5.1091, 2.416, 2.7161, 2.1202, 3.2546, 5.0722 |
| pb_ENSG00000154263 | float32 | 0 | 0 | 88 | 0.0, 0.2322, 0.538, 1.0028, 0.337, 0.5036, 0.68, 0.2054, 0.2401, 0.1842 |
| pb_ENSG00000251595 | float32 | 0 | 0 | 11 | 0.0, 2.3403, 2.1202, 0.6524, 2.0574, 2.7892, 2.4388, 1.52, 0.5489, 2.0845 |
| pb_ENSG00000144452 | float32 | 0 | 0 | 30 | 0.0, 0.0674, 0.7823, 0.0162, 0.2388, 0.1354, 0.0094, 1.5013, 0.0218, 0.0328 |
| pb_ENSG00000179869 | float32 | 0 | 0 | 81 | 0.0, 0.5492, 0.2665, 2.1333, 4.0539, 0.0531, 1.0836, 0.0321, 1.0435, 0.0653 |
| pb_ENSG00000238098 | float32 | 0 | 0 | 5 | 0.0, 0.3587, 1.463, 1.6787, 0.7478 |
| pb_ENSG00000107331 | float32 | 0 | 0 | 96 | 2.2425, 2.7576, 1.3914, 1.7089, 0.0, 3.1384, 1.6163, 1.6863, 0.6483, 1.8176 |
| pb_ENSG00000167972 | float32 | 0 | 0 | 93 | 0.0, 0.5887, 0.6504, 0.7317, 0.3771, 1.2398, 0.9283, 0.0631, 0.2401, 1.324 |
| pb_ENSG00000198691 | float32 | 0 | 0 | 20 | 0.0, 0.0531, 0.5309, 1.4811, 0.025, 0.0315, 0.1599, 0.0094, 0.0372, 0.0296 |
| pb_ENSG00000154265 | float32 | 0 | 0 | 96 | 1.5008, 3.3314, 2.7518, 1.7886, 4.0225, 2.7166, 2.4547, 0.0, 2.0862, 1.1542 |
| pb_ENSG00000154262 | float32 | 0 | 0 | 85 | 0.0, 0.2459, 0.538, 2.0396, 0.337, 0.3994, 1.081, 0.9028, 0.282, 0.7351 |
| pb_ENSG00000064687 | float32 | 0 | 0 | 96 | 2.3053, 2.6485, 3.2796, 2.4601, 0.0, 3.0245, 3.0722, 2.999, 2.867, 2.4498 |
| pb_ENSG00000141338 | float32 | 0 | 0 | 40 | 0.0, 0.0173, 0.1024, 0.0557, 0.0787, 0.0653, 0.0689, 0.0808, 0.1855, 1.449 |
| pb_ENSG00000154258 | float32 | 0 | 0 | 84 | 0.0, 0.1151, 0.2665, 2.0255, 0.0557, 1.0297, 0.1895, 0.6819, 0.0631, 0.9665 |
| pb_ENSG00000231749 | float32 | 0 | 0 | 26 | 0.0, 0.0674, 0.1024, 0.6841, 0.0672, 0.0252, 0.0094, 0.562, 0.084, 0.0328 |
| pb_ENSG00000085563 | float32 | 0 | 0 | 96 | 2.7157, 3.5699, 2.5461, 1.1555, 0.0, 1.4133, 2.0826, 2.331, 0.3182, 3.1466 |
| pb_ENSG00000135776 | float32 | 0 | 0 | 96 | 2.2407, 2.3385, 2.928, 2.8249, 2.0612, 2.914, 2.2571, 2.8691, 3.7634, 2.0866 |
| pb_ENSG00000005471 | float32 | 0 | 0 | 85 | 0.0, 0.0674, 1.4724, 0.3587, 0.7895, 0.0269, 1.6163, 0.0783, 1.0647, 1.324 |
| pb_ENSG00000004846 | float32 | 0 | 0 | 71 | 0.0, 0.286, 0.097, 1.2158, 0.0531, 0.0672, 1.2367, 0.2054, 0.2401, 0.1265 |
| pb_ENSG00000115657 | float32 | 0 | 0 | 92 | 0.0, 0.0994, 0.5958, 0.3587, 0.2517, 0.7634, 0.68, 1.4678, 0.4336, 1.0435 |
| pb_ENSG00000131269 | float32 | 0 | 0 | 96 | 3.7378, 2.808, 3.3116, 3.1691, 3.0711, 3.4939, 3.0625, 3.589, 3.5783, 3.0092 |
| pb_ENSG00000197150 | float32 | 0 | 0 | 94 | 0.0, 1.6283, 2.1792, 1.3075, 2.1797, 2.8793, 2.4956, 1.0836, 2.3164, 2.1829 |
| pb_ENSG00000150967 | float32 | 0 | 0 | 94 | 0.0, 1.4072, 0.8859, 0.9624, 0.9567, 1.3303, 0.9005, 2.3196, 0.8575, 0.6521 |
| pb_ENSG00000124574 | float32 | 0 | 0 | 95 | 0.0, 1.3943, 2.1792, 1.8553, 1.8075, 2.3323, 2.0826, 1.4866, 0.9604, 1.2363 |
| pb_ENSG00000121270 | float32 | 0 | 0 | 64 | 0.0, 0.0674, 0.8859, 0.1084, 0.0787, 0.3967, 0.108, 0.3867, 0.0235, 0.0808 |
| pb_ENSG00000140798 | float32 | 0 | 0 | 4 | 0.0, 1.2706, 0.1952, 0.1583 |
| pb_ENSG00000243064 | float32 | 0 | 0 | 11 | 0.0, 0.4991, 0.6819, 2.2011, 0.3553, 1.3996, 0.0986, 1.5011, 0.4671, 1.1025 |
| pb_ENSG00000023839 | float32 | 0 | 0 | 90 | 0.0, 0.1606, 0.4115, 0.4991, 0.6199, 0.6419, 0.8423, 0.9028, 0.1921, 0.4336 |
| pb_ENSG00000108846 | float32 | 0 | 0 | 85 | 0.0, 0.2595, 1.1755, 0.4314, 0.0557, 0.3994, 1.0327, 1.0836, 0.8056, 1.9021 |
| pb_ENSG00000125257 | float32 | 0 | 0 | 96 | 3.374, 2.246, 3.0678, 2.2899, 2.6886, 2.8793, 2.0383, 3.023, 3.1856, 1.8176 |

(19,598 more rows not shown)

</details>

### Target distribution

| eln_adverse_vs_favourable_binary | count | pct |
|---|---|---|
| Yes | 50 | 52.08 |
| No | 46 | 47.92 |

### Numeric features

<details>
<summary>Show the table (19,656 rows)</summary>

| index | count | mean | std | min | max |
|---|---|---|---|---|---|
| comp_B_cell | 96 | 0.0434537 | 0.0834654 | 0 | 0.423836 |
| comp_T_cell | 96 | 0.137735 | 0.157962 | 0 | 0.736565 |
| comp_common_myeloid_progenitor | 96 | 0.0490393 | 0.122203 | 0 | 0.850594 |
| comp_conventional_dendritic_cell | 96 | 0.0400358 | 0.099995 | 0 | 0.643089 |
| comp_erythroid_lineage_cell | 96 | 0.0301653 | 0.0716326 | 0 | 0.490272 |
| comp_granulocyte_monocyte_progenitor_cell | 96 | 0.100106 | 0.20784 | 0 | 0.947867 |
| comp_hematopoietic_stem_cell | 96 | 0.303366 | 0.283255 | 0 | 0.966326 |
| comp_megakaryocyte_erythroid_progenitor_cell | 96 | 0.0417379 | 0.115653 | 0 | 0.915779 |
| comp_monocyte | 96 | 0.1857 | 0.23062 | 0 | 0.968521 |
| comp_natural_killer_cell | 96 | 0.0234811 | 0.0514022 | 0 | 0.402974 |
| comp_plasma_cell | 96 | 0.0040614 | 0.0115908 | 0 | 0.0739785 |
| comp_plasmacytoid_dendritic_cell | 96 | 0.00502523 | 0.0216567 | 0 | 0.190628 |
| comp_pro_B_cell | 96 | 0.00215571 | 0.0109524 | 0 | 0.101408 |
| comp_promonocyte | 96 | 0.0339374 | 0.0599274 | 0 | 0.251643 |
| pb_ENSG00000121410 | 96 | 3.71902 | 0.762291 | 0.906081 | 4.65228 |
| pb_ENSG00000268895 | 96 | 1.45565 | 0.602724 | 0 | 2.86172 |
| pb_ENSG00000148584 | 96 | 0.0295739 | 0.118836 | 0 | 0.877534 |
| pb_ENSG00000175899 | 96 | 0.763051 | 0.763558 | 0 | 3.41845 |
| pb_ENSG00000245105 | 96 | 1.43713 | 0.862065 | 0 | 3.5839 |
| pb_ENSG00000166535 | 96 | 0.119858 | 0.261183 | 0 | 2.00704 |
| pb_ENSG00000256661 | 96 | 0.0160285 | 0.0473973 | 0 | 0.350516 |
| pb_ENSG00000256069 | 96 | 0.0465922 | 0.183186 | 0 | 1.20016 |
| pb_ENSG00000128274 | 96 | 0.923611 | 0.941895 | 0 | 4.30671 |
| pb_ENSG00000081760 | 96 | 1.89191 | 0.54175 | 0 | 3.47411 |
| pb_ENSG00000114771 | 96 | 0.0192505 | 0.0715736 | 0 | 0.476521 |
| pb_ENSG00000109576 | 96 | 0.678575 | 0.680995 | 0 | 2.80878 |
| pb_ENSG00000103591 | 96 | 2.99447 | 0.40023 | 2.25546 | 4.3063 |
| pb_ENSG00000115977 | 96 | 4.5588 | 0.618266 | 2.68857 | 5.84637 |
| pb_ENSG00000087884 | 96 | 3.03715 | 0.480684 | 1.45574 | 4.39289 |
| pb_ENSG00000127837 | 96 | 3.65714 | 0.515664 | 2.72136 | 5.3815 |
| pb_ENSG00000129673 | 96 | 0.142684 | 0.261262 | 0 | 1.5904 |
| pb_ENSG00000131043 | 96 | 2.64526 | 0.557983 | 0 | 4.43224 |
| pb_ENSG00000205002 | 96 | 0.188659 | 0.332103 | 0 | 1.81146 |
| pb_ENSG00000124608 | 96 | 1.92883 | 0.635583 | 0 | 3.95667 |
| pb_ENSG00000266967 | 96 | 3.02589 | 0.567216 | 1.28347 | 3.9107 |
| pb_ENSG00000157426 | 96 | 2.74028 | 0.511964 | 1.43402 | 3.68077 |
| pb_ENSG00000149313 | 96 | 3.60297 | 0.469297 | 2.75784 | 5.65664 |
| pb_ENSG00000008311 | 96 | 1.00887 | 1.04334 | 0 | 3.56321 |
| pb_ENSG00000215458 | 96 | 1.18413 | 0.808457 | 0 | 4.00651 |
| pb_ENSG00000181409 | 96 | 1.06436 | 0.680374 | 0 | 3.19707 |
| pb_ENSG00000281376 | 96 | 0.532345 | 0.604269 | 0 | 2.81388 |
| pb_ENSG00000183044 | 96 | 1.87476 | 0.732935 | 0 | 3.29722 |
| pb_ENSG00000165029 | 96 | 2.59383 | 1.11576 | 0.259544 | 5.16 |
| pb_ENSG00000154263 | 96 | 0.406813 | 0.33646 | 0 | 1.52702 |
| pb_ENSG00000251595 | 96 | 0.174063 | 0.584281 | 0 | 2.78915 |
| pb_ENSG00000144452 | 96 | 0.0586889 | 0.193315 | 0 | 1.50134 |
| pb_ENSG00000179869 | 96 | 0.501402 | 0.775482 | 0 | 4.05392 |
| pb_ENSG00000238098 | 96 | 0.0442516 | 0.239697 | 0 | 1.67869 |
| pb_ENSG00000107331 | 96 | 2.13825 | 0.766826 | 0 | 4.27375 |
| pb_ENSG00000167972 | 96 | 0.787442 | 0.553227 | 0 | 2.73842 |
| pb_ENSG00000198691 | 96 | 0.0332716 | 0.16668 | 0 | 1.48114 |
| pb_ENSG00000154265 | 96 | 1.93743 | 0.871652 | 0 | 4.02253 |
| pb_ENSG00000154262 | 96 | 0.651939 | 0.764512 | 0 | 4.41947 |
| pb_ENSG00000064687 | 96 | 2.71114 | 0.791873 | 0 | 4.87365 |
| pb_ENSG00000141338 | 96 | 0.0919088 | 0.291231 | 0 | 2.15419 |
| pb_ENSG00000154258 | 96 | 0.444758 | 0.610341 | 0 | 2.81491 |
| pb_ENSG00000231749 | 96 | 0.0627165 | 0.291237 | 0 | 2.68275 |
| pb_ENSG00000085563 | 96 | 1.84307 | 0.959999 | 0 | 4.50984 |
| pb_ENSG00000135776 | 96 | 2.63783 | 0.602308 | 1.21428 | 4.92281 |
| pb_ENSG00000005471 | 96 | 0.585451 | 0.58724 | 0 | 2.44191 |

(19,596 more rows not shown)

</details>

### Categorical features

| column | rank | value | count | pct |
|---|---|---|---|---|
| eln_adverse_vs_favourable_binary | 1 | Yes | 50 | 52.08 |
| eln_adverse_vs_favourable_binary | 2 | No | 46 | 47.92 |
| study | 1 | lasry_2022 | 33 | 34.38 |
| study | 2 | beneyto-calabuig-2023 | 16 | 16.67 |
| study | 3 | mumme_2023 | 14 | 14.58 |
| study | 4 | zhang_2023 | 11 | 11.46 |
| study | 5 | van_galen_2019 | 10 | 10.42 |

## Build

Not built yet. `dataset build` saves the container to the warehouse and records its UUID, checksum and provenance here.
