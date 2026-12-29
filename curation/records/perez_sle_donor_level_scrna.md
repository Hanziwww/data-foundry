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

## Review

**Outcome:** added. Pool-grouped PBMC single-cell pseudobulk definition for systemic lupus erythematosus (SLE) (`datasets/_dev/biogaps/perez_sle_donor_level_scrna/dataset.py`, 223 donors x 25,508 features across 3 mixed-class multiplexing pools after dropping 100%-control `Pool 1.0`, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm dropping 100%-control `Pool 1.0` (38 controls / 0 SLE) with 3-pool leave-one-pool-out CV (`n=223`), and weigh the strong single-gene Type-I interferon marker (`pb_ENSG00000133106` / `EPSTI1` single-feature ROC AUC 0.947).

**Record judgment:** deconfounded `TBD -> 2nd Tier` cross-pool SLE pseudobulk definition (`Stage-A` 0 leaks across all 25,508 columns; `Stage-B` full-gene 3-pool LOGO LightGBM ROC AUC 0.939 / Linear 0.931 vs shuffled 0.468 / 0.465; `probe task` 2,000-gene random sample LightGBM 0.949, `selected_linear` 0.910, RF 0.903, Linear 0.888 vs single-feature `pb_ENSG00000133106` 0.947 [`one_feature`]; `probe group` IID LGBM 0.972 vs grouped 0.949 [gap +0.023], across-pool LGBM 0.923 / Linear 0.752 / RF 0.712; `probe leak` 0.0% exact copies, without `pb_ENSG00000133106` AUC 0.884).

**Issues for the curator:**

1. **Keep 3-pool LOGO after dropping 100%-control `Pool 1.0` (`n=223`), revert to 261-donor IID, or retire due to single-gene interferon dominance (`0.947` AUC)?**

   * **Problem:**
     - Raw multiplexing `Pool 1.0` contains 38 healthy controls and 0 SLE cases (100% control), creating severe batch-by-class confounding under IID splits; dropping `Pool 1.0` and applying 3-pool LOGO removes `Pool 1.0` leakage and lowers cross-pool Linear transfer from 0.985 IID to 0.752 across-pool (0.888 per-fold) while preserving genuine SLE signal (`Pool 2` 108/12, `Pool 3` 19/7, `Pool 4` 35/42)[^1].
     - Even across unseen processing pools, a single canonical interferon-stimulated gene (`pb_ENSG00000133106`, `EPSTI1`) achieves 0.947 ROC AUC on the 2,000-gene probe sample (nearly matching LightGBM 0.949; dropping it lowers AUC to 0.884), triggering `one_feature`[^2].
   * **Experiments:**

     | Evaluation (3-pool LOGO on `n=223`, ROC AUC) | Linear | Selected Linear | RandomForest | LightGBM | Single feature / Shuffled |
     |---|---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.931 | — | — | 0.939 | 0.465 / 0.468 (shuf) |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.888 | 0.910 | 0.903 | 0.949 | 0.947 (`pb_ENSG00000133106`) |
     | Official `probe group` (2,000 random genes, across pools) | 0.752 | — | 0.712 | 0.923 | 0.972 (IID LGBM, gap +0.023) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop `Pool 1.0` (38 controls) and apply 3-pool LOGO (`n=223`) (implemented) | Holds out each mixed-class processing pool (`Pools 2, 3, 4`); `log1p`-CPM and `shortcut_meta_*` dropped | Blocks 100%-control `Pool 1.0` confounding completely; shows +0.122 non-linear spread over linear (`probe task`); min 7 controls/fold clears BioGAPs >=5 floor | `Pool 2` remains 90% SLE (108/12); single interferon gene (`EPSTI1`) reaches 0.947 (`one_feature`) |
     | B | Keep all 261 donors IID in `2nd Tier` | Retains `Pool 1.0` under random donor splits | Full 261-donor BioGAPs count | Leaves 100%-control `Pool 1.0` (38/0) batch confounding unblocked (inflates Linear AUC to 0.992) |
     | C | Retire as `No` | Excludes cohort on single-gene interferon dominance + residual `Pool 2` prevalence shift | Strictly guards against `one_feature` dominance and clinical case-control treatment shift | Drops the only SLE single-cell pseudobulk cohort |

   * **Recommendation:** A (or C if human curators judge single-gene interferon separation too dominant for core TabArena). **Decision:** A, B, or C?

   [^1]: **LEAK-15** / **SPLIT-29** (Must): class-imbalanced processing pools (`Pool 1.0` 38/0) require dropping the single-class pool and grouping by pool to block batch shortcuts.
   [^2]: **TP-4** (Should): a single Type-I interferon gene (`pb_ENSG00000133106`) reaches 0.947 ROC AUC on the 2,000-gene probe sample (`one_feature`).
