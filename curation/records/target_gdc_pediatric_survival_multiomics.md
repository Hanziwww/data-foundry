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

## Review

**Outcome:** added. NCI TARGET pediatric cancer 36-month survival cohort (Clinical + 19,575 active RNA-seq genes, N=2,385) with mandatory Step 0 administrative cutoff and leak-free 3-year-gap temporal windows; recommended to ship.

**Main points:** Sign off on the temporal horizon and 3-year closed-outcome gap (window 2 trains on 43.1%) and the Step 0 `<= 2014` cutoff.

**Record judgment:** valid temporal multi-omics oncology cohort after critical censoring remediation. Stage-A scan found zero leaks and zero global z-scoring; Stage-B temporal probes confirmed real forward-in-time signal (Linear AUROC 0.634 vs 0.518 shuffled; LightGBM 0.633 vs 0.494).

**Horizon:**

* **Verdict:** Keep 3 expanding annual windows (`2014`, `2013`, `2012`) with a strict 3-year closed-outcome gap (high confidence).
* **Length:** 1 calendar year per test window (`year_of_diagnosis`), matching annual pediatric oncology consortium reporting and giving 207-250 test patients (76-93 deaths) per window[^1].
* **Gap:** 3 unique calendar years (`gap=3`, training on `<= window_year - 4`), ensuring every training patient diagnosed on or before Dec 31 of `window_year - 4` completed their entire 36-month survival follow-up before Jan 1 of the test year[^2].
* **Time frame:** Raw TARGET spans 1986-2016, but `2016` has 68.2% early censoring (85.7% apparent mortality under naive dropna) and `2015` jumps to 25.2% early censoring; our mandatory Step 0 administrative cutoff ends the dataset at `2014` (leaving 110 patients from `2011` unused inside window 0's gap)[^3].
* **Options:**

  | | Option | What it does | Test windows | Pro | Con |
  |---|---|---|---|---|---|
  | A | 3 annual windows, 3-year gap (implemented) | tests 2014, 2013, 2012; trains <=2010, <=2009, <=2008 | 3 windows: 230, 207, 250 rows (train shares 66.6%, 57.9%, 43.1%) | zero 36-month open-window leakage; captures real temporal RNA drift (PSI up to 7.07) | window 2 (`2012`) trains on 43.1% (<50% floor); 3 windows vs 30 IID splits |
  | B | 3 annual windows, 2-year gap | tests 2014, 2013, 2012; trains <=2011, <=2010, <=2009 | 3 windows: 230, 207, 250 rows (train shares 71.2%, 66.6%, 57.9%) | every window trains on >50% of rows | patients diagnosed in late `window_year - 3` still have open 36-month outcome windows during test year |
  | C | 2 annual windows, 3-year gap | tests 2014, 2013 only | 2 windows: 230, 207 rows (train shares 66.6%, 57.9%) | both windows >50% train share | drops below minimum of 3 temporal test windows |

* **Recommendation:** A, accepting window 2's 43.1% train share as a principled exception to protect the 36-month closed-outcome gap. **Decision:** A, B, or C?

[^1]: **SPLIT-15** (Should): 3 annual windows are the maximum achievable under a 3-year gap and accrual span.
[^2]: **SPLIT-10** (Must) and **SPLIT-14** (Should): closing the 36-month survival window before test start requires `gap=3`, motivating the documented curator exception for window 2's 43.1% train share.
[^3]: **LEAK-24** (Must): Step 0 administrative cutoff (`year_of_diagnosis <= 2014`) removes right-censoring distortion before dropping remaining `<NA>` targets.

**Issues for the curator:**

1. **Confirm shipping the primary aligned Clinical + RNA-seq block (`N=2,385`) while documenting auxiliary TARGET omics blocks separately?**

   * **Problem:**
     - Auxiliary somatic mutation (`n=2,310`), miRNA (`n=2,185`), 27K methylation (`n=919`), and CNA (`n=458`) blocks have severe block-wise missingness that strongly confounds survival via cancer project (`p <= 2.77e-07`)[^1].
     - Shipping the primary aligned Clinical + RNA-seq table with all `modality_present_*` flags stripped prevents modality-presence leakage while retaining 2,385 patients.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Primary Clinical + RNA-seq only (implemented) | N=2,385 with 19,575 active genes + 13 clinical variables (19,588 features) | eliminates modality-presence confounding; clean temporal benchmark | omits sparser Mut/miRNA/Meth/CNA blocks (documented separately) |
     | B | Inner-join all 5 modalities | restricts to patients with all 5 blocks | full multi-omics columns | collapses sample size below 400 and concentrates on a single cancer project |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-13** (Must): block-missingness indicators confounded with outcome must be excluded from model features.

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
