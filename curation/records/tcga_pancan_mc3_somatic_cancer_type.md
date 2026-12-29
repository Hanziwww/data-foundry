---
unique_name: tcga_pancan_mc3_somatic_cancer_type
name: TCGA PanCanAtlas MC3 Somatic Mutation + GISTIC2 CNA Clinical Panel Cohort
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Random (IID)
- Many features
- Many class
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
collection_period: 2006-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.cels.2018.03.002
- https://api.gdc.cancer.gov/data/1c8cfe5f-e52d-41ba-94da-f15ea1337efc
- https://gdc.cancer.gov/about-data/publications/pancanatlas
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 10,106 TCGA PanCanAtlas primary tumors with harmonized MC3 somatic mutations + GISTIC2 copy-number calls mapped to the 750-gene clinical panel union across 21 harmonized cancer families (min class 80, only 2.77% NaN), distinct DNA-genomic modality from RNA-seq sibling `tcga_pancancer_tumor_type`.
- Source: Ellrott et al., "Scalable Open Science Approach for Mutation Calling of Tumor Exomes Using Multiple Genomic Pipelines" (MC3), Cell Systems 6(3):271-281.e7 (2018; doi 10.1016/j.cels.2018.03.002; NCI GDC Open-Tier Public Access) + TCGA-CDR (Liu et al. 2018) + GISTIC2 CNA; BioGAPs `D1_TCGA_PANCAN_MC3_PANEL` (`10,106` unique patients × `1,515` features [`750` mut + `750` cna + `14` dna_*], 21-class `harmonized_cancer_family` [min `80` Eye, max `1,287` Gynecologic], `2.77%` overall NaN [`24` all-NaN cols + `21` zero-var cols + `249` rows missing CNA], `1` tumor/patient verified).
- Use case: tissue-of-origin classification of tumors from somatic DNA mutation and copy-number profiles mapped to clinical sequencing panel genes (`USE-1` 2026-11-11 amendment); fit approximate (resected primary tumors stand in for CUP metastases; `Selection Bias` for TCGA project enrollment). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-FORCED.random]` Random · `ForcedIIDFromTemporal` (one primary tumor per patient, no collection dates in parquet; note TCGA Tissue Source Site [TSS] encoded in `patient_id` barcode `TCGA-<TSS>-*` is heavily confounded with cancer project so TSS-grouped CV can remove entire classes, documented as open review point as in `tcga_pancancer_tumor_type`).
- Siblings and duplicates: `tcga_pancancer_tumor_type` (`TBD -> Yes`, priority 3) predicts 33 TCGA tumor types from **bulk RNA-seq** on overlapping TCGA patients, whereas this module predicts 21 harmonized cancer families from **somatic DNA mutations + CNA** (`PROV-7` distinct clinical assay modality — though patient overlap with `tcga_pancancer_tumor_type` and `cuplr_wgs_tissue_of_origin` PCAWG-TCGA subset is flagged for curator decision under `PROV-6`/`PROV-7`); `msk_met_2021_somatic_cancer_type` & `origimed_china_pancan_2022_somatic` are disjoint clinical cohorts. External collections: BioGAPs (`D1_TCGA_PANCAN_MC3_PANEL`).
- Better data: none for open pan-cancer WES MC3 + GISTIC2 across 21 cancer families.
- Papers and pages: Ellrott et al. 2018 (Cell Systems, PMID 29596782); Hoadley et al. 2018 (Cell).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) Drop `24` all-NaN cols, `21` zero-var cols, constant `dna_panel_genes_measured`, `patient_id` (contains TCGA TSS code!), `sample_id`, `cohort`, `centre`, `seq_assay_id`, `gene_panel`, and `cancer_type` (`LEAK-10`/`LEAK-33`/`CLEAN-5`); (2) audit whether missingness of CNA (`249` rows = `2.5%`) is class-conditional (`LEAK-13`); (3) note `PROV-6`/`PROV-7` patient overlap with RNA-seq `tcga_pancancer_tumor_type`; open NCI GDC public tier.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (approximate CUP fit), source + (NCI GDC / Cell Systems 2018), shape + (10,106 patients, 21 classes, min 80, ~1,470 active features, only 2.8% NaN), risk - (same underlying TCGA patients as RNA-seq record, 249 missing-CNA rows).

## Reference

@article{ellrott2018scalable,
  title={Scalable Open Science Approach for Mutation Calling of Tumor Exomes Using Multiple Genomic Pipelines},
  author={Ellrott, Kyle and Bailey, Matthew H and Saksena, Gordon and Covington, Kyle R and Kandoth, Cyriac and Stewart, Chip and Hess, Julian and Ma, Singer and Chiotti, Kami E and McLellan, Michael and Sofia, Heidi J and Hutter, Carolyn and Getz, Gad and Wheeler, David and Ding, Li},
  journal={Cell Systems},
  volume={6},
  number={3},
  pages={271--281.e7},
  year={2018},
  doi={10.1016/j.cels.2018.03.002}
}
