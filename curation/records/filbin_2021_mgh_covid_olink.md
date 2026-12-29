---
unique_name: filbin_2021_mgh_covid_olink
name: Filbin 2021 MGH Emergency Department COVID-19 Olink Explore 1536 plasma proteomics (28-day mortality)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Fixed Delay'
- Tiny Data
- Many features
- Random (IID)
collections:
- BioGAPs
original_source: Other
year: '2021'
collection_period: Mar 2020 - Apr 2020
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.xcrm.2021.100287
- https://data.mendeley.com/datasets/nf853r8xsj/2
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: prospective Massachusetts General Hospital Emergency Department Day-0 plasma Olink Explore 1536 proteomics + clinical admission labs (N=383, p=1,429 proteins + 19 Day-0 clinical features) predicting 28-day mortality (49 deceased / 334 survived), a clean acute triage prognosis benchmark with zero missing protein cells and zero global z-scoring.
- Source: Filbin et al., "Longitudinal proteomic analysis of severe COVID-19 reveals survival-associated signatures, tissue-specific cell death, and cell-cell interactions", *Cell Reports Medicine* 2(5):100287 (2021, DOI 10.1016/j.xcrm.2021.100287); Mendeley Data `10.17632/nf853r8xsj.2` (CC-BY-4.0). BioGAPs `PR1_FILBIN_2021_MGH_OLINK` as audited: 383 unique Day-0 ED patients × 1,460 cols (1,429 Olink Explore 1536 NPX proteins + Day-0 clinical/demographics/labs + outcome cols). Target `mortality_28d`: 49 deceased (`1`, 12.8%), 334 survived (`0`), 0% missing; passes `BIO-TP5` Tier 1 (`N=383 >= 40, N_min=49 >= 15`).
- Use case: an emergency physician at ED presentation (Day 0) assessing 28-day mortality risk among acute respiratory distress patients from baseline plasma proteomics and admission labs to triage ICU level of care and early immunomodulatory therapy; fit direct for acute ED triage (approximate transfer to non-pandemic or other-hospital cohorts; USE-1). Collection: consecutive ED enrollments during March–April 2020 at one hospital (MGH) with no per-patient admission date column in the public de-identified release (`Samples: Over Time`, `Time: Lost`, `Target: Fixed Delay`, 1 Day-0 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: one hospital MGH ED, one row per patient, no hospital/batch group key; transfer to another ED untested) because the model transfers to other EDs (`[CLI.meets]` another site, `[PLACE.several]` no, `[PLACE.units]` no); open: none.
- Siblings and duplicates: `sinai_covid_olink_gse178399` and `demichev_2022_covid_icu_proteomics` (different hospitals, assays, and cohorts; no overlap, PROV-7). External collections: BioGAPs (`PR1_FILBIN_2021_MGH_OLINK`), Mendeley Data.
- Better data: none found for open-access Day-0 ED Olink Explore 1536 prognosis (UKB-PPP is gated/controlled, SEL-1).
- Papers and pages: Filbin et al. 2021 *Cell Reports Medicine* (384 enrolled ED patients: 306 COVID+ and 78 COVID- symptomatic controls; 383 with Day-0 Olink).
- Metric: paper analyzes survival-associated proteins and classifiers without a single fixed decision threshold or cost matrix (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) MUST strip post-baseline outcome columns `outcome_severe_28d` (`r=0.528, p=6.7e-29`) and `outcome_acuity_max` (`r=-0.610, p=1.95e-40`) (`LEAK-10`), plus redundant coarsening `clin_age_group_65plus` (coarsening of `clin_age_cat`); (2) verify whether `outcome_covid_positive` (305 COVID+ vs 78 COVID- ED respiratory distress controls; `chi2_p=0.346` vs mortality) is available at ED Day-0 triage (RT-PCR turnaround in Mar–Apr 2020 was hours–days -> drop from `X` or confirm in `## Review`); (3) zero global z-score leak verified (`frac_z_like=0.0`, median NPX mean 2.66, std 0.79); 0% protein missingness (only 0.8%–6.8% missingness in Day-0 categorical clinical labs). Open public CC-BY-4.0 Mendeley download.
- Priority: gap 0, use case + (direct Day-0 ED triage prognosis), source + (peer-reviewed *Cell Rep Med* + CC-BY-4.0 Mendeley), shape + (383 patients, 49 positives, 0% protein NA, zero z-score leak), risk 0 (straightforward leak-column stripping).

## Review

**Outcome:** added. Clean prospective emergency-department plasma Olink proteomics cohort predicting 28-day mortality; recommended to ship.

**Main points:** Confirm dropping delayed RT-PCR status (`outcome_covid_positive`) and keeping the single-hospital IID split.

**Record judgment:** valid. Prospective MGH emergency-department plasma Olink Explore 1536 cohort (N=383, 1,447 baseline features, 0% global z-scoring, strong linear/tree signal beating dummy on 100% of splits).

**Issues for the curator:**

1. **Keep `outcome_covid_positive` dropped from Day-0 emergency-department features?**

   * **Problem:**
     - Emergency-department blood draws occur at presentation before RT-PCR results return, so `outcome_covid_positive` is a post-draw diagnostic result[^1].
     - Dropping it leaves a pure Day-0 triage benchmark of 1,429 Olink proteins plus 18 admission clinical, comorbidity, symptom, and lab band variables (1,447 features total).
   * **Background:** Official leak probes found zero shared-unit leaks across 60 splits, and official task probes beat the dummy on 100% of splits with zero flags (LightGBM AUROC 0.832, Linear 0.822, RF 0.811 vs single-feature AUROC 0.703).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop `outcome_covid_positive` (implemented) | uses 1,429 Day-0 Olink proteins plus 18 admission clinical variables (1,447 features) | faithful to triage before PCR returns; zero post-draw leakage | slightly narrower clinical context for known-positive transfers |
     | B | Retain `outcome_covid_positive` | adds PCR confirmation as an input feature | matches post-PCR ward reassessment | leaks delayed lab confirmation not available at ED blood draw |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-10** (Must): features recorded after the prediction point are removed.

## Reference

@article{filbin2021longitudinal,
  title={Longitudinal proteomic analysis of severe COVID-19 reveals survival-associated signatures, tissue-specific cell death, and cell-cell interactions},
  author={Filbin, Michael R and Mehta, Arnav and Schneider, Alexis M and Kays, Kyle R and Guess, Jamey R and Gentili, Matteo and Fenyves, Bence G and Charland, Nicole C and Gonye, Anna L K and Gushterova, Irena and others},
  journal={Cell Reports Medicine},
  volume={2},
  number={5},
  pages={100287},
  year={2021},
  doi={10.1016/j.xcrm.2021.100287}
}
