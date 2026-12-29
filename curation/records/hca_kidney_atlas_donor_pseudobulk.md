---
unique_name: hca_kidney_atlas_donor_pseudobulk
name: HCA Integrated Human Kidney Atlas Donor-Level scRNA-seq Pseudobulk (CELLxGENE)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- Class-dependent Recording
- Selection Bias
- No Good Target / Scientific Discovery
- Too Small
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
year: '2026'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://datasets.cellxgene.cziscience.com/fc78d427-9f46-4cc5-b0f2-877ca7d6f928.h5ad
- https://www.kidneycellatlas.org/
- https://doi.org/10.64898/2026.08.12.744548
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Class-dependent Recording`, `No Good Target / Scientific Discovery`, `Too Small`; `LEAK-14`, `LEAK-15`, `SEL-3`, `USE-2`, `TP-5`/`BIO-TP5` Tier 3): integrated 12-study human kidney scRNA-seq donor pseudobulk atlas (133 donors: 16 disease / 117 normal, BioGAPs `SC2_HCA_KIDNEY_ATLAS`) fails multiple Data Foundry Must red lines simultaneously — (1) near-total study and 10x chemistry confounding (`10x 3' v3` = 78 controls / 0 disease; `10x 5' v1+v2` = 10 disease / 0 controls; 109/117 [93.2%] controls come from 7 control-only studies and 11/16 [68.8%] cases come from 2 disease-only studies, `LEAK-14`/`LEAK-15`); (2) pooled heterogeneous target mixing 3 unrelated pathologies (8 transplant injury, 6 clear cell renal carcinoma, 2 ANCA glomerulonephritis) with no clinical decision (`SEL-3`/`USE-2`); (3) after excluding single-class studies, only **13 donors (5 cases / 8 controls)** remain across 3 mixed studies (`Too Small`, fails `BIO-TP5` Tier 3).
- Source: Human Cell Atlas Kidney Biological Network Integrated Human Kidney Cell Atlas (CZ CELLxGENE Discover CC-BY-4.0 asset `fc78d427-9f46-4cc5-b0f2-877ca7d6f928`, 12 studies, 744k cells; associated bioRxiv preprint https://doi.org/10.64898/2026.08.12.744548 / https://www.kidneycellatlas.org/). BioGAPs `SC2_HCA_KIDNEY_ATLAS`: `133 x 35,543` — 35,458 raw-UMI `pb_ENSG*` (2,562 zero-var) + 73 `comp_*`, 117 `normal` vs 16 diseased (`disease related to transplantation` 8, `clear cell renal carcinoma` 6, `pauci-immune glomerulonephritis with ANCA` 2); `libsize_auroc = 0.683`, `n_cells_donor` AUROC = 0.629.
- Use case: none (`USE-2`, `SEL-3`). Pooling transplant rejection, renal cancer, and ANCA vasculitis into a single binary "any kidney pathology vs healthy tissue" label from an integration reference atlas serves no clinical actor or diagnostic workflow (all 3 are diagnosed from distinct clinical/biopsy work-ups; `SEL-7`). Collection: 12 disparate surgical/biopsy studies without per-row dates (`Samples: Over Time`, `Time: Lost`); type `Clinical Study`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `shortcut_meta_study`, 12 studies) collapses because 9 of 12 studies are single-class (`Kidney_Raji` 0/52, `Kidney_McEvoy` 0/19, `Kidney_BenPublished` 0/13, `Kidney_Broad` 0/12, `Kidney_Obradovic` 0/10, `Kidney_Liao` 0/2, `Kidney_BenUnpublished` 0/1; `Kidney_Malone` 6/0, `Kidney_Krishna` 5/0) and the 3 mixed studies hold only 5 cases and 8 controls total.
- Siblings and duplicates: no duplicate in `curation/records/`; clinical kidney transplant records (`gse112927_kidney_allograft_loss`, `gse175718_kidney_rejection_type`) are distinct bulk cohorts.
- Better data: dedicated single-pathology kidney biopsy transcriptomic cohorts (`gse112927_kidney_allograft_loss`, `gse175718_kidney_rejection_type`) or KPMP (Lake et al. 2023 Nature) for specific AKI/CKD endpoints.
- Papers and pages: HCA Kidney Biological Network / Stewart & Clatworthy Kidney Cell Atlas.
- Metric: N/A (rejected; fallback would be `roc_auc`).
- Risks for /add-dataset: irremovable `LEAK-14`/`LEAK-15` assay+study confounding (`10x 3' v3` 78/0 vs `10x 5'` 0/10; 93% controls in control-only studies), library-size leak (`libsize_auroc=0.683`), pooled unrelated pathologies (`SEL-3`/`USE-2`), and `Too Small` (only 16 total cases; 5 cases in unconfounded studies, failing `BIO-TP5` Tier 3).

## Review

**Outcome:** not added; rejected (`No`). Direct inspection of BioGAPs `SC2_HCA_KIDNEY_ATLAS` (133 donors: 16 diseased / 117 normal across 12 studies) confirmed fatal study and 10x chemistry confounding alongside a heterogeneous three-pathology target, leaving only 13 donors (5 cases / 8 controls) in mixed studies.

**Main points:** Confirm leaving out this kidney pseudobulk atlas as rejected (`No`).

**Record judgment:** reject. Near-total class-by-study and class-by-assay separation plus unrelated pooled pathologies and only 5 mixed-study cases violate validity and minimum sample-size floors.

**Issues for the curator:**

1. **Confirm rejecting `hca_kidney_atlas_donor_pseudobulk` without building a Stage-2 definition?**

   * **Problem:**
     - Nine of twelve studies are 100% single-class (109/117 controls sit in seven control-only studies and 11/16 cases sit in two disease-only studies), while `10x 3' v3` holds 78 controls / 0 disease and `10x 5'` holds 10 disease / 0 controls[^1].
     - The binary target pools three unrelated conditions (8 transplant injury, 6 renal cell carcinoma, 2 ANCA vasculitis) with no single clinical decision[^2].
     - Restricting to the three mixed studies leaves only 13 donors (5 cases / 8 controls), failing standalone minimum-size floors[^3].
   * **Background:** Raw integer UMI pseudobulk sums also exhibit strong library-size confounding (`libsize_auroc = 0.683`), and dedicated single-pathology kidney cohorts (`gse112927_kidney_allograft_loss`, `gse175718_kidney_rejection_type`) already exist in the records.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as `No` (implemented) | Keeps `suggestion: No` with no `dataset.py` | Avoids severe assay/study leakage and an underpowered composite target | None found |
     | B | Add a 13-donor mixed-study subset | Ships a tiny 5-case table | Avoids single-class studies | Only 1-2 cases per test fold, violating minimum-size standards |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-14** / **LEAK-15** (Must): class-dependent recording or batch confounding where platform/site predicts class membership rather than biology.
   [^2]: **SEL-3** / **USE-2** (Must): a benchmark target must represent a coherent real-world decision rather than an artificial union of unrelated labels.
   [^3]: **TP-5** (Must): a test fold must hold enough minority units to measure performance reliably (BioGAPs Tier-3 floor rejects `N_min < 8`).

## Reference

@article{hkca2026integrated,
  title={An Integrated Atlas of the Human Kidney Spanning Health and Disease},
  author={{Human Cell Atlas Kidney Biological Network} and Stewart, Benjamin J and Clatworthy, Menna R},
  journal={bioRxiv},
  year={2026},
  doi={10.64898/2026.08.12.744548}
}
