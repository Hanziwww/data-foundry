---
unique_name: sle_plasma_olink_gse318618
name: SLE-BRAVE Phase 3 trials systemic lupus erythematosus vs healthy plasma Olink Explore 3072 cohort (GSE318618)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: One Moment'
- 'Time: Lost'
- Many features
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: GOV Website
year: '2026'
collection_period: 2018-2022
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE318618
- https://ftp.ncbi.nlm.nih.gov/geo/series/GSE318nnn/GSE318618/suppl/GSE318618_NPX.csv.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: large Phase 3 SLE trial (BRAVE-I/II) + healthy control plasma Olink Explore 3072 cohort (N=804: 720 SLE vs 84 Healthy; 2,941 proteins across 15 plates), demoted to 2nd Tier due to severe assay-plate confounding (`chi2_p=4.99e-35`, 4 plates are 100% healthy controls) and case-control selection bias (`BIO-CC`).
- Source: NCBI GEO `GSE318618` ("Multi-omic analysis reveals molecular subtypes with distinct immunological phenotypes in SLE", baseline Olink Explore 3072 proteomics from Phase 3 SLE-BRAVE-I NCT03616912 and SLE-BRAVE-II NCT03616964 trials + healthy controls; GEO public deposit, companion journal manuscript pending/not indexed in Crossref under GSE318618 as of screening, PROV-2/PROV-9). BioGAPs `PR1_GSE318618_SLE_OLINK` as audited: 804 unique participants × 2,953 cols (2,941 Olink Explore 3072 NPX proteins + `clin_sex`, `meta_qc_warn_frac`, `batch_id` PlateID). Target `sle_status`: 720 SLE (`1`, 89.6%), 84 Healthy (`0`, 10.4%), 0% missing; passes `BIO-TP5` Tier 1 (`N=804, N_min=84`).
- Use case: plasma proteomic discrimination of SLE vs healthy controls; fit approximate (`Selection Bias`, `BIO-CC`: Phase 3 moderate-to-severe trial SLE patients vs healthy volunteers, not an undifferentiated rheumatology referral population; `SEL-7`/`USE-1` caveat). Collection: baseline cross-sectional draws from Phase 3 trials + healthy controls, no per-patient date column (`Samples: One Moment`, `Time: Lost`, 1 row/donor); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup` on `batch_id`, 15 Olink plates) because deploying to a new plate/lab tests cross-plate generalization (`[CLI.meets]` another lab/plate, `[PLACE.several]` yes); open: **CRITICAL plate confounding** — plates `056-012` through `056-015` contain **22 Healthy controls and 0 SLE patients (100% control plates)** while plates `056-001`..`056-011` are mixed (`chi2_p=4.99e-35`), so grouped CV must verify whether dropping the 4 control-only plates (leaving 11 mixed plates, n=782: 720 SLE / 62 Healthy) removes plate-batch shortcuts!
- Siblings and duplicates: `sle_plasma_somascan_zenodo20342569` (N=346 SomaScan v4.1 SLE cohort, distinct study & platform, PROV-7); `perez_sle_donor_level_scrna`. External collections: BioGAPs (`PR1_GSE318618_SLE_OLINK`), NCBI GEO.
- Better data: largest open-access SLE plasma proteomics cohort found (checked GEO, Zenodo, PRIDE), though plate confounding and case-control design limit clinical realism.
- Papers and pages: GEO `GSE318618` (part of the SLE-BRAVE-I/II multi-omic profiling series with EM-seq and RNA-seq).
- Metric: exploratory multi-omic subtyping study with no fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **Severe plate confounding (`LEAK-14`, `Class-dependent Recording`)**: `chi2_p=4.99e-35` across 15 plates with 4 control-only plates (`056-012..015`, 22 Healthy / 0 SLE) -> MUST drop `batch_id`, group splits by plate, audit `meta_qc_warn_frac` for class correlation (`LEAK-13`), and evaluate sensitivity on the 11 mixed plates only; (2) Olink Explore 3072 NPX values are centered near 0 (`median mean=0.04, std=0.73`, native Olink intensity normalization, `frac_z_like=0.002` — check `LEAK-30`); (3) companion journal citation not yet verified (GEO direct source). Open public GEO FTP download.
- Priority: gap 0, use case 0 (case-control established Phase 3 SLE vs healthy volunteers), source 0 (GEO deposit without verified peer-reviewed DOI yet), shape + (N=804, 2,941 proteins, 15 plates), risk - (severe `p=4.99e-35` plate confounding with 4 control-only plates and `Selection Bias`).

## Reference

@misc{gse318618sle2026,
  title={Multi-omic analysis reveals molecular subtypes with distinct immunological phenotypes in SLE (Olink Explore 3072, GEO Accession GSE318618)},
  author={{SLE-BRAVE Multi-Omic Consortium}},
  howpublished={NCBI Gene Expression Omnibus, Accession GSE318618},
  year={2026},
  url={https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE318618}
}
