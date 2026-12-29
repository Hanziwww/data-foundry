---
unique_name: anderson_2023_brain_multiome_gse214979
name: Anderson et al. 2023 Human Prefrontal Cortex snMultiome ATAC<->GEX Atlas (GSE214979)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Multi-target
- Many features
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Other
source_links:
- https://doi.org/10.1016/j.xgen.2023.100263
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE214979
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: human prefrontal cortex single-nucleus 10x Multiome (ATAC <-> GEX) across 105,332 nuclei from 15 donors (AD & Control), 3 cortical regions (`BA46`, `DLPFC`, `BA9`), and 4 brain repositories (Anderson et al. 2023 Cell Genomics, GEO `GSE214979`, BioGAPs `SC1_ANDERSON_2023_BRAIN_MULTIOME`); `NON_STANDARD_PROJECTION` ultra-wide multi-output cross-modality regression (`150,614` ATAC peaks <-> `36,601` GEX genes, `7.05 GiB` sparse CSR `.h5ad`). **PROVENANCE WRINKLE CAUGHT**: BioGAPs metadata cites a wrong journal/DOI (`Nature Communications`, `10.1038/s41467-023-36455-5`); verified publication for `GSE214979` is Anderson et al. 2023 *Cell Genomics* (`10.1016/j.xgen.2023.100263`).
- Source: Anderson, Rogers, Loupe, ..., Rizzardi, "Single nucleus multiomics identifies ZEB1 and MAFB as candidate regulators of Alzheimer's disease-specific cis-regulatory elements", Cell Genomics 3(3):100263 (2023, https://doi.org/10.1016/j.xgen.2023.100263); GEO `GSE214979` (`GSE214979_filtered_feature_bc_matrix.h5` + `GSE214979_cell_metadata.csv.gz`). BioGAPs `SC1_ANDERSON_2023_BRAIN_MULTIOME` (`sc1_anderson_2023_brain_multiome.h5ad`, 7.05 GiB CSR, 927.3M non-zeros): `105,332` nuclei x `187,215` features (150,614 ATAC + 36,601 GEX), 15 donors, 3 cortical regions (`BA46` 58,295, `DLPFC` 36,072, `BA9` 10,965), 4 brain repositories (`HBSFRC`, `UCI`, `NT_BrainBank`, `Miami`), 8 major brain `cell_type`s and 36 `cell_subtype`s, `layers=['binarized', 'counts', 'lognorm']` (strictly per-modality CP10k+`log1p`, max error 2.4e-7; `.obsm` empty, zero global SVD/PCA/UMAP).
- Use case: neurogenomics researchers predicting single-nucleus gene expression from chromatin accessibility (ATAC -> GEX) or chromatin state from RNA on unseen donors and cortical subregions (`USE-1` approximate: scientific modality-imputation benchmark, `BIO-MULTI`; note donor-level `diagnosis` AD vs Ctrl has only 15 donors -> `Too Small` under `BIO-TP5` Tier 3 and post-mortem `SEL-7`). Collection: banked post-mortem brain nuclei assayed by one 10x Multiome protocol (`Samples: No Time Dimension`, nuclei recur per donor `Entities: Recur`); type `Experimental Results`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `donor_id`, 15 donors -> 5 donors per 3-fold test split; also supports 3-region `site_id` or 4-bank `repository` OOD shift) because `[EXP.meets]` unseen donors/brain banks and `[PLACE.several]` yes (`groups_test_groups_few` warning for 15 groups).
- Siblings and duplicates: no duplicate in `curation/records/`; Multiome sibling of `neurips2021_bmmc_multiome_atac_gex` (bone marrow, 10 donors). External collections: BioGAPs, NCBI GEO.
- Better data: largest open paired single-nucleus brain multiome ATAC+GEX cohort in BioGAPs.
- Papers and pages: Anderson et al. 2023 Cell Genomics.
- Metric: `rmse` (cross-modality standard per Lance et al. 2022 / fallback `MET-8`). Inputs: `donor_id` for grouped splitting.
- Risks for /add-dataset: multi-output 187k-feature / 7.05 GiB CSR `.h5ad` (`NON_STANDARD_PROJECTION`, must never densify into RAM, `BIO-WIDE`; full multi-output cross-modality specification noted for Stage 2); **provenance bug in BioGAPs metadata** (wrong DOI `10.1038/s41467-023-36455-5` logged for BioGAPs remediation; corrected here to `10.1016/j.xgen.2023.100263`, `PROV-15`); do NOT predict donor `diagnosis` (only 15 donors -> `Too Small` + post-mortem `SEL-7`) or GEX->`cell_type` (`SEL-4` circularity); cross-modality donor-blocked ATAC -> single landmark brain lineage gene GEX is leak-free.
- Priority: gap 0, use case 0 (scientific imputation benchmark), source + (Cell Genomics 2023 + GEO), shape + (105k nuclei, 15 donors, 4 brain banks), risk - (multi-output non-standard, 7.05 GiB sparse, wrong upstream BioGAPs DOI).

