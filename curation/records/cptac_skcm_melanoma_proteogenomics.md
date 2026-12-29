---
unique_name: cptac_skcm_melanoma_proteogenomics
name: CPTAC-4 cutaneous melanoma discovery paired TMT18 + DIA-MS proteome/phosphoproteome from RNA/CNA (PDC000735)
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
year: '2026'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1158/2159-8290.CD-26-0302
- https://pdc.cancer.gov/pdc/study/PDC000735
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: CPTAC-4 cutaneous melanoma multi-omics discovery cohort (N=163 patients across 10 countries & 11 TMT18 plexes; RNA 15,053 + CNA 33,244 -> dual TMT18 proteome 13,275 + DIA-MS proteome 11,347 + phosphoproteome 75,959 [47.4% NaN]), matching `cptac_protein_phosphosite_from_rna` (`NON_STANDARD_PROJECTION`, `BIO-MULTI`).
- Source: Gong et al. (CPTAC-4 Melanoma Working Group), "A comprehensive proteogenomic, immunopeptidomic, and metabolomic atlas decodes immunogenicity in cutaneous melanoma", *Cancer Discovery* (2026, DOI 10.1158/2159-8290.CD-26-0302); NCI PDC `PDC000735` (TMT18), `PDC000742` (DIA), `PDC000733` (phospho) + GDC open tier (CC-BY-4.0). BioGAPs `PR2_CPTAC_SKCM_DISCOVERY` as audited: 163 unique melanoma patients (78 Primary, 83 Metastasis, 2 Unknown; 10 countries; 11 TMT18 plexes) × 5 blocks (`rna` 15,053 [1 missing], `cna` 33,244, `proteome` TMT18 13,275, `proteome_dia` 11,347, `phosphoproteome` 75,959 [47.35% NaN]). Zero global z-score leak (`frac_z_like=0.0`).
- Use case: predicting cutaneous melanoma proteome/phosphoproteome abundance (and cross-platform TMT18 <-> DIA-MS consistency) from RNA-seq and CNA; fit approximate (`2nd Tier / Scientific Discovery`, `BIO-MULTI`, matching `cptac_protein_phosphosite_from_rna`). Collection: closed CPTAC-4 discovery cohort profiled across 11 TMT18 plexes (`Samples: No Time Dimension`, 1 row/patient); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` (Grouped · `UnseenGroup` by `tmt_plex_prot` 11 TMT18 plexes, 15 patients/plex, or `country`) because deployment transfers to new MS plexes/sites (`[EXP.meets]` a kind/lab, `[EXP.kind-key]` yes); open: none.
- Siblings and duplicates: `cptac_protein_phosphosite_from_rna` (earlier CPTAC-2/3 10-cancer cohort, excludes SKCM; no overlap, PROV-7), `cptac_pbta_pediatric_brain_proteogenomics`. External collections: BioGAPs (`PR2_CPTAC_SKCM_DISCOVERY`), NCI PDC.
- Better data: `cptac_protein_phosphosite_from_rna` is larger (N=1,028), while CPTAC-4 SKCM uniquely pairs both TMT18 and DIA-MS proteomics on the same 163 melanoma tumors.
- Papers and pages: Gong et al. 2026 *Cancer Discovery* (CPTAC-4 SKCM).
- Metric: proteogenomic RNA-protein correlation and cross-platform concordance (`MET-1`); for a single-target projection, fallback `rmse` (`MET-8`); inputs none.
- Risks for /add-dataset: (1) **Non-standard 100,581-target cross-modality task (`BIO-MULTI`)** -> full spec separately for Stage 2 plus optional clearly labeled single-target projection (e.g., `EGFR`/`MAPK1`/`VIM` TMT18 abundance from RNA+CNA, dropping the 1 `has_rna=False` patient -> n=162); (2) drop TMT plex/channel/aliquot IDs & `has_*`/`n_*` metadata flags from `X` (`LEAK-33`); (3) note mix of Primary (78) vs Metastasis (83) `tumor_site`; (4) `BIO-WIDE` memory protocol for 48,297 features. Open CC-BY-4.0 NCI PDC download.
- Priority: gap 0, use case 0 (scientific discovery / cross-modality imputation), source + (*Cancer Discovery* + NCI PDC CC-BY-4.0), shape 0 (compact N=163, unique dual TMT18+DIA blocks), risk - (non-standard 100,581-target output and 47.4% phosphoproteome missingness).

## Reference

@article{gong2026cptacskcm,
  title={A comprehensive proteogenomic, immunopeptidomic, and metabolomic atlas decodes immunogenicity in cutaneous melanoma},
  author={Gong, X and others},
  journal={Cancer Discovery},
  year={2026},
  doi={10.1158/2159-8290.CD-26-0302}
}
