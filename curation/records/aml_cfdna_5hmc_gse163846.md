---
unique_name: aml_cfdna_5hmc_gse163846
name: Shao 2022 Acute Myeloid Leukemia Plasma cfDNA 5hmC-Seal Cohort (GSE163846)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
- Class-dependent Recording
- Data Quality Issue
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
- Many features
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41598-022-16685-3
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE163846
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: plasma cfDNA 5hmC-Seal cohort in acute myeloid leukemia (Shao et al. 2022 *Sci Rep*, `n = 164` x `57,446` raw gene counts); **TWO SEVERE WRINKLES DISCOVERED BY INSPECTION** — (1) broken longitudinal patient linkage across `122` AML rows drawn from `<= 103` GEO patients (`LEAK-17`, `Entities: Recur`), and (2) **raw sequencing library depth alone yields `0.762` AUROC** (`Class-dependent Recording`, `LEAK-14`/`LEAK-39`)!
- Source: Shao, Wang, West-Szymanski, ..., Li, "Cell-free DNA 5-hydroxymethylcytosine is an emerging marker of acute myeloid leukemia", *Scientific Reports* 12(1):12410 (2022), https://doi.org/10.1038/s41598-022-16685-3 (PMID 35859008); GEO GSE163846 (Houston Methodist Hospital). GEO summary states "239 plasma cfDNA samples from **103 AML patients** and 81 non-cancer controls"; BioGAPs `ME2_GSE163846` ingests `164` rows (`122` AML [`74.4%` pos] / `42` controls) x `57,446` raw integer-valued float32 counts (`0.032 GiB`, `0.00%` NaN, **`19,979` [34.8%] zero-variance cols**, SHA-256 `3756c336e219...`).
- Use case: minimally invasive blood monitoring / diagnosis of AML from plasma 5hmC (`USE-1`, `BIO-CC`; note standard AML diagnosis uses peripheral blood smear / bone marrow flow cytometry, so cfDNA 5hmC is primarily adjunctive/monitoring, `fit='approximate'`, `Selection Bias`). Collection: retrospective AML and control blood draws including serial/longitudinal AML samples without per-sample dates (`Samples: Over Time`, `Time: Lost`, `Entities: Recur`); type `Clinical Study` (`SPLIT-34`).
- Split: requires `Grouped (NON-IID)` by true patient ID (`LEAK-17`, `SPLIT-24`), **which is currently broken in the BioGAPs Parquet**: `patient_id` reports `164` unique values (`0` repeat donors) despite `122` AML rows exceeding the study's `103` total AML patients! Inspecting `patient_id` prefixes reveals `3B` (`45` AML / `0` ctrl), `L` (`33` AML / `0` ctrl), and `BL` (`44` AML / `42` ctrl) — `3B` and `L` are 100%-AML serial/relapse or separate sub-cohorts whose mapping to baseline `BL` patients is missing!
- Siblings and duplicates: `pancancer_cfdna_5hmc_gse202988` (same Houston Methodist lab Shao & Li, solid tumours, `PROV-7` distinct cohort/cancer); `cfdna_5hmc_cancer_detection` (GSE89570).
- Better data: `pancancer_cfdna_5hmc_gse202988` (`n=524`, CPM-normalized, verified unique donors) for general 5hmC liquid biopsy.
- Papers and pages: Shao et al. 2022 (above); GEO GSE163846.
- Metric: paper reports diagnostic ROC-AUC -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **CRITICAL `LEAK-17` / `Data Quality Issue`**: `122` AML rows from `<= 103` patients with unlinked `3B`/`L`/`BL` prefixes (`3B` and `L` are 100% AML) — must resolve true donor IDs from GEO sample metadata or restrict to baseline `BL` (`44` AML / `42` ctrl = `n=86`) before shipping! (2) **CRITICAL `LEAK-14`/`LEAK-39` (`Class-dependent Recording`)**: unlike BioGAPs's CPM-normalized 5hmC sets (`GSE202988`, `GSE246110`, `row_sum_AUC = 0.50-0.52`), `ME2_GSE163846` ships raw unnormalized counts whose total library depth differs sharply (`med(AML) = 6.54M` vs `med(ctrl) = 9.36M`, **`row_sum_AUC = 0.762`**!) -> requires per-sample CPM normalization (`CLEAN-2`/fold-safe) AND depth-shift audit; (3) `19,979` (`34.8%`) zero-variance columns (`CLEAN-5`), small `n=164` (`42` controls), `BIO-WIDE` (`57,446` cols).
- Priority: gap 0, use case 0 (adjunctive to blood/marrow cytology, `Selection Bias`), source + (*Sci Rep*, GEO), shape - (`n=164`, 35% zero-var), risk - (broken repeat-patient linkage + 0.762 raw library-depth AUC).

## Review

**Outcome:** not added; broken longitudinal patient linkage and severe raw library-depth confounding. The BioGAPs table holds 122 AML rows from at most 103 GEO patients with unlinked donor prefixes and raw total read counts whose univariate AUROC is 0.762.

**Main points:** Hold out until upstream patient linkage and normalization are repaired?

**Issues for the curator:**

1. **Hold out until donor IDs and library depth are fixed upstream?**

   * **Problem:**
     - The GEO study explicitly reports 103 AML patients, yet the table contains 122 AML rows with 164 distinct patient identifiers across `BL`, `L`, and `3B` prefixes and 16 colliding numeric IDs between `BL` and `L`, preventing leak-free patient grouping[^1].
     - Raw unnormalized total gene counts separate AML from controls with univariate AUROC 0.762 overall (median 6.54M vs 9.36M reads) and 0.703 even within the `BL` subset alone[^2].
     - Over one third of the columns (19,979 of 57,446) have zero variance across all 164 rows.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out (implemented) | withholds Stage-2 definition until BioGAPs repairs patient IDs and baseline filtering | prevents repeat-patient leakage and depth-confounded evaluation | defers AML 5hmC coverage |
     | B | Restrict to `BL` subset with per-sample CPM | builds an 86-row table (44 AML, 42 controls) | avoids `3B` and `L` rows | cannot verify `BL` baseline/donor purity without author supplement; raw depth shift still 0.703 |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **LEAK-17** / **SPLIT-24** (Must): repeated samples from the same patient must never span train and test folds.
   [^2]: **LEAK-14** / **LEAK-39** (Must): technical sequencing-depth differences confounded with disease status create class-dependent recording leakage.

## Reference

@article{shao2022cell,
  title={Cell-free DNA 5-hydroxymethylcytosine is an emerging marker of acute myeloid leukemia},
  author={Shao, Jianming and Wang, Shuai and West-Szymanski, Diana and Karpus, Jason and Shah, Shalin and Ganguly, Sudipto and Smith, Jeffrey and Zu, Youli and He, Chuan and Li, Zejuan},
  journal={Scientific Reports},
  volume={12},
  number={1},
  pages={12410},
  year={2022},
  doi={10.1038/s41598-022-16685-3}
}
