---
unique_name: cfdna_5hmc_cancer_detection
name: cfDNA 5hmC-Seal plasma (GSE89570)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2017'
domain: medical & healthcare
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE89570
- https://doi.org/10.1038/cr.2017.121
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 2: genome-wide 5hmC-Seal profiles of plasma cfDNA from 245 cancer patients (colorectal, gastric, pancreatic, liver, thyroid), 96 healthy people and 71 with benign disease, open on GEO with the disease state and site per sample; a real blood-test task from a case-control cohort, a little over 400 plasma samples.
- Source: Li, Zhang, Lu, ..., He and Liu, "5-Hydroxymethylcytosine signatures in circulating cell-free DNA as diagnostic biomarkers for human cancers", Cell Res 27(10):1243-1257 (2017), doi 10.1038/cr.2017.121 (PMC5630683; erratum 2019); GEO GSE89570 (submitted 2016-11-05; Fudan University, University of Chicago, Northwestern). As published: one processed matrix (`GSE89570_Processed_Data.txt.gz`, 15 MB, gene-body read counts: `gene`, `pos`, then one column per sample) over 604 GEO samples: 412 plasma (disease state cancer 245, healthy 96, benign 71; `disease site` colon, stomach, pancreas, liver, thyroid or healthy), 96 tumours and 96 adjacent tissues; age and sex per sample. Series design: "421 + 11 individual (90 healthy individuals, 260 cancer patients, 71 patients with benign disease from China; 6 healthy individuals, 5 caner patients from the United States)".
- Use case: a clinician decides from one blood draw whether a patient needs a diagnostic work-up for cancer and for which organ; the paper: "this new strategy could lead to the development of effective, minimally invasive methods for diagnosis and prognosis of cancer from the analyses of blood samples". Fit approximate: patients "recently diagnosed" against healthy and benign controls, not a screened population (`Selection Bias`, USE-8). Collection: patients recruited at several hospitals over time, no date per sample; sample titles such as `SHBPL000002CAC` look like running numbers (an order to check); type Clinical Study.
- Split: leaf [L-FORCED.random] (Random · `ForcedIIDFromTemporal`) because the use case meets later patients [CLI.meets], no date is recorded [CLI.dated] and no order is confirmed (Order and windows step → Forced step); open: whether the sample numbers give an order of arrival, and whether the hospitals (Huashan, PUMCH, Shanghai Cancer Center, US samples) are recorded for a place split.
- Siblings and duplicates: `cancerseek_blood_cancer_detection` (`TBD -> Yes`, priority 3: protein and ctDNA mutation blood test, 1,817 people) is the closest task; `cfdna_targeted_methylation_gse97923`, `cfmedip_plasma_cancer_detection`, `gse243474_cfdna_medip_profiles` and `cfchip_sclc_subtyping` (this run) are other plasma-epigenomics sets; no duplicate. External collections: none found.
- Better data: none clean. GSE112679 (Cai et al., Gut 2019, 5hmC-Seal on 2,554 subjects for liver cancer) is larger, but its GEO note of 2023-06-05 says "the 'diagnosis' and 'BCLC stage' characteristics have been removed from the Sample records" after a sample mix-up. GSE263030 (PLCO trial plasma, 201 colorectal cases diagnosed within 36 months and 402 controls, 5hmC; a prediagnostic design that fits screening better) masks its labels ("Must contact NCI CDAS to unmask clinicopathologic characteristics"); both leads, no record made.
- Papers and pages: Li et al. 2017 (above).
- Metric: the paper reports the diagnostic performance of its weighted 5hmC models in training and validation sets (AUC by abstract and summary; full text not read), so the fallback `roc_auc` for cancer against non-cancer, `log_loss` for the organ (MET-5, MET-8).
- Risks for /add-dataset: map the matrix's numeric column ids to GSM records and their labels (unverified); collection site and country confounded with the label (healthy and cancer samples from different hospitals and the US; Class-dependent Recording, LEAK-39); tissue samples to drop; count normalisation fitted per fold (LEAK-31); about 400 plasma samples and tens of thousands of genes.
- Priority: gap + (multiclass for the organ is thin), use case 0 (stated, approximate fit), source + (Cell Research paper, GEO), shape 0 (about 400 plasma samples), risk - (case-control design confounded with site).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- cfDNA 5hmC-Seal plasma (GSE89570): Task ME2: cancer present / tissue of origin from plasma cfDNA 5hmC; binary or multiclass; 421 individuals, processed matrix; access: open (GEO); the paper's use: Proposal only, no experiments: candidate set for ME2 (leave-one-study-out, AUROC, sens@99% spec); remarks: Counts over genomic regions (thousands to 100k+); collection site likely confounded with label.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME2_GSE89570` (`412` plasma samples x `19,100` gene-body raw 5hmC read counts, float32, `0.034 GiB`, `0.00%` NaN, `1,420` zero-variance cols droppable under `CLEAN-5`, SHA-256 `c846073d6097...`; `245` cancer [colon 78, stomach 62, thyroid 46, pancreas 34, liver 25] vs `167` non-cancer [96 healthy + 71 benign]; tissue/adjacent samples already stripped and GSM IDs cleanly mapped). **Key wrinkles verified directly from Parquet:** (1) **Severe `Class-dependent Recording` (`LEAK-13`/`LEAK-33`/`LEAK-39`, `BIO-CC`)**: BioGAPs already collapsed hospital labels to `collection_site` (`China` 401 vs `US` 11) because hospital prefixes embedded in `patient_id` are 1:1 confounded with organ/healthy status (`SHZ` 90/90 healthy, `HXG` 34/34 pancreas, `HXJ` 46/46 thyroid, `SHD` 25/25 liver, `MAC` 5/5 US colon, `MAZ` 6/6 US healthy) — `patient_id` MUST be dropped from `X` (`LEAK-33`), and residual hospital-processing batch effects inside the 5hmC counts remain an irremovable risk to disclose in `## Review` (`Selection Bias`, `USE-8` approximate fit). (2) **Unnormalized raw counts**: total library `row_sum` is higher in cancer (median `6.64M` pos vs `5.38M` neg, univariate `row_sum_AUC = 0.576`); per-sample CPM/log1p or fold-safe normalization should be evaluated cleanly without whole-table scaling (`LEAK-31`).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/cfdna_5hmc_cancer_detection/dataset.py` (412 plasma samples x 17,680 per-sample CPM 5hmC genes); the AI recommends keeping at 2nd Tier due to hospital-by-organ recruitment confounding.

