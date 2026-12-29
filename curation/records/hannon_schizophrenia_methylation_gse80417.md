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
