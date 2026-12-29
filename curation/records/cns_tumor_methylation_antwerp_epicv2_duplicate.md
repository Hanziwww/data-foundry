---
unique_name: cns_tumor_methylation_antwerp_epicv2_duplicate
name: BioGAPs ME1_EPIC_V2_FULL (Exact Duplicate of Antwerp FFPE CNS EPIC v2, GSE325845)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- Duplicate
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2026'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE325845
- https://doi.org/10.1111/bpa.70137
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Duplicate`, `PROV-4`, `PROV-6`): BioGAPs module `ME1_EPIC_V2_FULL` is a **100% row- and probe-identical duplicate** of `ME1_GSE325845` (`cns_tumor_methylation_antwerp_epicv2`). Rejected; do NOT build a Stage 2 definition.
- Forensic verification on disk: Comparing BioGAPs module `ME1_EPIC_V2_FULL` (`me1_epic_v2_full.parquet`, `SHA-256 282bd13c75ae...`) against `ME1_GSE325845` (`me1_gse325845.parquet`, `SHA-256 e04487e25017...`) confirmed:
  - Identical dimensions: `205 x 918,577` (`918,565` EPIC v2 beta probes, `0.8559 GiB` each);
  - Identical column sets (`intersection = 918,577`, symmetric difference `= 0`);
  - Identical `205` `sample_id` values (`GSM9615439..`) in identical row order;
  - Identical target/label distributions (`26` `who_entity` classes, `202` tumours + `3` controls), identical `0.1385%` missingness, `19` zero-variance cols, and `max_abs_diff = 0.0` across sampled CpG probes;
  - Only two metadata columns differ: `dataset_id` (`ME1_EPIC_V2_FULL` vs `ME1_GSE325845`) and `cohort_split_role` (`wave4_epic_v2_stress_test` vs `external_validation`).
- Provenance discrepancy logged (`PROV-12`): BioGAPs's master registry lists `source_accession_or_url = "GEO:GSE325845 + GEO:GSE289137"` for `ME1_EPIC_V2_FULL`, but `0` rows from `GSE289137` exist in the Parquet; moreover, `ME1_GSE325845` already ships the full `918,565`-probe EPIC v2 panel, making `ME1_EPIC_V2_FULL` completely redundant (`0.856 GiB` duplicate artifact).
- Siblings and duplicates: exact duplicate of `cns_tumor_methylation_antwerp_epicv2` (`ME1_GSE325845`, Dahnoun et al. 2026 *Brain Pathol*, `10.1111/bpa.70137`). All screening & Stage 2 curation belongs solely on `cns_tumor_methylation_antwerp_epicv2`.

## Reference

@article{dahnoun2026clinical,
  title={Clinical evaluation of the CrossNN DNA methylation classifier for central nervous system tumors},
  author={Dahnoun, Jonas and van Kempen, Leon C and Koljenovi{\'c}, Senada and Op de Beeck, Ken and Menovsky, Tomas and Feyen, Bart and Ahmed, A I and Sieben, Anne and Zwaenepoel, Karen},
  journal={Brain Pathology},
  pages={e70137},
  year={2026},
  doi={10.1111/bpa.70137}
}
