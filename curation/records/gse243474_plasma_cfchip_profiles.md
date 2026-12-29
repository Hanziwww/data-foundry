---
unique_name: gse243474_plasma_cfchip_profiles
name: Baca 2023 Plasma Cell-Free Chromatin Histone cfChIP-seq Profiles (GSE243474)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
- Needs extensive data wrangling
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Other
source_links:
- https://doi.org/10.1038/s41591-023-02605-z
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE243474
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: multi-mark plasma cfChIP-seq histone-modification profiles (`966` profiles across `489` unique donors x `30,970` genomic bins, Baca et al. 2023 *Nat Med*, GSE243474); distinct molecular assay from `gse243474_cfdna_medip_profiles` (`PROV-7`, NOT a duplicate — though shares `82` overlapping donor-roots!), with repeat-donor grouping, 3-antibody mixing, `19` missing-target `post_BMT` rows, and `92.9%` cancer imbalance.
- Source: Baca, Seo, Davidsohn et al., "Liquid biopsy epigenomic profiling for cancer subtyping", *Nature Medicine* 29(11):2737-2741 (2023), https://doi.org/10.1038/s41591-023-02605-z (PMID 37865722; follow-ups PMID 40634667, 41509217); GEO GSE243474 (Dana-Farber Cancer Institute, Freedman Lab; 966 cfChIP-seq BEDs binned by BioGAPs into `PARKED_CFCHIP_GSE243474`). BioGAPs Parquet ships `966` profiles from `489` unique `patient_id`s (`429` cancer, `47` healthy, `13` `post_BMT` with `cancer_status = NaN` [`19` rows -> drop under `CLEAN-15`], leaving `947` labeled rows: `880` cancer / `67` non-cancer = `92.9%` pos) x `30,970` float32 bin values (`0.144 GiB`, `0.00%` NaN, `1,135` zero-variance cols droppable under `CLEAN-5`, SHA-256 `253abf2eb577...`).
- Use case: plasma liquid-biopsy cancer detection & subtyping via cell-free nucleosome histone marks (`H3K4me3`, `H3K27ac`, `PanH3ac`) when tissue biopsy is infeasible (`USE-1`, `BIO-CC`); advanced-cancer referral cohort (`92.9%` cancer across 15 types vs `47` healthy donors -> `Selection Bias`, `fit='approximate'`, `USE-8`). Collection: DFCI clinical research samples collected over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), with multiple histone marks/replicates per patient (`Entities: Recur`); type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.groups` (`Grouped (NON-IID)` · `ForcedGroupedFromTemporal`) grouped strictly on `patient_id` (`476` labeled unique donors: `429` cancer / `47` healthy) to prevent cross-mark/replicate leakage (`LEAK-17`, `SPLIT-24`).
- Siblings and duplicates: `gse243474_cfdna_medip_profiles` (`ME2_GSE243474`, 301 MeDIP-seq profiles from the same GSE243474 super-series) is a **distinct molecular assay** (`PROV-7`, NOT duplicate), verified to share **`82` overlapping donor-roots** (`AMP11`, `BC287`, etc. -> never combine across train/test without donor grouping!). `cfchip_sclc_subtyping` (Zenodo 13766909, Friedman lab) is an independent cfChIP cohort.
- Better data: `cfchip_sclc_subtyping` ships author-normalized promoter counts (no custom BED binning) but has fewer total profiles (441 vs 966) and severe post-treatment/sex-missingness wrinkles.
- Papers and pages: Baca et al. 2023 (above); Semaan et al. 2025 *NPJ Precis Oncol* (`10.1038/s41698-025-01031-3`).
- Metric: paper evaluates liquid-biopsy classifiers via ROC-AUC -> `roc_auc` (`Metric.fallback`, `MET-5`, `MET-8`, `MET-9`, `BIO-MET`).
- Risks for /add-dataset: (1) **Mixed ChIP antibodies (`Class-dependent Recording`, `LEAK-14`)**: pools `H3K4me3` (`578` rows: `513` pos / `46` neg / `19` NaN = `91.8%` pos), `H3K27ac` (`309` rows: `300` pos / `9` neg = `97.1%` pos), and `PanH3ac` (`79` rows: `67` pos / `12` neg = `84.8%` pos) in one feature matrix — unequal cancer rates across antibodies mean antibody-specific chromatin profiles partially leak class (`histone_mark`/`assay` MUST be carefully audited: either restrict to single-mark `H3K4me3` [`559` labeled rows] or document pooled multi-mark heterogeneity in `## Review`!); (2) **Drop `19` `post_BMT` rows with `<NA>` target** (`CLEAN-15`); (3) **Custom BED binning (`Needs extensive data wrangling`)**, `1,135` zero-variance cols (`CLEAN-5`), `30,970` cols (`BIO-WIDE`), and `92.9%` class imbalance (`47` healthy donors -> ~15/fold in 3-fold donor-grouped CV).
- Priority: gap 0, use case 0 (approximate fit, multi-mark heterogeneity), source + (*Nat Med*, GEO), shape 0 (`947` labeled rows / `476` donors, 31k bins), risk - (3-antibody mix, BED binning, 92.9% imbalance).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/gse243474_plasma_cfchip_profiles/dataset.py` (559 labeled H3K4me3 cfChIP-seq profiles across 437 unique donors x 29,828 non-constant genomic bins, grouped on `patient_id`); the AI recommends keeping the pure H3K4me3 subset at 2nd Tier.

**Main points:** Confirm restricting to the single `H3K4me3` antibody rather than pooling all three ChIP marks?

**Record judgment:** valid 2nd Tier candidate. Restricting to `H3K4me3` eliminates 3-antibody class-prevalence confounding cleanly while retaining 40 healthy donors (~13/fold) and strong signal (Stage B ROC-AUC 0.972 linear, 0.905 LightGBM vs 0.53–0.58 shuffled).

**Issues for the curator:**

1. **Restrict to single-antibody `H3K4me3` (`n=559`) rather than pooling `H3K4me3`, `H3K27ac`, and `PanH3ac` (`n=947`)?**

   * **Problem:**
     - The raw 966-row table pools three distinct histone antibodies whose cancer rates differ sharply (`H3K27ac` 97.1% cancer with only 9 healthy donors, `H3K4me3` 91.8% with 40 healthy donors, `PanH3ac` 84.8% with 9 healthy donors)[^1].
     - Pooling antibodies in one matrix allows models to detect antibody-specific chromatin profiles as a shortcut for cancer probability[^1].
     - Nineteen `post_BMT` rows within `H3K4me3` lack a `cancer_status` target and are dropped[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Restrict strictly to `H3K4me3` (implemented) | retains 559 labeled profiles across 437 donors (397 cancer, 40 healthy) | eliminates antibody-confounding shortcut; uniform biological assay matching `cfchip_sclc_subtyping`; 40 healthy donors | omits 309 `H3K27ac` and 79 `PanH3ac` profiles |
     | B | Pool all 3 antibodies (947 rows / 476 donors) | retains all labeled cfChIP profiles across 3 marks | larger row count | mixes incompatible epigenomic marks with unequal class rates |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-14** / **LEAK-39** (Must): mixing assays with unequal class prevalence creates class-dependent recording leakage.
   [^2]: **CLEAN-15** (Must): rows with missing target labels are dropped rather than imputed.

## Reference

@article{baca2023liquid,
  title={Liquid biopsy epigenomic profiling for cancer subtyping},
  author={Baca, Sylvan C and Seo, Ji-Heui and Davidsohn, Matthew P and Fortunato, Brad and Semaan, Karl and Sotudian, Shahabeddin and Elmarakeby, Haitham and Hwang, Justin H and Takeda, David Y and Freedman, Matthew L and others},
  journal={Nature Medicine},
  volume={29},
  number={11},
  pages={2737--2741},
  year={2023},
  doi={10.1038/s41591-023-02605-z}
}
