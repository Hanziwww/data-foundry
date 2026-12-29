---
unique_name: sle_plasma_somascan_zenodo20342569
name: Leung 2026 systemic lupus erythematosus (SLE) vs healthy plasma SomaScan v4.1 cohort (Zenodo 20342569)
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
- Random (IID)
collections:
- BioGAPs
original_source: Other
year: '2026'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1172/jci.insight.206938
- https://zenodo.org/records/20342569
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: case-control plasma SomaScan v4.1 proteomics (N=346: 260 SLE vs 86 healthy controls; 7,288 aptamers) with zero global z-scoring and CC-BY-4.0 Zenodo provenance, demoted to 2nd Tier due to healthy-volunteer case-control selection bias (`BIO-CC`, `USE-1`/`SEL-7` caveat) and batch/sex confounding across only 2 assay batches.
- Source: Leung et al., "Mapping the plasma proteomic architecture of systemic lupus erythematosus", *JCI Insight* (2026, DOI 10.1172/jci.insight.206938); Zenodo record `20342569` (CC-BY-4.0; parent Zenodo DOI `10.5281/zenodo.17692315`). BioGAPs `PR1_ZENODO_20342569_SLE_SOMASCAN` as audited: 346 unique participants × 7,302 cols (7,288 log-scale SomaScan v4.1 aptamers + `clin_age_group`, `clin_sex`, `batch_id`, and SLE-only outcome cols). Target `sle_status`: 260 SLE (`1`, 75.1%), 86 Healthy (`0`, 24.9%), 0% missing; passes `BIO-TP5` Tier 1 (`N=346, N_min=86`).
- Use case: a rheumatology diagnostic assay screening plasma proteomics for SLE vs non-SLE; fit approximate (`Selection Bias`, `BIO-CC`: recruited established SLE cases vs healthy volunteers rather than symptomatic undifferentiated connective-tissue disease referrals, and `SEL-7`/`USE-1` must weigh whether established treated SLE vs healthy controls reflects a real diagnostic moment). Collection: cross-sectional case-control biobank draw (`Samples: One Moment`, `Time: Lost`, 1 row/donor); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: only 2 assay batches `Batch_A` [n=252, 82.1% SLE] and `Batch_B` [n=94, 56.4% SLE], which fails the enough-groups check for repeated CV; batch shift `chi2_p=1.65e-06` makes batch confounding a serious evaluation hazard).
- Siblings and duplicates: `sle_plasma_olink_gse318618` (larger N=804 Olink Explore 3072 SLE cohort, different study & platform, PROV-7); `perez_sle_donor_level_scrna` (single-cell RNA-seq SLE). External collections: BioGAPs (`PR1_ZENODO_20342569_SLE_SOMASCAN`), Zenodo.
- Better data: `sle_plasma_olink_gse318618` is larger (N=804 vs 346) on Olink Explore 3072, though it also suffers severe plate confounding; no open symptomatic differential-diagnosis SLE proteomics cohort found (checked GEO, Zenodo, PRIDE).
- Papers and pages: Leung et al. 2026 *JCI Insight* (discovers interferon and renal proteomic modules and autoantibody-stratified SLE endotypes; also includes `outcome_disease_activity` and `outcome_ln_group` within SLE cases).
- Metric: paper is exploratory/proteomic architecture without a fixed diagnostic threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **CRITICAL direct-leak columns (`LEAK-10`)**: MUST drop `outcome_sledai_2k`, `outcome_disease_activity` (NaN in all 86 Healthy controls!), and `outcome_ln_group` (`'Healthy'` for all 86 controls -> 100% leak); (2) **Batch & sex confounding (`LEAK-14`, `Class-dependent Recording`)**: `batch_id` differs sharply by class (`Batch_A` 82.1% SLE vs `Batch_B` 56.4% SLE, `chi2_p=1.65e-06`) and `clin_sex` is strongly skewed (`p=2.18e-05`) -> drop `batch_id` from `X` and report cross-batch (`Batch_A` <-> `Batch_B`) transfer check; (3) consider alternative within-SLE clinical target (`outcome_disease_activity` active vs remission among the 260 SLE patients, or lupus nephritis `outcome_ln_group`) to resolve `SEL-7` healthy-control bias; (4) zero global z-score leak verified (`frac_z_like=0.0`, median mean 9.58, std 0.45). Open CC-BY-4.0 Zenodo download.
- Priority: gap 0, use case 0 (case-control established SLE vs healthy volunteers, `BIO-CC` approximate), source + (*JCI Insight* + CC-BY-4.0 Zenodo), shape + (346 samples, 7,288 un-scaled aptamers), risk - (`Batch_A`/`Batch_B` class confounding `p=1.65e-06` and case-control `Selection Bias`).

## Review

**Outcome:** added. Plasma SomaScan 7K lupus cohort with direct clinical activity leaks removed and 2-batch provenance preserved; curator weighs case-control design and batch class-rate shift.

**Main points:** Keep despite 2-batch SLE prevalence shift (`Batch_A` 82.1% vs `Batch_B` 56.4%) and case-control design, or retire?

**Record judgment:** valid after stripping direct `outcome_*` leaks (`SLEDAI-2K`, `disease_activity`, `ln_group`). Two batches are too few for group CV, so `batch` is kept strictly as a provenance non-feature; official probes confirm zero flags (Linear AUROC 0.991, RF 0.955 vs 1-feature 0.842).

**Issues for the curator:**

1. **Keep the SomaScan 7K SLE cohort with `batch` as a non-feature despite the 2-batch prevalence shift?**

   * **Problem:**
     - `Batch_A` contains 82.1% SLE cases versus 56.4% in `Batch_B` (chi2 p = 1.65e-06), so batch-level proteomic drift could partially correlate with diagnosis in random CV[^1].
     - Only two batches exist, preventing repeated grouped CV, and the comparator group consists of healthy controls rather than rheumatology mimics[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep IID with `batch` non-feature (implemented) | N=346 across 7,288 SomaScan aptamers (7,290 features) with `outcome_*` leaks stripped | retains high-dimensional 7K SomaScan proteomics with batch transfer auditable | two-batch class shift and case-control healthy comparator remain approximate |
     | B | Retire as `No` | excludes dataset | eliminates two-batch confounding risk completely | loses a clean 7K SomaScan autoimmune cohort |

   * **Recommendation:** A as a 2nd-tier dataset if cross-batch audit holds, else B. **Decision:** A or B?

   [^1]: **LEAK-14** (Should): uneven class balance across two batches must be disclosed and audited via provenance non-feature.
   [^2]: **SPLIT-6** and **SEL-7** (Should): two groups are too few for grouped CV; healthy-control comparators are approximate.

## Reference

@article{leung2026sle,
  title={Mapping the plasma proteomic architecture of systemic lupus erythematosus},
  author={Leung, Geoffrey H D and others},
  journal={JCI Insight},
  year={2026},
  doi={10.1172/jci.insight.206938}
}
