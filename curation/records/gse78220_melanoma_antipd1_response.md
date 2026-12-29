---
unique_name: gse78220_melanoma_antipd1_response
name: Hugo 2016 anti-PD-1 melanoma (GSE78220)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- 'Entities: Recur'
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2016'
collection_period: Unknown
domain: medical & healthcare
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE78220
- https://doi.org/10.1016/j.cell.2016.02.065
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: anti-PD-1 response from pre-treatment melanoma RNA-seq, a real treatment decision, but 28 biopsies of 27 patients (15 responders) against about 25k genes.
- Source: Hugo et al., "Genomic and Transcriptomic Features of Response to Anti-PD-1 Therapy in Metastatic Melanoma", Cell 165:35-44 (2016), https://doi.org/10.1016/j.cell.2016.02.065; GEO GSE78220 (public 2016-03-18): `GSE78220_PatientFPKM.xlsx` (genes x samples) and the series matrix (previewed): 28 samples, `anti-pd-1 response` (Progressive Disease 13, Partial Response 10, Complete Response 5), study site (UCLA 23, VIC 5), sex, age, M stage, overall survival, vital status, previous MAPK inhibitor, anatomical location, BRAF/NRAS/NF1 status, biopsy time (one on-treatment), stranded or not.
- Use case: an oncologist decides whether a metastatic melanoma patient starts anti-PD-1 therapy from a pre-treatment biopsy. The paper looks for correlates of response, not a predictor ("to find the correlates of response vs. non-response to the therapy", GEO overall design). Fit approximate (discovery cohort, the use case is ours); collection: patients treated over years at two sites, no dates; the response (RECIST) arrives weeks to months after the biopsy; type Clinical Study.
- Split: leaf L-PLACE.random (Random · `ForcedIIDFromGrouped`) because the use case meets other hospitals [CLI.meets] and two sites are too few groups [PLACE.several]; open: Pt27's two biopsies (group them), the one on-treatment biopsy (drop).
- Siblings and duplicates: `gse91061_melanoma_nivolumab_response`, `gide_melanoma_checkpoint_response`, `liu2019_melanoma_pd1_response` (this run) and `imvigor210_checkpoint_response` (urothelial) are the same task on other cohorts (PROV-7); pooling the melanoma cohorts into one leave-one-cohort-out task is the proposal's plan. External collections: TIDE, ICBatlas and similar ICB compendia carry it.
- Better data: Chowell et al., "Improved prediction of immune checkpoint blockade efficacy across multiple cancer types", Nature Biotechnology 40:499-506 (2022), https://doi.org/10.1038/s41587-021-01070-8: 1,479 MSK patients treated with checkpoint inhibitors across 16 cancer types (melanoma among them), RECIST response from 16 clinical and genomic features (TMB, NLR, albumin, HLA, ...), patient-level data in Supplementary Table 3 and ioexplorer.org; the same target (ICB response) at a pre-treatment prediction point, with routine instead of RNA features; no record yet.
- Papers and pages: the Cell paper; reused in nearly every ICB-response signature paper (IMPRES, TIDE).
- Metric: none found (GEO page, the paper's abstract: an association study, no prediction scored), so the fallback.
- Risks for /add-dataset: `Too Small` (28 rows; TP-5); the response classes need a responder rule (CR/PR vs PD; no SD here); FPKM in an xlsx to reshape; overall survival and vital status are outcomes, not inputs (LEAK).
- Priority: gap 0, use case 0 (ours), source + (Cell, GEO), shape - (28 rows), risk - (better data found); a score of 1.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Hugo 2016 anti-PD-1 melanoma (GSE78220): R1: response; 28 patients; access: open (GEO); the paper's use: Proposal only, no experiments: R1 cohort; remarks: Tiny n (28).

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `R1_GSE78220` (N=26 strictly pre-treatment `timepoint='pre'` melanoma patients; 25,192 HGNC FPKM genes, 0% missing, zero z-score leak `frac_z_like=0.0`; 20 unstranded / 6 stranded `p=0.652`; `responder`: 14 pos / 12 neg). Falls in updated `BIO-TP5` **Tier 2** (`N=26 < 40`, `N_min=12 < 15`, 4 minority/fold in 3-fold CV -> **pooled 16-cohort R1 RNA-seq LOCO `N=1,210` strongly preferred over standalone `dataset.py`**). Strip direct leak `recist_raw` (`LEAK-10`) when pooling.

## Review

**Outcome:** not added; below standalone sample and minority-class floor (Too Small standalone; reserved for pooled multi-cohort R1 LOCO). Pre-treatment melanoma anti-PD-1 cohort holds only 26 patients.

**Main points:** Confirm reserving for pooled multi-cohort R1 LOCO rather than adding standalone?

**Record judgment:** Tier-2 small cohort (N=26: 14 responders, 12 non-responders; 20 unstranded / 6 stranded libraries, balanced p=0.652).

**Issues for the curator:**

1. **Leave out as standalone and reserve for pooled 16-cohort R1 LOCO?**

   * **Problem:**
     - Only 26 pre-treatment patients (12 non-responders, 4 per test fold) exist after excluding one on-treatment sample[^1].
     - Evaluating all 26 patients together as an intact external trial fold in pooled R1 LOCO avoids 8-9 row test splits.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out standalone / reserve for pooled LOCO (implemented) | keeps record `TBD -> 2nd Tier` without standalone folder | avoids 8-row test splits; preserves Hugo 2016 for LOCO | not evaluated standalone |
     | B | Add standalone | builds 26-row standalone folder | exposes canonical melanoma cohort directly | violates N >= 40 and N_min >= 15 floor |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Should): biomedical Tier-1 standalone floor requires N >= 40 and N_min >= 15.

## Reference

@article{hugo2016melanoma,
  title={Genomic and transcriptomic features of response to anti-PD-1 therapy in metastatic melanoma},
  author={Hugo, Willy and Zaretsky, Jesse M and Sun, Lu and Song, Chunying and Moreno, Blanca Homet and Hu-Lieskovan, Siwen and Berent-Maoz, Beata and Pang, Jia and Chmielowski, Bartosz and Cherry, Grace and others},
  journal={Cell},
  volume={165},
  number={1},
  pages={35--44},
  year={2016},
  doi={10.1016/j.cell.2016.02.065}
}
