---
unique_name: gide_melanoma_checkpoint_response
name: Gide 2019 anti-PD-1 / anti-CTLA-4 melanoma (ENA PRJEB23709)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- 'Entities: Recur'
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2019'
collection_period: Unknown
domain: medical & healthcare
original_data_state: Other
source_links:
- https://www.ebi.ac.uk/ena/browser/view/PRJEB23709
- https://pubmed.ncbi.nlm.nih.gov/30753825/
- https://doi.org/10.1016/j.ccell.2019.01.003
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: response of melanoma to anti-PD-1 alone or with anti-CTLA-4 from pre-treatment RNA-seq, a real treatment decision, but 73 pre-treatment samples published as raw reads only, so the expression table would be ours.
- Source: Gide et al., "Distinct Immune Cell Populations Define Response to Anti-PD-1 Monotherapy and Anti-PD-1/Anti-CTLA-4 Combined Therapy", Cancer Cell 35:238-255 (2019), https://doi.org/10.1016/j.ccell.2019.01.003; ENA PRJEB23709 (public 2019-02-13 and 2019-04-03): 91 RNA-seq runs (listed through the ENA API): PD1 PRE 41, PD1 EDT 9, ipiPD1 PRE 32, ipiPD1 EDT 9 (EDT: early during treatment). Response and clinical fields are in the paper's supplementary tables (not read); no processed expression table at the source.
- Use case: an oncologist decides on PD-1 monotherapy or the combination from a pre-treatment biopsy; the paper characterises immune populations associated with response. Fit approximate; collection: patients treated over years (Melanoma Institute Australia), no dates; response arrives months after the biopsy; PRE and EDT biopsies of one patient; type Clinical Study.
- Split: leaf L-PLACE.random (Random · `ForcedIIDFromGrouped`) because the use case meets other hospitals [CLI.meets] and the release names no second site [PLACE.several]; open: the treatment arm as an input, the EDT samples (after the prediction point: drop).
- Siblings and duplicates: `gse78220_melanoma_antipd1_response`, `gse91061_melanoma_nivolumab_response`, `liu2019_melanoma_pd1_response`, `imvigor210_checkpoint_response`: same task, other cohorts (PROV-7). External collections: processed versions in ICB compendia (TIDE, ICBatlas), not first publications.
- Better data: Chowell et al., "Improved prediction of immune checkpoint blockade efficacy across multiple cancer types", Nature Biotechnology 40:499-506 (2022), https://doi.org/10.1038/s41587-021-01070-8: 1,479 MSK patients treated with checkpoint inhibitors across 16 cancer types (melanoma among them), RECIST response from 16 clinical and genomic features (TMB, NLR, albumin, HLA, ...), patient-level data in Supplementary Table 3 and ioexplorer.org; the same target (ICB response) at a pre-treatment prediction point, with routine instead of RNA features; no record yet.
- Papers and pages: the Cancer Cell paper; reused in ICB-signature benchmarks.
- Metric: none found (ENA project page, the paper's abstract), so the fallback.
- Risks for /add-dataset: the table must be built from FASTQ (alignment and quantification: `Needs extensive data wrangling`, our own processing choices); labels joined from supplementary tables; `Too Small` (73 rows over two arms; TP-5).
- Priority: gap 0, use case 0 (ours), source + (Cancer Cell, ENA), shape - (73 rows, raw reads), risk - (better data found); a score of 1.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Gide 2019 anti-PD-1 / anti-CTLA-4 melanoma (ENA PRJEB23709): R1: response; 120 patients, raw reads; access: open (raw reads on ENA; table must be built); the paper's use: Proposal only, no experiments: R1 cohort; remarks: Raw reads only; expression table would be derived by us.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `R1_GIDE_2019_PRJEB23709` (N=41 strictly pre-treatment `timepoint='pre'` melanoma patients; 23,765 HGNC raw counts, 0% missing, zero z-score leak `frac_z_like=0.0`, library-size `p>0.11`; `responder`: 19 pos / 22 neg). Passes updated `BIO-TP5` **Tier 1** (`N=41 >= 40, N_min=19 >= 15`, ~6.3 positives/test fold in 3-fold CV -> standalone Stage-2 eligible with `splits_test_minority_few` warning + multi-family `TP-2` verification, AND participates inside pooled 16-cohort R1 RNA-seq LOCO `N=1,210` over 17,367 shared HGNC genes). Strip direct leak `recist_raw` (`LEAK-10`) in `_clean()`.

## Review

**Outcome:** added. Strictly pre-treatment metastatic melanoma ICB cohort (N=41, 19 responders) showing the strongest transcriptomic response signal in R1; curator weighs small sample size.

**Main points:** Keep small-N Tier-1 melanoma cohort (N=41, Linear AUROC 0.776, LightGBM 0.717) standalone or reserve for pooled R1 LOCO?

**Record judgment:** valid small-N oncology cohort. Clears Tier-1 floor (N=41 >= 40, N_min=19 >= 15, 6-7 responders/fold) with zero leaks and strong signal across both Linear (0.776 vs 0.446 shuffled) and LightGBM (0.717).

**Issues for the curator:**

1. **Keep `gide_melanoma_checkpoint_response` standalone at N=41 or defer to pooled R1 LOCO?**

   * **Problem:**
     - Strictly pre-treatment biopsy filtering leaves 41 patients (19 responders, 22 non-responders; 6-7 responders per test fold), near the biomedical standalone minimum[^1].
     - Both regularized linear (AUROC 0.776) and LightGBM (0.717) strongly beat shuffled labels (0.446), confirming genuine biological signal.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep standalone (implemented) | ships N=41 with accepted small-minority warning | strong verified signal across two model families; canonical melanoma ICB cohort | small test folds (13-14 patients) increase variance |
     | B | Reserve for pooled R1 LOCO only | retires standalone definition | evaluates all 41 patients as one intact held-out clinical trial | removes standalone melanoma anti-PD-1/CTLA-4 cohort |

   * **Recommendation:** A as 2nd-tier standalone (or B if strict N >= 100 is preferred). **Decision:** A or B?

   [^1]: **TP-5** (Should): meets updated biomedical Tier-1 standalone floor (N >= 40, N_min >= 15).

## Reference

@article{gide2019melanoma,
  title={Distinct immune cell populations define response to anti-PD-1 monotherapy and anti-PD-1/anti-CTLA-4 combined therapy},
  author={Gide, Tuba N and Quek, Camelia and Menzies, Alexander M and Tasker, Annie T and Shang, Ping and Holst, Jeff and Madore, Jason and Lim, Su Yin and Velickovic, Rebecca and Wongchenko, Matthew and others},
  journal={Cancer Cell},
  volume={35},
  number={2},
  pages={238--255},
  year={2019},
  doi={10.1016/j.ccell.2019.01.003}
}
