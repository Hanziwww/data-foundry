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
