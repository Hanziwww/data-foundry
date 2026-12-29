---
unique_name: target_gdc_pediatric_survival_multiomics
name: NCI TARGET pediatric multi-omics & 36-month overall survival cohort (GDC)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
tags:
- AI-Filled (Verify)
- Dated Event Log
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Varying Delay'
- Many features
- Non-IID (Temporal)
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
collection_period: 1986-2016
domain: medical & healthcare
required_split:
- Temporal (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/nature25795
- https://portal.gdc.cancer.gov/
- https://api.gdc.cancer.gov/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: NCI TARGET pan-pediatric-cancer multi-omics cohort (N=4,502 across 9 pediatric cancer projects; 3,113 with 19,938-gene RNA-seq) predicting 36-month overall survival (`os_36m_event`), a large open-tier pediatric oncology prognosis benchmark with recorded `year_of_diagnosis` (1986–2016), minus one point for late-year administrative censoring (`2015–2016`) and modality-presence confounding.
- Source: Ma et al., "Pan-cancer genome and transcriptome analyses of 1,699 paediatric leukaemias and solid tumours", *Nature* 555:371-376 (2018, DOI 10.1038/nature25795); NCI GDC Open-Tier TARGET release (9 projects: `TARGET-AML` 2,255, `TARGET-ALL-P2` 883, `TARGET-NBL` 808, `TARGET-ALL-P3` 178, `TARGET-OS` 156, `TARGET-WT` 128, `TARGET-RT` 69, `TARGET-CCSK` 13, `TARGET-ALL-P1` 12). BioGAPs `MO1_TARGET_GDC_PEDIATRIC` as audited: 6 blocks — clinical (`4,502 × 44`), RNA (`3,113 × 19,938`), Mut (`2,310 × 8,797`), miRNA (`2,185 × 1,881`), Meth (`919 × 27,578`), CNA (`458 × 59,104`). Target `os_36m_event`: 1,113 deceased (`1`), 2,752 alive past 36m (`0`), 637 `<NA>` (14.15% = 330 censored early + 307 missing -> 3,865 labeled; 28.8% positive).
- Use case: a pediatric oncologist at initial diagnosis predicting 3-year overall survival from baseline clinical pathology and tumor RNA-seq to stratify treatment intensity and relapse monitoring; fit approximate (fixed-horizon binary projection dropping lost-to-follow-up rows; USE-1, BIO-CENS). Collection: patients diagnosed from 1986 to 2016 with `year_of_diagnosis` recorded per row (285 missing, 97.9% of which also lack survival), fixed 36-month survival outcome (`Samples: Over Time`, `Time: Dated`, `Target: Varying Delay` in raw GDC TARGET survival follow-up, projected to fixed 36m horizon; one row per patient); type `Dated Event Log` (SPLIT-34: raw rows record diagnosis year).
- Split: leaf `[L-ORDER.windows]` (Temporal · windows on `year_of_diagnosis` with a 3-year closed-outcome-window gap per SPLIT-10) because the model predicts outcomes for later newly diagnosed children (`[LOG.meets]` cases after the data, `[ORDER.order]` yes, `[ORDER.windows]` yes over 1986–2014); open: 285 rows lack `year_of_diagnosis` (279 of them already have `<NA>` target), and BioGAPs also defines cancer-type/project splits (`project_id` is cancer type, not hospital).
- Siblings and duplicates: `target_pediatric_relapse_transcriptome` (GeneICL pediatric relapse classification subset; distinct task & endpoint from full 9-project 36-month OS multi-omics under PROV-7). External collections: BioGAPs (`MO1_TARGET_GDC_PEDIATRIC`), NCI GDC.
- Better data: none found for open-tier pediatric pan-cancer multi-omics survival (checked GDC, PedcBioPortal, Kids First).
- Papers and pages: Ma et al. 2018 *Nature* (TARGET pan-cancer landscape); NCI GDC TARGET portal.
- Metric: pediatric survival benchmarks evaluate C-index / time-dependent AUC; for fixed-horizon 36m binary survival no single threshold is fixed (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **CRITICAL `BIO-CENS` Step 0 administrative censoring trap (`LEAK-24`, `SPLIT-9`)**: in `year_of_diagnosis == 2016` (n=22), 68.2% are early censored (`15/22`) leaving 6 deaths vs 1 survivor (`85.7%` apparent mortality!); in `2015` (n=266), 25.2% are early censored (`38.2%` mortality vs `24.6%–35.9%` in 2009–2012) -> MUST apply Step 0 administrative cutoff (`year_of_diagnosis <= 2014`, or `<= 2013` for strict 3-year follow-up) BEFORE dropping remaining `<NA>` targets; (2) **Modality-presence confounding (`LEAK-13`)**: `modality_present_rna/mut/meth/cna` strongly predict `os_36m_event` (`p <= 2.77e-07`, driven by `project_id` `p=1.84e-47`) -> MUST drop all `modality_present_*`, `aliquot_id_*`, `n_modalities_present`, all `OS/EFS` & `censoring_status_*` columns; (3) drop 2 all-NaN columns (`tumor_stage`, `tumor_grade`, `CLEAN-5`); (4) primary Clinical + RNA aligned subset (n~2,700+ labeled after Step 0) vs all-patient clinical-only; auxiliary CNA/Meth/Mut/miRNA blocks documented separately for Stage 2. Open public NCI GDC API.
- Priority: gap 0, use case + (real pediatric oncology prognosis), source + (NCI GDC open-tier TARGET), shape + (N>3,000 labeled across 9 pediatric cancers with diagnosis years), risk - (2015–2016 administrative censoring cutoff required, modality-presence confounding, multi-block alignment).

## Reference

@article{ma2018target,
  title={Pan-cancer genome and transcriptome analyses of 1,699 paediatric leukaemias and solid tumours},
  author={Ma, Xiaotu and Liu, Yu and Liu, Yanling and Alexandrov, Ludmil B and Edmonson, Michael N and Gawad, Charles and Zhou, Xin and Li, Yongjin and Rusch, Michael C and Easton, John and others},
  journal={Nature},
  volume={555},
  number={7696},
  pages={371--376},
  year={2018},
  doi={10.1038/nature25795}
}
