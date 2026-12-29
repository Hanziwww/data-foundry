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

## Reference

@article{li2025lymphomap,
  title={Large B cell lymphoma microenvironment archetype profiles},
  author={Li, Xubin and Green, Michael R and others},
  journal={Cancer Cell},
  year={2025},
  doi={10.1016/j.ccell.2025.06.002}
}
