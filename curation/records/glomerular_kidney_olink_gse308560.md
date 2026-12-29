---
unique_name: glomerular_kidney_olink_gse308560
name: Hong 2026 primary glomerular kidney disease plasma Olink Explore HT cohort (GSE308560)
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
- Tiny Data
- Many features
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: GOV Website
year: '2026'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1093/ckj/sfag442
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE308560
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: multi-center 5-class primary glomerular kidney disease plasma Olink Explore HT cohort (N=232, 5,414 proteins: IgAN 78, MCD 63, Control 38, FSGS 28, MN 25) filling Data Foundry's multiclass gap, demoted to 2nd Tier because **100% of Controls come from a single center (`AJH`) and 100% of disease cases come from 5 other centers (`chi2_p=3.15e-43`)**, plus a 100% missingness leak in `clin_proteinuria_upcr` — strongly recommending re-framing as **4-class biopsy-confirmed glomerular subtype diagnosis (N=194 across 5 centers)** in Stage 2!
- Source: Hong, Park, Kim et al., "Plasma protein patterns and clinical features of primary glomerular diseases", *Clinical Kidney Journal* (2026, DOI 10.1093/ckj/sfag442); NCBI GEO `GSE308560` (Olink Explore HT). BioGAPs `PR1_GSE308560_GLOMERULAR_OLINK_HT` as audited: 232 unique participants × 5,435 cols (5,414 Olink Explore HT NPX proteins + clinical/center/batch cols). BioGAPs target `glomerular_disease_5class`: IgAN (78), MCD (63), Control (38), FSGS (28), MN (25), 0% missing; all classes >= 25 (`BIO-TP5` Tier 1).
- Use case: a nephrologist evaluating a patient with suspected primary glomerular disease (proteinuria/hematuria) to non-invasively distinguish IgAN, MCD, FSGS, and MN before or instead of invasive renal biopsy (a high-value diagnostic assay where ground truth comes from independent kidney biopsy pathology; USE-1, BIO-CC); fit approximate under 5-class (`Selection Bias`: healthy controls recruited separately at a single hospital `AJH`) vs much stronger direct diagnostic fit under 4-class biopsy-confirmed differential diagnosis (`N=194`). Collection: multi-center cross-sectional clinical cohort with no per-patient dates (`Samples: One Moment`, `Time: Lost`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup` on `meta_center_name`: 5 biopsy centers `SNUH` 123, `DSM` 36, `BRM` 14, `KNU` 12, `SSV` 9 for 4-class) because deployment transfers to another nephrology center (`[CLI.meets]` another site, `[PLACE.several]` yes); open: in the raw 5-class table `AJH` holds 38/38 Controls and 0 cases, making 5-class site-grouped evaluation impossible (no training fold could contain Controls when `AJH` is held out!), whereas 4-class across the 5 disease centers keeps all 4 subtypes in every 3-fold group split (note `KNU` lacks MCD and `SSV` lacks MN, so 3-fold group CV aggregating centers keeps every class present).
- Siblings and duplicates: `nhanes_ckd_screening` (general population CKD screening, different cohort and task, PROV-7). External collections: BioGAPs (`PR1_GSE308560_GLOMERULAR_OLINK_HT`), NCBI GEO.
- Better data: none found for open-access Olink Explore HT primary glomerular subtype proteomics (checked GEO, PRIDE, NephroSeq).
- Papers and pages: Hong et al. 2026 *Clinical Kidney Journal* (discovery n=147 + validation n=85 across Korean nephrology centers).
- Metric: multiclass clinical subtype differential diagnosis without a single fixed cost matrix (MET-6, MET-11), so fallback `log_loss` (MET-1, MET-11); inputs none.
- Risks for /add-dataset: (1) **CRITICAL 100% center & batch confounding (`LEAK-14`, `LEAK-15`, `Class-dependent Recording`)**: `meta_center_name == 'AJH'` contains **38/38 Controls and 0 disease cases**, while `SNUH/DSM/BRM/KNU/SSV` contain **194/194 disease cases and 0 Controls** (`chi2_p=3.15e-43`); `batch_1` contains all 38 Controls while `batch_2` has 0 Controls (`p=1.18e-05`) -> dropping `Control` (`AJH`) to form a **4-class biopsy-confirmed subtype benchmark (`N=194`: IgAN 78, MCD 63, FSGS 28, MN 25)** eliminates the 100% center confound completely! (2) **CRITICAL 100% missingness-as-label leak (`LEAK-10`, `LEAK-13`)**: `clin_proteinuria_upcr` is 100% NaN in Controls and 0% NaN in all 194 disease cases -> MUST drop `clin_proteinuria_upcr` (if 5-class) and ALWAYS drop `outcome_disease_binary`, `meta_cohort`, `meta_center_name`, `batch_id`, `meta_bridgesample`; (3) zero global z-score leak (`frac_z_like=0.004`, median mean 0.33, std 1.07). Open public GEO download.
- Priority: gap + (multiclass classification is thin: 21/201), use case + (non-invasive biopsy-sparing glomerular subtype diagnosis under 4-class framing), source + (*Clinical Kidney Journal* + GEO), shape 0 (N=194–232, 5,414 proteins), risk - (severe 100% AJH control-center confound and 100% `clin_proteinuria_upcr` missingness leak in the raw 5-class framing).

## Review

**Outcome:** added. Biopsy-confirmed 4-class glomerular kidney disease plasma Olink Explore HT cohort after dropping 38 site-confounded controls and leaking UPCR; recommended to ship.

**Main points:** Confirm the 4-class biopsy-confirmed reformulation (dropping AJH-exclusive controls) and the IID split fallback.

**Record fields that disagree with the definition:**

- `required_split`: record `Grouped (NON-IID)`, definition `IID`.

**Record judgment:** valid after critical leak remediation. Official 4-class task probe beats dummy on 100% of splits with zero flags (RF beats LightGBM by +0.280, single-feature macro AUC 0.706).

**Issues for the curator:**

1. **Confirm dropping the 38 AJH-exclusive controls to make this a 4-class biopsy-confirmed glomerular subtype task?**

   * **Problem:**
     - In the raw release, hospital `AJH` holds all 38 healthy controls and zero disease cases while the other 5 centers hold all 194 disease cases and zero controls (chi2 p = 3.15e-43)[^1].
     - Clinical covariate `clin_proteinuria_upcr` is 100% missing in controls and 0% missing in disease cases, creating a trivial missingness-as-label leak[^2].
     - Grouping the remaining 194 patients by the 5 imbalanced disease centers (SNUH 63.4%; KNU lacks MCD; SSV lacks MN) fails 7/60 CV folds with missing classes, requiring stratified IID CV with `center` kept as a non-feature[^3].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | 4-class disease subtype, IID with `center` non-feature (implemented) | drops 38 AJH controls and UPCR; classifies IgAN, MCD, FSGS, MN (N=194) | eliminates 100% site and missingness leaks; realistic non-invasive biopsy differential diagnosis; zero probe flags | drops healthy controls and cannot hold out whole centers |
     | B | Keep 5-class raw table | includes AJH controls | matches BioGAPs raw row count | completely confounded by AJH hospital/batch-1 identity |
     | C | Retire as `No` | excludes dataset | avoids non-grouped multi-center evaluation | loses a clean 5,414-protein (5,420-feature) Explore HT multiclass benchmark |

   * **Recommendation:** A. **Decision:** A, B, or C?

   [^1]: **LEAK-14** and **LEAK-15** (Must): perfect site/batch confounding with a class must be eliminated.
   [^2]: **LEAK-10** and **LEAK-13** (Must): class-conditional 100% missingness shortcuts must be removed.
   [^3]: **SPLIT-6** (Should) and **TP-8** (Must): grouped folds that drop classes fall back to stratified IID with provenance non-feature.

## Reference

@article{hong2026glomerular,
  title={Plasma protein patterns and clinical features of primary glomerular diseases},
  author={Hong, Shaun G and Park, Sehoon and Kim, Dong Ki and others},
  journal={Clinical Kidney Journal},
  year={2026},
  doi={10.1093/ckj/sfag442}
}
