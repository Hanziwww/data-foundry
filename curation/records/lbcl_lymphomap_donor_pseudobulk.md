---
unique_name: lbcl_lymphomap_donor_pseudobulk
name: LBCL LymphoMAP Large B-Cell Lymphoma Multiome Donor-Level Pseudobulk (Li et al. 2025)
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
year: '2025'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.ccell.2025.06.002
- https://datasets.cellxgene.cziscience.com/777cf301-2f1a-4429-9bb9-19173ba586d2.h5ad
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: large B-cell lymphoma (LBCL) lymph-node donor-level snRNA-seq pseudobulk atlas (Li, Green et al. 2025 Cancer Cell, n=227: 212 LBCL [173 DLBCL + 39 high-grade/DHL/other LBCL] / 15 reactive lymph-node controls, BioGAPs `SC2_LBCL_LYMPHOMA_ATLAS`); high-value oncology atlas, **BUT THREE KEY WRINKLES**: (1) `disease_binary` has only **15 controls (6.6% minority, 5/test fold)** and massive cell-count/library-size shift (`libsize_auroc = 0.763`, `n_cells_donor` AUROC = 0.723!); (2) `lymphomap_archetype` (`FMAC`/`LN`/`TEX`) is an **unsupervised NMF/clustering TME archetype (`SEL-4` forbidden!)**; (3) subtype discrimination within LBCL (`173` DLBCL vs `39` high-grade/DHL/other) is clinically stronger than LBCL-vs-reactive lymph node (which H&E/IHC pathology settles prior to snRNA-seq).
- Source: Li, Green et al., "Large B cell lymphoma microenvironment archetype profiles", Cancer Cell (2025, https://doi.org/10.1016/j.ccell.2025.06.002); CZ CELLxGENE Discover CC-BY-4.0 asset `777cf301-2f1a-4429-9bb9-19173ba586d2` (592k nuclei across 227 primary donors). BioGAPs `SC2_LBCL_LYMPHOMA_ATLAS`: `227 x 35,208` — 35,180 exact integer raw-UMI `pb_ENSG*` (only 57 zero-var) + 18 `comp_*` proportions summing to 1.0, `disease_binary` (212 LBCL / 15 control), `disease_severity` (173 `dlbcl`, 39 `high_grade_or_other_lbcl`, 15 `healthy`), `lymphomap_archetype` (84 `FMAC`, 76 `LN`, 62 `TEX`, 5 `unassigned`).
- Use case: lymphoma molecular subtyping / TME biomarker classification from lymph-node biopsies (`USE-1` approximate: standard H&E/IHC/FISH already diagnoses LBCL vs reactive lymph node [`SEL-7` caveat], whereas distinguishing aggressive high-grade/double-hit LBCL [39] from standard DLBCL [173] has clearer clinical prognostic relevance; `Selection Bias` 93.4% cancer enrichment). Collection: retrospective lymphoma biopsy series without per-row dates (`Samples: Over Time`, `Time: Lost`), 1 row/donor; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because `[CLI.meets]` later biopsy patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (no hospital/batch column shipped; 1 row/donor).
- Siblings and duplicates: no duplicate in `curation/records/`; bulk lymphoma records (`mantle_cell_lymphoma_gene_expression`, `rsctc2010_burkitt_lymphoma`) are distinct cohorts (`PROV-7`). External collections: BioGAPs, CZ CELLxGENE.
- Better data: none larger among open CC-BY-4.0 single-cell LBCL donor cohorts.
- Papers and pages: Li et al. 2025 Cancer Cell.
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; note per `MET-9` that on `disease_binary` positive class is 93.4% majority so PR-AUC would be uninformative). Inputs: none.
- Risks for /add-dataset: **MASSIVE LIBRARY-SIZE LEAK ON RAW UMI**: controls median 2.06M UMI vs LBCL 8.78M UMI (`libsize_auroc = 0.763`, `n_cells_donor` AUROC = 0.723) — per-donor `log1p`-CPM normalization is mandatory in Stage 2! Only 15 healthy controls (~5/fold in 3-fold CV -> `splits_test_minority_few`, borderline `BIO-TP5` Tier 1); **NEVER target `lymphomap_archetype` (`SEL-4` unsupervised TME cluster!)**; strip `lymphomap_archetype`, `disease_status`, `disease_severity`, `n_cells_donor`, `shortcut_meta_*` (`LEAK-10`), and 57 zero-var genes; evaluate `high_grade_or_other_lbcl` vs `dlbcl` (n=212, 39 minority) as alternative clinically cleaner framing in `## Review`.
- Priority: gap 0, use case 0 (approximate biopsy diagnosis), source + (Cancer Cell 2025 + CELLxGENE), shape - (n=227, only 15 controls), risk - (`libsize_auroc=0.763`, 15 controls, `SEL-4` trap on archetype).

