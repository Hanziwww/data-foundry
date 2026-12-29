---
unique_name: cfmedip_plasma_cancer_detection
name: cfMeDIP plasma (GSE275598)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: medical & healthcare
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE275598
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 2: 93 plasma cfMeDIP-seq profiles (77 paediatric brain tumours, 16 non-neoplastic) for a liquid-biopsy tumour-or-not task; about 3 negatives per test fold, between `parkinsons` (retired) and `musk` (kept).
- Source: An, McCortney, Walshon, Leonard, Wray, McCord, DeCuypere and Horbinski, "Methylation profiling of plasma cell-free DNA in pediatric brain tumor patients", Acta Neuropathol 148(1):29 (2024), doi 10.1007/s00401-024-02795-x (PMC12194907); GEO GSE275598 (submitted 2024-08-24, Northwestern University, Lurie Children's Hospital); as published: one CPM-normalised matrix (`GSE275598_cpm_normalized.csv.gz`) over genomic windows (very wide), the class in each sample's source name.
- Use case: a paediatric neuro-oncologist tells a tumour from a non-neoplastic lesion, and its type, from a blood draw before surgery; fit approximate (a case series, controls from non-neoplastic patients).
- Split: leaf L-PLACE.units (clinical study, one patient per row); open: control counts per test fold under the planned split.
- Siblings and duplicates: `cns_tumor_methylation_classification` (tissue arrays, 2,801 tumours), `gse243474_cfdna_medip_profiles` and `cfdna_5hmc_cancer_detection` (plasma epigenomics, adults); no duplicate. External collections: none found.
- Papers and pages: An et al. 2024 (above); GEO: "Binomial GLMnet classifiers of tumor and tumor subtypes were built in training sets, and performance was evaluated in test sets", tumour against non-tumour "with 0.83 accuracy".
- Metric: accuracy with precision in a held-out test set (GEO summary).
- Fast reject refuted: a fast reject was proposed under `Too Small`, TP-5 and refuted by the reject check, because: TP-5 counts a class per test fold and in total: GSE275598 has 77 tumour and 16 non-neoplastic plasma samples, about 3 controls per fold, between parkinsons (8 in total, retired) and musk (13 per fold, kept); a real use exists (a liquid biopsy for paediatric brain tumours).
- Risks for /add-dataset: confirm GEO ships a processed cfMeDIP matrix with one sample per patient and who the non-neoplastic controls are; count controls per test fold under the planned split and apply TP-5 then; keep the binary task.
- Priority: gap 0, use case + (liquid biopsy), source +, shape - (93 rows, very wide), risk - (TP-5 borderline).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- cfMeDIP plasma (GSE275598): ME2: cancer vs non-cancer from cfMeDIP; 93 plasma samples; access: open (GEO); the paper's use: Proposal only, no experiments: candidate set for ME2; remarks: Tiny n, very wide.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME2_GSE275598` (`93 x 756,217` plasma cfMeDIP-seq windows, float32, `0.539 GiB`, `0.00%` NaN, `0` all-NaN, `0` zero-var, values in `[1.0, 18.193]` indicating shifted/1+log-CPM scale, SHA-256 `86e24853ed08...`; `77` pediatric brain tumours vs `16` non-neoplastic controls across `93` unique patients). **MAJOR NEW WRINKLE VERIFIED (`Class-dependent Recording`, `LEAK-14`/`LEAK-39`, `BIO-CC`):** `sequencing_platform` shows a **3.5x control-prevalence shift** across Illumina sequencers — `GPL24676` (NovaSeq 6000) has `52` tumours / `5` controls (`8.8%` ctrl), whereas `GPL34284` (NovaSeq X Plus) has `25` tumours / `11` controls (`30.6%` ctrl)! `sequencing_platform` MUST NOT be used as a feature (`LEAK-33`), and sequencer-driven read-distribution differences inside the `756,217` windows are a serious `LEAK-14` risk requiring explicit probe verification and `## Review` disclosure. Confirms `BIO-TP5` Tier 1 borderline size (`n=93`, `16` controls -> ~5 controls/test fold under 3-fold CV; binary `cancer_status` only, not 14-way subtypes) and extreme dimensionality (`p/N = 8,131` -> `BIO-WIDE` float32 protocol required).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/cfmedip_plasma_cancer_detection/dataset.py` (93 unique pediatric patients x 756,217 cfMeDIP-seq windows, zero errors and zero unaccepted warnings); the AI recommends careful human review of the 3.5x Illumina sequencer prevalence shift.

**Main points:** Accept or retire given the 3.5x sequencer control-rate shift and compact `n=93`?

**Record judgment:** borderline 2nd Tier (`N_min = 16` controls -> 5–6/fold, clearing `BIO-TP5` Tier 1; Stage A verified 0 leaks across all 756,217 windows; Stage B ROC-AUC 0.627 linear, 0.708 LightGBM vs 0.44–0.47 shuffled).

**Issues for the curator:**

1. **Keep at 2nd Tier or retire due to the 3.5x sequencer control-prevalence shift?**

   * **Problem:**
     - Non-neoplastic pediatric controls make up 30.6% (11/36) of NovaSeq X Plus (`GPL34284`) runs versus only 8.8% (5/57) of NovaSeq 6000 (`GPL24676`) runs[^1].
     - Dropping `sequencing_platform` removes the explicit covariate, but residual sequencer-specific read bias across the 756,217 windows cannot be eliminated from the processed CPM matrix[^1].
     - Only 16 non-neoplastic controls exist (5–6 per test fold in 3-fold CV), yielding high fold variance (`±0.10` AUROC)[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep at 2nd Tier with `sequencing_platform` dropped and explicit disclosure (implemented) | retains the rare pediatric brain-tumour liquid-biopsy dataset with `splits_test_minority_few` accepted | clears `N_min >= 15` floor; real multi-family signal; unique pediatric neuro-oncology modality | 3.5x sequencer shift remains an unremovable batch risk; high split variance |
     | B | Retire as `No` (`Class-dependent Recording`) | excludes GSE275598 from the benchmark | eliminates sequencer-confounding risk and `p/N = 8,131` noise | loses the sole pediatric brain cfMeDIP-seq dataset |

   * **Recommendation:** A for 2nd Tier pending human curator decision on sequencer confounding. **Decision:** A or B?

   [^1]: **LEAK-14** / **LEAK-39** / **BIO-CC**: sequencer imbalance across classes is a class-dependent recording risk that column dropping cannot fully undo.
   [^2]: **BIO-TP5** / **TP-5**: `N_min = 16 >= 15` meets the biomedical Tier-1 minimum (5–6 controls/test fold) with verified two-family signal above shuffled labels.
