---
unique_name: tcga_multiomics_pfi_survival
name: TCGA open-tier multi-omics with TCGA-CDR endpoints (PanCanAtlas)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Target: Varying Delay'
- Many features
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
domain: medical & healthcare
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://gdc.cancer.gov/about-data/publications/pancanatlas
- https://doi.org/10.1016/j.cell.2018.02.052
- https://doi.org/10.1016/j.cell.2018.03.022
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> Yes`, priority 3: real pan-cancer patients with a curated follow-up endpoint (progression-free interval) and open omics blocks, a prognosis task none of the TCGA records covers; the survival target and the block-wise missing omics need a curator decision.
- Source: the TCGA Research Network's PanCanAtlas (NCI GDC publication page; 11,160 patients of 33 cancer types per the Zotero paper's count), with the clinical outcome resource TCGA-CDR of Liu et al., "An Integrated TCGA Pan-Cancer Clinical Data Resource to Drive High-Quality Survival Outcome Analytics", Cell 2018 (doi 10.1016/j.cell.2018.02.052). The GDC page lists TCGA-CDR-SupplementalTableS1.xlsx ("a curated resource of the clinical annotations for TCGA data", recommended first for survival outcomes), batch-corrected RNA-seq (EBPlusPlus), 450K and merged 27K/450K methylation, miRNA, RPPA, the MC3 mutation calls and copy-number segments; it states no per-file access labels (the page offers an open and a controlled manifest; the MC3 PUBLIC maf and the TCGA-CDR table are open, the ABSOLUTE-annotated maf is controlled). As a task: one row per patient, the endpoints OS, DSS, DFI and PFI as event plus time (right-censored), features the omics blocks and clinical columns.
- Use case: a clinician or tumour board, after resection and molecular profiling, estimates the patient's risk of progression (PFI) to choose surveillance or adjuvant treatment; fit approximate, because TCGA samples are surgical specimens of treatment-naive primaries profiled in a research programme. Collection: patients accrued over time into one programme (`Samples: Over Time`; whether the release dates each patient (a year of diagnosis) the pages read do not say, so no `Time:` tag), the endpoint is observed at the data cut and censored for patients without an event (`Target: Varying Delay`), one row per patient; type `Clinical Study`.
- Split: leaf [L-PLACE.groups] (Place step, via CLI.meets "at another hospital or site") if the actor is another hospital, because the tissue source site is a recorded unit and the Zotero paper's proposal holds sites out; open: whether the use case is another site or later patients (then CLI.dated: no per-patient date known, so the Order and windows step on a rebuilt order), and the cancer type as a group.
- Siblings and duplicates: `tcga_pancancer_tumor_type` (draft PR 67, the same PanCanAtlas, target tumour type), `tcga_coad_molecular_subtype`, `tcga_brca_2y_survival_omics`, `tcga_kirc_2y_survival_omics`, `tcga_ucec_2y_survival_omics` (per-cancer 2-year OS or PFI binaries from the same TCGA patients, another source paper and binary target), `mlomics_tcga_brca_subtype`: other tasks on overlapping patients (PROV-7). No record of the pan-cancer PFI as a time-to-event task. External collections: none found.
- Better data: none found (TCGA is the open pan-cancer reference; the Zotero paper itself proposes the task without experiments; searched GDC, the PanCanAtlas page, the sibling records).
- Papers and pages: Liu et al. 2018 (the endpoint definitions, with guidance on which endpoint to use for which cancer type); Hoadley et al. 2018 (Cell, doi 10.1016/j.cell.2018.03.022, the pan-cancer molecular classification). Zotero item 13 proposes MO1 with Uno's C-index and site hold-out (proposal, no experiments).
- Metric: none fixed by the data source; the Zotero proposal names Uno's C-index (a time-to-event measure, one of several in survival work, MET-5); so the fallback (MET-1), for example `roc_auc` on progression within a fixed horizon among patients with enough follow-up; inputs: the time and event columns, the horizon.
- Risks for /add-dataset: right-censoring (a fixed-horizon target drops patients censored before it, as the 2-year siblings do) and which endpoint (PFI is Liu et al.'s recommended one for most types, not all); omics blocks missing for most patients per block (block missingness by design; up to ~100k columns, a block choice and the row budget); the cancer type and tissue source site are strong group or shortcut columns; stage and grade are clinical columns known at resection; the mutation and copy-number files and the ABSOLUTE ones are in part controlled (check each file's tier); batch effects across sites (LEAK-checks); open data licence not stated.
- Priority: gap +, use case +, source +, shape - (big and wide, but block-missing, censored, and a survival target the benchmark has few precedents for; the many TCGA siblings take the gap point only partly).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- TCGA open-tier multi-omics with TCGA-CDR endpoints (PanCanAtlas): Task MO1: progression-free interval from clinical + whichever omics blocks exist; survival; 11,160 patients, 33 types, up to ~100k features; access: open (GDC open tier, no formal licence); the paper's use: Proposal only, no experiments: MO1, patient folds within type + tissue-source-site hold-out, Uno C-index; related records: `tcga_pancancer_tumor_type`, `tcga_coad_molecular_subtype` (TBD -> Yes / (no suggestion line)); remarks: Records use TCGA for other targets (tumour type, subtype); no TCGA survival record found. Block missingness by design.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `MO1_TCGA_GDC_CDR` (N=11,160 patients across 33 cancer types & 722 `tss` tissue source sites; 6 core blocks: clinical `11,160 × 59`, RNA `10,471 × 19,938`, CNA `11,048 × 59,284`, Meth27K `10,879 × 27,578`, Mut `10,098 × 18,952`, RPPA `7,806 × 487`, plus 20 full 450K methylation shards `17.4 GiB`). Primary target `pfi_12m_event`: 2,029 progressed / 7,285 event-free / 1,846 `<NA>` (16.54% = 1,593 early censored + 253 missing incl. all 200 TCGA-LAML). Four critical measured wrinkles for Stage 2: (1) **`BIO-CENS` Step 0 administrative censoring jump (`LEAK-24`)**: in `initial_pathologic_dx_year == 2013` (n=886), early censoring jumps to **27.4%** (vs 16.6%–20.9% in 2009–2012) and apparent 12m PFI rate spikes to **27.7%** (vs 18.5%–22.0%) -> evaluate `<= 2012` Step 0 cutoff and flag >15% attrition (`fit='approximate'`); (2) **Modality-presence confounding (`LEAK-13`)**: `modality_present_rna` (`p=1.38e-57`), `meth` (`p=1.29e-32`), `mut` (`p=2.33e-14`), `rppa` (`p=1.10e-07`) strongly predict `pfi_12m_event` via cancer type -> MUST drop all `modality_present_*`, `aliquot_id_*`, `n_core_modalities_present`, `all_5_core_modalities_present`, all `OS/DSS/DFI/PFI` & `censoring_status_*`; (3) drop all-NaN `gdc_gender` (`CLEAN-5`) and duplicate `birth_days_to`; (4) group on 722 `tss` sites (`[L-PLACE.groups]`), ship aligned Clinical + RNA primary block in `dataset.py`, and document extra blocks + 20 450K shards separately for Stage 2.

## Review

**Outcome:** added. Pan-cancer TCGA 12-month progression-free interval cohort (Clinical + 19,570 active RNA-seq genes, N=8,004 across 564 hospitals) with mandatory Step 0 cutoff and strong cross-hospital signal; recommended to ship.

**Main points:** Confirm Step 0 administrative cutoff (`<= 2012`) and shipping primary Clinical + RNA-seq while documenting auxiliary blocks and 17.4 GiB 450K methylation shards separately.

**Record judgment:** valid flagship pan-cancer multi-hospital benchmark. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed strong unseen-hospital signal across 564 sites (Linear AUROC 0.663 vs 0.475 shuffled; LightGBM 0.768 vs 0.491).

**Issues for the curator:**

1. **Confirm the Step 0 cutoff (`initial_pathologic_dx_year <= 2012`) and primary Clinical + RNA-seq scope?**

   * **Problem:**
     - Diagnosis year `2013` (n=886) jumps to 27.4% early censoring and a 27.7% apparent 12-month progression rate versus 18.5%-22.0% in 2009-2012, requiring an administrative cutoff before dropping `<NA>` targets[^1].
     - Auxiliary CNA, 27K methylation, mutation, RPPA, and 20 full 450K methylation shards (17.4 GiB) have cancer-confounded presence rates (`p <= 1.1e-07`) and exceed single-table tabular memory budgets[^2].
   * **Background:** TCGA tissue source site codes were prefixed (`TSS_`) so real NCI hospital code `NA` is not misread as missing; 564 sites show 31x feature clustering (18.9% same-site nearest neighbors vs 0.6% chance), confirming the need for `tss`-grouped CV.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | `dx_year <= 2012` + primary Clinical + RNA, `tss`-grouped (implemented) | N=8,004 across 564 unseen hospitals and 19,594 features (19,570 active genes + 24 clinical) | removes 2013 censoring distortion and modality-presence confounding; strong 0.768 LightGBM signal | omits auxiliary CNA/Meth/Mut/RPPA blocks (documented separately) |
     | B | Keep 2013 enrollments without Step 0 cutoff | retains ~640 extra patients | slightly larger N | injects 27.4% administrative right-censoring bias |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-24** (Must): administrative follow-up cutoff must precede dropping early-censored targets.
   [^2]: **LEAK-13** (Must): cancer-confounded `modality_present_*` indicators are stripped.

## Reference

@article{liu2018tcgacdr,
  title={An integrated TCGA pan-cancer clinical data resource to drive high-quality survival outcome analytics},
  author={Liu, Jianfang and Lichtenberg, Tara and Hoadley, Katherine A and Poisson, Laila M and Lazar, Alexander J and Cherniack, Andrew D and Kovatich, Albert J and Benz, Christopher C and Levine, Douglas A and Lee, Adrian V and others},
  journal={Cell},
  volume={173},
  number={2},
  pages={400--416},
  year={2018},
  doi={10.1016/j.cell.2018.02.052}
}
