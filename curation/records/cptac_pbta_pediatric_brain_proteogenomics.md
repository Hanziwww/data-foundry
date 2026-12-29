---
unique_name: cptac_pbta_pediatric_brain_proteogenomics
name: Petralia 2020 CBTN-CPTAC Pediatric Brain Tumor Atlas TMT11 proteome/phosphoproteome from RNA/CNA (PDC000180)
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
original_source: GOV Website
year: '2020'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.cell.2020.10.044
- https://pdc.cancer.gov/pdc/study/PDC000180
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: pediatric primary brain tumor paired multi-omics proteogenomics (N=196 unique patients across 9 CNS histologies & 23 TMT11 plexes; RNA 60,325 + CNA 27,217 -> 7,154 proteins + 6,137 phosphosites [78.4% NaN]), matching `cptac_protein_phosphosite_from_rna` (`NON_STANDARD_PROJECTION`, `BIO-MULTI`).
- Source: Petralia et al., "Integrated proteogenomic characterization across major histological types of pediatric brain cancer", *Cell* 183(7):1962-1985 (2020, DOI 10.1016/j.cell.2020.10.044); NCI Proteomic Data Commons `PDC000180` + CBTN/CPTAC open tier (CC-BY-4.0). BioGAPs `PR2_CPTAC_PBTA_PEDIATRIC_BRAIN` as audited: 196 unique patients (21 multi-tumor patients already deduplicated to 1) × 4 blocks (`pr2_pbta_rna.parquet` 60,325 genes [194 non-null], `pr2_pbta_cna.parquet` 27,217 genes [184 non-null], `pr2_pbta_proteome.parquet` 7,154 proteins, `pr2_pbta_phosphoproteome.parquet` 6,137 phosphosites [78.40% NaN]). Zero global z-score leak (`frac_z_like=0.0`).
- Use case: predicting tumor proteome and kinase-signaling phosphoproteome abundance from RNA-seq and CNA in pediatric CNS tumors where biopsy tissue volume is too scarce for mass spectrometry; fit approximate (`2nd Tier / Scientific Discovery`, `BIO-MULTI`, matching `cptac_protein_phosphosite_from_rna`). Collection: closed pediatric tumor atlas profiled across 23 TMT11 plexes (`Samples: No Time Dimension`, 1 row/patient); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` (Grouped · `UnseenGroup` by `tmt_plex_prot` 23 TMT11 plexes or `cohort` 9 histologies) because deployment transfers to unseen MS batches/tumor histologies (`[EXP.meets]` a kind/lab, `[EXP.kind-key]` yes); open: `cohort` has ultra-small histologies (`GNT=2`, `Germ cell=1`), so grouping on the 23 TMT11 plexes is cleaner for balanced folds.
- Siblings and duplicates: `cptac_protein_phosphosite_from_rna` (adult CPTAC-2/3 10-cancer cohort, no pediatric PBTA overlap, PROV-7), `cptac_skcm_melanoma_proteogenomics`. External collections: BioGAPs (`PR2_CPTAC_PBTA_PEDIATRIC_BRAIN`), NCI PDC.
- Better data: `cptac_protein_phosphosite_from_rna` is 5.2× larger (N=1,028 adult tumors), while PBTA is the unique pediatric brain tumor proteogenomic cohort.
- Papers and pages: Petralia et al. 2020 *Cell* (CPTAC/CBTN PBTA landmark study).
- Metric: paper analyzes per-gene RNA-protein correlation and kinase-substrate signaling (`MET-1`); for a single-target projection, fallback `rmse` (`MET-8`); inputs none.
- Risks for /add-dataset: (1) **Non-standard 13,291-target cross-modality task (`BIO-MULTI`)** -> full spec separately for Stage 2 plus optional clearly labeled single-target biomarker projection (e.g., `EGFR`/`CDK2`/`MAPK1`, 100% observed); (2) 2 patients lack RNA (`has_rna=False`) and 12 lack CNA (`has_cna=False`); (3) drop TMT plex/channel/biospecimen IDs & `has_*`/`n_*` metadata flags from `X` (`LEAK-33`); (4) `BIO-WIDE` memory protocol for 87,542 features. Open CC-BY-4.0 NCI PDC download.
- Priority: gap 0, use case 0 (scientific discovery / cross-modality imputation), source + (*Cell* + NCI PDC CC-BY-4.0), shape 0 (compact N=196, 87.5k inputs, 13.3k targets), risk - (non-standard multi-thousand-target output and 78.4% phosphoproteome missingness).

## Review

**Outcome:** added. Clearly labeled single-target oncology biomarker projection (`MAPK1`/ERK2 TMT11 protein abundance from RNA-seq, N=194 across 23 TMT11 plexes); full 13,291-target task documented separately.

**Main points:** Confirm shipping the single-target `MAPK1` pediatric brain tumor projection grouped by 23 TMT11 plexes.

**Record judgment:** valid single-target cross-modality projection. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed strong cross-plex signal (Linear RMSE 0.433 vs 1.008 shuffled; LightGBM 0.438 vs 0.863).

**Issues for the curator:**

1. **Ship the single-target `MAPK1` pediatric CNS projection grouped by TMT11 mass-spectrometry plex?**

   * **Problem:**
     - Native PBTA proteogenomics predicts 7,154 proteins and 6,137 phosphosites (78.4% missing) across 194 pediatric brain tumors, exceeding single-target v2 tables[^1].
     - Holding out 23 complete TMT11 plexes prevents mass-spectrometry batch leakage while demonstrating >2x RMSE reduction over shuffled controls.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship `MAPK1` TMT11-plex-grouped projection (implemented) | N=194 x 53,867 RNA features grouped by 23 TMT11 plexes | strong cross-plex signal (RMSE 0.433 vs 1.008 shuffled); pediatric brain tumor diversity | single-target simplification of 13,291-target atlas |
     | B | Park until multi-output support exists | keeps record without v2 folder | avoids single-target projection | excludes pediatric neuro-oncology proteogenomics |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **USE-5** (Should): single-target projection clearly marked as `fit="approximate"` while full multi-output benchmark is specified separately.

## Reference

@article{petralia2020pbta,
  title={Integrated proteogenomic characterization across major histological types of pediatric brain cancer},
  author={Petralia, Francesca and Tignor, Nicole and Reva, Boris and Koptyra, Mateusz and Chowdhury, Shrabanti and Rykunov, Dmitry and Krek, Azra and Ma, Weiping and Zhu, Yuankun and Ji, Jiayi and others},
  journal={Cell},
  volume={183},
  number={7},
  pages={1962--1985},
  year={2020},
  doi={10.1016/j.cell.2020.10.044}
}
