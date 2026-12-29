---
unique_name: perez_sle_donor_level_scrna
name: Perez 2022 SLE single-cell cohort (CELLxGENE)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2022'
domain: medical & healthcare
problem_type: Binary Classification
source_links:
- https://cellxgene.cziscience.com/collections/436154da-bcf1-4130-9c8b-120ff9a888f2
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE137029
- https://doi.org/10.1126/science.abf1970
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: SLE case against control from single-cell PBMC expression of 261 donors, an association study whose donor-level table we would have to build (cell-type proportions or pseudobulk), with cases recruited from lupus clinics and controls from other cohorts.
- Source: Perez et al. 2022, "Single-cell RNA-seq reveals cell type-specific molecular and genetic associations to lupus", Science 376:eabf1970 (PMID 35389781): "more than 1.2 million peripheral blood mononuclear cells (162 cases, 99 controls)" by multiplexed scRNA-seq (mux-seq); "All data are available in the Human Cell Atlas Data Coordination Platform and at GEO accession number GSE137029. Genotypes are at dbGap accession number phs002812.v1.p1"; the CELLxGENE collection carries the processed object (CC BY 4.0 per the proposal; not read). Cases partly from the California Lupus Epidemiology Study (CLUES), "including 19 samples from SLE cases in an active disease flare and 10 matched samples".
- Use case: a rheumatologist testing a patient with suspected lupus, from a blood draw; the source's aim is association ("Cell-type-specific expression also predicted case-control status" is a side result), so the use case is ours; fit approximate: the cases are diagnosed, mostly treated patients and the controls healthy, not the suspected-lupus population (SEL-7 doubt, not decisive: the diagnosis comes from a separate work-up, USE-1). Collection: patients and controls from several cohorts, no dates (Samples Unknown); some cases sampled twice (flare and follow-up); the diagnosis exists with the features; type Clinical Study.
- Split: leaf [L-FORCED.groups] (Grouped · `ForcedGroupedFromTemporal`, by donor) because later patients ([CLI.meets]), no date ([CLI.dated] no, [ORDER.order] no), nothing measurable, and donors recur ([FORCED.groups] yes). Open: whether the cohort or the processing pool must be a group (cases and controls come from different cohorts and ancestries, a confound the source names by modelling batch).
- Siblings and duplicates: `lupus` (another source), `combat_covid_donor_level_scrna` and `stephenson_covid_donor_level_scrna` (the same donor-level construction for COVID-19, this run): no duplicate.
- Better data: none found (quick look: bulk-blood SLE cohorts such as GSE65391 are other assays, not compared).
- Papers and pages: Perez et al. 2022; the proposal (item 13) names it as cohort SC2.
- Metric: none for a donor-level prediction (the paper's association tests; the abstract read), so the fallback (`roc_auc`, `log_loss`; MET-8).
- Risks for /add-dataset: the donor table is our construction (cell-type calls made from the same profiles, LEAK-27); case-control confounding by cohort, ancestry, processing pool and treatment (USE-8, LEAK); 261 donors (TP-5); repeated donors (LEAK-17).
- Priority: gap 0, use case 0 (written by us), source + (Science paper, GEO), shape - (261 donors), risk - (derived table, confounding).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Perez 2022 SLE single-cell cohort (CELLxGENE): Task SC2: disease status from per-donor single-cell summaries; binary; 261 donors, 1.26M cells; access: open (processed, CC BY 4.0); raw dbGaP phs002812; the paper's use: Proposal only, no experiments: SC2 cohort; leave-one-cohort-out, donor-blocked; remarks: Single-cell; donor-level table would be derived (proportions / pseudobulk). Pool/batch confounding.

**BioGAPs Audit Note (AI, 2026-12-29):** Maps to BioGAPs `SC2_PEREZ_2022_SLE` (`sc2_perez_2022_donor_summary.parquet`, `261` deduplicated unique donors [162 SLE / 99 normal] x `30,194` columns: `30,172` verified exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` [Phase 2 rebuilt from `adata.raw.X`, removing earlier globally z-scored `adata.X` leakage; 4,015 = 13.3% zero-variance] + `11` `comp_*` cell-type proportions summing to 1.0; `libsize_auroc = 0.472`, `n_cells_donor` AUROC = 0.509). **Critical batch confounding uncovered (`LEAK-15`, `Selection Bias`, `Class-dependent Recording`):** `shortcut_meta_pool` (4 processing cohorts) is severely confounded with SLE status — Pool `1.0` holds **38 controls / 0 SLE (100% control)**, Pool `2.0` holds **108 SLE / 12 controls (90% SLE)**, Pool `3.0` holds 19 SLE / 7 controls, Pool `4.0` holds 35 SLE / 42 controls; ancestry also shifts (`Asian`: 83 SLE / 24 control vs `European American`: 75 / 74), and cases are largely diagnosed/treated CLUES patients (`SEL-7`/`BIO-CC`). Even after stripping all `shortcut_meta_*` (`pool`, `library`, `age`, `sex`, `ancestry`), `n_cells_donor`, and secondary labels (`LEAK-10`/`LEAK-33`), Pool 1/2 processing effects remain baked into raw counts; note naive 4-pool LOGO fails because Pool 1 is single-class (`splits_test_single_class`). Stage 2 must evaluate within-pool/batch-aware controls and flag `LEAK-15` prominently in `## Review`.
