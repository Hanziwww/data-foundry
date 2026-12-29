---
unique_name: msk_met_2021_somatic_cancer_type
name: MSK MetTropism Pan-Cancer Targeted Sequencing Cohort (Nguyen et al., Cell 2022)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
decision_markers:
- Selection Bias
- Class-dependent Recording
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
original_source: Other
year: '2022'
collection_period: 2013-2021
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1016/j.cell.2022.01.003
- https://www.cbioportal.org/study/summary?id=msk_met_2021
- https://datahub.assets.cbioportal.org/msk_met_2021.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 25,775 unique solid-tumor patients profiled by clinical MSK-IMPACT targeted sequencing across 15 harmonized cancer families (min class 244), the largest pan-cancer clinical panel cohort for molecular tissue-of-origin classification (CUP diagnostics).
- Source: Nguyen et al., "Genomic characterization of metastatic patterns from prospective clinical sequencing of 25,000 patients", Cell 185(3):563-575.e11 (2022; doi 10.1016/j.cell.2022.01.003; cBioPortal `msk_met_2021`, Open Academic Terms); BioGAPs `D1_MSK_MET_2021` (`25,775` unique patients × `1,515` union-panel features [`750` `mut_*` + `750` `cna_*` + `14` `dna_*` mutational/SBS6 summaries + `gene_panel`], 15-class `harmonized_cancer_family` [min `244` Mesothelium, max `5,346` Gastrointestinal], `1` tumor per patient verified, `40.25%` NaN including `563` off-panel all-NaN columns + `18` zero-variance columns).
- Use case: a molecular tumor board or pathologist classifies the tissue of origin of a Cancer of Unknown Primary (CUP) from a clinical targeted DNA sequencing panel (MSK-IMPACT) when histology/IHC is inconclusive (matching OncoNPC / CUPLR and `USE-1`'s 2026-11-11 amendment for tissue-of-origin tools); fit approximate (patients with known primary sites at one tertiary cancer center stand in for CUP metastases; `Selection Bias` for tertiary-center sequencing referral mix). Collection `Samples: Over Time`, `Time: Lost` (no sequencing date per row, though `seq_assay_id` spans 3 chronological panel versions `IMPACT341` [1,801], `IMPACT410` [6,372], `IMPACT468` [17,602]); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (one center `MSK`, 1 tumor/patient -> cross-center transfer untested) or `[L-FORCED.random]` Random · `ForcedIIDFromTemporal` (dates lost; 3 panel versions are too few periods for temporal windows under `SPLIT-14`/`SPLIT-33`); open: whether panel-version missingness shift requires dropping/harmonizing panel-specific genes.
- Siblings and duplicates: **heavy cross-release MSK patient overlap (`PROV-6`)** with `msk_impact_2017_somatic_cancer_type` (`7,382` shared patients) and `msk_chord_2024_somatic_cancer_type` (`13,015` shared patients) — `D1_MSK_MET_2021` is the largest broad pan-cancer MSK release (`15` families vs `5` in CHORD), recommended as the primary MSK representative while 2017/2024 sit in `2nd Tier`; `cuplr_wgs_tissue_of_origin` (WGS, HMF+PCAWG), `origimed_china_pancan_2022_somatic` (East Asian panel, 0 overlap), and `tcga_pancan_mc3_somatic_cancer_type` (TCGA WES, 0 overlap) are independent cohorts. External collections: BioGAPs (`D1_MSK_MET_2021`).
- Better data: AACR Project GENIE is larger multi-center but Tier-B Synapse-registered / no-redistribution; among open Tier-A panels, `msk_met_2021` is the largest broad pan-cancer cohort.
- Papers and pages: Nguyen et al. 2022 (Cell, PMID 35120664); Moon et al. 2023 (Nat Med, OncoNPC).
- Metric: `log_loss` (`MET-11` multiclass fallback; CUP tissue-of-origin papers report top-1 accuracy/F1/AUROC side by side with no single cost matrix, and clinical triage needs calibrated probabilities); inputs none.
- Risks for /add-dataset: (1) **Drop `563` all-NaN off-panel columns and `18` zero-variance columns** in `_clean()` (`CLEAN-5`, leaving ~934 active panel features); (2) **Panel-version missingness shortcut (`LEAK-13`/`Class-dependent Recording`)**: `seq_assay_id` shifts over time with changing cancer mix (Breast `17.5%` in IMPACT341 -> `8.3%` in IMPACT468; Gynecologic `8.4%` -> `13.0%`), and off-panel genes added in IMPACT410/468 are NaN in IMPACT341, encoding panel version -> MUST drop `seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, `patient_id`, `sample_id`, `cohort`, `centre`, and `cancer_type` (direct finer target leak, `LEAK-10`), and measure panel-missingness shortcut in Stage 2 probes! (3) `PROV-6` cross-release MSK overlap documented; open cBioPortal download.
- Priority: gap + (`Multiclass Classification` is thin at 10.4%), use case 0 (approximate CUP fit), source + (Cell 2022 / cBioPortal), shape + (25,775 patients, 15 well-populated classes, min 244), risk - (panel-era missingness shift, 563 all-NaN cols, MSK cross-release overlap).

## Review

**Outcome:** added. The MSK MetTropism pan-cancer targeted sequencing cohort (`25,775` unique patients x `932` somatic panel features across `15` cancer families) is defined in `datasets/_dev/biogaps/msk_met_2021_somatic_cancer_type/dataset.py` with 0 bundle errors and 0 task-probe flags; the AI recommends shipping it as the primary Tier-1 MSK clinical panel benchmark while keeping the overlapping MSK-IMPACT 2017 and MSK-CHORD 2024 releases in 2nd Tier.

**Main points:** Confirm shipping MSK-MET 2021 as the primary MSK representative over its overlapping 2017 and 2024 siblings (issue 1), and confirm retaining natural IMPACT341/410/468 gene missingness un-imputed (issue 2).

**Record judgment:** strong Tier-1 multiclass somatic panel benchmark (`25,775` patients, `15` well-populated classes with smallest test fold class = `81`, `0` task flags, Probe 23 shared-profile lookup gain `-0.0022`).

**Issues for the curator:**

1. **Ship MSK-MET 2021 as the primary MSK clinical panel dataset while parking MSK-IMPACT 2017 and MSK-CHORD 2024 in 2nd Tier?**

   * **Problem:**
     - Three MSK-IMPACT cBioPortal releases overlap heavily in patients: MSK-MET 2021 (`n = 25,775`, `15` families) shares 7,382 patients with MSK-IMPACT 2017 (`n = 10,117`, `19` families) and 13,015 patients with MSK-CHORD 2024 (`n = 24,950`, `5` families)[^1].
     - MSK-MET 2021 combines large sample size (minimum class `Mesothelium` = 244, 81 per test fold) with broad 15-family tissue-of-origin coverage across IMPACT341, IMPACT410, and IMPACT468.
     - Shipping more than one MSK release in Tier 1 would double-count thousands of patients from the same hospital programme.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (5 splits) | 2.3298 | 0.500 | prior frequencies |
     | LightGBM (best untuned) | 0.9745 | 0.949 | beats dummy on 5/5 splits (skill +0.582); 0 task flags |
     | Random Forest | 1.2162 | 0.938 | skill +0.478 |
     | Linear (L2) | 2.1012 | 0.894 | skill +0.109 |
     | Single best feature (`mut_KRAS`) | 2.1780 | 0.603 | 5/5 splits |
     | Leak probe (3 splits) | — | 0.947 | top single `dna_mut_panel_gene_rate` 0.685; Probe 23 lookup gain -0.0022 (`flag = false`) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship MSK-MET 2021 in Tier 1 and park 2017/2024 siblings in 2nd Tier (implemented) | designates the 25,775-patient 15-class release as the sole Tier-1 MSK benchmark | largest broad pan-cancer MSK cohort; zero cross-release patient duplication in Tier 1 | leaves 4 extra rare families of 2017 and `IMPACT505` of 2024 in 2nd Tier |
     | B | Ship MSK-IMPACT 2017 or MSK-CHORD 2024 instead | substitutes a narrower (5-class) or smaller (10k) MSK release | either 19 classes (2017) or `IMPACT505` (2024) | smaller per-class counts or only 5 classes |
     | C | Ship multiple MSK releases in Tier 1 | includes overlapping releases together | exposes all three MSK snapshots | double-counts 7,382 to 13,015 Memorial Sloan Kettering patients |

   * **Recommendation:** A, shipping `msk_met_2021_somatic_cancer_type` as the primary Tier-1 MSK panel benchmark. **Decision:** A, B, or C?

   [^1]: **PROV-6** (Should): avoid duplicating heavily overlapping releases of the same hospital cohort in Tier 1.

2. **Retain natural IMPACT341/410/468 gene missingness un-imputed despite mild panel-era class shifts?**

   * **Problem:**
     - Genes added in IMPACT410 (n = 6,372) and IMPACT468 (n = 17,602) are structurally missing in IMPACT341 (n = 1,801), while cancer-family mix shifts slightly across eras (Breast 17.5% to 8.3%, Gynecologic 8.4% to 13.0%)[^1].
     - Missingness indicators alone score only 0.540 macro ROC-AUC (`probe leak` single mask 0.540; all-mask LightGBM 0.541) and reduce log loss by just 0.0165 over dummy (2.3131 vs 2.3296, 0.7% of dummy loss)[^2].
     - Keeping all 932 active genes improves fold-0 LightGBM log loss from 0.9624 (691 complete IMPACT341 core features) to 0.9512 after stripping 563 all-NaN columns and 18 zero-variance panel-only columns.
   * **Experiments:**

     | Feature set / Probe | Features (`p`) | Log loss (fold 0) | Macro ROC-AUC |
     |---|---|---|---|
     | Dummy baseline | — | 2.3296 | 0.500 |
     | Missingness indicators only (all NaN masks) | 932 masks | 2.3131 | 0.541 (`probe leak` single mask max 0.540) |
     | Full cleaned panel (implemented) | 932 | 0.9512 | — |
     | Complete-only IMPACT341 core (no NaN cols) | 691 | 0.9624 | — |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 932 active features with natural panel missingness un-imputed (implemented) | retains IMPACT410/468 genes without imputation | respects no-imputation rule; improves log loss (-0.0112) with negligible missingness shortcut (0.7% of dummy) | minor class-dependent recording signal (0.541 AUC) |
     | B | Restrict to the 691 complete IMPACT341 core features | drops all 241 IMPACT410/468-only columns | eliminates panel-version missingness completely | discards 241 assayed clinical panel genes and slightly worsens log loss |

   * **Recommendation:** A, keeping all 932 active panel features un-imputed since the missingness shortcut is minimal (0.0165 log loss) and clinical panel evolution is realistic. **Decision:** A or B?

   [^1]: **LEAK-13** (Must): class-dependent recording differences across assay versions must be audited and quantified.
   [^2]: **CLEAN-2** / **CLEAN-5** (Must / Should): strip constant-when-non-null panel flags while leaving natural missingness un-imputed.

## Reference

@article{nguyen2022genomic,
  title={Genomic characterization of metastatic patterns from prospective clinical sequencing of 25,000 patients},
  author={Nguyen, Bastien and Fong, Christopher and Luthra, Anisha and Smith, Shaleigh A and DiNatale, Renzo G and Nandakumar, Subhiksha and Walch, Henry and Chatila, Walid K and Madupuri, Ramyasree and Kundra, Ritika and Bielski, Craig M and Mastrogiacomo, Brooke and Donoghue, Mark T A and Boire, Adrienne and Chandarlapaty, Sarat and Ganesh, Karuna and Harding, James J and Iacobuzio-Donahue, Christine A and Razavi, Pedram and Reznik, Ed and Rudin, Charles M and Zamarin, Dmitriy and Abida, Wassim and Abou-Alfa, Ghassan K and Aghajanian, Carol and Cercek, Andrea and Chi, Ping and Feldman, Darren and Ho, Alan L and Iyer, Gopa and Janjigian, Yelena Y and Morris, Michael and Motzer, Robert J and O'Reilly, Eileen M and Postow, Michael A and Raj, Nitya P and Riely, Gregory J and Robson, Mark E and Rosenberg, Jonathan E and Safonov, Anton and Shoushtari, Alexander N and Tap, William and Teo, Min Yuen and Varghese, Anna M and Voss, Martin and Yaeger, Rona and Zauderer, Marjorie G and Abu-Rustum, Nadeem and Garcia-Aguilar, Julio and Bochner, Bernard and Hakimi, A Ari and Jarnagin, William R and Jones, David R and Molena, Daniela and Morris, Luc and Rios-Doria, Eric and Russo, Paul and Singer, Samuel and Strong, Vivian E and Chakravarty, Debyani and Ellenson, Lora Hedrick and Gopalan, Anuradha and Reis-Filho, Jorge S and Weigelt, Britta and Ladanyi, Marc and Gonen, Mithat and Shah, Sohrab P and Massague, Joan and Gao, Jianjiong and Zehir, Ahmet and Berger, Michael F and Solit, David B and Bakhoum, Samuel F and Sanchez-Vega, Francisco and Schultz, Nikolaus},
  journal={Cell},
  volume={185},
  number={3},
  pages={563--575.e11},
  year={2022},
  doi={10.1016/j.cell.2022.01.003}
}
