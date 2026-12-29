---
unique_name: ist3_acute_stroke_alteplase_trial
name: Third International Stroke Trial (IST-3) Acute Ischaemic Stroke Thrombolysis Trial (Edinburgh DataShare; BioGAPs CL2_IST3_STROKE_RCT)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Dated Event Log
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Fixed Delay'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: Other
year: '2016'
collection_period: 2000-2011
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.7488/ds/1350
- https://doi.org/10.1186/s13063-016-1468-0
- https://doi.org/10.1016/S0140-6736(12)60768-5
- https://www.isrctn.com/ISRCTN25765518
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: the Third International Stroke Trial (IST-3, 3,035 acute ischaemic stroke patients randomized 2000-2011 across 156 hospitals in 12 countries, Edinburgh DataShare DOI 10.7488/ds/1350) — the modern thrombolysis (rt-PA) successor to shipped `international_stroke_trial_outcome`, adding NIHSS, GCS components, pre-stroke ADL independence, baseline CT/MRI ASPECTS imaging features, and randomization year/month, with 99.64% complete 6-month mortality (`death_6m`: 3,024 observed, 815 deaths = 26.95%).
- Source: IST-3 Collaborative Group (Sandercock et al.), "The benefits and harms of intravenous thrombolysis with recombinant tissue plasminogen activator within 6 h of acute ischaemic stroke (the third international stroke trial [IST-3]): a randomised controlled trial", Lancet 379(9834):2352-2363 (2012, doi 10.1016/S0140-6736(12)60768-5); public data release paper Sandercock, Wardlaw, Lindley et al., "The IST-3 trial dataset", Trials 17:375 (2016, doi 10.1186/s13063-016-1468-0) and Edinburgh DataShare DOI 10.7488/ds/1350 (governed by Edinburgh DataShare DUA v2.1, `IST3_DUA_NOTICE.txt` verified in BioGAPs — noted under `EV-4`). As materialized in BioGAPs `CL2_IST3_STROKE_RCT` (`3,035 x 65` parquet): 54 baseline randomization + pre-treatment neuroimaging features (age, sex, delay, SBP/DBP, weight, glucose, NIHSS, GCS eye/motor/verbal/total, Oxfordshire subtype, 8 deficits, pre-stroke living alone & ADL independence, comorbidities, antiplatelet/anticoagulant history, baseline CT/MRI ASPECTS/infarct/swelling/hyperdense artery/atrophy/old lesion, `rand_year` 2000-2011, `rand_month`, `hospital_id` [156], `country_code`, `allocated_rtpa`); BioGAPs stripped prognostic score leaks (`konprob`, `pred_nihss`) and post-randomization outcomes, and set 96 trial-imputed 6m OHS labels to `<NA>`. Primary target `death_6m` (3,024 observed, 815 pos = 26.95%, 11 `<NA>` = 0.36%); secondary `dead_or_dependent_6m` (2,939 observed, 1,874 pos = 63.76%, 96 `<NA>`).
- Use case: at hospital admission within 6h of acute ischaemic stroke onset, after clinical exam (NIHSS, GCS) and baseline brain CT/MRI, a stroke physician estimates 6-month mortality risk to guide thrombolysis discussion, ICU/stroke-unit triage, and family counseling; fit direct for acute stroke prognosis in the thrombolysis era (directly remedying the missing NIHSS, pre-stroke dependency, and pre-thrombolysis era limitations noted on `international_stroke_trial_outcome`; trial enrolled patients with uncertain rt-PA indication, `USE-8`). Collection: `Samples: Over Time` (2000-2011) with exact `rand_year` and `rand_month` recorded on every row (`Time: Dated`), fixed 6-month follow-up (`Target: Fixed Delay`), 156 hospitals recurring (`Entities: Recur`); type `Dated Event Log` (`SPLIT-34`, matching `international_stroke_trial_outcome`).
- Split: leaf `L-PLACE.groups` (Grouped · `UnseenGroup` on `hospital_id`, 156 hospitals) because the use case serves unseen hospitals outside the trial (`LOG.meets` new places and `PLACE.several` 156 hospitals, exact match to `international_stroke_trial_outcome`); open: check temporal split over `rand_year` (2000-2011) and `country_code` ablation in Stage 2 (noting IST-1's country-effect audit; `death_6m` is measured uniformly across countries unlike self-reported dependency!).
- Siblings and duplicates: `international_stroke_trial_outcome` (`TBD -> Yes`, Andrej & Lennart, `tabarena-v0pt2/`; IST-1 1991-1996, 19,285 patients, no thrombolysis, no NIHSS, no CT ASPECTS — distinct modern trial cohort, `PROV-4`). External collections: BioGAPs (`CL2_IST3_STROKE_RCT`).
- Better data: none open and modern with NIHSS + baseline brain imaging + 6-month mortality (IST-1 is larger at 19k but 1990s pre-thrombolysis without NIHSS/CT; VISTA and NINDS rt-PA require formal committee applications).
- Papers and pages: IST-3 Collaborative Group Lancet 2012; Sandercock et al. Trials 2016; Edinburgh DataShare DOI 10.7488/ds/1350; BioGAPs `CL2_IST3_STROKE_RCT` parquet audit (2026-12-29).
- Metric: none fixed by the data paper for prognosis (trial compared alive-and-independent proportions between rt-PA and control); fallback `roc_auc` (`MET-1`, `MET-8`); inputs none.
- Risks for /add-dataset: (1) raw Edinburgh DataShare download requires accepting DUA v2.1 (`IST3_DUA_NOTICE.txt` — flag reproducibility/fetch step, `EV-4`); (2) strip secondary/survival cols (`death_7d`, `ohs_alive_independent_6m`, `dead_or_dependent_6m`, `time_to_death`, `event`), redundant `allocated_rtpa`/`treatment_arm`, `country_region` vs `country_code`, and `patient_id`, `cohort` (`LEAK-10`); (3) decide whether `allocated_rtpa` stays as a known randomization input (as `trial_aspirin`/`trial_heparin` stay in `international_stroke_trial_outcome`); (4) drop 11 `<NA>` rows on `death_6m` (0.36%, `CLEAN-15`, `BIO-CENS`); (5) check `gcs_score_rand` and `deficit_count` derived sums (`CLEAN-22`).
- Priority: gap 0 (medical & healthcare and binary not thin), use case + (modern thrombolysis-era stroke prognosis with NIHSS and baseline CT imaging), source + (Lancet 2012 + Trials 2016 data paper + Edinburgh DataShare DOI), shape + (3,024 patients, 50+ rich clinical & imaging features, 156 hospitals, dated 2000-2011), risk - (DUA-gated raw download and trial treatment arm `allocated_rtpa`).

## Review

**Outcome:** added. International IST-3 acute stroke trial (`3,024` patients across `156` hospitals, `815` 6-month deaths = `27.0%`, `54` baseline features, random forest ROC AUC `0.790` vs `nihss` `0.746`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm retaining randomized thrombolysis allocation (`treatment_arm`) as a baseline input.

**Record judgment:** valid. High-quality multicenter stroke RCT with hospital-grouped splits (`probe group` split gap `+0.003`) complementing `international_stroke_trial_outcome`.

**Issues for the curator:**

1. **Keep randomized thrombolysis allocation (`treatment_arm`) as a feature?**

   * **Problem:**
     - Patients in IST-3 were randomized `1:1` to intravenous alteplase or open control, so retaining `treatment_arm` frames 6-month mortality prognosis under an assigned treatment plan[^1].
     - Across `156` held-out hospitals, random forest scores ROC AUC `0.790` (linear `0.789`, `nihss` alone `0.746`) with near-zero group split gap (`+0.003`).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `treatment_arm` (implemented) | predicts 6-month mortality under assigned thrombolysis decision | matches clinical bedside treatment prognosis and retains all 3,024 patients | includes a randomized intervention indicator |
     | B | Drop `treatment_arm` | predicts marginal risk across pooled arms | avoids treatment indicator | discards a known acute intervention |

   * **Recommendation:** A, matching prognosis-under-treatment clinical framing used on `international_stroke_trial_outcome`. **Decision:** A or B?

   [^1]: **USE-3** (Must): randomized treatment assignment is known at the acute stroke bedside decision point.

## Reference

@article{ist32012benefits,
  title={The benefits and harms of intravenous thrombolysis with recombinant tissue plasminogen activator within 6 h of acute ischaemic stroke (the third international stroke trial [IST-3]): a randomised controlled trial},
  author={{IST-3 Collaborative Group}},
  journal={The Lancet},
  volume={379},
  number={9834},
  pages={2352--2363},
  year={2012},
  doi={10.1016/S0140-6736(12)60768-5}
}
@article{sandercock2016ist3data,
  title={The International Stroke Trial-3 (IST-3) dataset: a unique resource for stroke researchers},
  author={Sandercock, Peter and Wardlaw, Joanna and Lindley, Richard and Whiteley, William and Cohen, Geoff and others},
  journal={Trials},
  volume={17},
  pages={375},
  year={2016},
  doi={10.1186/s13063-016-1468-0}
}
