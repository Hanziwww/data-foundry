---
unique_name: imvigor210_checkpoint_response
name: IMvigor210 (atezolizumab, urothelial cancer; IMvigor210CoreBiologies)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2018'
domain: medical & healthcare
problem_type: Binary Classification
source_links:
- http://research-pub.gene.com/IMvigor210CoreBiologies/
- https://pubmed.ncbi.nlm.nih.gov/29443960/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> Yes`, priority 2: objective response to atezolizumab (anti-PD-L1) in metastatic urothelial cancer from pre-treatment tumour RNA-seq, TMB and clinical covariates, the largest open cohort of its kind; a real treatment decision, but about 300 evaluable patients and a package whose host refused the connection today.
- Source: Mariathasan et al. 2018, "TGFβ attenuates tumour response to PD-L1 blockade by contributing to exclusion of T cells", Nature 554:544-548 (doi 10.1038/nature25501), biomarker analysis of the phase 2 trial IMvigor210 (two cohorts: cisplatin-ineligible first line, and after platinum); data in the R package IMvigor210CoreBiologies "under the CC-BY license" (as cited by the easierData Bioconductor package, which redistributes it). As published (not read, the host research-pub.gene.com refused the connection on 2026-12-01): about 348 patients with RNA-seq counts over the transcriptome, best confirmed overall response by RECIST (CR, PR, SD, PD), TMB, immune phenotype, IC and TC PD-L1 levels, overall survival; the proposal's 298 evaluable patients is unverified. Raw reads at EGA (accession not checked).
- Use case: an oncologist deciding whether to start a PD-(L)1 inhibitor for a patient with metastatic urothelial cancer, from the pre-treatment biopsy; fit direct for the response label (approximate: the patients are trial participants all treated). Collection: patients enrolled over the trial's accrual (Samples over time), no date per row in the package (Time lost); the response is read during follow-up after treatment starts (varying delay); one row per patient; type Clinical Study.
- Split: leaf [L-FORCED.random] (Random · `ForcedIIDFromTemporal`) because later patients ([CLI.meets]), no date per patient ([CLI.dated] no), no order to rebuild ([ORDER.order] no), nothing measurable ([FORCED.test]), and no period or recurring unit to group ([FORCED.groups] no). Open: whether the package keeps a site or enrolment order, and whether the two trial cohorts (lines of therapy) should be a group (USE-10).
- Siblings and duplicates: `gide_melanoma_checkpoint_response`, `gse78220_melanoma_antipd1_response`, `liu2019_melanoma_pd1_response` (other cancers and cohorts of the same task, this run, not screened here): no duplicate.
- Better data: CRI iAtlas immune checkpoint inhibitor modules (https://www.cri-iatlas.org/, data on Synapse; ISB and the Cancer Research Institute, 2020): primary sequencing of 12 immuno-oncology trials harmonised (STAR and Salmon on hg38), IMVigor210 among them; larger and pan-cancer, counts not verified; no record.
- Papers and pages: Mariathasan et al. 2018; Rosenberg et al. 2016 and Balar et al. 2017 (Lancet, the trial cohorts); many reanalyses (TIDE, easier, IO score papers).
- Metric: none found for prediction (the paper tests associations, not a ranked classifier; the abstract and the easierData page read); the proposal's AUROC and AUPRC are not a source; so the fallback (`roc_auc`, `log_loss`; MET-8).
- Risks for /add-dataset: the responder rule (CR/PR against SD/PD, and the not-evaluable patients) must be fixed (USE-5); post-treatment variables and survival must leave the features (LEAK-10); count normalisation over all samples in the package (LEAK-30); about 20k-30k genes on ~300 rows (TP-5, TP-8); the package host may be gone, then easierData or EGA.
- Priority: gap 0, use case + (a treatment decision the paper's biomarker aim serves), source + (Nature paper, the trial), shape 0 (about 300 patients), risk - (better data found, unclear responder rule, download host).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- IMvigor210 (atezolizumab, urothelial cancer; IMvigor210CoreBiologies): Task R1: objective response to PD-L1 blockade from pre-treatment RNA-seq (+TMB, clinical); binary; 298 patients with RNA-seq x ~20k genes; access: open (CC BY 3.0 R package); the paper's use: Proposal only, no experiments: R1 cohort; leave-one-cohort-out AUROC/AUPRC; remarks: Package URL from memory, not in the proposal; verify. SD rule for responder must be fixed.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `R1_IMVIGOR210` (N=298 strictly pre-treatment `timepoint='pre'` urothelial carcinoma patients; 31,099 HGNC raw counts, 0% missing, zero z-score leak `frac_z_like=0.0`, library-size `p>0.11`; `responder`: 68 pos / 230 neg, 22.8% pos; CC-BY-3.0 `IMvigor210CoreBiologies`). Largest standalone cohort in R1, firmly passing updated `BIO-TP5` **Tier 1** (`N=298, N_min=68`, ~22.7 positives/fold) and anchor cohort of pooled 16-cohort R1 RNA-seq LOCO (`N=1,210`). Stage 2 cleaning notes: strip direct leak `recist_raw` (`LEAK-10`), drop **5,115 (16.4%) zero-variance genes** (`CLEAN-5`, leaving 25,984 genes), and apply `BIO-WIDE` memory protocol.

## Review

**Outcome:** added. Largest pre-treatment immunotherapy RNA-seq anchor cohort (N=298 urothelial carcinoma, atezolizumab) with zero leaks and confirmed signal; recommended to ship.

**Main points:** Confirm preserving the 175 sparse rare-gene tie groups and single-cohort random split.

**Record judgment:** valid anchor cohort. Stage-A full-column scan found zero leaks and zero z-scoring; Stage-B probes confirmed real signal (LightGBM AUROC 0.616 vs 0.525 shuffled; Linear 0.584).

**Issues for the curator:**

1. **Preserve the 175 sparse rare-gene count-tie groups as distinct biological features?**

   * **Problem:**
     - Across N=298 tumors, 175 groups of distinct low-expression lncRNA/LOC genes coincide numerically because they share raw count 1 in the same single patient and 0 elsewhere[^1].
     - Dropping one gene from each pair would arbitrarily discard distinct HGNC symbols based on sample-size sparsity.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Preserve all active HGNC genes (implemented) | keeps 25,984 non-constant genes and accepts `dataset_duplicate_columns` | faithful to assay without arbitrary gene deletion | 554 sparse columns are numerically identical in this sample |
     | B | Deduplicate identical gene columns | drops 554 coincident rare-gene columns | silences duplicate-column check | arbitrarily discards biological gene identities |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **CLEAN-22** (Should): distinct biological features are preserved rather than silently pruned by ad-hoc filters.

## Reference

@article{mariathasan2018imvigor210,
  title={TGF{\beta} attenuates tumour response to PD-L1 blockade by contributing to exclusion of T cells},
  author={Mariathasan, Sanjeev and Turley, Shannon J and Nickles, Dorothee and Castiglioni, Alessandra and Yuen, Kobe and Wang, Yulei and Kadel III, Edward E and Koeppen, Hartmut and Astarita, Jillian L and Cubas, Rafael and others},
  journal={Nature},
  volume={554},
  number={7693},
  pages={544--548},
  year={2018},
  doi={10.1038/nature25501}
}
