---
unique_name: hannon_schizophrenia_methylation_gse80417
name: Hannon 2016 Schizophrenia Whole-Blood 450K DNA Methylation Cohort, Phase 1 UCL (GSE80417)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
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
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE80417
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: whole-blood Illumina 450K EWAS of chronic schizophrenia vs controls (Hannon et al. 2016 *Genome Biol* Phase 1 UCL cohort, `n = 675` x `483,636` probes); weak standalone clinical decision (`SEL-7`, `USE-2`) and severe age/sex/smoking/medication confounding (`Selection Bias`), paralleling Data Foundry's `gse147221_schizophrenia_methylation`.
- Source: Hannon, Dempster, Viana et al., "An integrated genetic-epigenetic analysis of schizophrenia: evidence for co-localization of genetic associations and differential DNA methylation", *Genome Biology* 17(1):176 (2016), https://doi.org/10.1186/s13059-016-1041-x (PMID 27572077; later meta-analyzed in Hannon et al. 2021 *eLife*, `10.7554/eLife.58430`); GEO GSE80417 (University of Exeter / UCL London). BioGAPs `ME1_HANNON_SCZ_GSE80417` ships `675` whole-blood samples (`353` schizophrenia / `322` controls, `52.3%` pos) x `483,636` float32 beta probes (`1.127 GiB`, `0.00%` NaN, `[2.4e-5, 1.0]`, SHA-256 `897136c699c6...`), plus `age_years` (`39` nulls) and `sex`.
- Use case: none strong for routine clinical decision-making (`SEL-7`, `USE-2`, `BIO-CC`). Schizophrenia is diagnosed via psychiatric interview; this EWAS enrolled established, predominantly medicated cases rather than undifferentiated first-episode psychosis, so blood methylation strongly reflects smoking (e.g. `AHRR` hypomethylation) and antipsychotic medication / white-cell shifts rather than pre-diagnostic etiology (`fit='approximate'` at best). Collection: case-control cohort recruited over time without per-sample dates in GEO (`Samples: Over Time`, `Time: Lost`), one sample per subject; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) because no recruitment date or assay batch/plate column ships in the Parquet (`GSE80417_UCL` single site).
- Siblings and duplicates: `hannon_schizophrenia_methylation_gse84727` (Aberdeen Phase 2 of the same 2016 paper, disjoint cohort) and `gse147221_schizophrenia_methylation` (Dublin cohort in Hannon 2021 *eLife*, already `TBD -> 2nd Tier`, priority 1) are distinct cohorts (`PROV-4`, not duplicates).
- Better data: none in open blood methylation EWAS without first-episode unmedicated prospective design.
- Papers and pages: Hannon et al. 2016 (above); Hannon et al. 2021 *eLife* (`10.7554/eLife.58430`).
- Metric: association EWAS study with no primary classifier metric -> fallback `roc_auc` (`MET-1`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Strong demographic `Selection Bias` verified in Parquet**: cases are **+11 years older** in median age (`42.0` yr, mean `43.7` vs controls median `31.0` yr, mean `36.8`; `21` nulls in cases, `18` in controls) and **72.0% male** (`254` M / `99` F) vs **44.1% male** in controls (`142` M / `180` F) — keeping `age_years`/`sex` leaks recruitment imbalance, while methylation itself encodes chronological age, sex (chrX/Y), and smoking; (2) Chronic antipsychotic & smoking confounding (`SEL-7`, `USE-2`); (3) No BeadChip/plate column in Parquet to guard batch effects (`LEAK-15`) and all-sample processed normalization (`LEAK-30`); (4) Ultra-wide `483,636` cols -> `BIO-WIDE` protocol.
- Priority: gap 0, use case - (`SEL-7`/`USE-2`), source + (*Genome Biol*, GEO), shape 0 (`675` rows, 484k cols), risk - (severe age/sex/smoking/medication confounding).

## Review

**Outcome:** added. Hannon et al. (2016) Phase 1 UCL schizophrenia whole-blood 450K cohort (`GSE80417`) built under `datasets/_dev/biogaps/hannon_schizophrenia_methylation_gse80417/dataset.py` with 675 unique subjects, 483,636 beta probes, and decoded binary target `target_binary` (`353` cases / `322` controls); the AI recommends keeping it as a 2nd-tier scientific-discovery dataset rather than a clinical diagnostic benchmark.

**Main points:** Keep `age_years` and `sex` dropped to remove explicit recruitment-imbalance covariates (issue 1), and confirm 2nd-tier status given chronic EWAS smoking/medication confounding (issue 2)?

**Record judgment:** valid. Dropping imbalanced demographics removes direct demographic shortcutting while full-column scanning confirms zero missingness gaps, zero single-probe leaks, and real two-family methylation signal above shuffled controls.

**Issues for the curator:**

1. **Keep `age_years` and `sex` dropped from features due to strong case-control recruitment imbalance?**

   * **Problem:**
     - Schizophrenia cases are 11 years older in median age (`42.0` vs `31.0` years; mean `43.7` vs `36.8`) and predominantly male (`72.0%` vs `44.1%` male) compared with controls[^1].
     - Including explicit age and sex hands recruitment bias directly to models, though whole-blood methylation itself still encodes chronological age and sex chromosomes[^2].
   * **Experiments:** Inside-training-fold top-2,000 variance methylation probes only (without explicit age/sex) across 6 splits (`roc_auc`, higher is better; Stage-A scan across all 483,636 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 high-correlation, and 0 missingness-gap columns):

     | Model family | Real ROC AUC | Shuffled ROC AUC |
     |---|---|---|
     | Regularized Logistic Regression | 0.6346 (+/- 0.0361) | 0.5098 (+/- 0.0428) |
     | Regularized LightGBM | 0.6660 (+/- 0.0225) | 0.5015 (+/- 0.0513) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop `age_years` and `sex` (implemented) | models read only the 483,636 whole-blood methylation probes | prevents explicit demographic recruitment shortcuts; matches sibling GSE84727 | methylation probes themselves still correlate with age and sex |
     | B | Keep `age_years` and `sex` as features | adds both imbalanced demographics to the 483,636 probes | matches raw Parquet schema | directly rewards models for exploiting +11 yr age and +28 pp sex recruitment bias |

   * **Recommendation:** A, keeping both imbalanced demographics out of `X`. **Decision:** A or B?

   [^1]: **LEAK-13** / **BIO-CC**: demographic imbalances arising from case-control recruitment (`Selection Bias`) should not be handed directly to models as shortcut features.
   [^2]: **CLEAN-22**: all 483,636 deposited 450K probes (including 65 `rs` SNP probes) are preserved without width-based pruning.

2. **Retain as a 2nd-tier EWAS benchmark or retire for weak clinical diagnostic utility?**

   * **Problem:**
     - Schizophrenia is already clinically diagnosed in established, predominantly medicated cases, so whole-blood methylation largely reflects heavy smoking (`AHRR`) and antipsychotic exposure rather than pre-diagnostic etiology[^3].
     - No BeadChip/plate batch column ships in the Parquet to guard against laboratory batch confounding[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as 2nd-tier scientific-discovery dataset (implemented) | retains clean probe-only definition (`fit="approximate"`) parallel to `gse147221_schizophrenia_methylation` | enables cross-cohort EWAS transfer tests with GSE84727 and GSE147221 | lacks prospective first-episode clinical diagnostic utility |
     | B | Retire (`No`) | removes standalone task from benchmark scope | strict adherence to clinical decision utility | loses open high-dimensional whole-blood EWAS transfer pair |

   * **Recommendation:** A, keeping 2nd-tier status consistent with `gse147221_schizophrenia_methylation`. **Decision:** A or B?

   [^3]: **SEL-7** / **USE-2**: chronic case-control EWAS cohorts of established treated disease lack routine pre-diagnostic clinical decision utility.
   [^4]: **LEAK-15** / **LEAK-30**: no plate/BeadChip key ships in the Parquet and GEO processed betas reflect whole-cohort normalization.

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
