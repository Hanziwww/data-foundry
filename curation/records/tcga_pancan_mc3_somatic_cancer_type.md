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

## Review

**Outcome:** added. The TCGA PanCanAtlas MC3 somatic mutation plus GISTIC2 copy-number cohort (`10,106` unique patients x `1,458` panel-union features across `21` cancer families) is defined in `datasets/_dev/biogaps/tcga_pancan_mc3_somatic_cancer_type/dataset.py` with 0 bundle errors and 0 task-probe flags; the AI recommends shipping it as a strong, distinct somatic DNA pan-cancer benchmark alongside MSK-MET 2021 and OrigiMed.

**Main points:** Confirm retaining all 249 patients missing GISTIC2 CNA calls un-imputed (issue 1), and confirm shipping this somatic DNA modality alongside the bulk RNA-seq TCGA sibling `tcga_pancancer_tumor_type` (issue 2).

**Record judgment:** strong Tier-1 21-class pan-cancer DNA benchmark (`10,106` patients, smallest test fold class = `26`, `lightgbm log_loss 0.8561` / macro ROC-AUC `0.981`, `0` task flags, Probe 23 `flag = false`), with a minor class-skewed CNA missingness block (`2.46%` of rows) quantified below.

**Issues for the curator:**

1. **Keep the 249 TCGA patients missing GISTIC2 CNA calls un-imputed rather than dropping them or dropping CNA?**

   * **Problem:**
     - Exactly 249 of the 10,106 patients (2.46%) lack all 714 `cna_*` and 3 `dna_cna_*` features, skewed toward `Skin` (105 of 466 = 22.5%) and `Neuroendocrine` (17 of 179 = 9.5%) versus under 2% in most other families[^1].
     - Missingness indicators alone score only 0.512 macro ROC-AUC (`probe leak` and full NaN-mask LightGBM) and reduce dummy log loss by just 0.0189 (2.7276 vs 2.7465, 0.7% of dummy loss)[^2].
     - Dropping the 717 CNA columns would nearly double LightGBM log loss (1.2377 vs 0.6775 on fold 0), proving GISTIC2 copy-number variation provides massive genuine biological signal.
   * **Experiments:**

     | Feature set / Probe | Features (`p`) | Log loss (fold 0 / 5-split task) | Macro ROC-AUC |
     |---|---|---|---|
     | Dummy baseline (5 splits) | — | 2.7461 | 0.500 |
     | Missingness indicators only (fold 0) | 1,458 masks | 2.7276 | 0.512 (`probe leak` 0.512) |
     | Mutations only (drop all 717 CNA cols, fold 0) | 741 | 1.2377 | — |
     | Full mutations + GISTIC2 CNA (fold 0 ablation) | 1,458 | 0.6775 | — |
     | LightGBM (5-split `probe task`, best untuned) | 1,458 | 0.8561 | 0.981 (beats dummy 5/5, skill +0.688; 0 flags) |
     | Random Forest (5-split `probe task`) | 1,458 | 1.2248 | 0.962 (skill +0.555) |
     | Selected Linear / Linear (5-split `probe task`) | 1,458 | 1.3660 / 1.6600 | 0.958 / 0.960 |
     | Single best feature (`dna_mut_total_nonsilent`) | 1 | 2.5536 | 0.761 (`probe leak` all-features 0.981, Probe 23 `flag = false`) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 10,106 patients and all 1,458 mutation+CNA features un-imputed (implemented) | retains all patients with natural 2.46% CNA missingness | preserves complete TCGA MC3 cohort and huge CNA signal (-0.560 log loss); missingness shortcut is tiny (0.512 AUC) | 22.5% of Skin tumours lack CNA calls |
     | B | Drop the 249 patients missing GISTIC2 CNA | restricts to 9,857 complete-case patients with both MC3 and CNA | 0.0% missingness; removes the Skin CNA missingness skew | removes 22.5% of Skin tumours (105 patients) |
     | C | Drop all 717 CNA columns | restricts to 741 mutation-only features | 0.0% missingness and keeps all 10,106 patients | destroys half the predictive signal (+0.560 log loss penalty) |

   * **Recommendation:** A, keeping all 10,106 patients and CNA features un-imputed (or B if zero-NaN strictness is preferred over retaining all 466 Skin tumours). **Decision:** A, B, or C?

   [^1]: **LEAK-13** (Must): class-dependent missingness across assay blocks must be audited and quantified.
   [^2]: **CLEAN-2** (Must): natural missing values stay un-imputed for the benchmark pipeline.

2. **Ship TCGA MC3 somatic DNA alongside the existing bulk RNA-seq TCGA record?**

   * **Problem:**
     - This dataset draws from the same underlying TCGA PanCanAtlas patients as the bulk RNA-seq record `tcga_pancancer_tumor_type` (and overlaps the TCGA subset inside PCAWG of `cuplr_wgs_tissue_of_origin`)[^1].
     - The input modality and clinical assay are fundamentally different: discrete somatic DNA mutations and GISTIC2 copy-number calls mapped to a 750-gene clinical DNA panel versus continuous bulk RNA-seq transcript expression across ~20,000 genes.
     - Both modalities represent distinct diagnostic assays used in clinical oncology, with DNA panel profiling being far more routine in FFPE CUP workups than RNA-seq.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship as a distinct somatic DNA modality alongside TCGA RNA-seq (implemented) | retains this 21-class DNA mutation+CNA cohort as its own benchmark | distinct clinical assay, feature space, and 21-family target; essential open reference for DNA panel CUP | shares underlying TCGA patients with bulk RNA-seq sibling |
     | B | Keep in 2nd Tier to avoid cross-modality patient overlap | defers to TCGA RNA-seq or MSK-MET 2021 | zero patient overlap across TCGA benchmarks | loses the only 21-class open exome DNA+CNA benchmark |

   * **Recommendation:** A, shipping TCGA MC3 DNA+CNA as a distinct clinical assay modality complementing MSK-MET 2021 and OrigiMed. **Decision:** A or B?

   [^1]: **PROV-6** / **PROV-7** (Should): datasets from the same cohort with genuinely distinct measurement modalities and feature spaces may ship side by side when the overlap is transparently documented.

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
