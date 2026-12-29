---
unique_name: yoshida_2022_covid_donor_pseudobulk
name: Yoshida et al. 2022 Paediatric and Adult COVID-19 PBMC Donor-Level Pseudobulk
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: '2020'
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41586-021-04345-x
- https://datasets.cellxgene.cziscience.com/4554d5bf-9182-47af-8caf-6b2c93513829.h5ad
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: paediatric and adult COVID-19 vs healthy PBMC donor-level scRNA-seq pseudobulk (Yoshida et al. 2022 Nature, n=64 primary donors after removing 11 Stephenson 2021 duplicates: 29 positive / 35 healthy, BioGAPs `SC2_YOSHIDA_2022_COVID`); **CRITICAL `SEL-7` MIXED-STATE & TINY-N WRINKLE**: **15 of 29 (51.7%) positives are `PostCOVID19_Severe` (14) or `PostCOVID19_Mild` (1) convalescent/MIS-C donors** (past infection already known!), leaving only 14 active COVID-19 donors, with 19.8% zero-variance genes and strong paediatric/elderly age shift.
- Source: Yoshida, Worlock, Huang et al., "Local and systemic responses to SARS-CoV-2 infection in children and adults", Nature 602:321-327 (2022, online Dec 2021, https://doi.org/10.1038/s41586-021-04345-x); CZ CELLxGENE Discover CC-BY-4.0 asset `4554d5bf-9182-47af-8caf-6b2c93513829`. BioGAPs `SC2_YOSHIDA_2022_COVID`: `64 x 32,388` (11 duplicate donors shared with `SC2_STEPHENSON_2021` already dropped, verified 0 donor overlap) — 32,344 exact integer raw-UMI `pb_ENSG*` (6,408 = 19.8% zero-variance) + 29 `comp_*` proportions summing to 1.0 (`libsize_auroc = 0.467`, `n_cells_donor` AUROC = 0.480). `disease_status`: 35 `Healthy`, 14 `PostCOVID19_Severe`, 7 `COVID19_Severe`, 5 `COVID19_Asymptomatic`, 2 `COVID19_Mild`, 1 `PostCOVID19_Mild` (`disease_binary`: 29 positive / 35 healthy; `active_covid_vs_healthy_binary`: 14 active / 35 healthy, n=49).
- Use case: immune-response signature classification across paediatric (39) and adult (25) COVID-19 blood draws (`USE-1` approximate; `SEL-7` severe concern because >50% of positive donors are post-COVID convalescent/MIS-C and PCR diagnoses active SARS-CoV-2 directly; `Selection Bias`). Collection: 2020 UK hospital cohort without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 row/donor; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because `[CLI.meets]` later patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (1 row/donor; 21 multiplexing libraries in `shortcut_meta_library` should be checked for library-level class purity in Stage 2!). Prefer pooled 4-cohort COVID-19 LOCO (`COMBAT` + `Stephenson` + `Ren` + `Yoshida`, 18,620 shared Ensembl genes) over standalone n=64 CV.
- Siblings and duplicates: COVID-19 PBMC donor-level sibling of `combat_covid_donor_level_scrna` (n=124), `stephenson_covid_donor_level_scrna` (n=120; 11 shared donors already removed from Yoshida), and `ren_covid_pbmc_atlas_gse158055` (n=151); no duplicate. External collections: BioGAPs, CZ CELLxGENE.
- Better data: `ren_covid_pbmc_atlas_gse158055` (n=151), `combat_covid_donor_level_scrna` (n=124), and `stephenson_covid_donor_level_scrna` (n=120) are larger COVID-19 PBMC donor cohorts.
- Papers and pages: Yoshida et al. 2022 Nature.
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`). Inputs: none.
- Risks for /add-dataset: tiny cohort (n=64: 9-10 positives/fold -> `splits_test_minority_few`, borderline `BIO-TP5` Tier 1; restricting to active COVID leaves n=49 with only 14 positives = 4-5/fold (`BIO-TP5` Tier 2: `N_min = 14 < 15`)); 51.7% of `disease_binary=1` are `PostCOVID19_*` (`SEL-7`); age shift (`Elderly` 9 pos / 2 ctrl; `Young child` 0 pos / 7 ctrl); drop 6,408 zero-variance genes (`CLEAN-5`), all secondary targets, `n_cells_donor`, `age_group_cohort`, and all `shortcut_meta_*` (`LEAK-10`/`LEAK-33`); normalize `pb_ENSG*` per donor (`log1p`-CPM); check `shortcut_meta_library` batch confounding in Stage 2.
- Priority: gap 0, use case 0 (post-COVID mix + PCR exists), source + (Nature 2022 + CELLxGENE), shape - (n=64, 6,408 zero-var), risk - (52% post-COVID `SEL-7`, tiny n, larger COVID siblings).

## Review

**Outcome:** added. Library-grouped paediatric and adult COVID-19 PBMC donor pseudobulk definition (`datasets/_dev/biogaps/yoshida_2022_covid_donor_pseudobulk/dataset.py`, 64 donors x 25,965 features grouped across 21 10x multiplexing libraries, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm upgrading the split from Wave-1 IID to 21-library `Grouped` (`probe group` measured +0.125 AUC of library batch leakage!) and weigh the 51.7% `PostCOVID19_*` convalescent/MIS-C mix (`n=64`).

**Record fields that disagree with the definition:**

- `required_split`: record `Random (IID)`, definition `Grouped (NON-IID)`.

**Record judgment:** compact `TBD -> 2nd Tier` cohort with major Stage-2 batch-leak rescue (`Stage-A` 0 leaks across all 25,965 columns; `Stage-B` full-gene Linear ROC AUC 0.922 / LGBM 0.818 vs shuffled 0.564 / 0.525; `probe group` 2,000-gene random sample IID 0.908 vs grouped 0.783 — removing **+0.125 AUC** of library batch leakage while preserving across-library RF 0.808 / Linear 0.796; `probe leak` 0.0% exact copies).

**Issues for the curator:**

1. **Keep 21-library grouped `disease_binary` (`n=64`: 29 COVID/Post-COVID vs 35 healthy) as `2nd Tier`, or retire / pool into 4-cohort COVID-19 LOCO due to 51.7% post-COVID mixing?**

   * **Problem:**
     - Direct Stage-2 inspection revealed 14 of 21 10x multiplexing libraries are 100% single-class (6 `KM9166*` libraries hold 22/35 healthy controls with 0 COVID), and `probe group` confirmed IID splits inflate LightGBM AUC by +0.125 (0.908 vs 0.783 grouped)[^1].
     - Fifteen of the 29 positive donors (51.7%) are `PostCOVID19_*` convalescent/MIS-C donors rather than active acute COVID-19[^2].
     - Restricting strictly to active COVID-19 leaves only 14 positives (`n=49`), dropping below the `N_min >= 15` standalone floor[^3].
   * **Experiments:**

     | Evaluation (21-library grouped CV, ROC AUC) | Linear | Selected Linear | RandomForest | LightGBM | Shuffled / IID LGBM |
     |---|---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.922 | — | — | 0.818 | 0.564 / 0.525 (shuf) |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.915 | 0.876 | 0.915 | 0.783 | 0.500 (dummy) |
     | Official `probe group` (2,000 random genes, across libs) | 0.796 | — | 0.808 | 0.654 | 0.908 (IID LGBM, gap +0.125) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep 21-library grouped `disease_binary` (`n=64`) (implemented) | Holds out whole 10x libraries; clears `>=5` minority/fold floor | Empirically removes +0.125 AUC of library batch leakage; real unseen-library signal (RF 0.808) | Mixes 15 post-COVID/MIS-C donors with 14 acute COVID donors; small `n=64` |
     | B | Restrict to `active_covid_vs_healthy_binary` (`n=49`: 14/35) | Drops post-COVID/MIS-C donors | Pure acute infection target | Only 14 positives (<15 Tier-1 floor; ~4/fold under library grouping) |
     | C | Retire standalone / fold into pooled 4-cohort COVID-19 LOCO | Uses Yoshida as an external paediatric/adult fold inside pooled COVID LOCO | Resolves small-N and tests cross-cohort transfer | Drops standalone Yoshida entry |

   * **Recommendation:** A for BioGAPs `2nd Tier` parity (accepting the `required_split` update to `Grouped (NON-IID)`), or C for core TabArena curation. **Decision:** A, B, or C?

   [^1]: **LEAK-15** / **SPLIT-29** (Must): 14/21 single-class multiplexing libraries create +0.125 AUC batch leakage under IID splits and require library grouping.
   [^2]: **SEL-7** (Must): post-COVID convalescent donors have already resolved acute SARS-CoV-2 infection.
   [^3]: **TP-5** (Must): dropping post-COVID donors leaves `N_min = 14 < 15` (BioGAPs Tier-2 floor).

## Reference

@article{yoshida2022local,
  title={Local and systemic responses to SARS-CoV-2 infection in children and adults},
  author={Yoshida, Masahiro and Worlock, Kaylee B and Huang, Ni and Lindeboom, Rik G H and Butler, Colin R and Kumasaka, Natsuhiko and Dominguez Conde, Cecilia and Mamanova, Lira and Bolt, Liam and Richardson, Laura and others},
  journal={Nature},
  volume={602},
  number={7896},
  pages={321--327},
  year={2022},
  doi={10.1038/s41586-021-04345-x}
}
