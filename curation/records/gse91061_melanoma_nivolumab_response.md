---
unique_name: gse91061_melanoma_nivolumab_response
name: Riaz 2017 nivolumab melanoma (GSE91061)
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
year: '2018'
collection_period: Unknown
domain: medical & healthcare
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE91061
- https://doi.org/10.1016/j.cell.2017.09.028
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: nivolumab response from melanoma RNA-seq in the CheckMate 038 trial, a real treatment decision, but only 51 pre-treatment samples (10 responders, PR or CR; 16 SD, 23 PD, 2 unknown) against about 22k genes.
- Source: Riaz et al., "Tumor and Microenvironment Evolution during Immunotherapy with Nivolumab", Cell 171:934-949 (2017), https://doi.org/10.1016/j.cell.2017.09.028; GEO GSE91061 (public 2018-01-23), "109 RNASeq samples (58 On-treatment and 51 Pre-treatment) from 65 patients": FPKM, raw counts, rlog matrices and a cytolytic score; series matrix (previewed): `visit` (Pre 51, On 58) and `response` (PD 48, SD 34, PRCR 23, UNK 4 over all 109 samples). Prior ipilimumab status and mutation data are in the paper's supplement (not read).
- Use case: an oncologist decides whether a melanoma patient (ipilimumab-naive or -progressed) receives nivolumab, from a pre-treatment biopsy. The paper studies how tumours evolve on therapy, not a predictor. Fit approximate; collection: trial patients enrolled over time, no dates; the RECIST response arrives months after the biopsy; pre and on-treatment biopsies of one patient; type Clinical Study.
- Split: leaf L-PLACE.random (Random · `ForcedIIDFromGrouped`) because the use case meets other hospitals [CLI.meets] and the release names no site [PLACE.several]; open: keep pre-treatment rows only (the on-treatment rows are after the decision), and the responder rule for SD.
- Siblings and duplicates: `gse78220_melanoma_antipd1_response`, `gide_melanoma_checkpoint_response`, `liu2019_melanoma_pd1_response` (this run), `imvigor210_checkpoint_response`: same task, other cohorts (PROV-7). External collections: TIDE, ICBatlas and similar compendia.
- Better data: Chowell et al., "Improved prediction of immune checkpoint blockade efficacy across multiple cancer types", Nature Biotechnology 40:499-506 (2022), https://doi.org/10.1038/s41587-021-01070-8: 1,479 MSK patients treated with checkpoint inhibitors across 16 cancer types (melanoma among them), RECIST response from 16 clinical and genomic features (TMB, NLR, albumin, HLA, ...), patient-level data in Supplementary Table 3 and ioexplorer.org; the same target (ICB response) at a pre-treatment prediction point, with routine instead of RNA features; no record yet.
- Papers and pages: the Cell paper; widely reused in ICB-signature benchmarks.
- Metric: none found (GEO page, the paper's abstract), so the fallback.
- Risks for /add-dataset: `Too Small` (51 pre-treatment rows, 10 responders; TP-5); on-treatment samples must not enter (LEAK: after the prediction point); responder definition (SD: USE-5).
- Priority: gap 0, use case 0 (ours), source + (Cell, GEO), shape - (51 rows), risk - (better data found); a score of 1.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Riaz 2017 nivolumab melanoma (GSE91061): R1: response from pre-treatment RNA-seq; 51 pre-treatment of 109 samples; access: open (GEO); the paper's use: Proposal only, no experiments: R1 cohort; remarks: Tiny; pre/on-treatment pairs per patient.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `R1_GSE91061` (N=49 strictly pre-treatment `timepoint='pre'` melanoma patients — on-treatment biopsies already removed; 22,065 HGNC raw counts, 0% missing, zero z-score leak `frac_z_like=0.0`; `responder`: 10 pos / 39 neg). Under updated `BIO-TP5` (`N_min >= 15` Tier 1 floor), `N_min=10` (~3.3 positives/test fold) places `R1_GSE91061` in **Tier 2** -> **pooled 16-cohort R1 RNA-seq LOCO (`N=1,210`) strongly preferred over standalone `dataset.py`**. Strip direct leak `recist_raw` (`LEAK-10`) when pooling.

## Reference

@article{riaz2017nivolumab,
  title={Tumor and microenvironment evolution during immunotherapy with nivolumab},
  author={Riaz, Nadeem and Havel, Jonathan J and Makarov, Vladimir and Desrichard, Alexis and Urba, Walter J and Sims, Jennifer S and Hodi, F Stephen and Mart{\'i}n-Algarra, Salvador and Mandal, Rajna and Sharfman, William H and others},
  journal={Cell},
  volume={171},
  number={4},
  pages={934--949},
  year={2017},
  doi={10.1016/j.cell.2017.09.028}
}