**Main points:** Accept residual hospital-batch confounding after stripping hospital-prefixed IDs and library depth?

**Record judgment:** valid 2nd Tier with disclosed confounding risk. Per-sample CPM removes raw read-depth imbalance (`row_sum_AUC = 0.576`), `patient_id` is stripped, and multi-family signal holds cleanly (Stage B ROC-AUC 0.795 linear, 0.799 LightGBM vs 0.45–0.47 shuffled).

**Issues for the curator:**

1. **Keep at 2nd Tier with disclosed hospital-by-organ batch confounding, or retire?**

   * **Problem:**
     - Originating hospital prefixes in raw `patient_id` correlate one-to-one with healthy status and specific cancer organs (`SHZ` 90/90 healthy, `HXG` 34/34 pancreas, `HXJ` 46/46 thyroid, `SHD` 25/25 liver)[^1].
     - Dropping `patient_id` removes the explicit identifier and per-sample CPM removes library-size bias, but pre-analytical blood-processing differences between hospitals cannot be stripped from the gene counts[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep at 2nd Tier with per-sample CPM and explicit leak note (implemented) | ships definition while disclosing irremovable hospital-batch risk | preserves benchmark access to classic Li et al. 2017 plasma 5hmC cohort with benign controls | hospital processing may partially inflate cancer-vs-healthy score |
     | B | Retire as `No` (`Class-dependent Recording`) | excludes GSE89570 in favor of cleaner `pancancer_cfdna_5hmc_gse202988` | zero hospital-confounding risk | drops a well-known 5hmC cohort with 71 benign disease controls |

   * **Recommendation:** A for BioGAPs 2nd Tier, deferring to `pancancer_cfdna_5hmc_gse202988` for clean Tier-1 5hmC benchmarking. **Decision:** A or B?

   [^1]: **LEAK-33** / **LEAK-39** (Must): identifiers encoding confounded recruitment hospitals must be dropped, and class-dependent recording must be audited and disclosed.
   [^2]: **LEAK-14** / **BIO-CC**: residual pre-analytical batch differences across single-class sites cannot be removed purely by column dropping.
