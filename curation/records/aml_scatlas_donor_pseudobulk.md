---
unique_name: aml_scatlas_donor_pseudobulk
name: AML scAtlas 20-Study Bone Marrow Donor-Level scRNA-seq Pseudobulk (Whittle et al. 2025)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Non-IID (Grouped)
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2025'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.7554/eLife.104978
- https://datasets.cellxgene.cziscience.com/be1f3ced-6b8f-47b0-a3e2-7edc8d466abd.h5ad
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: bone marrow single-cell RNA-seq donor-level pseudobulk across 207 donors from 20 studies and 9 assays (AML scAtlas, Whittle et al. 2025/2026 eLife, BioGAPs `SC2_AML_SCATLAS`); **CRITICAL TARGET CHOICE & `LEAK-14`/`LEAK-15` CONFOUNDING**: the BioGAPs default binary target `disease_binary` (159 AML vs 48 normal) is fatally study- and assay-confounded (75% of controls come from 4 healthy-only studies; 12 studies are 100% AML), whereas the secondary target `eln_adverse_vs_favourable_binary` (n=113 AML patients: 54 ELN adverse vs 59 ELN favourable) represents a genuine clinical AML molecular risk-stratification decision (though still requires study-grouped evaluation and `10x 3' v2` confounding audit).
- Source: Whittle et al., "Single-cell atlas of AML reveals age-related gene regulatory networks in t(8;21) AML", eLife (2025/2026, https://doi.org/10.7554/eLife.104978); CZ CELLxGENE Discover CC-BY-4.0 asset `be1f3ced-6b8f-47b0-a3e2-7edc8d466abd` (720k bone marrow cells across 20 published studies). BioGAPs `SC2_AML_SCATLAS`: `207 x 21,614` — 21,588 exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` (0 zero-variance) + 14 `comp_*` cell-type proportions summing to 1.0, across 20 studies and 9 scRNA assays (`10x 3' v3` 97, `10x 3' v2` 53, `Seq-Well` 21, `10x 5' v1` 14, `Smart-seq2` 8, `SORT-seq` 6, `10x 5' v2` 5, `10x 3' v1` 2, `10x` 1); `disease_binary` (159 AML / 48 normal), `eln_adverse_vs_favourable_binary` (54 adverse / 59 favourable, 94 NaN [48 healthy + 24 unclassified + 22 intermediate]).
- Use case: for `eln_adverse_vs_favourable_binary`, a hematologist stratifying newly diagnosed AML patients into ELN adverse vs favourable risk from baseline bone marrow profiling to guide intensive chemotherapy vs allogeneic transplant (`USE-1`, `BIO-CC`; approximate because ELN risk is defined clinically by cytogenetics/NGS panels rather than scRNA alone). By contrast, `disease_binary` (AML vs healthy bone marrow) is already settled by routine morphology/flow cytometry (`SEL-7` / `USE-1` weak) AND severely study-confounded.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `shortcut_meta_study`, 20 studies overall / 14 studies on the n=113 ELN subset) because `[CLI.meets]` another clinical center/study and `[PLACE.several]` yes (use 3-fold study-grouped CV rather than LOGO, since several small studies are single-class).
- Siblings and duplicates: no duplicate in `curation/records/`; bulk AML expression records (`bullinger_aml_gene_expression_survival`, `golub_all_aml_leukemia_expression`, `beataml_ohsu_survival_multiomics`) are distinct bulk-assay cohorts (`PROV-7`). External collections: BioGAPs, CZ CELLxGENE.
- Better data: bulk AML RNA-seq + survival cohorts (`beataml_ohsu_survival_multiomics`, n=541) have larger patient counts and true survival endpoints, though not single-cell.
- Papers and pages: Whittle et al. 2025/2026 eLife; Lasry et al. 2022, van Galen et al. 2019, Oetjen et al. 2018 (major constituent studies).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`). Inputs: `study` as group column (`LEAK-33`).
- Risks for /add-dataset: **CRITICAL `LEAK-14`/`LEAK-15` CONFOUNDING**: on `disease_binary`, 36/48 (75%) of healthy controls sit in 4 healthy-only studies (`oetjen_2018` 22, `human_cell_atlas` 8, `caron_2020` 3, `setty_2019` 3), 12 studies (80 donors) are 100% AML, and `10x 3' v2` holds 36/48 controls while `10x 5'`, `Smart-seq2`, `SORT-seq` are 100% AML (`libsize_auroc = 0.639`)! Even on `eln_adverse_vs_favourable_binary` (n=113, `BIO-TP5` Tier 1), `10x 3' v2` is 12 favourable / 0 adverse (`jiang_2020` 9/0), requiring strict study-grouped splits and assay-confounding audit in Stage 2 + `## Review`. Strip all `shortcut_meta_*`, `n_cells_donor`, `age_group_cohort`, and secondary targets (`LEAK-10`/`LEAK-33`); normalize `pb_ENSG*` per donor (`log1p`-CPM); note `comp_*` `LEAK-27`.
- Priority: gap 0, use case 0 (ELN risk approximate; AML-vs-normal weak), source + (eLife + CELLxGENE CC BY 4.0), shape - (n=207 full / n=113 ELN), risk - (severe study/assay confounding on `disease_binary`, residual assay shift on ELN, `Selection Bias`).

