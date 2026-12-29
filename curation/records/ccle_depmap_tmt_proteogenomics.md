---
unique_name: ccle_depmap_tmt_proteogenomics
name: Nusinow 2020 CCLE / DepMap 24Q4 pan-cancer cell-line TMT10-MS3 proteome from RNA/CNA
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- Multi-target
- Many features
- Tiny Data
- 2nd Tier / Scientific Discovery
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.cell.2019.12.023
- https://depmap.org/portal/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: pan-cancer cell-line cross-modality proteogenomics (N=373 CCLE cell lines from 366 patients; 19,193 RNA + 38,590 CNA -> 12,755 TMT10-MS3 proteins with 28.0% natural MS missingness), matching upstream precedent `cptac_protein_phosphosite_from_rna` (`NON_STANDARD_PROJECTION`, `BIO-MULTI`: multi-thousand-target regression outside standard single-target Data Foundry v2, with optional actionable biomarker single-target projection).
- Source: Nusinow et al. (Gygi Lab), "Quantitative proteomics of the Cancer Cell Line Encyclopedia", *Cell* 180(2):387-402 (2020, DOI 10.1016/j.cell.2019.12.023) paired with Broad DepMap 24Q4 Public RNA/CNA (CC-BY-4.0, Figshare). BioGAPs `PR2_CCLE_DEPMAP_TMT` as audited: 373 cell lines (366 unique `patient_id`s across 22 tissue lineages and 42 TMT10 plexes) × 3 molecular blocks (`pr2_ccle_rna.parquet` 19,193 genes [3 lines missing RNA], `pr2_ccle_cna.parquet` 38,590 genes, `pr2_ccle_proteome.parquet` 12,755 proteins [27.99% NaN]). Zero global z-score leak (`frac_z_like=0.0`).
- Use case: a translational oncology researcher imputing unmeasured cancer protein abundance (e.g., actionable drug target proteins such as `ERBB2`/`EGFR`/`AKT1`) from cheaper transcriptomics and copy-number profiles when mass-spectrometry proteomics is unavailable; fit approximate (immortalized cancer cell lines rather than clinical tumors; `2nd Tier / Scientific Discovery`, `BIO-MULTI`, matching `cptac_protein_phosphosite_from_rna`). Collection: closed cell-line profiling panel (`Samples: No Time Dimension`, 7 patients contribute 2 cell lines each); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` (Grouped · `UnseenGroup` by `cohort` 22 tissue lineages, or `[L-EXP.item]` by `patient_id` to prevent the 7 same-patient cell lines from leaking across folds, `LEAK-17`, `SPLIT-24`) because cross-modality imputation meets unseen lineages/donors (`[EXP.meets]` a kind/family, `[EXP.kind-key]` yes); open: **301 of 373 cell lines overlap `procan_depmapsanger_dia_proteogenomics`** (`PROV-4`: MUST exclude shared cell lines in cross-platform transfer!).
- Siblings and duplicates: `cptac_protein_phosphosite_from_rna` (same `PR2` cross-modality task in primary CPTAC tumors, `TBD -> 2nd Tier`), `procan_depmapsanger_dia_proteogenomics` (larger N=940 DIA-MS cell-line proteome sharing 301 lines, PROV-4/PROV-7), `cell_model_passports_creammist_ic50`, `prism_repurposing_drug_sensitivity`. External collections: BioGAPs (`PR2_CCLE_DEPMAP_TMT`), DepMap.
- Better data: `procan_depmapsanger_dia_proteogenomics` is larger (N=940 cell lines, DIA-MS) and `cptac_protein_phosphosite_from_rna` profiles primary human tumors (N=1,028), though CCLE TMT10-MS3 is the deepest cell-line proteome (12,755 proteins).
- Papers and pages: Nusinow et al. 2020 *Cell* (CCLE proteome); Ghandi et al. 2019 *Nature* (CCLE RNA/CNA).
- Metric: cross-modality proteogenomics benchmarks report per-protein Pearson/Spearman correlation across samples and RMSE (`MET-1`, `MET-5`); for a single-target abundance projection, fallback `rmse` (`MET-8`); inputs none.
- Risks for /add-dataset: (1) **Non-standard multi-thousand-target task (`BIO-MULTI`)**: 12,755 regression targets with 28.0% natural MS missingness -> document complete cross-modality specification separately for Stage 2 and optionally provide a clearly labeled representative single-target projection (e.g., `ERBB2` protein abundance from RNA+CNA, 100% observed, dropping 3 lines with `has_rna=False`); (2) **7 same-patient cell-line pairs** (`373` lines from `366` `patient_id`s -> MUST group on `patient_id` or `cohort`, `LEAK-17`); (3) **301 cell lines shared with ProCan-DepMapSanger** (`PROV-4`); (4) drop TMT plex/metadata flags (`has_rna`, `n_prot_non_null`, `tmt_plex_prot`) from `X`; `BIO-WIDE` protocol for 57,783 features. Open CC-BY-4.0 DepMap/Figshare.
- Priority: gap 0, use case 0 (scientific discovery / cell-line imputation, `2nd Tier`), source + (*Cell* + DepMap CC-BY-4.0), shape 0 (373 cell lines, 12,755 targets), risk - (non-standard 12,755-target output, 301-line overlap with ProCan, 7 same-patient pairs).

## Review

**Outcome:** added. Clearly labeled single-target oncology biomarker projection (`ERBB2`/HER2 TMT10-MS3 protein abundance from DepMap RNA-seq, N=370 across 22 lineages); full 12,755-protein task documented separately.

**Main points:** Confirm shipping the single-target `ERBB2` cell-line projection alongside ProCan DIA (301 shared cell lines).

**Record judgment:** valid single-target cross-modality projection. Verified all 7 same-patient cell-line pairs stay inside the same `cohort` lineage; Stage-B probes confirmed strong cross-lineage signal (LightGBM RMSE 0.971 vs 1.304 shuffled; Linear 1.068 vs 1.472).

**Issues for the curator:**

1. **Ship the single-target `ERBB2` CCLE TMT projection alongside sibling `procan_depmapsanger_dia_proteogenomics`?**

   * **Problem:**
     - Native CCLE proteogenomics predicts 12,755 TMT10-MS3 proteins from RNA + CNA, and 301 of its 373 cell lines also appear in ProCan-DepMapSanger DIA[^1].
     - Grouping on 22 cancer lineages keeps all 7 same-patient cell-line pairs together and yields clean cross-lineage `ERBB2` prediction.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship `ERBB2` CCLE TMT projection (implemented) | N=370 x 19,166 RNA features grouped by 22 lineages | strong cross-lineage signal (RMSE 0.971 vs 1.304 shuffled); zero same-patient leakage | shares 301 cell lines with ProCan DIA; single-target simplification |
     | B | Park in favor of ProCan DIA or CPTAC tumors | sets record to `TBD -> 2nd Tier` without folder | avoids cell-line overlap | loses TMT10-MS3 cell-line benchmark |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **PROV-4** (Must) and **SPLIT-6** (Must): 301-line cross-dataset overlap documented and all 7 same-patient pairs verified within-group.

## Reference

@article{nusinow2020quantitative,
  title={Quantitative proteomics of the Cancer Cell Line Encyclopedia},
  author={Nusinow, David P and Szpyt, John and Ghandi, Mahmoud and Rose, Christopher M and McDonald, E Robert and Kalocsay, Marian and Jané-Valbuena, Judit and Gelfand, Ellen and Schweppe, Devin K and Jedrychowski, Mark and others},
  journal={Cell},
  volume={180},
  number={2},
  pages={387--402},
  year={2020},
  doi={10.1016/j.cell.2019.12.023}
}
