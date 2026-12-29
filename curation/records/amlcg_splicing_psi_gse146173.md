---
unique_name: amlcg_splicing_psi_gse146173
name: Bamopoulos/Herold 2020 AMLCG Acute Myeloid Leukemia RNA Splicing PSI Survival Cohort (GSE146173)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Fixed Delay'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41375-020-0839-4
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE146173
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: prospective clinical AML RNA-splicing PSI overall-survival cohort (Bamopoulos/Herold et al. 2020 *Leukemia*, `n = 240` x `80,984` LeafCutter PSI features, `13.49%` natural NaN, transparently substituting for dbGaP-controlled BeatAML); clean `BIO-CENS` 12-month OS binary projection (`n = 235`, only `2.08%` early censoring), **WITH ONE CRITICAL WRINKLE DISCOVERED**: `AMLCG-1999` (`n=38`) specifically enrolled **resistant-disease** patients (`85.7%` 12-month mortality) vs unselected `AMLCG-2008` (`n=202`, `27.5%` 12-month mortality)!
- Source: Bamopoulos, Batcha, Jurinovic, ..., Herold et al., "Clinical presentation and differential splicing of SRSF2, U2AF1 and SF3B1 mutations in patients with acute myeloid leukemia", *Leukemia* 34(10):2621-2634 (2020), https://doi.org/10.1038/s41375-020-0839-4 (PMID 32358566); GEO GSE146173 (LMU Munich; raw FASTQ withheld under German law, splice junction/LeafCutter PSI + clinical outcomes open). BioGAPs `PARKED_SPLICING_AMLCG_GSE146173` ships `240` unique AML patients (`196` primary, `31` secondary, `13` treatment-associated; `202` from AMLCG-2008 NCT01382147 + `38` from AMLCG-1999 NCT00266136) x `80,984` float32 PSI values in `[0.0, 1.0]` (`0.072 GiB`, `13.49%` natural NaN, `0` all-NaN, `0` zero-variance, SHA-256 `5cfbc972bf42...`), plus baseline clinical/genomic covariates (`age_years`, `sex`, `diagnosis`, `eln2017`, `mrc_risk`, mutation flags) and survival endpoints (`os_days`, `os_event`, `os_12m_event`, `os_24m_event`, `efs_*`, `rfs_*`).
- Use case: hematologist estimates 12-month mortality risk at AML diagnosis/presentation using tumour RNA splicing + baseline clinical risk factors to guide induction intensity or transplant timing (`USE-1`, `BIO-CENS`). Under `BIO-CENS`, native time-to-event survival (`os_days`, `os_event`) projects cleanly to fixed-horizon **`os_12m_event`**: dropping only `5` (`2.08%`) early-censored `<NA>` rows (`LEAK-23`, `CLEAN-15`) yields analytic `n = 235` (`85` deaths [`36.2%`] / `150` alive past 12m). Collection: two multi-centre German clinical trials accrued over time without per-sample dates in GEO (`Samples: Over Time`, `Time: Lost`), with fixed 12-month outcome horizon (`Target: Fixed Delay`), one row per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) — only 2 trials exist (`SPLIT-33`), and `AMLCG-1999` is enriched for resistant disease rather than a random site.
- Siblings and duplicates: `tcga_splicing_psi` (Kahles 2018 pan-cancer solid tumours, 8,616 patients) is a different cohort/disease (`PROV-4`). Open-tier substitute for dbGaP-controlled BeatAML (`SEL-1` compliant).
- Better data: `tcga_splicing_psi` is much larger (`7,292` uncensored at 12m) for pan-cancer PFI, whereas GSE146173 uniquely provides hematologic AML splicing PSI with low (`2.08%`) 12-month censoring.
- Papers and pages: Bamopoulos et al. 2020 (above); GEO GSE146173.
- Metric: paper analyzes survival with Cox/Kaplan-Meier rather than one ranked fixed-horizon binary metric -> fallback `roc_auc` for the 12-month fixed-horizon projection (`MET-1`, `MET-8`, `BIO-MET`, `BIO-CENS`).
- Risks for /add-dataset: (1) **CRITICAL TRIAL-ENRICHMENT WRINKLE (`Selection Bias`, `LEAK-13`)**: GEO `overall_design` explicitly states the `AMLCG-1999` arm consists of *"additional 41 patients **with resistant disease**"* — verified in Parquet as **`30/35` (`85.7%`) 12-month mortality** (`3` censored) vs **`55/200` (`27.5%`)** (`2` censored) in unselected `AMLCG-2008`! `study` MUST be dropped from `X` (`LEAK-13` outcome-selected trial indicator), and pooling a resistant-disease cohort with an unselected cohort yields `fit='approximate'` (`Selection Bias` — document `AMLCG-2008`-only sensitivity in `## Review`!); (2) **Strict `BIO-CENS` hygiene (`LEAK-10`, `LEAK-23`, `LEAK-24`, `LEAK-41`, `CLEAN-15`)**: drop `5` (`2.08%`) early-censored rows (`os_12m_event` NaN; calendar enrollment dates are not in GEO for Step 0, but `2.08%` total censoring minimizes `LEAK-24`/`SPLIT-9` distortion) and strip ALL survival/follow-up columns (`os_days`, `os_event`, `efs_days`, `efs_event`, `rfs_days`, `rfs_event`, `os_24m_event`, `censoring_status_os_12m`, `censoring_status_os_24m`); (3) **Literal `'NA'` strings**: convert `'NA'` (`8` rows each) in `eln2017` and `mrc_risk` to proper NaN; (4) **Ultra-wide `80,984` PSI cols** (`13.49%` NaN -> `BIO-WIDE` float32 protocol) with native time-to-event survival framing noted.
- Priority: gap 0, use case 0 (strong AML prognosis + low 2.1% censoring, weakened by resistant-trial enrichment), source + (*Leukemia*, GEO), shape 0 (`n=235`, 81k PSI cols), risk - (AMLCG-1999 resistant-disease enrichment).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/amlcg_splicing_psi_gse146173/dataset.py` (235 adult AML patients x 80,995 features: 80,984 LeafCutter PSI junctions + 11 cleaned baseline clinical/mutation predictors, 12-month fixed-horizon OS projection); the AI recommends reviewing the AMLCG-1999 resistant-disease trial enrichment.

**Main points:** Keep the pooled 235-patient cohort without `study`, or restrict strictly to unselected AMLCG-2008 (`n=200`)?

**Record judgment:** valid 2nd Tier survival projection (only 2.08% early censoring dropped; baseline clinical + mutation risk achieves 3-fold ROC-AUC 0.712 linear / 0.712 LightGBM, while high-dimensional 81k PSI challenges feature integration without overfitting).

**Issues for the curator:**

1. **Keep the pooled cohort (`n=235`, `study` dropped) or restrict to unselected `AMLCG-2008` (`n=200`)?**

   * **Problem:**
     - GEO design metadata reveals that `AMLCG-1999` (`n=35` uncensored) specifically enrolled patients with resistant disease, yielding 85.7% 12-month mortality versus 27.5% in unselected `AMLCG-2008` (`n=200`)[^1].
     - Dropping `study` prevents direct leakage of trial enrollment selection, but pooling a resistant-disease cohort with an unselected trial still creates selection bias and mixture shift[^1][^2].
     - Unsupervised top-2k numeric variance filtering alone drops categorical clinical risk scores (`eln2017`, `mrc_risk`) and yields ~0.51 AUROC, whereas baseline clinical + mutation covariates alone achieve 0.712 AUROC (confirming real prognostic signal and genuine multimodal difficulty)[^3].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship pooled 235-patient cohort with `study` dropped (implemented) | retains full uncensored GSE146173 cohort (85 deaths / 150 alive) without trial ID | matches published GSE146173 cohort; low 2.08% censoring attrition; larger event count (85) | mixes 35 resistant-enriched trial patients into unselected AML cohort |
     | B | Restrict strictly to unselected `AMLCG-2008` (`n=200`, 55 deaths) | drops the 35 resistant-disease `AMLCG-1999` patients | clean homogeneous first-line AML prognostic cohort | reduces sample size to 200 and deaths to 55 (~18/test fold) |

   * **Recommendation:** B if prioritizing homogeneous clinical cohort validity, or A (as implemented) under `fit="approximate"` to preserve full GSE146173 coverage. **Decision:** A or B?

   [^1]: **LEAK-13** / **Selection Bias**: pooling an outcome-enriched resistant-disease trial (`AMLCG-1999`) with an unselected trial introduces selection bias if kept and direct leakage if `study` is exposed.
   [^2]: **BIO-CENS** / **LEAK-23**: dropping 5 early-censored rows (2.08%) avoids coding unknown survival outcomes as alive; native time-to-event survival is deferred to future survival support.
   [^3]: **TP-2**: verified prognostic signal (0.712 AUROC from baseline clinical/genomic predictors across linear and tree models).

## Reference

@article{bamopoulos2020clinical,
  title={Clinical presentation and differential splicing of SRSF2, U2AF1 and SF3B1 mutations in patients with acute myeloid leukemia},
  author={Bamopoulos, Stefanos A and Batcha, Aarif M N and Jurinovic, Vindi and Rothenberg-Thurley, Maja and Janke, Hanna and Ksienzyk, Bianka and Philippou-Massier, Julia and Graf, Alexander and Krebs, Stefan and Blum, Helmut and others},
  journal={Leukemia},
  volume={34},
  number={10},
  pages={2621--2634},
  year={2020},
  doi={10.1038/s41375-020-0839-4}
}
