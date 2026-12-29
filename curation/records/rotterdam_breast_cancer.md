---
unique_name: rotterdam_breast_cancer
name: Rotterdam tumour bank primary breast cancer cohort (rotterdam)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Dated Event Log
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Fixed Delay'
collections:
- BioGAPs
original_source: Other
year: '2013'
domain: medical & healthcare
original_data_state: One Table
source_links:
- https://doi.org/10.1186/1471-2288-13-33
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3667097/
- https://rdrr.io/cran/survival/man/rotterdam.html
- https://github.com/ErikinBC/SurvSet
- https://arxiv.org/abs/2203.03094
- https://cran.r-project.org/package=survival
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 2: 2,982 primary breast cancer patients of the Rotterdam tumour bank with tumour size, grade, nodes, hormone receptors, menopause, age, year of surgery, treatments and follow-up to relapse and death, published with Royston and Altman's prognostic-model paper; a classic prognostic cohort for a fixed-horizon survival target, with the adjuvant treatments to judge as inputs.
- Source: Royston and Altman, "External validation of a Cox prognostic model: principles and methods", BMC Medical Research Methodology 13:33 (2013, doi 10.1186/1471-2288-13-33): "The original dataset comprised 2982 primary breast cancer patients", follow-up 1 to 231 months (median 107), and "The Rotterdam data (with RFS truncated to 120 months) can be downloaded"; the full data ship as `rotterdam` in the R package survival: 2,982 rows x 15 columns (pid, year of surgery, age, meno, size in three bands, grade, nodes, pgr, er, hormon, chemo, rtime, recur, dtime, death). The help page notes 43 patients who died without a recorded relapse after their relapse censoring time (death dates updated later), an open question for recurrence-free survival. The surgery years are in `year`; their range was not read.
- Use case: at primary surgery the oncologist estimates the risk of death or relapse, which informs adjuvant therapy; the paper names the use only broadly ("informing treatment or other clinical decisions for individual patients", risk stratification for trial entry), fit approximate. Target: death (or relapse) within 5 years of surgery from dtime and death, patients censored earlier dropped (USE-5, as cirrhosis_patient_survival_prediction). Regime IID over patients, or temporal by year of surgery; to decide from the use case (SPLIT-1).
- Siblings and duplicates: `haberman_survival` (`No`, `Trivial`, `Outdated`: 306 patients, three features), for which this was found; `metabric_breast_cancer_clinical` (unscreened, another cohort and the same kind of task); the SurvSet siblings `flchain_mortality` and `smart_vascular_events` (unscreened, other cohorts). No record of the GBSG validation cohort (686 patients, the `gbsg` data of the survival package). External collections: SurvSet (Drysdale 2022, arXiv 2203.03094, GitHub ErikinBC/SurvSet; not in the `collections` vocabulary, so named here only); a use with GBSG in DeepSurv-style survival benchmarks was not checked.
- Better data: found as better data for `haberman_survival`, and from the curator's Zotero collection (items 96 and 140, SurvSet); no further search this round.
- Papers and pages: Royston and Altman 2013 (PMC3667097); the survival package help page; SurvSet. The tumour bank's own first publications (Erasmus MC) were not traced.
- Metric: the paper uses "Harrell's c-index of concordance", Gönen and Heller's K and the Royston-Sauerbrei D statistic, with calibration plots: several measures for a survival model, none fixed for a horizon, so the fallback `roc_auc` for the 5-year binary target (MET-5, MET-8); inputs none.
- Risks for /add-dataset: `hormon` and `chemo` are the adjuvant treatments given after surgery; for a risk estimate that informs that decision they are not inputs (USE-4, LEAK-10), for a prognosis under the treatment received they are, so the framing decides; rtime, recur, dtime and death are the outcomes and go except as the target's inputs; the 43 deaths after relapse censoring for a relapse target; the size bands are coarse; `pid` is an id.
- Priority: gap 0 (medical, binary, IID are not thin), use case 0 (named only broadly by the paper), source + (a methods paper and the survival package's documented copy), shape + (2,982 patients, 10 mixed features, 8 without the treatments), risk - (treatment columns and a target we build from censored follow-up).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through better data for `haberman_survival`; the curator's Zotero collection, item 140: "SurvSet: An open-source time-to-event dataset repository"; the curator's Zotero collection, item 96: "SurvSet: An open-source time-to-event dataset repository".
- as published: 2,982 primary breast cancer patients, 15 columns: year of surgery, age, menopause, tumour size, grade, positive nodes, PR, ER, hormonal and chemotherapy, days to relapse and relapse flag, days to ...; target: death within 5 years of primary surgery, built from dtime and death, with patients censored before 5 years dropped (Haberman's target); recurrence-free ...; access: open.
- Why: Same task as haberman_survival: survival 5 years after surgery for primary breast cancer. Haberman's three features (age, year of operation, positive axillary nodes) are all columns here. | Classic published prognostic cohort with a direct clinical use; fixed-horizon framing as in cirrhosis (USE-5). Also found by the ...
- Adds: 2,982 patients against 306. A cohort operated decades after Haberman's 1958-1970 one, so less Outdated. Adds tumour size, grade, ER, PR, menopausal status and the treatments, which answers the Trivial and Not Representative markers (two features plus a year). Event times are given, so the 5-year label can be rebuilt ...

**BioGAPs Audit Note (AI, 2026-12-29):** Maps BioGAPs `CL2_ROTTERDAM_BREAST_TRIAL` (2,982 x 20, CRAN `survival::rotterdam`, primary fixed-horizon `rfs_5yr`: 2,856 observed [1,275 events = 44.64%], 126 early-censored `<NA>` = 4.23%; secondary `os_5yr`: 2,837 observed [753 deaths = 26.54%], 145 `<NA>` = 4.86%). Very clean fixed-horizon projection (`BIO-CENS`, 4.23% censoring). Verified parquet wrinkles: (1) `surgery_year` spans 1978-1993 (16 years — enables temporal split check in Stage 2 under `SPLIT-10`/`SPLIT-14`); (2) `grade` takes only `{2, 3}`; (3) `hormon` and `chemo` are post-surgery adjuvant treatments (`USE-4`/`LEAK-10` framing choice: prognosis under assigned regimen vs pre-adjuvant risk — document in Stage 2 `## Review`); (4) strip `event_time`, `event_indicator`, `os_time`, `os_event`, `censoring_status_rfs_5yr`, `os_5yr`, `censoring_status_os_5yr`, `patient_id`, `cohort` (`LEAK-10`); (5) note the 43 deaths after relapse censoring (Royston & Altman 2013) and full survival/IPCW framing. Clean Stage 2 fixed-horizon build.

## Review

**Outcome:** added. Rotterdam Tumor Bank primary breast cancer cohort (`2,856` patients after dropping `4.23%` early censored, `10` features, five annual temporal windows `1989-1993`, linear ROC AUC `0.740` vs `nodes` `0.678`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm retaining post-surgery adjuvant treatment flags (`hormon`, `chemo`) and five annual temporal windows without a 5-year delay gap.

**Record judgment:** valid. Clean 5-year recurrence-free survival benchmark with low censoring (`4.23%`) and zero probe flags.

**Issues for the curator:**

1. **Retain adjuvant therapy indicators (`hormon`, `chemo`) under prognosis-under-regimen framing?**

   * **Problem:**
     - Adjuvant hormonal therapy and chemotherapy are assigned after primary surgery, and `hormon` usage shifts from `9.5%` in training to `27.6%` in the 1989-1993 test windows[^1].
     - Linear models reach ROC AUC `0.740` (random forest `0.726`, `nodes` alone `0.678`) with zero leak flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `hormon` and `chemo` (implemented) | predicts 5-year RFS under assigned adjuvant regimen | matches clinical follow-up prognosis and tests real treatment-practice shift | not usable before deciding whether to give adjuvant therapy |
     | B | Drop `hormon` and `chemo` | restricts to strictly surgical-pathology inputs | usable pre-adjuvant treatment decision | drops two major clinical prognostic modifiers |

   * **Recommendation:** A, matching standard prognosis-under-regimen modeling on Rotterdam. **Decision:** A or B?

   [^1]: **USE-4** (Must) and **LEAK-10** (Must): post-surgery treatment variables require either prognosis-under-regimen framing or exclusion for pre-treatment decision support.

2. **Confirm five annual forward windows (`1989-1993`) without a 5-year outcome-delay gap?**

   * **Problem:**
     - Adding a 5-year outcome-delay gap pushes the 1989-1991 test windows below the `50%` training-size floor[^2].
     - Probe 13 confirms no end-of-series censoring drop across `1978-1993` (`|z| < 3`).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Five annual windows, no gap (implemented) | tests 1989-1993 training on 55.9%-92.5% of rows | five clean forward windows above 50% train | omits 5-year maturation gap |
     | B | Insert 5-year gap (2 windows only: 1992-1993) | enforces strict real-time label delay | strict real-time refit realism | reduces evaluation to only two test years |

   * **Recommendation:** A, preserving five forward evaluation windows. **Decision:** A or B?

   [^2]: **SPLIT-10** (Should) and **SPLIT-33** (Should): gap enforcement is weighed against maintaining sufficient temporal test windows above the 50% training floor.
