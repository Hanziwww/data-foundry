---
unique_name: natri_2024_ild_lung_donor_pseudobulk
name: Natri et al. 2024 Human Lung ILD / IPF Multi-Centre Donor-Level scRNA-seq Pseudobulk
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Non-IID (Grouped)
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41588-024-01702-0
- https://datasets.cellxgene.cziscience.com/c3d9262e-0dc5-4eca-bf20-56e6d96d0306.h5ad
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: interstitial lung disease (ILD / idiopathic pulmonary fibrosis) vs healthy lung donor classification from donor-level lung tissue scRNA-seq pseudobulk (Natri et al. 2024 Nature Genetics, n=119: 67 ILD [39 IPF + 28 other ILD] / 52 controls across 2 processing centres `Vanderbilt` & `TGen`, BioGAPs `SC2_ILD_LUNG_ATLAS`); **MAJOR `LEAK-14` SAMPLE-SOURCE / ASSAY CONFOUNDING & LIBRARY-SIZE SHIFT FOUND ON AUDIT**, partially rescuable via centre-blocked evaluation and single-source Vanderbilt sensitivity check (n=72: 39 ILD / 33 controls) plus per-donor `log1p`-CPM normalization.
- Source: Natri, Delorey, Banovich et al., "Cell-type-specific and disease-associated expression quantitative trait loci in the human lung", Nature Genetics 56:595-604 (2024, https://doi.org/10.1038/s41588-024-01702-0); CZ CELLxGENE Discover CC-BY-4.0 asset `c3d9262e-0dc5-4eca-bf20-56e6d96d0306`. BioGAPs `SC2_ILD_LUNG_ATLAS`: `119 x 31,481` — 31,432 exact integer raw-UMI `pb_ENSG*` (2,590 = 8.2% zero-variance) + 33 `comp_*` proportions summing to 1.0, 2 processing centres (`Vanderbilt`: 38 ILD / 31 ctrl; `TGen`: 29 ILD / 21 ctrl), 24 sequencing flowcells; primary `disease_binary` (67 ILD / 52 ctrl), secondary `ipf_vs_control_binary` (39 IPF / 52 ctrl, n=91).
- Use case: pulmonary molecular phenotyping / ILD tissue-state classification (`USE-1` approximate: explanted end-stage ILD transplant lungs vs declined organ-donor lungs — diagnosis is already established prior to transplantation, `SEL-7` & `Selection Bias` caveat, though genuine biological multi-centre bench task under `BIO-CC` when audited across centres). Collection: multi-centre explant/donor lung biorepository without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 row/donor; type `Clinical Study`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `shortcut_meta_centre` [2 balanced centres `Vanderbilt` 38/31 & `TGen` 29/21 -> 2-fold LOGO] or `shortcut_meta_flowcell` [24 flowcells]); open: 2 centres is fewer than 3 folds (`groups_test_groups_few`, `splits_dimensions_off_protocol`), whereas flowcell grouping has 24 groups (check flowcell class balance in Stage 2!).
- Siblings and duplicates: no duplicate in `curation/records/`. External collections: BioGAPs, CZ CELLxGENE.
- Better data: none larger among open CC-BY-4.0 multi-centre human ILD lung scRNA-seq donor cohorts.
- Papers and pages: Natri et al. 2024 Nat Genet; Habermann et al. 2020 Sci Adv (10 included controls).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`). Inputs: centre/flowcell group column (`LEAK-33`).
- Risks for /add-dataset: **THREE CRITICAL WRINKLES**: (1) `shortcut_meta_sample_source` is 100% confounded outside Vanderbilt — `DNA` holds **19 controls / 0 ILD**, `NTI` holds **0 controls / 28 ILD**, while `Vanderbilt` holds 33 controls / 39 ILD (`LEAK-14`/`LEAK-15`, `Class-dependent Recording`); (2) `shortcut_meta_assay == "10x 5' v1"` (`Habermann_2020`) holds **10 controls / 0 ILD**; (3) strong library-size / cell-count leak on raw UMI pseudobulk (`libsize_auroc = 0.711`, `n_cells_donor` AUROC = 0.724 — per-donor `log1p`-CPM normalization mandatory in Stage 2!). Strip all 9 `shortcut_meta_*`, `n_cells_donor`, secondary targets, and 2,590 zero-var genes; audit the unconfounded Vanderbilt-only subcohort (n=72) in `_decisions()` and `## Review`.
- Priority: gap 0, use case 0 (explanted lungs, `SEL-7` caveat), source + (Nat Genet 2024 + CELLxGENE), shape - (n=119, 2 centres), risk - (severe `sample_source`/`assay` confounding, `libsize_auroc=0.711`).

