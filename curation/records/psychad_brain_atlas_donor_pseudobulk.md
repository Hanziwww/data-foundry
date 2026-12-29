---
unique_name: psychad_brain_atlas_donor_pseudobulk
name: PsychAD Cross-Disorder Human Prefrontal Cortex Donor-Level snRNA-seq Pseudobulk (Lee et al. 2026)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Non-IID (Grouped)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2026'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41586-025-09573-z
- https://cellxgene.cziscience.com/collections/84ce6837-548d-4a1f-919f-0bc0d9a3952f
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: neuropathological/psychiatric brain disorder vs neurotypical control classification from post-mortem dorsolateral prefrontal cortex (DLPFC) single-nucleus RNA-seq pseudobulk across 1,494 donors and 3 brain banks (Lee et al. 2026 Nature / PsychAD Consortium, BioGAPs `SC2_PSYCHAD_BRAIN_ATLAS`); by far the largest and cleanest single-assay (`10x 3' v3`, 0 zero-var genes) SC2 disease atlas, but **post-mortem brain tissue fails prospective clinical deployment (`SEL-7` / `USE-1` mechanistic neuropathology framing)** and exhibits major brain-bank age/diagnosis shift (`HBCC` contains 51 pediatric controls <18 yr down to age 0 and 0 Alzheimer's cases).
- Source: Lee, Koutrouli, Masse, ..., Roussos (PsychAD Consortium), "Single-cell atlas of transcriptomic vulnerability across brain disorders", Nature 657:988-1002 (2026; DOI https://doi.org/10.1038/s41586-025-09573-z); CZ CELLxGENE Discover CC-BY-4.0 collection `84ce6837-548d-4a1f-919f-0bc0d9a3952f` (`MSSM` 1,042, `HBCC` 300, `RADC` 152 donors; 6.32M nuclei). BioGAPs `SC2_PSYCHAD_BRAIN_ATLAS`: `1,494 x 34,228` — 34,176 exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` (0 zero-variance!) + 25 `comp_*` cell-type proportions summing to 1.0, uniform `10x 3' v3` assay, `libsize_auroc = 0.447`, `n_cells_donor` AUROC = 0.467. Primary target `disease_binary`: 1,015 brain-disorder donors (438 AD, 132 AD-comorbid, 159 SCZ, 98 Vascular/FTD/Tauopathy/ALS, 83 BD, 60 PD/DLBD, 39 Other, 6 MDD) vs 479 neurotypical controls; secondary `ad_binary` (570 AD vs 479 controls, n=1,049).
- Use case: post-mortem neuropathological phenotyping / mechanistic brain-disorder biomarker benchmarking across independent brain banks (`USE-1` approximate / scientific discovery: post-mortem DLPFC snRNA-seq cannot be sampled in living patients, so it does not model a clinical diagnostic decision — `SEL-7` caveat must be weighed by human curators; `Selection Bias` across brain-bank recruitment). Collection: brain-bank autopsy cohorts accumulated over time without per-row dates in public CELLxGENE (`Samples: Over Time`, `Time: Lost`), 1 row per donor; type `Clinical Study`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `shortcut_meta_brain_bank`, 3 brain banks `MSSM`/`HBCC`/`RADC` using `leave_one_group_out` for `disease_binary`, where every bank holds both classes: `MSSM` 735/307, `HBCC` 152/148, `RADC` 128/24) because `[CLI.meets]` another brain bank and `[PLACE.several]` yes (note: 3 banks is few, triggering `groups_test_groups_few`, and `MSSM` holds 69.7% of rows -> `groups_largest_share_high`). On `ad_binary`, `HBCC` has **0 AD cases** (`splits_test_single_class` error under LOGO).
- Siblings and duplicates: no duplicate in `curation/records/`; Synapse-gated Braak/CERAD tables and SEA-AD DREAM are strictly excluded from BioGAPs Tier A. External collections: BioGAPs, CZ CELLxGENE.
- Better data: none larger among open CC-BY-4.0 human brain single-nucleus donor atlases.
- Papers and pages: Lee et al. 2026 Nature / PsychAD Consortium.
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`). Inputs: `brain_bank` as group column (`LEAK-33`).
- Risks for /add-dataset: (1) **pediatric age confounding in `HBCC`**: `HBCC` includes **51 pediatric donors (<18 yr, min age 0.0 yr!)**, driving mean age 38.5 yr in `HBCC` vs 78.8 in `MSSM` and 84.4 in `RADC` (`age_years` AUROC = 0.678 on `disease_binary`, 0.782 on `ad_binary`); filtering to adults `>=18` (or `>=65` for AD) should be audited in Stage 2; (2) **label discrepancy**: `target_control` disagrees with `disease_binary` on 69 rows (32 of 39 `Other_brain_disorder` rows have `target_control=1.0`, and 37 `normal` rows have `target_control=0.0`); (3) strip all 15 secondary target columns (`ad_binary`, `target_*`, `disease_status`, `disease_severity`, etc.), `n_cells_donor`, and all `shortcut_meta_*` (`LEAK-10`/`LEAK-33`); (4) per-donor `log1p`-CPM normalization + `comp_*` `LEAK-27` note + `BIO-WIDE` probe protocol.
- Priority: gap 0, use case 0 (post-mortem neuropathology, `SEL-7` caveat), source + (Nature 2026 + CELLxGENE CC BY 4.0), shape + (n=1,494, 34,176 genes, 0 zero-var, 3 brain banks), risk - (post-mortem `SEL-7`, 51 pediatric `HBCC` controls, 3 brain banks with `MSSM`=70%, 69-row `target_control` mismatch).

## Review

**Outcome:** added. Adult prefrontal-cortex snRNA-seq pseudobulk disorder classification benchmark (`datasets/_dev/biogaps/psychad_brain_atlas_donor_pseudobulk/dataset.py`, 1,443 adult donors x 34,201 features, leave-one-brain-bank-out across 3 banks, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier` given post-mortem tissue framing.

**Main points:** Confirm filtering out 51 pediatric `<18` HBCC control donors (`n=1,494 -> 1,443`), weigh post-mortem neuropathology realism, and confirm keeping `disease_binary` (noting 69-row BioGAPs `target_control` mismatch).

**Record judgment:** largest and technically cleanest SC2 disease atlas (uniform `10x 3' v3`, 0 zero-var genes, `Stage-A` 0 leaks across all 34,201 columns; `Stage-B` full-gene LGBM ROC AUC 0.665 / Linear 0.600 vs shuffled 0.525 / 0.517; `probe group` 2,000-gene random sample IID 0.685 vs LOGO 0.641, gap +0.044, across-bank Linear 0.623 / LGBM 0.607).

**Issues for the curator:**

1. **Keep the adult-only (`age_years >= 18`, `n=1,443`) filter and leave-one-brain-bank-out split despite post-mortem brain tissue realism limits?**

   * **Problem:**
     - Post-mortem DLPFC snRNA-seq cannot be sampled prospectively in living patients, making this a mechanistic neuropathology benchmark rather than a clinical diagnostic tool[^1].
     - Raw `HBCC` includes 51 pediatric controls (`<18` yr down to age `0.0` yr) and zero Alzheimer's cases, while `MSSM` accounts for 72.2% of adult donors (`n=1,042`)[^2].
     - BioGAPs's secondary column `target_control` disagrees with `disease_binary` on 69 rows (32 `Other_brain_disorder` rows have `target_control=1`, 37 `normal` rows have `target_control=0`), so `disease_binary` is retained cleanly.
   * **Experiments:**

     | Evaluation (3-bank LOGO, ROC AUC) | Linear | RandomForest | LightGBM | Shuffled / Dummy |
     |---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.600 | — | 0.665 | 0.517 / 0.525 |
     | Official `probe task` (2,000 random genes, 3 banks) | 0.602 | 0.621 | 0.641 | 0.500 (dummy) |
     | Official `probe group` (2,000 random genes, across banks) | 0.623 | 0.588 | 0.607 | 0.500 (baseline) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Adult `>=18` 3-bank LOGO (implemented) | Ships 1,443 adults across MSSM, HBCC, RADC with `log1p`-CPM | Removes 51 pediatric HBCC controls; uniform `10x 3' v3`; genuine cross-bank signal | Post-mortem tissue (`approximate` scientific benchmark); only 3 brain banks |
     | B | Keep all 1,494 donors including `<18` pediatric controls | Retains raw BioGAPs donor count | Zero row filtering | Severe pediatric-control age shift in `HBCC` |
     | C | Retire on post-mortem non-clinical framing | Excludes dataset from TabArena | Strictly restricts medical tasks to living-patient decisions | Loses the largest open human brain single-nucleus donor atlas (`n=1,443`) |

   * **Recommendation:** A (parked in `2nd Tier` for human verdict between A and C). **Decision:** A, B, or C?

   [^1]: **SEL-7** / **USE-1** (Must): post-mortem autopsy phenotyping has an approximate scientific-discovery use case rather than a prospective clinical decision.
   [^2]: **USE-8** (Should): repository-specific recruitment (pediatric HBCC controls, 72% MSSM share) requires filtering and bank-grouped evaluation.

## Reference

@article{lee2026psychad,
  title={Single-cell atlas of transcriptomic vulnerability across brain disorders},
  author={Lee, Donghoon and Koutrouli, Mikaela and Masse, Nicolas Y and Hoffman, Gabriel E and Kinrot, Seon and Wang, Xinyi and {PsychAD Consortium} and Bendl, Jaroslav and Fullard, John F and Roussos, Panos},
  journal={Nature},
  volume={657},
  pages={988--1002},
  year={2026},
  doi={10.1038/s41586-025-09573-z}
}
