---
unique_name: niaid_flu_pbmc_cite_zenodo10546916
name: NIAID Influenza Vaccine Human PBMC CITE-seq Atlas (Mule et al. 2024, Zenodo 10546916)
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
year: '2024'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Other
source_links:
- https://doi.org/10.1016/j.immuni.2024.04.009
- https://doi.org/10.5281/zenodo.10546916
- https://zenodo.org/records/10546916
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: human PBMC CITE-seq atlas across 25 influenza-vaccinated donors (20 H1N1 + 5 H5N1, 142,243 cells x 19,733 GEX genes + 87 ADT surface proteins across 3 batches and 3 timepoints `d0/d1/d7`; Mule, Tsang et al. 2024 Immunity, Zenodo 10546916, BioGAPs `SC1_NIAID_FLU_PBMC_CITE`); strongest donor count (`25` donors!) among all 5 BioGAPs SC1 modules for donor-blocked cross-modality GEX<->ADT prediction (`NON_STANDARD_PROJECTION`, `BIO-MULTI`), with an important QC wrinkle caught on audit: **`1,236` cells in `obs['cell_type']` are labeled `DOUBLET`**.
- Source: Mule, Martins, Cheung, ..., Tsang, "Integrating population and single-cell variations in vaccine responses identifies a naturally adjuvanted human immune setpoint", Immunity 57(5):1160-1176 (2024, https://doi.org/10.1016/j.immuni.2024.04.009); Zenodo 10546916 (CC-BY-4.0, `flu_vacc_CITEseq_combinedassay.h5ad`). BioGAPs `SC1_NIAID_FLU_PBMC_CITE` (`sc1_niaid_flu_pbmc_cite.h5ad`, 1.19 GiB CSR, 125.8M non-zeros): `142,243` cells x `19,820` features (19,733 GEX + 87 `*_PROT` ADT), 25 donors (20 H1N1 + 5 H5N1), 3 sites (`H1N1_Batch1` 55,999, `H1N1_Batch2` 50,387, `H5N1_Batch3` 35,857), 3 vaccine timepoints (`d0` 75,181, `d1` 36,502, `d7` 30,560), `layers=['binarized', 'counts', 'lognorm']` (strictly per-modality CP10k+`log1p`, max error 4.7e-7; `.obsm` empty, zero global SVD/PCA/UMAP).
- Use case: single-cell immunology labs inferring surface-protein (ADT) abundance from scRNA-seq on unseen donors and vaccination cohorts (`USE-1` approximate: scientific modality-imputation benchmark, `BIO-MULTI`). Collection: designed H1N1/H5N1 vaccine perturbation study across 25 donors (`Samples: No Time Dimension` for experimental protocol days, cells recur per donor `Entities: Recur`); type `Experimental Results`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `donor_id`, 25 donors — ~8 donors per test fold in 3-fold donor-blocked CV, largest donor count in SC1; also supports H1N1->H5N1 cohort shift) because `[EXP.meets]` unseen donors/cohorts and `[PLACE.several]` yes.
- Siblings and duplicates: no duplicate in `curation/records/`; CITE-seq PBMC sibling of `hao_2021_pbmc_cite_gse164378` (8 donors, 228 ADT) and `neurips2021_bmmc_modality_prediction` (9 donors, 134 ADT). External collections: BioGAPs, Zenodo.
- Better data: best donor-count balance (25 donors) among open PBMC CITE-seq `.h5ad` benchmarks.
- Papers and pages: Mule et al. 2024 Immunity; Kotliarov et al. 2020 Nat Med (underlying H1N1 cohort).
- Metric: `rmse` (cross-modality standard per Lance et al. 2022 / fallback `MET-8`). Inputs: `donor_id` for grouped splitting.
- Risks for /add-dataset: multi-output 87-protein target (`NON_STANDARD_PROJECTION`, full multi-output cross-modality specification noted for Stage 2); **WRINKLES CAUGHT ON AUDIT**: (1) `obs['cell_type']` contains **1,236 `DOUBLET` QC-artifact cells** that MUST be dropped under `CLEAN-11`/`USE-7` in any Stage 2 projection; (2) `obs['responder_group']` (`high` / `low` / `AS03`) has `AS03` = 100% `H5N1_Batch3` and only 20 H1N1 donors (too small for donor-level vaccine-response classification, `BIO-TP5` Tier 3!); (3) `cell_type` (22 non-doublet classes) from GEX risks `SEL-4`/`LEAK-27` circularity, whereas donor-blocked **GEX -> single physically measured `*_PROT` ADT surface marker** (e.g., `CD19_PROT` or `CD161_PROT`, across 25 donors, with `DOUBLET`s dropped) is clean, fast, and completely leak-free!
- Priority: gap 0, use case 0 (scientific imputation benchmark), source + (Immunity 2024 + Zenodo CC BY 4.0), shape + (142k cells, 25 donors), risk - (multi-output non-standard, 1,236 `DOUBLET`s, 1.19 GiB sparse).

