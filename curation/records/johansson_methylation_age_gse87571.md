---
unique_name: johansson_methylation_age_gse87571
name: Johansson 2013 NSPHS Whole-Blood 450K DNA Methylation Chronological Age Cohort (GSE87571)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- Many features
- 'Samples: Over Time'
- 'Time: Lost'
collections:
- BioGAPs
original_source: Other
year: '2013'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Random (IID)
problem_type: Regression
original_data_state: One Table
source_links:
- https://doi.org/10.1371/journal.pone.0067378
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87571
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: whole-blood Illumina 450K DNA methylation chronological age regression across nearly the full human lifespan (`14-94` years, `n = 729` x `485,512` probes, Johansson et al. 2013 *PLoS One*, NSPHS Sweden); preserves natural `0.17%` missingness without KNN imputation, with key review caveats on hidden family kinship in NSPHS and published-clock contamination (`LEAK-9`, `PROV-15`).
- Source: Johansson, Enroth, Gyllensten, "Continuous Aging of the Human DNA Methylome Throughout the Human Lifespan", *PLoS One* 8(6):e67378 (2013), https://doi.org/10.1371/journal.pone.0067378 (PMID 23826282); GEO GSE87571 (submitted 2016-10-03, Uppsala University; expanded NSPHS cohort of 732 arrays, 729 with recorded age). BioGAPs `ME1_JOHANSSON_GSE87571` ships `729` white-blood-cell 450K profiles (`388` F mean age `46.8 ± 20.9`, `341` M mean age `48.0 ± 21.0`, range `14-94` yr) x `485,512` float32 beta probes (`1.204 GiB`, `0.17%` natural NaN, `[0.0, 0.9975]`, `0` all-NaN, `0` zero-variance, SHA-256 `c8e64beda4df...`).
- Use case: building or benchmarking an epigenetic clock to estimate donor chronological age or biological aging residual from peripheral blood (`USE-1` direct fit, identical to TabArena's accepted `gse40279_methylation_age`). Collection: population study blood drawn once per participant with age fixed at blood draw and no per-sample date in GEO (`Samples: No Time Dimension`, no target tag); type `Experimental Results` (`SPLIT-34` rule 5, mirroring `gse40279_methylation_age`).
- Split: leaf `L-PLACE.random` (`Random (IID)` · `ForcedIIDFromGrouped`): a clock generalizes to external laboratories/cohorts `[EXP.meets]`, but GEO GSE87571 releases neither assay `plate`/BeadChip batch nor NSPHS family/pedigree IDs (`cohort_shift_group` in BioGAPs is only `sex`, never a split key!).
- Siblings and duplicates: `gse40279_methylation_age` (`Yes`, Hannum 2012, US `n=656`, ages 19-101, 9 plates) is the same task on an independent US cohort (`PROV-4`, not duplicate); `gse55763_methylation_age` (Lehne 2015, `n=2,664`, ages 23.7-75.0) is larger with narrower age span.
- Better data: `GSE55763` (`n=2,664`) is larger for adults 24-75, whereas `GSE87571` spans adolescence to old age (`14-94` yr) in a Nordic cohort.
- Papers and pages: Johansson et al. 2013 (above); GEO GSE87571.
- Metric: mirrors `gse40279_methylation_age` (Andrej sign-off 2026-11-26): epigenetic clock field convention is `mae` in years (`Metric.from_context`, `MET-11`, `BIO-MET`; paper itself ran linear age-association regressions without a single ranked predictive loss, fallback `rmse` if human reviewer prefers `MET-8`).
- Risks for /add-dataset: (1) **Hidden pedigree relatedness (`LEAK-17`, `SPLIT-24`)**: the Northern Sweden Population Health Study (NSPHS) is a **family-based pedigree cohort** of isolated northern Swedish villages (~150-200 extended families), and family IDs are NOT included in GEO GSE87571 — related family members split across train/test could inflate random-CV accuracy via shared mQTL genetics (flag prominently in `## Review`!); (2) **Published-clock contamination (`LEAK-9`, `PROV-15`)**: GSE87571 is widely included in multi-cohort epigenetic clock training sets (e.g., Zhang 2019, AltumAge, cAge) -> apply the exact same outside-model protocol clause as `gse40279_methylation_age`; (3) No assay plate/batch key in Parquet (`LEAK-15`) and all-sample processed normalization (`LEAK-30`); (4) Ultra-wide `485,512` cols -> `BIO-WIDE` float32 protocol (`CLEAN-22`).
- Priority: gap 0, use case + (epigenetic age clock, matches accepted `gse40279_methylation_age`), source + (*PLoS One*, GEO), shape 0 (`729` rows, 486k cols), risk - (hidden NSPHS family kinship, published-clock contamination, larger `GSE55763`).

## Review

**Outcome:** added. Johansson et al. (2013) Northern Sweden Population Health Study whole-blood 450K chronological age cohort (`GSE87571`) built under `datasets/_dev/biogaps/johansson_methylation_age_gse87571/dataset.py` with 729 unique participants aged 14 to 94 years, 485,513 features (485,512 probes preserving 0.17% natural NaN plus sex), and MAE in years; the AI recommends shipping it with explicit disclosure of hidden NSPHS family kinship and published-clock contamination.

**Main points:** Accept the random split despite missing NSPHS pedigree and assay-plate keys (issue 1), declare the published-clock contamination protocol clause matching GSE40279 (issue 2), and confirm MAE in years as the declared metric (issue 3)?

**Record judgment:** valid. Unlike GSE40279's KNN-imputed deposit, GSE87571 preserves 0.17% natural missingness across 485,512 probes and spans adolescence to old age (14 to 94 yr), with both linear and boosted models decisively beating shuffled controls even on unsupervised top-variance probes.

**Issues for the curator:**

1. **Accept the forced random split despite hidden NSPHS family kinship and absent assay-plate keys?**

   * **Problem:**
     - NSPHS is a family-based cohort spanning ~150 to 200 extended pedigrees in isolated northern Swedish villages, yet GEO GSE87571 releases neither family IDs nor Illumina plate IDs[^1].
     - Random cross-validation can place related family members and same-plate arrays on both sides of a fold, potentially overstating out-of-cohort epigenetic clock accuracy[^2].
   * **Experiments:** Inside-training-fold unsupervised top-2,000 variance probes across 6 splits (RMSE and MAE in years, lower is better; full-column scan verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 global z-scoring, and strong biological aging signal such as `ELOVL2` probe `cg16867657`):

     | Model family | Real RMSE (yr) | Shuffled RMSE (yr) | Real MAE (yr) | Shuffled MAE (yr) |
     |---|---|---|---|---|
     | Regularized Ridge | 20.8167 (+/- 0.7503) | 25.9331 (+/- 0.6878) | 16.9367 | 21.3319 |
     | Regularized LightGBM | 15.6368 (+/- 0.5435) | 21.2605 (+/- 0.4094) | 13.0069 | 18.1092 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship forced IID split (`L-PLACE.random`) with kinship and batch gaps declared (implemented) | evaluates all 729 Nordic lifespan samples (14 to 94 yr) under 20x3 CV | unique full-lifespan age coverage; preserves 0.17% natural NaN | relatives and same-plate arrays can sit in both train and test |
     | B | Defer or retire in favor of plate-grouped `gse40279_methylation_age` | relies solely on US cohort GSE40279 (19 to 101 yr, 9 plates) | strict batch grouping | loses Nordic cohort and adolescent ages (14 to 18 yr) |

   * **Recommendation:** A, documenting hidden NSPHS pedigree and plate overlap explicitly in `group_basis` and `fit_reason`. **Decision:** A or B?

   [^1]: **LEAK-17** / **SPLIT-24**: related family members should be grouped when pedigree IDs are available; GEO omits both family and plate keys (**LEAK-15**).
   [^2]: **SPLIT-35**: `ForcedIIDFromGrouped` (`group_basis`) declares the unkeyable group transfer left untested by random CV.

2. **Declare the published-clock contamination protocol clause matching `gse40279_methylation_age`?**

   * **Problem:**
     - GEO GSE87571 has been included in published multi-cohort epigenetic clock training sets such as Zhang (2019), AltumAge, and cAge[^3].
     - No table edit removes external published weights, and no automated check can detect an entry applying pre-fitted public clock weights[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep with explicit contamination note and protocol clause (implemented) | mirrors the curator-approved `gse40279_methylation_age` declaration forbidding pre-fitted weights | consistent benchmark rule across sibling methylation-age cohorts | relies on protocol compliance rather than automated detection |
     | B | Exclude GSE87571 due to public clock contamination | retires the cohort from standalone evaluation | removes all risk of public-weight reuse | discards a flagship open lifespan methylation-age dataset |

   * **Recommendation:** A, matching the settled `gse40279_methylation_age` precedent. **Decision:** A or B?

   [^3]: **LEAK-9** / **PROV-15**: public models trained on the benchmark's labels represent an evaluation-level contamination risk that must be declared.
   [^4]: **EV-4**: external model contamination is handled via explicit protocol declaration when no table repair exists.

3. **Keep `mae` in years (context origin) or switch to the `rmse` regression fallback?**

   * **Problem:**
     - The original Johansson (2013) paper ran epigenome-wide linear age-association regressions without fixing a predictive loss, while epigenetic clock benchmarks standardly report absolute error in years[^5].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | `mae` in years with `context` origin (implemented) | matches accepted sibling `gse40279_methylation_age` and field reporting convention | directly comparable in years across methylation clocks; less driven by extreme tails | overrides the default regression fallback |
     | B | `rmse` fallback | uses the standard regression fallback metric | needs no context override | differs from sibling `gse40279_methylation_age` |

   * **Recommendation:** A, keeping strict metric parity with `gse40279_methylation_age`. **Decision:** A or B?

   [^5]: **MET-11** / **BIO-MET**: `Metric.from_context("mae")` overrules the `rmse` fallback when domain practice uniformly evaluates absolute error in years.

## Reference

@article{johansson2013continuous,
  title={Continuous aging of the human DNA methylome throughout the human lifespan},
  author={Johansson, {\AA}sa and Enroth, Stefan and Gyllensten, Ulf},
  journal={PLoS One},
  volume={8},
  number={6},
  pages={e67378},
  year={2013},
  doi={10.1371/journal.pone.0067378}
}
