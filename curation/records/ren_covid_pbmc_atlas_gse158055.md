---
unique_name: ren_covid_pbmc_atlas_gse158055
name: COVID-19 single-cell PBMC atlas (Ren et al. 2021, GSE158055)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2021'
domain: medical & healthcare
problem_type: Multiclass Classification
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE158055
- https://doi.org/10.1016/j.cell.2021.01.053
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: single-cell RNA-seq of 284 samples of 196 people in China (COVID-19 patients, convalescents and healthy controls), with PBMC, lavage and sputum; more people than the Stephenson cohort, but the donor-level table and its label are ours to build, the sample types are mixed and the raw reads are withheld; found as better data for `stephenson_covid_donor_level_scrna`.
- Source: Ren, Wen, Fan, ..., Zhang (Peking University), "COVID-19 immune features revealed by a large-scale single-cell transcriptome atlas", Cell 184(7):1895-1913, 2021; GEO GSE158055, "Large-scale single-cell analysis reveals critical immune characteristics of COVID-19 patients", public 2021-02-04. As published (GEO page read 2026-12-01): "scRNA-seq of 284 samples collected from 196 individuals, including 22 patients with mild/moderate symptoms, 54 hospitalized patients with severe symptoms, and 95 recovered convalescent persons, as well as 25 healthy controls", of which PBMC 249, bronchoalveolar lavage 12, pleural effusion 1, sputum 22; supplementary: raw counts as a sparse matrix (barcodes, features), `GSE158055_cell_annotation.csv.gz`, `GSE158055_sample_metadata.xlsx` (not opened), BCR and TCR tables. "The GEO records contain only processed data (raw counts in sparse matrix format) as raw data is unavailable due to patient privacy concerns."
- Use case: a clinician triaging a COVID-19 patient by expected severity from a blood draw; as for the sibling the severity is the patient's state at sampling and the convalescent group is a past state, so the label is known with the blood (SEL-7 doubt); fit approximate, the donor table is built by us. Collection: patients and controls sampled during 2020 in China, dates not stated on the GEO page (`Samples: Unknown`), several samples per donor (284 samples for 196 people; `Entities: Recur`); type `Clinical Study`.
- Split: leaf [L-PLACE.random] (Random · `ForcedIIDFromGrouped`) on a donor-level table (one row per donor) provisionally, because the use case meets another hospital ([CLI.meets]) and the page names no hospital or batch column ([PLACE.several] unknown); open: the sample metadata's hospital, batch and days from onset (not opened), and, on a per-cell table, grouping by donor (USE-10).
- Siblings and duplicates: `stephenson_covid_donor_level_scrna` (found for), `combat_covid_donor_level_scrna`, `perez_sle_donor_level_scrna` (same construction); no record holds GSE158055 (grep; none in the draft PR records).
- Better data: found as better data for `stephenson_covid_donor_level_scrna`. Nothing larger on a quick look.
- Papers and pages: Ren et al. 2021 (a discovery atlas; the GEO page read, the paper not).
- Metric: none found (an atlas paper, descriptive), so the fallback `log_loss` for the severity classes (MET-1, MET-8); inputs the donor for grouping (ships in the sample metadata).
- Risks for /add-dataset: the donor table is derived from per-cell annotations made on the same profiles (LEAK-27); a donor-level label from per-sample groups (a donor with BALF and PBMC samples); severity and recovery confounded with sample type and batch (USE-8, TP-4); counts as processed sparse matrices of 1.46 million cells; about 196 donors (TP-5).
- Priority: gap 0, use case 0 (written by us), source + (Cell, GEO), shape - (196 donors, a built table), risk - (label moment, derived table, mixed tissues).

**Assessment (AI, 2026-12-01):** a candidate from the screening of the curator's Zotero collection "Data Sources - Domain Benchmarks", not screened yet. Found as better data for `stephenson_covid_donor_level_scrna`: about 196 individuals (171 with COVID-19), 284 samples (counts from memory, not checked).