## Review

**Outcome:** added. Donor-blocked 25-donor PBMC CITE-seq cross-modality projection (`ADT -> gex_CD74`, `datasets/_dev/biogaps/niaid_flu_pbmc_cite_zenodo10546916/dataset.py`, 141,007 clean singlet cells x 83 biological surface proteins across 25 donors after dropping 1,236 `DOUBLET` rows and 4 isotype controls, 0 errors, 0 unaccepted warnings); recommended as the strongest single-cell CITE-seq projection (`TBD -> 2nd Tier`).

**Main points:** Confirm dropping the 1,236 `DOUBLET` QC-artifact cells (`142,243 -> 141,007`) and 4 mouse/rat isotype controls, and confirm keeping the 25-donor `ADT -> gex_CD74` projection.

**Record judgment:** strongest donor-blocked single-cell CITE-seq projection (`25` donors, 8-9 unseen donors per fold; `probe task` `flags: none`, RF RMSE 0.925 / R^2 0.712, LightGBM 0.926, Linear 0.979 vs single-feature `adt_HLA-DR_PROT` 1.033 and dummy 1.729; `probe group` IID R^2 0.709 vs grouped 0.670, gap +0.040, across-donor RF 0.695; `probe leak` 0.0% exact copies across 423,021 test rows, drop-`adt_HLA-DR_PROT` R^2 still 0.700). Note on target distribution: `gex_CD74` has `36.0%` exact zeros (`non_positive_pct = 36%`) driven by natural lineage-specific MHC-II expression (zero in MHC-II-negative T/NK cells, high continuous log1p expression in antigen-presenting B/myeloid cells), creating a biologically expected zero-inflated/two-regime target rather than measurement corruption.

**Issues for the curator:**

1. **Keep the de-doubleted 25-donor `ADT -> gex_CD74` projection (`141,007 x 83`) as the primary single-cell CITE-seq tabular representative?**

   * **Problem:**
     - Raw BioGAPs `SC1_NIAID_FLU_PBMC_CITE` retains 1,236 `DOUBLET` multiplet QC-artifact rows inside `obs['cell_type']` and 4 negative-control isotype antibodies, both cleanly stripped here[^1].
     - As a single-target projection (`gex_CD74`) of a multi-output CITE-seq experiment, curators must confirm whether single-gene cross-modality regression belongs in TabArena v0.2 or waits for native multi-output support[^2].
   * **Experiments:**

     | Evaluation (25-donor grouped CV, RMSE / R^2) | Dummy | Single feature (`adt_HLA-DR_PROT`) | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|---|
     | Official `probe task` (3 splits, RMSE) | 1.729 | 1.033 | 0.979 | 0.925 | 0.926 |
     | Official `probe task` (3 splits, R^2) | -0.006 | 0.641 | 0.677 | 0.712 | 0.712 |
     | Official `probe group` (across donors, R^2) | 0.000 | — | 0.663 | 0.695 | 0.688 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep 25-donor `ADT -> gex_CD74` projection (implemented) | Ships 141,007 clean singlets x 83 biological ADTs grouped by 25 donors | Largest donor count (25 donors, 8-9/fold); verified donor gap (+0.040); `flags: none`, 0.0% copies; `<50 MB` RAM | Single-gene projection standing in for 19,733-gene / 83-ADT multi-output task |
     | B | Defer entirely until native multi-output sparse support | Removes `dataset.py` and keeps only the non-standard spec | Preserves original multi-output framing | Leaves no runnable single-cell cross-modality task in v2 |

   * **Recommendation:** A (strongest candidate among the 3 CITE-seq projections). **Decision:** A or B?

   [^1]: **USE-7** / **CLEAN-11** (Must): technical multiplet artifacts (`DOUBLET`) and negative-control isotype antibodies should be excluded from biological modeling.
   [^2]: **USE-1** (Should): scientific cross-modality imputation is an approximate benchmark framing relative to operational clinical decisions.

## Reference

@article{mule2024integrating,
  title={Integrating population and single-cell variations in vaccine responses identifies a naturally adjuvanted human immune setpoint},
  author={Mul{\`e}, Matthew P and Martins, Andrew J and Cheung, Foo and Farmer, Rohit and Sellers, Brian A and Quiel, Juan A and Jain, Arjun and Kotliarov, Yuri and Bansal, Neha and Chen, Jinguo and Schwartzberg, Pamela L and Tsang, John S},
  journal={Immunity},
  volume={57},
  number={5},
  pages={1160--1176},
  year={2024},
  doi={10.1016/j.immuni.2024.04.009}
}
