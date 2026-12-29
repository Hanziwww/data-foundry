---
unique_name: onek1k_pbmc_donor_age_pseudobulk
name: OneK1K Population PBMC Single-Cell Donor-Level Pseudobulk Age Clock (Yazar et al. 2022)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- Non-IID (Grouped)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1126/science.abf3041
- https://datasets.cellxgene.cziscience.com/1e44db10-b572-46cc-adae-dcc7acd44ca6.h5ad
- https://cellxgene.cziscience.com/collections/dde06e0f-ab3b-46be-96a2-a8082383c4a1
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: chronological age regression (19-97 years) from donor-level PBMC single-cell RNA-seq pseudobulk expression and cell-type composition across 981 healthy Australian donors multiplexed across 75 sequencing pools (Yazar et al. 2022 Science, BioGAPs `SC2_ONEK1K_PBMC`); directly parallels Data Foundry's human-accepted whole-blood aging clock benchmark `gse40279_methylation_age` (`Yes`, Andrej/Lennart), with larger donor count (981 vs 656), 75 clean multiplexing pools for `UnseenGroup` splitting, and exact integer raw UMI counts free of global scaling.
- Source: Yazar, Alquicira-Hernandez, Wing et al., "Single-cell eQTL mapping identifies cell type-specific genetic control of autoimmune disease", Science 376(6589):eabf3041 (2022, https://doi.org/10.1126/science.abf3041); CZ CELLxGENE Discover CC-BY-4.0 release (1.25M PBMCs, 981 healthy Tasmanian/Australian donors, 75 pools). BioGAPs `SC2_ONEK1K_PBMC` (`sc2_onek1k_pbmc_donor_summary.parquet`): `981 x 35,570` — 35,528 exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` (min 0, max 877,156, 4,959 = 14.0% zero-variance) + 29 `comp_*` PBMC cell-type proportions summing to 1.0, plus `age_years` (19-97 yr, 0 NaN), `shortcut_meta_pool` (75 pools, ~13 donors/pool), `shortcut_meta_sex` (565 female / 416 male), and constant healthy-cohort fields (`disease_status=normal`, `disease_binary=0`, `ancestry=Australian`).
- Use case: a biological-aging / immunosenescence clock builder selecting a transcriptomic immune-age model by held-out error on unseen sequencing pools (direct analog of `gse40279_methylation_age`, whose clock-builder use case was accepted as `fit="direct"` by Andrej/Lennart, 2026-11-26). Collection: healthy population volunteers sampled once by study protocol with age a fixed fact at blood draw (`Samples: No Time Dimension`, 1 row per donor); type `Experimental Results` (per `SPLIT-34` rule 5 and `gse40279_methylation_age` precedent).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `shortcut_meta_pool`, 75 pools) because `[EXP.meets]` another sequencing batch/pool and `[PLACE.several]` yes (75 pools; ~25 pools per 3-fold test split, clearing `groups_test_groups_few`!). **Critical audit finding:** `shortcut_meta_pool` alone explains `R^2 = 0.234` of `age_years` (pool mean ages range 46.9-79.9 yr, SD 8.01 yr), so pool-grouped splitting is mandatory to prevent pool-batch leakage (`LEAK-15`/`LEAK-33`).
- Siblings and duplicates: transcriptomic single-cell PBMC sibling (`PROV-7`) of whole-blood methylation aging clock `gse40279_methylation_age` (n=656); no duplicate record in `curation/records/`. External collections: BioGAPs, CZ CELLxGENE.
- Better data: none larger for open public single-cell PBMC donor-level age regression with raw UMI counts.
- Papers and pages: Yazar et al. 2022 Science; `gse40279_methylation_age` precedent (Andrej/Lennart 2026-11-26).
- Metric: `mae` in years, origin `context` (following Andrej's settled `gse40279_methylation_age` precedent of 2026-11-26: biological aging clock reporting convention in years; `rmse` as alternative fallback `MET-8`). Inputs: `pool` as group column (never a feature, `LEAK-33`).
- Risks for /add-dataset: drop 100% direct target leaks `shortcut_meta_age` and `older_adult_65plus_binary` (`LEAK-10`), `sex_binary` (duplicate of `shortcut_meta_sex`), `n_cells_donor` (`r = -0.097` with age), IDs, constant columns (`disease_status`, `disease_binary`, `disease_severity`, `shortcut_meta_ancestry`), and 4,959 zero-variance genes (`CLEAN-5`); normalize raw summed UMI `pb_ENSG*` per donor (`log1p`-CPM, strictly row-wise so zero `LEAK-30`) to remove library-size variation; note `comp_*` cell-type proportions derive from cell-type annotations on the same scRNA profiles (`LEAK-27` note; audit gene-only vs gene+composition); wide p=30,598 requires `BIO-WIDE` two-stage probe protocol.
- Priority: gap 0 (biology & life sciences, regression, grouped not thin), use case + (transcriptomic aging clock builder, `gse40279_methylation_age` precedent), source + (Science 2022 + CELLxGENE CC BY 4.0), shape + (n=981, 75 pool groups, clean healthy cohort), risk - (pool-age correlation `R^2=0.234`, `comp_*` annotation note, wide matrix).

## Review

**Outcome:** added. Flagship single-cell PBMC transcriptomic aging-clock regression benchmark (`datasets/_dev/biogaps/onek1k_pbmc_donor_age_pseudobulk/dataset.py`, 981 healthy donors x 30,599 features grouped across 75 multiplexing pools, 0 errors, 0 unaccepted warnings); recommended to ship (`Yes`).

**Main points:** Confirm `mae` in years (matching `gse40279_methylation_age`), confirm keeping `comp_*` cell-type proportions alongside `log1p`-CPM gene expression, and note pool-grouped validation (`pool` explains `R^2 = 0.234` of age).

**Record judgment:** strong `TBD -> Yes` benchmark directly paralleling TabArena's human-accepted `gse40279_methylation_age` (`Stage-A` 0 leaks across all 30,599 columns; `Stage-B` full-gene Linear RMSE 9.95 vs shuffled 20.38, LightGBM 10.50 vs 16.90; official `probe task` 2,000-gene sample `flags: none`, LightGBM MAE 9.77 yr vs dummy 12.94 yr, beats dummy on 100% of splits; `probe group` IID 0.465 vs grouped 0.421, gap +0.044, across-pool LightGBM R^2 0.434; `probe leak` 0.0% exact copies, max single gene R^2 0.129).

**Issues for the curator:**

1. **Keep `mae` in years (context metric, matching `gse40279_methylation_age`) rather than the `rmse` regression fallback?**

   * **Problem:**
     - The OneK1K *Science* 2022 eQTL publication does not fix a supervised competition metric for chronological age prediction, so declaring `mae` relies on aging-clock domain convention[^1].
     - TabArena's accepted methylation aging-clock sibling `gse40279_methylation_age` settled on `mae` in years (`Metric.from_context`), whereas the default regression fallback is `rmse`.
   * **Experiments:**

     | Evaluation (75-pool grouped CV) | Dummy | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|
     | `probe task` MAE in years (2,000 random genes) | 12.935 | 10.755 | 10.786 | 9.774 |
     | `probe task` RMSE in years (2,000 random genes) | 16.485 | 13.737 | 13.825 | 12.517 |
     | Full-gene `BIO-WIDE` Stage-B RMSE (real / shuffled) | — | 9.954 / 20.380 | — | 10.496 / 16.900 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `mae` in years via `Metric.from_context` (implemented) | Scores absolute error in years | Directly consistent with accepted `gse40279_methylation_age` and biological-clock reporting | Overrules regression fallback `rmse` by context |
     | B | Switch to `rmse` fallback | Uses default `Metric.fallback` | Zero context override | Inconsistent with `gse40279_methylation_age` |

   * **Recommendation:** A, matching `gse40279_methylation_age`. **Decision:** A or B?

   [^1]: **MET-11** (Should): a context metric overrules the fallback when the field's actors consistently act on that error unit (precedent: `gse40279_methylation_age`).

2. **Keep the 29 `comp_*` PBMC cell-type proportions alongside the 30,569 `log1p`-CPM `pb_ENSG*` genes?**

   * **Problem:**
     - The 29 `comp_*` proportions derive from single-cell reference annotations applied to the same PBMC scRNA profiles rather than an independent flow-cytometry panel[^2].
     - Retaining `comp_*` captures immunosenescence composition shifts (e.g., naive T-cell decline with age) obtainable on any new donor using the same reference annotator, whereas dropping them isolates pure pseudobulk gene counts.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `pb_ENSG*` + `comp_*` + `sex` (implemented) | Ships 30,569 active genes, 29 cell proportions, and sex | Preserves full BioGAPs donor summary and biological immune-composition signal | Reference annotation labels derive from the same scRNA reads |
     | B | Drop `comp_*` (keep `pb_ENSG*` + `sex` only) | Ships 30,570 purely count-derived features | Strictly zero annotation-pipeline dependency | Discards single-cell cell-type abundance features |

   * **Recommendation:** A. **Decision:** A or B?

   [^2]: **LEAK-27** (Should): features derived from upstream single-cell annotation pipelines should be explicitly reviewed for cohort-level clustering leakage.

## Reference

@article{yazar2022single,
  title={Single-cell eQTL mapping identifies cell type-specific genetic control of autoimmune disease},
  author={Yazar, Seyhan and Alquicira-Hernandez, Jose and Wing, Kristof and Senabouth, Anne and Gordon, M Grace and Andersen, Stacey and Lu, Qinyi and Rowson, Antonia and Taylor, Thomas R P and Clarke, Linda and others},
  journal={Science},
  volume={376},
  number={6589},
  pages={eabf3041},
  year={2022},
  doi={10.1126/science.abf3041}
}
