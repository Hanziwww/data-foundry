---
unique_name: demichev_2022_covid_icu_proteomics
name: Demichev 2022 multi-country ICU COVID-19 DIA-MS plasma proteomics mortality cohort (Charite + Innsbruck)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Tiny Data
- Random (IID)
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: '2020'
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1371/journal.pdig.0000007
- https://www.ebi.ac.uk/pride/archive/projects/PXD029009
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: two-country hospitalized/ICU COVID-19 DIA-MS plasma proteomics cohort (Charite Berlin n=110 + Innsbruck n=38; N=148, 318 proteins) predicting in-hospital mortality (24 deceased / 124 survived), a genuine critical-care prognosis task with zero global z-scoring and CC-BY-4.0 mass-spectrometry provenance, minus one point for compact N, 38.1% MS missingness shift between hospitals, and hospital-exclusive clinical missingness requiring careful stripping.
- Source: Demichev et al., "A proteomic survival predictor for COVID-19 patients in intensive care", *PLOS Digital Health* 1(1):e0000007 (2022, DOI 10.1371/journal.pdig.0000007; S1_Data.zip + PRIDE `PXD029009`, CC-BY-4.0). BioGAPs `PR1_DEMICHEV_2022_COVID_ICU_MS` as audited: 148 unique patients × 338 cols (318 DIA-MS plasma proteins + clinical/hospital/outcome cols). Target `in_hospital_mortality`: 24 deceased (`1`, 16.2%), 124 survived (`0`), 0% missing; passes updated `BIO-TP5` Tier 1 (`N=148 >= 40, N_min=24 >= 15`, giving 8 minority/test fold in 3-fold CV).
- Use case: an intensivist managing critically ill hospitalized COVID-19 patients using baseline plasma DIA-MS proteomics and WHO severity grade at draw to predict in-hospital mortality and prioritize escalation/resource allocation; fit direct (prospective ICU survival cohort; USE-1). Collection: hospitalized ICU patients enrolled in 2020 across two European hospitals (Charite Berlin, Innsbruck) with no per-patient admission date column and varying length of stay (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 baseline row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: only 2 hospitals — Charite Berlin n=110 [19 deaths] and Innsbruck n=38 [5 deaths] — which fails `split_tree.md`'s enough-groups check for repeated CV folds, so repeated 3-fold stratified CV is primary while cross-hospital Berlin -> Innsbruck external transfer is documented as an auxiliary audit; balanced mortality across hospitals `chi2_p=0.735`); open: confirm random vs 2-hospital holdout in `## Review`.
- Siblings and duplicates: `filbin_2021_mgh_covid_olink`, `sinai_covid_olink_gse178399` (different hospitals, cohorts, and MS vs Olink platforms; PROV-7). External collections: BioGAPs (`PR1_DEMICHEV_2022_COVID_ICU_MS`), PRIDE.
- Better data: `filbin_2021_mgh_covid_olink` is larger (N=383, Olink), but Demichev 2022 is the strongest open CC-BY-4.0 **untargeted LC-MS/DIA-MS** ICU survival cohort (distinct assay modality).
- Papers and pages: Demichev et al. 2022 *PLOS Digital Health* (trains SVM survival predictor on Charite and validates externally on Innsbruck, reporting AUROC).
- Metric: paper reports AUROC on the external validation cohort (`MET-1`, `MET-5`), so `roc_auc`; inputs none.
- Risks for /add-dataset: (1) **CRITICAL hospital-exclusive clinical missingness (`LEAK-13`)**: `Innsbruck_Austria` (n=38) is **100% NaN** for `clin_age`, `clin_bmi`, `meta_apache_score`, `meta_sofa_score`, and `meta_charlson_score`, whereas `Charite_Berlin` (n=110) is 0%–0.9% NaN for age/BMI/Charlson! MUST drop those 5 hospital-exclusive clinical columns (and `batch_id`, `meta_hospital`, `meta_country`), retaining the 318 DIA-MS proteins + `meta_who_grade_at_draw` (0% NaN in both sites); (2) strip direct/post-baseline outcome leaks `outcome_time_to_event_days`, `outcome_event_observed` (`r=1.0`), `outcome_mortality_28d_censored_safe` (`r=0.836`) (`LEAK-10`, `LEAK-41`); (3) **DIA-MS missingness shift by site**: 38.05% overall protein NaN (`42.22%` Charite Berlin vs `25.99%` Innsbruck, though balanced by outcome `37.7%` vs `39.7%`), preserved un-imputed (`CLEAN-22`); (4) zero global z-score leak verified (`frac_z_like=0.0`, median mean 8.07, std 0.61); accept `splits_test_minority_few` (`8` minority/test fold in 3-fold CV under `BIO-TP5` Tier 1). Open CC-BY-4.0 PLOS / PRIDE download.
- Priority: gap 0, use case + (real ICU mortality prognosis), source + (peer-reviewed *PLOS Digital Health* + PRIDE CC-BY-4.0), shape 0 (N=148, 24 positives, only 2 hospitals), risk - (100% Innsbruck clinical missingness and 38% DIA-MS missingness shift across sites).

## Review

**Outcome:** added. Two-hospital ICU plasma DIA-MS proteomics mortality cohort with 5 hospital-exclusive clinical columns removed; recommended to ship.

**Main points:** Confirm dropping the 5 Innsbruck-all-NaN clinical columns and using an IID split across the 2 hospitals.

**Record judgment:** valid. Clean 2-hospital ICU DIA-MS dataset (N=148, 319 baseline features; official task probe beats dummy on 100% of splits with zero flags and +0.095 RF-over-linear spread).

**Issues for the curator:**

1. **Keep the 5 hospital-exclusive clinical columns dropped and keep the IID split?**

   * **Problem:**
     - Five clinical variables (`clin_age`, `clin_bmi`, `meta_apache_score`, `meta_sofa_score`, `meta_charlson_score`) are 100% missing in Innsbruck (n=38) yet populated in Charite Berlin (n=110), creating a hospital-missingness shortcut[^1].
     - Only two hospitals exist in the cohort, which is too few groups for repeated grouped cross-validation[^2].
   * **Background:** Dropping all 5 site-exclusive clinical columns retains 318 DIA-MS proteins plus `meta_who_grade_at_draw` (0% missing in both sites), while keeping `hospital` strictly as a provenance non-feature for Berlin-to-Innsbruck audit checks.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop 5 clinical columns and keep IID (implemented) | 319 features across N=148 with `hospital` non-feature | eliminates 100% hospital-missingness shortcut; beats dummy on 100% of splits | loses Berlin clinical scores; 2-hospital transfer stays audited rather than primary split |
     | B | Leave-one-hospital-out (2 folds) | splits Berlin (n=110) vs Innsbruck (n=38) | tests cross-hospital transfer directly | only 2 folds with 10-16 deaths in Innsbruck and strong DIA missingness shift (42% vs 26%) |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-13** (Must): site-conditional missingness artifacts must not enter model inputs.
   [^2]: **SPLIT-6** (Should): grouping requires enough groups for stable folds; two sites fall back to `L-PLACE.random` with provenance non-feature.

## Reference

@article{demichev2022proteomic,
  title={A proteomic survival predictor for COVID-19 patients in intensive care},
  author={Demichev, Vadim and Tober-Lau, Pinkus and Nazarenko, Tatiana and Lemke, Oliver and Kaur Aulakh, Simran and Whitwell, Harry J and Röhl, Annika and Freiwald, Anja and Mülleder, Michael and Sander, Leif Erik and others},
  journal={PLOS Digital Health},
  volume={1},
  number={1},
  pages={e0000007},
  year={2022},
  doi={10.1371/journal.pdig.0000007}
}