**BioGAPs Audit Note (AI, 2026-12-29):** Maps to BioGAPs `SC2_REN_2021_COVID_PBMC` (`sc2_ren_2021_covid_pbmc_donor_summary.parquet`, strictly unsorted fresh/frozen PBMC baseline donors with BALF/sputum removed: `151` unique donors [70 Severe/Critical, 61 Mild/Moderate, 20 Healthy] x `27,969` columns: `27,943` exact integer raw-UMI pseudobulk genes [`19,950` `pb_ENSG*` + `7,993` unmapped gene symbols; 1,421 = 5.1% zero-variance] + `10` `comp_*` proportions summing to 1.0; `libsize_auroc = 0.488`, `n_cells_donor` AUROC = 0.478). **Critical wrinkles audited:** (1) `sampling_phase` reveals **74 / 131 (56.5%) COVID-19 donors were sampled in `convalescence` (recovery)** vs 57 in `progression` (`SEL-7`: past infection/severity already known at blood draw); (2) `outcome_status` (10 `deceased` vs 121 `discharged` + 20 `control`) is a genuine prognostic endpoint in principle, but only 10 deaths across 11 cities/14 batches borders `BIO-TP5` Tier 2/3 and mixes convalescent survivors with progression patients; (3) severe assay & city confounding on `disease_binary` (`LEAK-14`/`LEAK-15`, `Class-dependent Recording`): `shortcut_meta_assay == "10X 3'"` is **22 COVID / 0 controls**, and 6 of 11 cities (`Harbin` 12, `Shenzhen` 13, `Zhuhai` 12, `Shandong` 5, `Hefei` 2, `Guangzhou` 1) hold **100% COVID / 0 controls**; (4) `sampling_phase`, `outcome_status`, all secondary targets, `n_cells_donor`, and all `shortcut_meta_*` (`age`, `sex`, `centre`, `pool`, `assay`, `sample_prep`) must be stripped in Stage 2 (`LEAK-10`/`LEAK-33`).

## Review

**Outcome:** added. Deconfounded `10X 5'` acute-progression COVID-19 PBMC donor pseudobulk definition (`datasets/_dev/biogaps/ren_covid_pbmc_atlas_gse158055/dataset.py`, 68 donors x 25,594 features after removing 22 `10X 3'` COVID-only rows and 61 convalescent donors, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm restricting `n=151 -> 68` to remove `10X 3'` assay confounding and post-acute convalescent contamination, and weigh near-ceiling discrimination (0.997 AUC) and small control count (`n=20`).

**Record judgment:** cleanly deconfounded `TBD -> 2nd Tier` definition (`Stage-A` 0 leaks across all 25,594 columns; `Stage-B` full-gene Linear ROC AUC 1.000 / LGBM 0.973 vs shuffled 0.566 / 0.601; `probe task` 2,000-gene sample LGBM 0.997, Linear 0.991, RF 0.979 vs single-feature 0.836; `probe leak` 0.0% exact copies; `probe hidden-groups` 0 hits).

**Issues for the curator:**

1. **Keep the deconfounded `10X 5'` acute-only cohort (`n=68`: 48 acute COVID / 20 healthy) as `2nd Tier`, or retire / pool into 4-cohort COVID-19 LOCO due to near-ceiling AUC (0.997) and small control size?**

   * **Problem:**
     - In the raw 151-donor BioGAPs table, `10X 3'` holds 22 COVID / 0 controls and 61 of 109 `10X 5'` COVID donors were sampled during post-acute convalescence, requiring filtering to `n=68` (48 acute progression / 20 healthy controls, 6-7 controls per test fold)[^1].
     - Acute hospitalized COVID-19 vs healthy blood produces near-ceiling discrimination (LGBM 0.997, Linear 0.991-1.000), while multi-city hospital batches remain ungrouped because six cities hold exclusively COVID donors[^2].
     - The alternative clinical mortality target `outcome_status` has only 10 deaths across all assays (too small for standalone 3-fold CV)[^3].
   * **Experiments:**

     | Evaluation (IID 3-fold CV, ROC AUC) | Linear | Selected Linear | RandomForest | LightGBM | Shuffled / Single feature |
     |---|---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 1.000 | — | — | 0.973 | 0.566 / 0.601 (shuf) |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.991 | 0.988 | 0.979 | 0.997 | 0.836 (single feature) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `10X 5'` acute-only (`n=68`) in `2nd Tier` (implemented) | Ships 48 acute COVID vs 20 healthy on uniform `10X 5'` with `log1p`-CPM | Eliminates `10X 3'` chemistry leak and convalescent mixing; clears `N_min>=15` floor | Near-ceiling separation (`0.997`); only 6-7 controls/fold; 7,993 unmapped gene symbols |
     | B | Keep all `10X 5'` donors including 61 convalescents (`n=129`) | Retains recovered patients in positive class | Larger positive arm (`n=129`) | Mixes post-recovery convalescent donors into COVID diagnosis |
     | C | Retire standalone / fold into pooled 4-cohort COVID-19 LOCO | Uses Ren strictly inside multi-cohort cross-country COVID LOCO | Removes near-ceiling single-cohort evaluation | Drops standalone Ren definition |

   * **Recommendation:** A for BioGAPs parity (and C for core TabArena curation). **Decision:** A, B, or C?

   [^1]: **LEAK-14** / **SEL-7** (Must): single-class `10X 3'` chemistry and post-recovery convalescent sampling must be excluded.
   [^2]: **TP-3** / **LEAK-15** (Should/Must): near-ceiling discrimination (`0.997`) and ungrouped COVID-only recruitment cities limit standalone utility.
   [^3]: **TP-5** (Must): 10 mortality events fall below the `N_min >= 15` standalone floor.
