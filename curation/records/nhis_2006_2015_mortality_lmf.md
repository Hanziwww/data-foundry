---
unique_name: nhis_2006_2015_mortality_lmf
name: CDC/NCHS National Health Interview Survey (NHIS) 2006-2015 Sample Adult Linked to NDI 5-Year Mortality (BioGAPs CL3_NHIS_LMF_MORTALITY)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Survey
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Fixed Delay'
collections:
- BioGAPs
original_source: GOV Website
year: '2022'
collection_period: 2006-2015
domain: medical & healthcare
required_split:
- Temporal (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://www.cdc.gov/nchs/data-linkage/mortality-public.htm
- https://www.cdc.gov/nchs/nhis/data-questionnaires-documentation.htm
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: large-scale prospective 5-year all-cause mortality across 9 completely uncensored annual CDC/NCHS NHIS Sample Adult waves (2006-2014: 257,318 adults, ZERO `<NA>` censoring, 15,310 deaths = 5.95%) linked to the NCHS 2019 Public-Use Linked Mortality File; explicitly identified by `nhis_2023_adult_chronic_conditions` (2026-12-02) as the valid prospective NHIS task, requiring strict removal of the right-censored 2015 wave (`LEAK-24`), unconverted `alc_status==9` sentinel (`CLEAN-10`), survey weights (`MET-16`), and NCHS perturbation indicator (`PROV-3`).
- Source: CDC/NCHS National Health Interview Survey (NHIS) Sample Adult Public-Use Files (2006-2015) linked to the NCHS 2019 Public-Use Linked Mortality Files (NDI follow-up through Dec 31, 2019; released 2022; US federal public domain with NCHS statistical-use DUA, `EV-4`). As materialized in BioGAPs `CL3_NHIS_LMF_MORTALITY` (`290,447 x 74` parquet): 51 harmonized interview features (demographics, BMI, smoking, alcohol, physical activity, functional limitations, self-rated health, prior chronic-condition history, healthcare utilization, socioeconomic status) predicting objective future 5-year NDI-linked death (`mort_5yr`).
- Use case: a population-health team or primary-care/actuarial risk-stratification program estimates 5-year all-cause mortality from an adult's baseline health-interview profile (demographics, comorbidities, functional status, behaviors, prior utilization) without requiring blood draws; fit approximate because NHIS is a national household interview survey with NCHS public-use synthetic follow-up perturbation on a subset of decedents (`PROV-3`, as `nhanes_cvd_mortality`). Collection: `Samples: Over Time` across 10 annual waves (2006-2015) with exact `srvy_yr` and `srvy_quarter` recorded (`Time: Dated`), fixed 5-year mortality horizon (`Target: Fixed Delay`), 1 Sample Adult per household; type `Survey` (`SPLIT-34`).
- Split: leaf `L-ORDER.windows` (Temporal on annual `srvy_yr` across 2006-2014 [9 complete uncensored years, 257,318 rows]) because the use case scores later populations (`SUR.meets`), year is recorded (`ORDER.order`), and 9 waves give 3-4 test windows above 50% train (`ORDER.windows`); open: 5-year outcome delay gap (`SPLIT-10` — note a full 5-year gap would leave 2014 training on 2006-2009 [36.7%, under 50%], so weigh no-gap vs fixed-horizon `SPLIT-10` amendment in Stage 2).
- Siblings and duplicates: `nhis_2023_adult_chronic_conditions` (`No`, `SEL-7` cross-sectional self-reported chronic conditions; its Reject check on 2026-12-02 explicitly noted that NHIS linked to later LMF deaths is a distinct, valid prospective candidate!); `nhanes_1999_2018_mortality_lmf` & `nhanes_cvd_mortality` (independent NHANES exam/lab survey). External collections: BioGAPs (`CL3_NHIS_LMF_MORTALITY`).
- Better data: none open and larger for US prospective interview-based 5-year mortality (NHIS 1986-2005 older waves exist but have questionnaire changes; 2016-2018 waves have <5 years follow-up under the 2019 LMF cutoff; 2022 LMF linkage is restricted RDC-only).
- Papers and pages: NCHS Public-Use Linked Mortality Files documentation (2022); NHIS 2006-2015 Sample Adult codebooks; BioGAPs `CL3_NHIS_LMF_MORTALITY` forensic parquet audit (2026-12-29).
- Metric: none fixed by NCHS; fallback `roc_auc` (`MET-1`, `MET-8`); unweighted for individual risk scoring (survey weights `wtfa_sa`/`sa_wgt_new`/`survey_weight_adjusted` excluded from X per `MET-16`).
- Risks for /add-dataset (verified numerically on parquet, 2026-12-29):
  (1) CRITICAL 2015 CENSORING-BY-YEAR LEAK TRAP (`LEAK-24`, `SPLIT-9`, `BIO-CENS` Step 0): under Dec 31, 2019 LMF cutoff, years `2006-2014` (`srvy_yr <= 2014`, 257,318 rows) have **0 `<NA>` (0.00% censoring, 15,310 deaths = 5.95%)**, while `2015` (33,129 rows) has **31,278 `<NA>`, 0 alive, and 1,851 dead (100.0% positive!)**. MUST apply `BIO-CENS` Step 0 (`srvy_yr <= 2014`) in `_clean` before target cleanup (yielding 0% censoring!);
  (2) unconverted NHIS sentinel codes (`CLEAN-10`): `alc_status == 9.0` (995 rows = "Drinking status unknown") and `hispanic_subgroup == 9.0` (1 row) must become NaN;
  (3) `lmf_perturbation_disclosure` is a 100% deterministic proxy of `mortstat` (`30,319` deaths vs `260,128` alive) — MUST drop and disclose NCHS public-use synthetic perturbation (`PROV-3`);
  (4) strip `publicid`, `wtfa_sa`, `sa_wgt_new`, `survey_weight_adjusted`, `strat_p`, `psu_p`, `eligstat`, `mortstat`, `event_time`, `event_indicator`, `mort_10yr`, `censoring_status_*`, `cohort`, `era` (`LEAK-10`, `LEAK-41`, `MET-16`).
- Priority: gap 0 (medical & healthcare and binary not thin), use case + (prospective 5-year mortality risk stratification), source + (CDC/NCHS NHIS + NDI LMF), shape + (257,318 uncensored adults across 9 complete annual waves, ~50 mixed predictors), risk - (NCHS owner perturbation `PROV-3`, 2015 censoring cut, survey weights/DUA note).

## Review

**Outcome:** added. Large-scale CDC/NCHS NHIS 2006-2014 Sample Adult cohort linked to 5-year NDI mortality (`257,318` adults with `0.00%` censoring, `54` interview features, LightGBM ROC AUC `0.892` vs `age_years` `0.849`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm three annual forward windows (`2012-2014`) without a 5-year outcome-delay gap, and note the natural retirement skip-pattern missingness in `work_loss_days_12m`.

**Record judgment:** valid. Excluding the right-censored 2015 wave (`100%` death rate among non-null rows) yields zero censoring across `257,318` adults; NCHS public-use decedent perturbation is disclosed.

**Issues for the curator:**

1. **Confirm three annual forward windows (`2012`, `2013`, `2014`) without a 5-year outcome-delay gap?**

   * **Problem:**
     - Enforcing a 5-year outcome-delay gap leaves the newest wave (`2014`) training on only `36.7%` of the cohort (`2006-2009`), below the `50%` training floor[^1].
     - Without the gap, `2012`, `2013`, and `2014` train on `59.7%`, `72.9%`, and `86.0%` of rows with `2,068` to `2,363` deaths per test window; Probe 13 confirms zero censoring drop (`rate of Yes` slightly rises with cohort aging) and LightGBM scores ROC AUC `0.892` against `0.849` for age alone.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Three annual windows, no gap (implemented) | tests 2012, 2013, 2014 on 59.7%-86.0% train | zero censoring across 257,318 adults; three large forward test waves | omits 5-year label maturation lag |
     | B | Drop earlier waves / add 5-year gap | restricts train to 2006-2009 for 2014 test | strict real-time refit lag | violates 50% training floor and leaves only one test year |

   * **Recommendation:** A, preserving three complete annual waves above the 50% training floor. **Decision:** A or B?

   [^1]: **SPLIT-10** (Should) and **SPLIT-33** (Should): outcome-delay gaps are balanced against keeping >=3 forward windows above the 50% training floor.

## Reference

@misc{nchs2022nhislmf,
  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
  title={{Public-Use Linked Mortality Files (2006--2015 National Health Interview Survey linked to National Death Index through December 31, 2019)}},
  year={2022},
  howpublished={\url{https://www.cdc.gov/nchs/data-linkage/mortality-public.htm}}
}
