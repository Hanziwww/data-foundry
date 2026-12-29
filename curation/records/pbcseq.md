---
unique_name: pbcseq
name: pbcseq
checked_by:
- Lennart
suggestion: TBD -> Yes
decision_markers:
- Duplicate
tags:
- Non-IID (Temporal)
collections:
- TabArena Reject
- TabSTAR
- BioGAPs
year: '1991'
source_links:
- https://www.openml.org/d/516
- 'Statlib (mirror: https://mldata-static.ml.tu-berlin.de/repository/data/viewslug/statlib-20050214-pbcseq/index.html)'
source_row: 616
type_adapter_id: curation-record-v1
---

## Comments

CC: "Survival analysis task, likely better data exists nowadays, data collected from different sites, might require special preprocessing, might also require custom split; also temporal"

Duplicate / version of 10.24432/C5R02G, need to determine which one to use!

"The F&H data set contains only baseline measurements of the laboratory parameters. This data set contains multiple laboratory results, but only on the first 312 patients. Some baseline data values in this file differ from the original PBC file, for instance, the data errors in prothrombin time and age which were discovered after the original analysis, during research work on dfbeta residuals. (These two data points are discussed in F&H, figure 4.6.7). Another major difference is that there was significantly more follow-up for many of the patients at the time this data set was assembled."

Can only use 312 cases most likely? 

Also more clearly a strict survival task, so maybe out of scope task?

**BioGAPs Audit Note (AI, 2026-12-29):** Maps BioGAPs `CL2_PBCSEQ_TRIAL` (290 x 78, CRAN `survival::pbcseq`, 1-year [365-day] landmark longitudinal lab trajectories for 290 of the 312 Mayo PBC trial patients surviving past day 365). Differs from shipped `cirrhosis_patient_survival_prediction` (baseline 304 Mayo PBC patients in `tabarena-v0pt2/`) by adding 1-year longitudinal trajectories (`baseline`, `last_1yr`, `min_1yr`, `max_1yr`, `delta_1yr` across 12 markers + `n_visits_1yr`, `last_visit_day_1yr`), though sharing 290 trial subjects (human-flagged `Duplicate` by Lennart; `PROV-6`). CRITICAL COMPETING-RISK WRINKLE (`BIO-CENS`, `USE-5`, `LEAK-23`): BioGAPs primary `mort_5yr_post_landmark` treats 20 liver-transplant patients as early-censored `<NA>` (48/290 = 16.55% `<NA>`, N=242, 76 deaths = 31.4%), whereas secondary `composite_5yr_post_landmark` (death or transplant within 5 years post-landmark — matching Lennart & Andrej's endpoint convention on `cirrhosis_patient_survival_prediction`) cuts censoring to 28/290 (9.66%, N=262, 96 events = 36.6%). Also drop constant `landmark_days=365.0`, `cohort`, redundant `trt`/`treatment_arm`, and survival/censor cols. Full longitudinal survival/IPCW framing noted alongside `cirrhosis_patient_survival_prediction` (overlap & small N=262).

## Review

**Outcome:** added. Mayo Clinic PBC 1-year longitudinal landmark cohort (`262` uncensored patients, `67` trajectory features, random forest ROC AUC `0.889` vs `bili_last_1yr` `0.791`, zero probe flags); the AI recommends curator disposition on overlap with `cirrhosis_patient_survival_prediction`.

**Main points:** Decide whether this 1-year longitudinal landmark extension should coexist with shipped baseline `cirrhosis_patient_survival_prediction` despite sharing `290` trial patients.

**Record fields that disagree with the definition:**

- `tag`: record `Non-IID (Temporal)`, definition `Random (IID)`.

**Record judgment:** valid. Switching from BioGAPs `mort_5yr_post_landmark` (`16.6%` censoring from liver transplants) to `composite_5yr_post_landmark` (death or transplant, `9.7%` censoring) resolves informative competing-risk censoring and yields strong multi-feature lift (`0.889` vs `0.791`).

**Issues for the curator:**

1. **Keep `pbcseq` alongside shipped `cirrhosis_patient_survival_prediction` despite patient overlap?**

   * **Problem:**
     - The existing record carries a `Duplicate` marker because `pbcseq` follows `290` of the `312` randomized Mayo PBC patients already shipped at baseline in `cirrhosis_patient_survival_prediction`[^1].
     - `pbcseq` adds 1-year repeated-visit biomarker trajectories (`67` features) and reaches ROC AUC `0.889` (single feature `0.791`, zero probe flags), but drops to `N = 262` complete cases after removing early-censored rows.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as longitudinal landmark sibling (implemented) | ships 1-year trajectory composite death/transplant benchmark (`N = 262`) | tests longitudinal biomarker deltas; resolves competing-risk censoring (`9.7%`) | shares 290 trial patients with `cirrhosis_patient_survival_prediction`; small N |
     | B | Reject as duplicate of `cirrhosis_patient_survival_prediction` | removes `pbcseq` from `biogaps/` | eliminates patient overlap across benchmark | loses longitudinal laboratory trajectory modality |

   * **Recommendation:** B if strict zero-overlap with `cirrhosis_patient_survival_prediction` is preferred, or A as a Tier 2 longitudinal sibling. **Decision:** A or B?

   [^1]: **PROV-6** (Must) and **PROV-7** (Should): overlapping medical trial cohorts require explicit curator sign-off on whether longitudinal trajectory features justify a distinct task.

## Reference

PBC data set, as discussed in appendix D of Fleming and Harrington, Counting Processes and Survival Analysis, Wiley, 1991. An analysis based on the enclised data is found in Murtaugh PA. Dickson ER. Van Dam GM. Malinchoc M. Grambsch PM. Langworthy AL. Gips CH. "Primary biliary cirrhosis: prediction of short-term survival based on repeated patient visits." Hepatology. 20(1.1):126-34, 1994.