## Review

**Outcome:** added. Aggressive high-grade LBCL vs standard DLBCL lymph-node snRNA-seq pseudobulk subtyping definition (`datasets/_dev/biogaps/lbcl_lymphomap_donor_pseudobulk/dataset.py`, 212 LBCL patients x 35,136 features, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm reframing the target to `high_grade_or_other_lbcl` vs `dlbcl` (`n=212`: 39/173) instead of BioGAPs's 15-control `disease_binary` (`libsize_auroc = 0.763`) and strictly excluding unsupervised `lymphomap_archetype`.

**Record judgment:** clean, leak-free oncology subtyping task (`Stage-A` 0 leaks across all 35,136 columns; `Stage-B` full-gene LGBM ROC AUC 0.641 / Linear 0.603 vs shuffled 0.510 / 0.494; `probe task` 2,000-gene random sample Linear 0.593, RF 0.590, LGBM 0.564 vs single-feature 0.507; `probe leak` 0.0% exact copies; `probe hidden-groups` 0 hits).

**Issues for the curator:**

1. **Keep the reframed `high_grade_lbcl` vs `dlbcl` subtyping target (`n=212`, 39/173) rather than BioGAPs's default `disease_binary` (`n=227`, 212/15)?**

   * **Problem:**
     - BioGAPs's default `disease_binary` has only 15 reactive lymph-node controls (6.6%, 5 per fold), exhibits massive raw-UMI library-size confounding (`libsize_auroc = 0.763`), and asks a question routine H&E pathology already settles[^1].
     - The alternative BioGAPs column `lymphomap_archetype` (`FMAC`/`LN`/`TEX`) is an unsupervised NMF/clustering TME label that is forbidden as a supervised target[^2].
     - Subtyping aggressive high-grade/double-hit LBCL (39) vs standard DLBCL (173) eliminates library-size confounding (`libsize_auroc = 0.458`), clears minority-count warnings (13 per fold), and addresses a real clinical oncology decision.
   * **Experiments:**

     | Evaluation (IID 3-fold CV, ROC AUC) | Linear | RandomForest | LightGBM | Shuffled / Dummy |
     |---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.603 | — | 0.641 | 0.494 / 0.510 |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.593 | 0.590 | 0.564 | 0.500 (dummy) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | `high_grade_lbcl` vs `dlbcl` (`n=212`) (implemented) | Ships 39 aggressive LBCL vs 173 DLBCL with `log1p`-CPM | Zero library-size leak (`0.458`); 13 minority/fold; real clinical subtyping question; 0 hidden groups | Moderate signal (~0.60-0.64 AUC); no hospital site key for site grouping |
     | B | BioGAPs default `disease_binary` (`n=227`, 212/15) | Contrasts all LBCL vs 15 reactive lymph nodes | Matches BioGAPs primary column | Only 5 controls/fold; H&E already distinguishes lymphoma from reactive nodes |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **SEL-7** / **LEAK-14** (Must): H&E/IHC pathology settles lymphoma vs reactive node and raw UMI depth confounds controls.
   [^2]: **SEL-4** (Must): unsupervised clustering archetypes derived from the input expression matrix cannot be supervised targets.

## Reference

@article{li2025lymphomap,
  title={Large B cell lymphoma microenvironment archetype profiles},
  author={Li, Xubin and Green, Michael R and others},
  journal={Cancer Cell},
  year={2025},
  doi={10.1016/j.ccell.2025.06.002}
}
