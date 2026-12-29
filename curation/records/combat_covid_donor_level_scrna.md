---
unique_name: combat_covid_donor_level_scrna
name: COMBAT COVID-19 blood atlas (Zenodo 6120249)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: Other
year: '2021'
collection_period: Unknown
domain: medical & healthcare
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.5281/zenodo.6120249
- https://doi.org/10.1016/j.cell.2022.01.012
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: a deep immune-phenotyping atlas of COVID-19, sepsis, influenza and healthy donors (401 individuals in the public clinical table, 611 samples); the proposed target, severity, is the patient's state at the time of sampling and was used to select the samples, so it predicts nothing the clinician does not know; a 28-day death or WHO outcome target exists but is small.
- Source: COMBAT consortium, "A blood atlas of COVID-19 defines hallmarks of disease severity and specificity", Cell 185:916-938 (2022); Zenodo 6120249 (v1.0.1, CC BY 4.0, published 2021-08-17): 26 datasets (CyTOF, CITE-seq h5ad of 6.5 GB, bulk RNA, Luminex, proteomics at PRIDE, ATAC), detailed clinical data and genetics only through EGA (EGAS00001005493). Previewed: `CBD-KEY-CLINVAR` (611 samples of 401 individuals; `Source` group, age, sex, BMI, comorbidities, `Death28`, `Outcome`, `TimeSinceOnset`) and `CBD-KEY-ML` (73 hospitalised COVID samples, 21 selected genes and proteins, the severity at sample 0-3, a 62/11 train-test list).
- Use case: as proposed (severity from donor-level single-cell summaries), none: the data dictionary codes `Source` as "severity for COVID samples at TIME of sampling and not maximal severity of illness; used for early selection of samples" (SEL-7). A prognostic version (28-day death after the sample: 95 samples with `Death28` = 1, 67 individuals, across all groups) has an actor (the ward physician) but a few dozen events per group. Collection: hospital patients and volunteers sampled during the pandemic (an `Institute` column names the centre), several timepoints per patient, dates not released (`TimeSinceOnset` in days); groups recruited apart (COVID, sepsis, flu, healthy volunteers): `Selection Bias`; type Clinical Study.
- Split: leaf L-FORCED.groups (Grouped · `ForcedGroupedFromTemporal`, by participant) because later patients are the use case [CLI.meets], no date per row [CLI.dated], no order [ORDER.order]; open: the target (severity fails SEL-7; outcome is small) and the site key (`Institute`).
- Siblings and duplicates: none (no other COVID immune-atlas record). External collections: none found.
- Better data: for COVID prognosis from routine data, larger public sets exist (`sivep_gripe_sari_outcome`, draft PR 67, Brazil's SARI register); not the same features.
- Papers and pages: the Cell paper; the `CBD-KEY-ML` README (supervised classification of the severity, 73 samples).
- Metric: none found for a deliberate criterion (Zenodo README of `CBD-KEY-ML`, which names no score; the paper not read), so the fallback.
- Risks for /add-dataset: the donor-level single-cell table must be built by us (`Needs extensive data wrangling`); the severity target is known at sampling (SEL-7); repeated samples per patient (LEAK-17); the groups were recruited separately (`Selection Bias`).
- Priority: gap 0, use case 0 (none for severity), source + (Cell paper, Zenodo), shape 0 (401 individuals, a table to build), risk - (target known at sampling); a score of 1.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- COMBAT COVID-19 blood atlas (Zenodo 6120249): SC2: COVID severity from donor-level single-cell summaries; 124 donors; access: open (CC BY 4.0); the paper's use: Proposal only, no experiments: SC2 cohort; remarks: Derived donor table.

**BioGAPs Audit Note (AI, 2026-12-29):** Maps to BioGAPs `SC2_COMBAT_COVID19` (`sc2_combat_donor_summary.parquet`, `124` unique baseline donors x `37,713` columns: `37,502` exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` [5,714 = 15.2% zero-variance], `192` linear-scale mean surface proteins `adt_*` [min 0.0, median 9.11, max 708.98, cleanly separated from RNA], and `8` `comp_*` cell-type proportions summing to 1.0). Disease mix: 79 COVID-19 (32 `COVID_SEV`, 17 `COVID_MILD`, 15 `COVID_CRIT`, 13 `COVID_HCW_MILD`, 2 `COVID_LDN`) vs 45 non-COVID (23 `Sepsis`, 12 `Flu`, 10 `HV`). Direct inspection confirms the upstream `SEL-7` critique and surfaces additional Stage 2 wrinkles: (1) `covid_severe_binary` (49 severe/critical vs 30 mild, n=79) is clinical severity *at blood sampling* used to select donors (`SEL-7` failure; BioGAPs's parquet does not ship `Death28` from `CBD-KEY-CLINVAR`); (2) BioGAPs primary target `disease_binary` (79 COVID vs 45 Sepsis/Flu/HV) suffers centre confounding (`shortcut_meta_centre`: `St_Georges` has 12 non-COVID vs 2 COVID; `Oxford` has 33 non-COVID vs 77 COVID; `Selection Bias`, `BIO-CC`) and cannot run naive 2-centre LOGO cleanly; (3) raw summed UMI counts have benign library-size correlation here (`libsize_auroc = 0.512`, `n_cells_donor` AUROC = 0.503), unlike other SC2 cohorts, though per-donor `log1p`-CPM normalization removes cell-count dependence; (4) `comp_*` proportions derive from cell-type annotations on the same scRNA/CITE profiles (`LEAK-27` note); `shortcut_meta_*`, `n_cells_donor`, and all secondary targets (`disease_status`, `disease_severity`, `covid_vs_healthy_binary`, `covid_severe_binary`) must be stripped (`LEAK-10`/`LEAK-33`).