## Review

**Outcome:** not added; non-standard sparse multi-output cross-modality task (`ATAC <-> GEX`, 105,332 brain nuclei x 187,215 sparse features, 7.05 GiB CSR `.h5ad`). Full multi-output specification is documented in the BioGAPs non-standard single-cell report, and BioGAPs's erroneous *Nature Communications* DOI was corrected to *Cell Genomics* 2023 (`10.1016/j.xgen.2023.100263`).

**Main points:** Keep deferred pending sparse/multi-output support rather than building a truncated dense projection or an underpowered 15-donor diagnosis task.

**Record judgment:** valid non-standard candidate (`TBD -> 2nd Tier`). Per-modality `lognorm` and empty `.obsm` are verified leak-free across 15 donors and 4 brain banks, but dense `float32` requires 15.4 GiB (GEX) to 63.5 GiB (ATAC).

**Issues for the curator:**

1. **Keep `anderson_2023_brain_multiome_gse214979` deferred as a non-standard sparse multi-output specification?**

   * **Problem:**
     - Densifying `150,614` ATAC peaks or `36,601` GEX genes across `105,332` nuclei requires 15.4-63.5 GiB RAM, exceeding dense v2 tabular containers unless >95% of biological features are dropped[^1].
     - Retargeting to donor-level Alzheimer's diagnosis is invalid because only 15 post-mortem donors exist[^2].
     - Predicting `cell_type` from GEX would be circular because cell labels derive from GEX clustering[^3].
   * **Background:** Upstream BioGAPs metadata mistakenly cites DOI `10.1038/s41467-023-36455-5`; verified provenance is Anderson et al. 2023 *Cell Genomics* 3(3):100263 (`10.1016/j.xgen.2023.100263`) for GEO `GSE214979`[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Defer as non-standard spec (implemented) | Keeps `TBD -> 2nd Tier` with full sparse multi-output `.h5ad` spec | Preserves all 187k features and avoids circular or underpowered projections | Awaits sparse/multi-output benchmark support |
     | B | Ship a pruned top-peak dense projection | Truncates ATAC peaks to a small dense table | Runnable in v2 tabular harness | Drops >98% of chromatin peaks |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **CLEAN-22** (Should): measured biological features should not be discarded solely for width.
   [^2]: **TP-5** / **SEL-7** (Must): 15 donors fail minimum sample size and post-mortem autopsy diagnosis is not a prospective clinical decision.
   [^3]: **SEL-4** (Must): targets derived from unsupervised clustering of the input matrix are forbidden.
   [^4]: **PROV-8** / **PROV-15** (Must): records must cite the verified primary publication and flag upstream provenance errors.

## Reference

@article{anderson2023single,
  title={Single nucleus multiomics identifies ZEB1 and MAFB as candidate regulators of Alzheimer's disease-specific cis-regulatory elements},
  author={Anderson, Ashlyn G and Rogers, Brianne B and Loupe, Jacob M and Rodriguez-Nunez, Ivan and Roberts, Sydney C and White, Lauren M and Brazell, J Nicholas and Bunney, William E and Bunney, Blynn G and Watson, Stanley J and Cochran, J Nicholas and Myers, Richard M and Rizzardi, Lindsay F},
  journal={Cell Genomics},
  volume={3},
  number={3},
  pages={100263},
  year={2023},
  doi={10.1016/j.xgen.2023.100263}
}
