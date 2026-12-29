---
unique_name: cfdna_targeted_methylation_gse97923
name: Targeted cfDNA methylation sets (GSE97923, GSE97932)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2020'
domain: medical & healthcare
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE97923
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE97932
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: targeted cfDNA methylation at 888 regions in serum of 773 colon cancer patients (GSE97923) and 654 lung cancer patients (GSE97932); the releases hold no non-cancer controls and no outcome, so the proposed cancer-against-non-cancer task cannot be built; only colon against lung from two separately deposited series is left.
- Source: GEO GSE97923, "Cell-free DNA methylation markers in diagnosis and prognosis of common cancers (COAD)", and GSE97932, the same for lung cancer (LUNC); both submitted 2017-04-18, public 2020-01-01; contributors Krawczyk, Wang, Flagg and Kang Zhang (UCSD); no PubMed id linked. Design: "Base-pair resolution DNA methylation across 888 genomic ~100bp regions was analyzed in circulating tumor DNA (ctDNA) extracted from serum of 773 colon cancer patients" (654 lung cancer patients in GSE97932). As published (previewed): one processed matrix per series, samples x 888 regions of methylation fractions with NA, the same 888 columns in both (a few region names spreadsheet-mangled, `Oct-65`); every sample record says only "sample type: cell-free DNA", titles `COAD.ct-<n>` and `LUNC.ct-<n>`.
- Use case: the series' stated aim is diagnosis, surveillance and prognosis of colon and lung cancer from cfDNA, but no control, stage or outcome is released; colon against lung among patients known to have one of the two is no decision a clinician makes (USE-2), so no use case fits the release as it stands. Fit none yet; collection unknown (no dates, no centre); type Clinical Study.
- Split: leaf not reached: no target the use case would act on [CLI.meets]; open: whether the paper behind the series (not found) or the authors hold controls and outcomes.
- Siblings and duplicates: `cfdna_5hmc_cancer_detection`, `cfmedip_plasma_cancer_detection`, `gse243474_cfdna_medip_profiles` (this run) and `cancerseek_blood_cancer_detection` are other liquid-biopsy sets; no duplicate. The curator's proposal names GSE112679 as having lost its labels in 2023 (confirmed: GEO note of 2023-06-05). External collections: none found.
- Better data: see `cfdna_5hmc_cancer_detection` (labelled cases and controls); no search beyond it.
- Papers and pages: the two GEO series; no paper found (GEO lists none; one search).
- Metric: none found (GEO pages; no paper), so the fallback `roc_auc` if a binary task is ever built (MET-8).
- Risks for /add-dataset: no label beyond the series itself (`No Good Target (yet)` if no paper turns up); a colon-against-lung label equals the deposit, so any batch difference between the two series gives it away (Class-dependent Recording, LEAK-39); the region panels were chosen on tissue data, possibly including these patients.
- Priority: gap 0, use case 0 (none fits the release), source 0 (GEO only, no paper), shape + (1,427 samples x 888 regions), risk - (no usable target, series confounded with the only label).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Targeted cfDNA methylation sets (GSE97923, GSE97932): ME2: cancer vs non-cancer; 773 and 654 samples; access: open (GEO); the paper's use: Proposal only, no experiments: candidate sets for ME2; remarks: Two related series, likely one study; GSE112679 named as having lost its labels in 2023; GRAIL CCGA / NHS-Galleri not available.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME2_GSE97923` (`773 x 888` serum ctDNA targeted bisulfite methylation fractions in `[0.0, 1.0]`, `29.87%` NaN, `19` all-NaN cols, `8` zero-variance cols, SHA-256 `7c16afbab9bf...`; companion `ME2_GSE97932` holds `654 x 888`, `25.19%` NaN, `12` all-NaN cols, `13` zero-variance cols). **Upstream critique 100% confirmed by Parquet inspection:** standalone `ME2_GSE97923` contains **`n_classes = 1`** (`773/773` COAD, `positive_rate = 1.0`, `0` non-cancer controls, `0` clinical outcomes -> **unusable standalone** under `SEL-3` / `No Good Target / Scientific Discovery`). Pairing `ME2_GSE97923` + `ME2_GSE97932` (`1,427 x 888`, COAD vs LUNC) still fails `USE-2` (no clinical COAD-vs-LUNC blood-only decision among known cancer patients), confounds the target 1:1 with the separate GEO series (`Class-dependent Recording`, `LEAK-14`/`LEAK-39`), lacks any linked peer-reviewed publication (`PROV-8`), and contains **`12` Excel-date-mangled CpG column names** (`cpg_Oct_65`, `cpg_Oct_66`, `cpg_Nov_62`, `cpg_Jan_24`, `cpg_Apr_07`, `cpg_Jun_11`, etc. -> `PROV-12`). Standalone `ME2_GSE97932` (`cfdna_targeted_methylation_gse97923_duplicate`) is screened as `No` (`Duplicate`, `No Good Target / Scientific Discovery`, `Class-dependent Recording`); neither standalone single-class Parquet can ship in Stage 2.

## Review

**Outcome:** not added; single-class release with no controls and deposit-confounded pairing. Standalone GSE97923 contains 773 colon cancer samples with zero non-cancer controls or clinical outcomes, and pairing it with GSE97932 (654 lung cancer samples) confounds the binary cancer label one-to-one with the separate GEO deposits.

**Main points:** Leave out until matched controls or clinical outcomes are released?

**Issues for the curator:**

1. **Leave out as having no usable target?**

   * **Problem:**
     - Standalone GSE97923 contains 773 colon cancer serum samples and zero non-cancer controls or outcomes, leaving a single constant class[^1].
     - Pairing GSE97923 with GSE97932 (654 lung cancer samples) turns the class label into the GEO deposit identity, offers no realistic clinical decision among known cancer patients, lacks a linked peer-reviewed publication, and contains 12 spreadsheet-corrupted probe names[^2][^3][^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out (implemented) | keeps no Stage-2 folder and recommends `No` or holding at `TBD -> 2nd Tier` until controls arrive | avoids a single-class or deposit-confounded benchmark | none found |
     | B | Build paired COAD vs LUNC | combines GSE97923 and GSE97932 into 1,427 rows | none found | label equals GEO deposit; no clinical decision; no published paper |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **SEL-3** (Must): every dataset needs a real supervised prediction target with at least two classes or a valid outcome.
   [^2]: **LEAK-14** / **LEAK-39** (Must): class-dependent recording where each class comes from a separate deposit or assay run cannot be cleaned away.
   [^3]: **USE-2** (Must): the prediction must support a concrete real-world decision.
   [^4]: **PROV-8** / **PROV-12**: cite the primary publication and audit upstream identifier corruption (`cpg_Oct_65`, `cpg_Nov_62`, `cpg_Jan_24`).
