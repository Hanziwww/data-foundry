---
unique_name: hannon_schizophrenia_methylation_gse84727
name: Hannon 2016 Schizophrenia Whole-Blood 450K DNA Methylation Cohort, Phase 2 Aberdeen (GSE84727)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Class-dependent Recording
- No Good Target / Scientific Discovery
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
- 2nd Tier / Scientific Discovery
collections:
- BioGAPs
original_source: Other
year: '2016'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1186/s13059-016-1041-x
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE84727
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: whole-blood 450K EWAS of schizophrenia vs controls (Hannon et al. 2016 *Genome Biol* Phase 2 Aberdeen cohort, `n = 847` x `485,577` probes); shares the chronic-EWAS `SEL-7`/`USE-2`/`Selection Bias` limits of `GSE80417` & `gse147221_schizophrenia_methylation`, PLUS a **5.8x class-dependent `age_years` missingness leak (`LEAK-13`)** discovered in the Parquet.
- Source: Hannon, Dempster, Viana et al., *Genome Biology* 17(1):176 (2016), https://doi.org/10.1186/s13059-016-1041-x (PMID 27572077); GEO GSE84727 (Phase 2 Aberdeen cohort, University of Exeter). BioGAPs `ME1_HANNON_SCZ_GSE84727` ships `847` whole-blood samples (`414` schizophrenia / `433` controls, `48.9%` pos) x `485,577` float32 beta probes (`1.389 GiB`, `0.03%` natural NaN, `[1.8e-5, 1.0]`, SHA-256 `bb9064d475dd...`), plus `age_years` (`182` nulls) and `sex`.
- Use case: weak standalone diagnostic decision (`SEL-7`, `USE-2`, `BIO-CC`): established treated schizophrenia cases vs controls in blood, heavily confounded by smoking and antipsychotic exposure (matching `gse147221_schizophrenia_methylation`). Collection: retrospective case-control cohort without per-sample dates in GEO (`Samples: Over Time`, `Time: Lost`), one sample per subject; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) because no recruitment date or assay batch/plate column ships in the Parquet (`GSE84727_Aberdeen` single site).
- Siblings and duplicates: `hannon_schizophrenia_methylation_gse80417` (Phase 1 UCL, 675 subjects) and `gse147221_schizophrenia_methylation` (Dublin cohort, Hannon 2021) are distinct cohorts (`PROV-4`).
- Better data: none in open blood methylation EWAS without first-episode unmedicated prospective design.
- Papers and pages: Hannon et al. 2016 (above); Hannon et al. 2021 *eLife* (`10.7554/eLife.58430`).
- Metric: association EWAS study with no primary classifier metric -> fallback `roc_auc` (`MET-1`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **CRITICAL `LEAK-13`/`Class-dependent Recording` in `age_years`**: measured missingness is **`154/414` (`37.2%`) in schizophrenia cases vs `28/433` (`6.5%`) in controls** (5.8x gap!) -> `age_years` MUST be dropped from `X` in Stage 2! (By contrast, non-null age means [44.2 vs 44.9] and sex [68.4% vs 73.7% M] are much better balanced than in GSE80417); (2) Chronic smoking/antipsychotic confounding (`SEL-7`, `USE-2`); (3) No BeadChip/plate ID in Parquet (`LEAK-15`) and all-sample processed normalization (`LEAK-30`); (4) Ultra-wide `485,577` cols -> `BIO-WIDE` protocol.
- Priority: gap 0, use case - (`SEL-7`/`USE-2`), source + (*Genome Biol*, GEO), shape 0 (`847` rows, 486k cols), risk - (5.8x class-dependent `age_years` missingness, smoking/medication confounding).

## Review

**Outcome:** added. Hannon et al. (2016) Phase 2 Aberdeen schizophrenia whole-blood 450K cohort (`GSE84727`) built under `datasets/_dev/biogaps/hannon_schizophrenia_methylation_gse84727/dataset.py` with 847 unique subjects, 485,577 beta probes, and decoded binary target `target_binary` (`414` cases / `433` controls); the AI recommends keeping it as a 2nd-tier scientific-discovery dataset after stripping the severely leaky `age_years` column.

**Main points:** Confirm dropping `age_years` (5.8x class-dependent missingness leak) and `sex` (issue 1), and confirm 2nd-tier status given chronic EWAS smoking/medication confounding (issue 2)?

**Record judgment:** valid. Stripping `age_years` removes a major 5.8x class-dependent recording leak (`37.2%` missing in cases vs `6.5%` in controls), leaving zero probe missingness gaps (`>= 0.15`) and zero single-probe leaks across all 485,577 probes while preserving real methylation signal.

**Issues for the curator:**

1. **Keep `age_years` and `sex` dropped to eliminate the 5.8x class-dependent recording leak?**

   * **Problem:**
     - Recorded `age_years` is missing in 154 of 414 schizophrenia cases (`37.2%`) versus only 28 of 433 controls (`6.5%`), a 5.8x recording gap that directly leaks case status[^1].
     - Dropping both `age_years` and `sex` leaves all 485,577 whole-blood 450K probes clean with zero probe missingness gaps and keeps exact feature-schema parity with sibling cohort GSE80417[^2].
   * **Experiments:** Inside-training-fold top-2,000 variance methylation probes only across 6 splits (`roc_auc`, higher is better; full-column scan across all 485,577 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 high-correlation, and 0 missingness-gap columns; 0.027% natural probe NaN preserved):

     | Model family | Real ROC AUC | Shuffled ROC AUC |
     |---|---|---|
     | Regularized Logistic Regression | 0.5347 (+/- 0.0220) | 0.5006 (+/- 0.0289) |
     | Regularized LightGBM | 0.6557 (+/- 0.0098) | 0.5075 (+/- 0.0228) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop `age_years` and `sex` (implemented) | retains all 485,577 probes with zero covariate missingness leak | eliminates the 5.8x recording shortcut; matches GSE80417 schema | omits observed `sex` (68.4% vs 73.7% male) |
     | B | Drop `age_years` only and keep `sex` | retains sex alongside 485,577 probes | removes the missingness leak while keeping balanced sex | breaks schema symmetry with GSE80417 where sex is strongly imbalanced |

   * **Recommendation:** A, keeping both dropped for strict leak hygiene and sibling schema parity. **Decision:** A or B?

   [^1]: **LEAK-13**: class-dependent missingness (`Class-dependent Recording`) lets missingness-aware models shortcut the label without learning biology.
   [^2]: **CLEAN-2** / **CLEAN-22**: all 485,577 deposited probes (including 65 `rs` SNP probes) and 0.027% natural probe missingness are retained un-imputed.

2. **Retain as a 2nd-tier EWAS benchmark or retire for weak clinical diagnostic utility?**

   * **Problem:**
     - As an EWAS of established treated schizophrenia cases versus controls, blood methylation reflects smoking (`AHRR`) and antipsychotic exposure rather than pre-diagnostic clinical decision-making[^3].
     - No BeadChip/plate column ships in the Parquet and GEO betas underwent whole-cohort normalization[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as 2nd-tier scientific-discovery dataset (implemented) | preserves clean probe-only Aberdeen cohort (`fit="approximate"`) parallel to GSE80417 and GSE147221 | enables multi-cohort cross-site EWAS transfer experiments | lacks routine prospective clinical diagnostic utility |
     | B | Retire (`No`) | removes GSE84727 from benchmark scope | strict clinical utility filtering | loses the largest of the three Hannon whole-blood schizophrenia cohorts |

   * **Recommendation:** A, matching 2nd-tier sibling cohorts `hannon_schizophrenia_methylation_gse80417` and `gse147221_schizophrenia_methylation`. **Decision:** A or B?

   [^3]: **SEL-7** / **USE-2**: chronic case-control EWAS cohorts of established treated disease lack routine pre-diagnostic clinical utility.
   [^4]: **LEAK-15** / **LEAK-30**: laboratory batch keys are absent in the Parquet and processed GEO betas reflect whole-cohort normalization.

## Reference

@article{hannon2016integrated,
  title={An integrated genetic-epigenetic analysis of schizophrenia: evidence for co-localization of genetic associations and differential DNA methylation},
  author={Hannon, Eilis and Dempster, Emma and Viana, Joana and Burrage, Joe and Smith, Adam R and Macdonald, Ruby and St Clair, David and Mustard, Colette and Breen, Gerome and Therman, Sebastian and others},
  journal={Genome Biology},
  volume={17},
  number={1},
  pages={176},
  year={2016},
  doi={10.1186/s13059-016-1041-x}
}
