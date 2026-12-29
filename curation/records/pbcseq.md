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

## Reference

PBC data set, as discussed in appendix D of Fleming and Harrington, Counting Processes and Survival Analysis, Wiley, 1991. An analysis based on the enclised data is found in Murtaugh PA. Dickson ER. Van Dam GM. Malinchoc M. Grambsch PM. Langworthy AL. Gips CH. "Primary biliary cirrhosis: prediction of short-term survival based on repeated patient visits." Hepatology. 20(1.1):126-34, 1994.
