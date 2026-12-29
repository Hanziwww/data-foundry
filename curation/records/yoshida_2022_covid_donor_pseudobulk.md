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
