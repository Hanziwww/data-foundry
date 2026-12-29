---
unique_name: tcga_atac_seq_tumours
name: TCGA ATAC-seq (Corces 2018, 410 tumours)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
domain: medical & healthcare
problem_type: Multiclass Classification
source_links:
- https://gdc.cancer.gov/about-data/publications/ATACseq-AWG
- https://doi.org/10.1126/science.aav1898
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: chromatin accessibility of 410 TCGA tumours of 23 cancer types; the tumour-type task it allows is the one `tcga_pancancer_tumor_type` covers with about 10,000 tumours of the same programme, and the proposal that names it parks it as trivially predictable.
- Source: Corces et al. 2018, "The chromatin accessibility landscape of primary human cancers", Science 362:eaav1898 (doi 10.1126/science.aav1898); GDC publication page: "410 tumor samples spanning 23 cancer types"; open files: pan-cancer raw and normalised count matrices (RDS, TXT), cancer-type-specific matrices, pan-cancer and per-type peak sets, a lookup table of TCGA sample identifiers, bigWigs per cohort, supplements S1-S10 (S1: cancer types, donor characteristics, sequencing statistics); the base-level mutation file is controlled. Rows and peaks not counted here (the paper reports about 560k pan-cancer peaks and technical replicates per sample).
- Use case: a pathologist or molecular tumour board determining the tissue of origin of a metastasis (cancer of unknown primary) from a molecular profile; the source is an atlas (discovery), the use case ours, as for `tcga_pancancer_tumor_type`; fit approximate (primary tumours of known type). Collection: banked specimens profiled once (no time dimension); replicates and donors recur; the type is set by pathology before profiling; type Experimental Results.
- Split: leaf [L-EXP.item] (Grouped · `Timeless`, the donor) because a new tumour of the kinds the data holds ([EXP.meets] a new item) and replicates per sample and donor ([EXP.repeated] yes). Open: none beyond replicate handling (LEAK-19).
- Siblings and duplicates: `tcga_pancancer_tumor_type` (`TBD -> Yes`, 3: the same TCGA programme and task, RNA-seq of about 10,000 primary tumours) is a superset of the tumours but another assay, so not the same data (PROV-7 needs a distinct task, which this lacks: a PROV-6 question for the curator); `tcga_splicing_psi`, `tcga_multiomics_pfi_survival` and the other TCGA records: other tasks.
- Better data: `tcga_pancancer_tumor_type` (GDC PanCanAtlas, 2018, about 10,000 tumours of 33 types against 410 of 23), already a record.
- Papers and pages: Corces et al. 2018; the proposal (item 13) parks it ("cancer type trivially predictable") as an extra block.
- Metric: none (an atlas; the GDC page and abstract read), so the fallback (multiclass `log_loss`; MET-8).
- Risks for /add-dataset: the normalised matrix is quantile-normalised over all samples (use raw counts, LEAK-30); about 560k peak features on 410 rows; clustering-derived subgroups must not be targets (SEL-4); probably trivial (TP-4).
- Priority: gap 0, use case 0 (written by us), source + (Science paper, GDC), shape - (410 tumours), risk - (better data in an existing record).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- TCGA ATAC-seq (Corces 2018, 410 tumours): Extra sparse block for MO1; parked as standalone (cancer type trivially predictable); access: open; the paper's use: Proposal only, no experiments: parked; extra block in MO1; remarks: Parked by the proposal itself.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `MO1_TCGA_ATAC_AWG` (N=403 unique TCGA tumors across 149 `tss` sites; `mo1_tcga_atac_awg.parquet` 403 × 562,714: 562,709 `float32` pan-cancer ATAC peaks). Four critical BioGAPs wrinkles measured: (1) **Registry metadata bug**: `biogaps_master_registry.csv` mislabels `primary_task_type='fixed_horizon_censored'`, whereas the actual parquet targets `cancer_type` (`multiclass_classification`, 23 classes, 0% NA) with no survival columns; (2) **Corrupted `x`-suffixed labels**: 31/403 rows carry `LGGx` (13), `ACCx` (9), and `GBMx` (9) instead of canonical TCGA `LGG`/`ACC`/`GBM` (verified 403/403 exact patient match to `MO1_TCGA_GDC_CDR`); (3) **Ultra-rare classes (`TP-8`, `BIO-TP5`)**: `CESC` (n=2) and `CHOL` (n=4) trigger `splits_class_missing` across 3-fold `tss`-grouped CV unless `CESC` (<3) is dropped with explicit `## Review` disclosure (or alternatively linked to `MO1_TCGA_GDC_CDR` `pfi_12m_event`: 58 pos / 278 neg / 67 NA); (4) mild `LEAK-30` note on pan-cancer union peak calling across the 403 tumors, and mandatory `BIO-WIDE` `float32` memory/probe protocol for 562,709 features.

