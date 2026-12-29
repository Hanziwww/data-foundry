---
unique_name: cptac_protein_phosphosite_from_rna
name: CPTAC proteogenomics on PDC (DREAM proteogenomics sub-challenges 2/3) / cptac_histology
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- Multi-target
collections:
- https://arxiv.org/abs/2611.23779
- BioGAPs
domain: biology & life sciences
source_links:
- https://pdc.cancer.gov
- https://doi.org/10.1016/j.cels.2020.06.013
- https://pdc.cancer.gov/
- https://proteomic.datacommons.cancer.gov/pdc/cptac-pancancer
- https://pypi.org/project/cptac/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: CPTAC tumour proteogenomics holds two candidate tasks, neither a clear tabular decision: the DREAM task predicts thousands of protein abundances from mRNA and copy number (100-200 tumours per cohort, a research imputation), and TabBioMed's `cptac_histology` predicts a histology the pathologist already called from 101 tumours.
- Source: the NCI Clinical Proteomic Tumor Analysis Consortium on the Proteomic Data Commons (https://pdc.cancer.gov, pan-cancer page), with the open `cptac` Python package; the challenge: Yang et al., "Community assessment of the predictability of cancer protein and phosphoprotein levels from genomics and transcriptomics", Cell Systems 11:186-195 (2020), https://doi.org/10.1016/j.cels.2020.06.013 (the NCI-CPTAC DREAM Proteogenomics Challenge). As published: per-cohort tables of RNA-seq, copy number, global proteomics (7-11k proteins) and phosphoproteomics (10-90k sites), joined by patient; the challenge trained on 77 breast and 105 ovarian tumours and tested on 108 and 82 (a search summary). TabBioMed task #6 (`cptac_histology`, arXiv 2611.23779): 101 UCEC tumours x 12,592 proteins, endometrioid 80 vs serous 21.
- Use case: for the DREAM task, a researcher infers protein levels for tumours profiled by RNA only; no actor acts on one row's prediction (fit approximate at best, USE-1). For `cptac_histology`, the histology comes from the pathologist's slide before proteomics is run, so the prediction serves no decision (SEL-7 reading, not checked against the source). Collection: tumour specimens of closed CPTAC studies, measured once, no time; type Experimental Results.
- Split: leaf L-EXP.kind (Grouped · `UnseenGroup`, the cancer cohort) because the proposal's leave-one-cohort-out meets a cancer type the training lacks [EXP.meets] and the cohort is a column [EXP.kind-key]; open: whether the use case is a new tumour of a known type [EXP.repeated] instead.
- Siblings and duplicates: no CPTAC record; TCGA RNA tasks (`tcga_pancancer_tumor_type`, `tcga_*_2y_survival_omics`) use other data. External collections: TabBioMed (`cptac_histology`); the DREAM challenge on Synapse.
- Better data: not searched (the task, not the size, is the issue).
- Papers and pages: Yang et al. 2020; the 2nd-place team's write-up (Ardigen) and a BMC Bioinformatics paper on sub-challenge 2; Dou et al., Cell 2020 (UCEC proteogenomics).
- Metric: the DREAM sub-challenge 2 scored the mean over proteins of the Pearson correlation between predicted and observed abundance across samples, with NRMSE as the secondary score (challenge description, as summarised by participants; the paper's text not read); a deliberate leaderboard choice (MET-4), for a multi-output target. TabBioMed: ROC AUC for `cptac_histology`.
- Risks for /add-dataset: thousands of targets (one table per protein or a multi-output container; `Multi-target`); PDC data-use click-through; joins across omics by patient; `cptac_histology` is `Too Small` territory (21 serous) and probably SEL-7.
- Priority: gap 0, use case 0 (research imputation), source + (CPTAC, Cell Systems), shape 0 (100-200 tumours per cohort), risk - (multi-output, joins); a score of 1.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" (); item 43: "TabBioMed: A Large-Scale Benchmark for Biomedical Tabular Learning" (https://arxiv.org/abs/2611.23779).
- CPTAC proteogenomics on PDC (DREAM proteogenomics sub-challenges 2/3): Task PR2: protein and phosphosite abundance from tumour mRNA + CNA; multi-output regression; 100-200 tumours per cohort (>1,000 across 10 cohorts), 7-11k proteins and 10-90k phosphosites; access: open (PDC CPTAC DUA click-through, CC BY 4.0 proteomics); RNA/CNA from GDC open tier; the paper's use: Proposal only, no experiments: PR2, leave-one-cancer-cohort-out, per-target Pearson r (DREAM best 0.50-0.53 proteins); remarks: Thousands of targets: a multi-output task; would need one target or a set of per-target tables.
- cptac_histology: binary; 101 x 12592; domain Proteomics. Binary classification of endometrioid (0) versus serous (1) carcinoma from CPTAC UCEC tumour proteomics (umich), aligned to MSSM baseline histological annotations. One tumour profile per patient; clear-cell, mixed and unrecorded histologies are excluded. The release contains 101 patients: 80 endometrioid and 21 serous. Normal-tissue profiles and clinical annotations are excluded from the features; access: open (PDC, CC-BY-4.0); the paper's use: TabBioMed task #6: Five stratified outer folds use three-fold inner CV for hyperparameter selection; primary metric ROC-AUC; 21-23 models default + HPO (per-dataset scores in the repo, not extracted); remarks: Tiny n (101 patients, 80/21) with 12,592 protein features; endometrioid vs serous from UCEC tumour proteomics (Dou et al. 2020, Cell).

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `PR2_CPTAC_PDC_GDC` (N=1,028 primary tumors across 10 CPTAC-2/3 cancer cohorts & 189 TMT plexes; 4 blocks rebuilt from NCI PDC CC-BY-4.0 + GDC open tier: RNA `60,669` [1,027 non-null] + CNA `60,603` [1,013 non-null] -> TMT Proteome `15,094` [36.0% NaN] + Phosphoproteome `126,662` [83.3% NaN]; zero global z-score leak `frac_z_like=0.0`). Non-standard cross-modality 141,756-target regression (`BIO-MULTI`): full structured specification noted separately for Stage 2, plus optional clearly labeled representative single-target biomarker projection (e.g., `ERBB2`/`EGFR` abundance from RNA+CNA, ~100% observed, grouped by `cohort` `[L-EXP.kind]`).

## Review

**Outcome:** added. Clearly labeled single-target oncology biomarker projection (`ERBB2`/HER2 TMT protein abundance from primary RNA-seq, N=1,027 across 10 cancer cohorts); full 141,756-target proteogenomics task documented separately.

**Main points:** Confirm shipping the single-target `ERBB2` cross-lineage projection while keeping the full multi-output task documented as non-standard.

**Record judgment:** valid single-target cross-modality projection. Stage-A scan found zero leaks and zero z-scoring; Stage-B probes confirmed strong unseen-cohort regression signal (LightGBM RMSE 1.177 vs 1.277 shuffled; Linear 1.299 vs 1.493).

**Issues for the curator:**

1. **Ship the single-target `ERBB2` RNA-to-protein projection (`N=1,027`, 10 cancer cohorts) or wait for multi-output framework support?**

   * **Problem:**
     - Native CPTAC proteogenomics predicts 15,094 proteins and 126,662 phosphosites (36%-83% missing) from RNA + CNA, exceeding single-target tabular interfaces[^1].
     - Projecting onto clinically actionable `ERBB2` (HER2, 0% missing) preserves genuine cross-modality cross-cancer generalization (`cohort`-grouped) in v2 today.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship single-target `ERBB2` projection (implemented) | N=1,027 x 57,616 RNA features grouped by 10 cancer cohorts | immediate verified cross-modality regression benchmark (LightGBM RMSE 1.177 vs 1.277 shuffled) | represents 1 biomarker out of 141,756 native proteogenomic targets |
     | B | Park until multi-output support exists | keeps record as `TBD -> 2nd Tier` without v2 folder | avoids single-target simplification | excludes CPTAC proteogenomics from current tabular benchmarks |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **USE-5** (Should): representative single-target projections of multi-output benchmarks are clearly labeled as `fit="approximate"` projections.

## Reference

@article{yang2020cptac,
  title={Community assessment of the predictability of cancer protein and phosphoprotein levels from genomics and transcriptomics},
  author={Yang, Mi and Petralia, Francesca and Li, Zhi and Li, Hongyang and Ma, Weiping and Song, Xiaoyu and Kim, Sunkyu and Lee, Hyunwoo and Yu, Han and Lee, Boreom and others},
  journal={Cell Systems},
  volume={11},
  number={2},
  pages={186--195},
  year={2020},
  doi={10.1016/j.cels.2020.06.013}
}
