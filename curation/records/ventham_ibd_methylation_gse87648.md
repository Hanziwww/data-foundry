---
unique_name: ventham_ibd_methylation_gse87648
name: Ventham 2016 Newly-Diagnosed Inflammatory Bowel Disease Whole-Blood 450K Methylation Cohort (GSE87648)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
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
- https://doi.org/10.1038/ncomms13507
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87648
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: whole-blood Illumina 450K DNA methylation in **newly-diagnosed** IBD (`204`: 103 Crohn's, 101 ulcerative colitis) vs `175` controls including **`75` symptomatic non-IBD GI clinic controls** (`control_hs`) plus `100` healthy controls (`control_hl`, Ventham et al. 2016 *Nat Commun*, `n = 379` x `460,398` probes); markedly stronger clinical design and cleaner batch balance than chronic EWAS cohorts (`GSE42861`, `GSE80417`, `GSE147221`).
- Source: Ventham, Kennedy, Adams et al., "Integrative epigenome-wide analysis demonstrates that DNA methylation may mediate genetic risk in inflammatory bowel disease", *Nature Communications* 7:13507 (2016), https://doi.org/10.1038/ncomms13507 (PMID 27886173); GEO GSE87648 (sub-series of GSE87650, University of Edinburgh). BioGAPs `ME1_VENTHAM_IBD_GSE87648` ships `379` unique patients (`donor_id` verified 379/379 unique; `204` IBD [`103` CD, `101` UC] vs `175` non-IBD [`100` healthy `HL`, `75` symptomatic GI `HS`], `53.8%` pos) x `460,398` float32 beta probes (`0.644 GiB`, `0.00%` NaN, `[0.0064, 0.9938]`, SHA-256 `d0fe9e4d7cfd...`), plus `age_years` (`2` nulls in controls), `sex`, `smoking_status` (`7` nulls), and `scan_date`.
- Use case: non-invasive blood triage of patients presenting with GI symptoms for inflammatory bowel disease prior to/alongside endoscopy (`USE-1`, `BIO-CC`); enrollment at **new diagnosis** avoids chronic-treatment confounding, and inclusion of `75` symptomatic non-IBD GI controls (`control_hs`) reduces pure healthy-volunteer bias, though `100` healthy lab controls (`control_hl`) keep `fit='approximate'` (`Selection Bias`, `USE-8`). Collection: prospective Edinburgh GI clinic & healthy control recruitment over time without per-sample recruitment dates (`Samples: Over Time`, `Time: Lost`; `scan_date` is the array scanning run, not recruitment), one sample per donor; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`). Crucially, the two assay `scan_date` batches are **near-perfectly balanced by class**: `11/13/2014` has `102` IBD / `87` ctrl (`54.0%` IBD) and `11/20/2014` has `102` IBD / `88` ctrl (`53.7%` IBD) — ruling out scan-date class confounding (`LEAK-15` clean!), while 2 scan dates are too few for `UnseenGroup` CV (`SPLIT-33`; usable as an auxiliary 2-batch stress test).
- Siblings and duplicates: no other IBD methylation record in Data Foundry (`PROV-4`). Related immune/blood EWAS: `gse42861_rheumatoid_arthritis_methylation` (different disease, `PROV-7`).
- Better data: none found in open whole-blood IBD methylation with newly-diagnosed cases and symptomatic GI controls.
- Papers and pages: Ventham et al. 2016 (above); GEO GSE87648.
- Metric: association/epigenomic discovery paper without a single ranked classifier metric -> fallback `roc_auc` (`MET-1`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Moderate `Selection Bias` (`USE-8`, `BIO-CC`)**: `100/175` controls are healthy lab controls (`control_hl`) rather than symptomatic GI controls (`control_hs`); also modest smoking shift (`current`: `29.9%` IBD vs `21.7%` ctrl), whereas `age_years` (mean `38.0` vs `35.9`) and `sex` (`53.4%` vs `48.6%` M) are well balanced; (2) Drop `phenotype_label`, `disease_subtype`, `donor_id`, and `scan_date`/`cohort_shift_group` from `X` (`LEAK-10`, `LEAK-33`); (3) GEO processed matrix underwent whole-cohort normalization (`LEAK-30`, weak; note GEO `overall_design` mentions extra samples added during original processing); (4) Ultra-wide `460,398` cols -> `BIO-WIDE` float32 protocol (`CLEAN-22`).
- Priority: gap 0, use case + (newly diagnosed + symptomatic controls, clean scan-date balance), source + (*Nat Commun*, GEO), shape 0 (`379` rows, 460k cols), risk 0 (100 healthy lab controls, EWAS origin).

## Review

**Outcome:** added. Newly diagnosed inflammatory bowel disease whole-blood Illumina 450K cohort (`GSE87648`, Ventham et al. 2016) built under `datasets/_dev/biogaps/ventham_ibd_methylation_gse87648/dataset.py` with 379 unique donors, 460,401 features (460,398 beta probes plus age, sex, and smoking status), and decoded binary target `target_binary` (`204` IBD / `175` non-IBD); the AI recommends shipping it with selection bias documented.

**Main points:** Keep all 175 controls (100 healthy plus 75 symptomatic GI referrals) with approximate fit (issue 1), and keep clinical covariates and the 63 deposited SNP probes alongside CpGs (issue 2)?

**Record judgment:** valid. Enrollment at new diagnosis avoids chronic-treatment confounding, the two array scan dates are balanced across classes (`54.0%` vs `53.7%` IBD), and full-column scanning found zero missingness gaps, zero single-probe leaks, and zero global z-scoring.

**Issues for the curator:**

1. **Keep all 175 non-IBD controls (100 healthy volunteers + 75 symptomatic GI controls), or restrict to the 75 symptomatic GI controls?**

   * **Problem:**
     - Including 100 healthy laboratory volunteers alongside 75 symptomatic non-IBD GI clinic controls creates case-control selection bias relative to pure endoscopy triage[^1].
     - Restricting solely to the 75 symptomatic controls cuts the negative class by 57% (`n = 279` total, 25 controls per 3-fold test split) and increases variance.
   * **Experiments:** Inside-training-fold top-2,000 variance probes across 6 splits (Stage B) plus official `probe task` across 3 splits on a random 10,000-feature sample (`roc_auc`, higher is better; full-column scan verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 high-correlation, and 0 missingness-gap columns):

     | Probe / Model family | Real ROC AUC | Shuffled / Dummy ROC AUC |
     |---|---|---|
     | Stage B (top-2,000 var) Logistic Regression | 0.5686 (+/- 0.0503) | 0.4918 (+/- 0.0525) |
     | Stage B (top-2,000 var) LightGBM | 0.6140 (+/- 0.0386) | 0.5282 (+/- 0.0302) |
     | CLI `probe task` (10k random sample) Linear | 0.7694 | 0.5000 (dummy) |
     | CLI `probe task` (10k random sample) LightGBM / RF | 0.7413 / 0.7347 | 0.6731 (single feature) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 379 donors with `fit="approximate"` (implemented) | pools 204 newly diagnosed IBD against 75 symptomatic + 100 healthy controls | matches published cohort size; stronger statistical power across 3-fold CV | includes 100 healthy lab volunteers alongside symptomatic referrals |
     | B | Drop the 100 healthy volunteers (`control_hl`) | retains 204 IBD vs 75 symptomatic GI controls (`n = 279`) | closer to clinical GI clinic differential triage | drops 26% of donors and shifts prevalence to 73.1% IBD |

   * **Recommendation:** A, keeping the full published cohort while documenting `Selection Bias` and `fit="approximate"`. **Decision:** A or B?

   [^1]: **USE-8** / **BIO-CC**: mixed healthy-volunteer and symptomatic controls represent selection bias and warrant `fit="approximate"`.

2. **Keep basic clinical covariates (`age_years`, `sex`, `smoking_status`) and the 63 deposited `rs` SNP probes in `X`?**

   * **Problem:**
     - Univariate checks show none of the three covariates is a strong shortcut (`age_years` AUROC 0.5212, `sex` 0.4663, `smoking_status` 0.5674; missingness gap <= 1.9%), while 63 Illumina `rs` genotyping control probes ship in the GEO matrix[^2].
     - Retaining the full GEO beta matrix preserves deposited biological width without dropping features solely for array size[^3].
   * **Background:** Scan-date metadata (`11/13/2014`: 102/189 = 54.0% IBD; `11/20/2014`: 102/190 = 53.7% IBD) is dropped from features alongside donor/subtype IDs[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep clinical covariates and all 460,398 deposited probes (implemented) | ships 460,401 features with natural NaNs preserved in age (2) and smoking (7) | reflects realistic clinic inputs and exact deposited probes; zero covariate leakage | retains 63 genotyping `rs` probes alongside CpGs |
     | B | Drop clinical covariates and `rs` probes | leaves 460,335 `cg`/`ch` methylation probes only | strictly epigenetic feature space | discards standard clinic intake demographics |

   * **Recommendation:** A, retaining non-leaky clinic covariates and the deposited probe set. **Decision:** A or B?

   [^2]: **LEAK-13**: covariates are audited for class-dependent missingness and recruitment confounding before inclusion.
   [^3]: **CLEAN-22**: biological array width is not a reason to drop deposited probes; natural missingness stays un-imputed (**CLEAN-2**).
   [^4]: **LEAK-15** / **LEAK-33**: batch and subtype metadata columns are withheld from model inputs.

## Reference

@article{ventham2016integrative,
  title={Integrative epigenome-wide analysis demonstrates that DNA methylation may mediate genetic risk in inflammatory bowel disease},
  author={Ventham, Nicholas T and Kennedy, Nicholas A and Adams, Alex T and Kalla, Rahul and Heath, Simon and O'Leary, Kate R and Drummond, Hazel and Wilson, David C and Gut, Ivo G and Nimmo, Elaine R and others},
  journal={Nature Communications},
  volume={7},
  pages={13507},
  year={2016},
  doi={10.1038/ncomms13507}
}