## Review

**Outcome:** added. Deconfounded Vanderbilt `10x 5' v2` mixed-flowcell lung ILD/IPF pseudobulk definition (`datasets/_dev/biogaps/natri_2024_ild_lung_donor_pseudobulk/dataset.py`, 43 donors x 27,679 features across 5 balanced flowcells, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier` due to small post-deconfounding sample size and end-stage explant sampling.

**Main points:** Confirm filtering `n=119 -> 43` to eliminate 100%-confounded external tissue sources, `10x 5' v1` controls, and single-class ILD-only flowcells, and weigh end-stage explant pathology realism.

**Record judgment:** cleanly deconfounded `TBD -> 2nd Tier` definition (`Stage-A` 0 leaks across all 27,679 columns; `Stage-B` Linear ROC AUC 0.992 / LGBM 1.000 vs shuffled 0.296 / 0.558; `probe group` 2,000-gene sample RF 0.950 / Linear 0.912 across unseen flowcells).

**Issues for the curator:**

1. **Keep the strict deconfounded Vanderbilt `10x 5' v2` mixed-flowcell cohort (`n=43`, 5-flowcell LOGO) or retire due to heavy source/assay/flowcell attrition?**

   * **Problem:**
     - In the raw 119-donor BioGAPs table, external sources are 100% single-class (`DNA`: 19 controls / 0 ILD; `NTI`: 0 controls / 28 ILD), `10x 5' v1` holds 10 controls / 0 ILD, and raw UMI sums leak cell count (`libsize_auroc = 0.711`)[^1].
     - Within the 65 remaining Vanderbilt `10x 5' v2` donors, 13 tiny flowcells (22 donors) hold exclusively ILD cases, leaving 43 donors (17 ILD / 26 controls) across 5 mixed-class flowcells (`HFJKFDSXY` has 1 ILD / 1 control)[^2].
     - End-stage explanted ILD transplant lungs vs declined organ-donor lungs produce near-ceiling transcriptional separation (Stage-B AUC 0.992-1.000) and reflect established end-stage pathology rather than early clinical screening[^3].
   * **Experiments:**

     | Evaluation (5-flowcell LOGO, ROC AUC) | Linear | RandomForest | LightGBM | Shuffled / Dummy |
     |---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.992 | — | 1.000 | 0.296 / 0.558 |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.986 (`selected_linear`) | 0.986 | 0.667 | 0.500 (dummy) |
     | Official `probe group` (2,000 random genes, across flowcells) | 0.912 | 0.950 | 0.442 | 0.500 (baseline) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep deconfounded `n=43` 5-flowcell LOGO (implemented) | Ships 43 donors across 5 mixed Vanderbilt `10x 5' v2` flowcells with `log1p`-CPM | Zero source, assay, library-size, or flowcell confounding; clears `N>=40, N_min>=15` floor | Drops 64% of raw rows; near-ceiling separation (`~0.99`) on end-stage explants; tiny `HFJKFDSXY` fold (1/1) |
     | B | Keep all `n=65` Vanderbilt `10x 5' v2` as IID | Retains 22 ILD donors from ILD-only flowcells | Larger sample (`n=65`) | Leaves 13 ILD-only flowcells unblocked across splits |
     | C | Retire as `No` | Excludes cohort on end-stage explant realism + small `n=43` | Avoids near-ceiling explant classification | Loses human lung scRNA pseudobulk representation |

   * **Recommendation:** A for BioGAPs `2nd Tier` parity (human curator to weigh A vs C). **Decision:** A, B, or C?

   [^1]: **LEAK-14** / **LEAK-15** (Must): sample source, assay chemistry, and sequencing depth confounding must be removed.
   [^2]: **TP-5** / **SPLIT-29** (Must): single-class flowcells prevent clean cross-run validation and shrink the unconfounded cohort to `n=43`.
   [^3]: **SEL-7** / **TP-3** (Must/Should): end-stage explant pathology vs donor lung yields near-ceiling separation without a prospective clinical screening actor.

## Reference

@article{natri2024cell,
  title={Cell-type-specific and disease-associated expression quantitative trait loci in the human lung},
  author={Natri, Heini M and Delorey, Toni M and Banovich, Nicholas E and Kropski, Jonathan A and others},
  journal={Nature Genetics},
  volume={56},
  pages={595--604},
  year={2024},
  doi={10.1038/s41588-024-01702-0}
}