## Review

**Outcome:** added. Ultra-wide pan-cancer TCGA tumor chromatin-accessibility (ATAC-seq) multiclass benchmark (401 tumors x 562,709 peaks across 22 normalized cancer types); curator weighs upstream per-cancer peak calling and IID split.

**Main points:** Confirm dropping unsplitable `CESC` (n=2), normalizing 31 corrupted labels, and keeping stratified IID CV despite upstream per-cancer peak calling.

**Record judgment:** valid ultra-wide epigenomics benchmark after fixing 3 BioGAPs registry/label bugs (mislabelled task type, 31 `LGGx`/`ACCx`/`GBMx` corrupted labels, unsplitable `CESC` n=2); Stage-B probes confirm massive signal (Linear log_loss 0.821 vs 4.206 shuffled; LightGBM 0.977 vs 3.063).

**Issues for the curator:**

1. **Confirm the 22-class stratified IID split (dropping `CESC` n=2) and unavoidable upstream per-cancer peak calling?**

   * **Problem:**
     - `CESC` contains only 2 tumors from a single tissue source site, making 3-fold CV impossible without dropping it (leaving 22 classes down to `CHOL` n=4, with 0/60 splits missing any class)[^1].
     - Grouping 22 classes by 148 `tss` sites drops classes on 56/60 folds, forcing stratified IID CV with `tss` preserved strictly as a provenance non-feature[^2].
     - The 562,709 pan-cancer union peaks were called per cancer type across all 403 tumors and merged in the original Corces 2018 release (5,058 lineage peaks reach ANOVA eta^2 >= 0.70, max 0.943 on `atac_ACC_67941`), an unavoidable upstream step of the public matrix[^3].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | 22-class IID (`CESC` dropped) with `tss` non-feature (implemented) | N=401 x 562,709 float32 peaks, 0/60 folds missing a class | fixes 31 corrupted labels; clean ultra-wide epigenomic benchmark (Linear log_loss 0.821) | cannot hold out whole `tss` sites; per-cancer peak calling used full-cohort labels |
     | B | Park as `TBD -> 2nd Tier` / non-standard only | excludes ultra-wide 562k-column table from standard tabular suite | avoids 225M-cell footprint and upstream per-cancer peak-calling caveat | loses the only chromatin-accessibility epigenomics dataset |

   * **Recommendation:** A as a 2nd-tier ultra-wide benchmark. **Decision:** A or B?

   [^1]: **TP-8** (Must): every class must appear in both train and test splits.
   [^2]: **SPLIT-6** (Should): when grouping drops classes across 56/60 folds, fall back to stratified IID with provenance non-feature.
   [^3]: **LEAK-30** (Must/Document): unavoidable upstream per-cancer peak definition across the full cohort is disclosed explicitly.

## Reference

@article{corces2018tcgaatac,
  title={The chromatin accessibility landscape of primary human cancers},
  author={Corces, M Ryan and Granja, Jeffrey M and Shams, Shadi and Louie, Bryan H and Seoane, Jose A and Zhou, Wanding and Silva, Tiago C and Groeneveld, Clarice and Wong, Christopher K and Cho, Seung Woo and others},
  journal={Science},
  volume={362},
  number={6413},
  pages={eaav1898},
  year={2018},
  doi={10.1126/science.aav1898}
}
