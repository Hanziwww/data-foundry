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