## Review

**Outcome:** added. Study-grouped AML ELN risk-stratification pseudobulk benchmark (`datasets/_dev/biogaps/aml_scatlas_donor_pseudobulk/dataset.py`, 96 AML patients x 19,656 features across 7 mixed-class studies, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier` with strong cross-study biological signal.

**Main points:** Confirm targeting clinical ELN risk (`eln_adverse_vs_favourable_binary`) across the 7 multi-class studies rather than the study-confounded `disease_binary`, and confirm keeping `comp_*` cell-type proportions alongside `log1p`-CPM gene expression.

**Record judgment:** clean `TBD -> 2nd Tier` oncology pseudobulk definition once retargeted to ELN risk (`Stage-A` 0 leaks across all 19,656 columns; `Stage-B` Linear ROC AUC 0.959 / LGBM 0.759 vs shuffled 0.495 / 0.476; `probe group` 2,000-gene random sample Linear 0.794, RF 0.744, LGBM 0.716 across unseen studies with IID-vs-grouped gap +0.132).

**Issues for the curator:**

1. **Keep the ELN risk target across the 7 multi-class AML studies (`n=96`, LOGO) rather than BioGAPs's default `disease_binary`?**

   * **Problem:**
     - BioGAPs's default `disease_binary` (159 AML vs 48 normal) places 75% of healthy controls (36/48) in four healthy-only studies and 100% of `10x 5'`/`Smart-seq2`/`SORT-seq` runs in AML, failing batch-confounding rules[^1].
     - Even on `eln_adverse_vs_favourable_binary` (`n=113`), seven small studies (17 rows, including 0 adverse / 9 favourable `10x 3' v2` `jiang_2020`) are single-class and trigger single-class test-fold errors under study-grouped CV[^2].
     - Filtering to the 7 mixed-class studies (`n=96`: 50 adverse / 46 favourable) yields valid leave-one-study-out ROC AUC on every study, though smaller studies (`velten_2021` `n=4`) have few minority rows per fold[^3].
   * **Experiments:**

     | Evaluation (7-study LOGO, ROC AUC) | Linear | RandomForest | LightGBM | Shuffled control |
     |---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.959 | — | 0.759 | 0.495 / 0.476 |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.872 | 0.703 | 0.767 | 0.500 (dummy) |
     | Official `probe group` (2,000 random genes, across studies) | 0.794 | 0.744 | 0.716 | 0.500 (baseline) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | ELN risk on 7 mixed studies LOGO (implemented) | Ships `n=96` (50/46) across 7 multi-class studies | Clinically meaningful AML risk stratification; eliminates healthy-only study and `jiang_2020` `10x 3' v2` confounds; strong cross-study signal | Compact `n=96`; smallest study fold has 1 adverse case |
     | B | ELN risk with 3-fold grouped CV on 7 mixed studies | Pools 2-3 studies per fold across 20 repeats | Raises median minority count per fold to 11 | Still drops to 1 minority row in 9/60 repeats when small studies pair together |
     | C | Park in favor of bulk `beataml_ohsu_survival_multiomics` | Retires single-cell AML pseudobulk | Larger bulk survival cohort (`n=541`) | Loses single-cell bone marrow AML coverage |

   * **Recommendation:** A. **Decision:** A, B, or C?

   [^1]: **LEAK-14** / **LEAK-15** (Must): study and assay chemistry must not separate cases from controls.
   [^2]: **SPLIT-29** (Must): grouped splits must hold out studies cleanly without single-class test folds.
   [^3]: **TP-5** (Must): small held-out studies under LOGO have few minority cases per fold (BioGAPs Tier-1 overall `N_min=46 >= 15`).

2. **Keep `comp_*` bone marrow cell-type proportions alongside `pb_ENSG*` pseudobulk genes?**

   * **Problem:**
     - The 14 `comp_*` cell-type proportions derive from single-cell reference annotations on the same bone marrow cells rather than an independent flow-cytometry assay[^4].
     - Dropping `comp_*` tests pure pseudobulk gene expression (`19,642` genes), while keeping them preserves BioGAPs's shipped donor representation (measurable on any new donor by applying the same reference annotator).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `pb_ENSG*` + `comp_*` (implemented) | Ships 19,642 normalized genes + 14 cell-type proportions | Preserves full BioGAPs single-cell donor summary (myeloid/HSC blast fraction is directly biological) | Cell-type calls come from reference annotation of the same scRNA data |
     | B | Keep `pb_ENSG*` genes only | Drops all 14 `comp_*` columns | Purest raw-count-derived pseudobulk feature set | Discards single-cell cellular composition information |

   * **Recommendation:** A. **Decision:** A or B?

   [^4]: **LEAK-27** (Should): features derived from upstream single-cell annotation pipelines should be audited for cohort-level clustering leakage.

## Reference

@article{whittle2025amlscatlas,
  title={Single-cell atlas of AML reveals age-related gene regulatory networks in t(8;21) AML},
  author={Whittle, J and others},
  journal={eLife},
  year={2025},
  doi={10.7554/eLife.104978}
}
