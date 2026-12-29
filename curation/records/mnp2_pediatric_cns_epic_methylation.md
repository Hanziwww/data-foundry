---
unique_name: mnp2_pediatric_cns_epic_methylation
name: MNP 2.0 Prospective Pediatric Neuro-Oncology CNS Tumour Methylation Cohort (GSE215240)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
- Many class
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41591-023-02255-1
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE215240
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: prospective population-based pediatric CNS neuro-oncology methylation cohort (Sturm et al. 2023 *Nat Med*, MNP 2.0, `n = 1,084` patients <=21 yr x `898,918` EPIC/450K probes) with blinded reference neuropathology WHO diagnoses resolving `SEL-4`.
- Source: Sturm, Capper, Andreiuolo et al., "Multiomic neuropathology improves diagnostic accuracy in pediatric neuro-oncology", *Nature Medicine* 29(4):917-926 (2023), https://doi.org/10.1038/s41591-023-02255-1 (PMID 36928815); GEO GSE215240 (submitted 2022-10-11, DKFZ). GEO releases 1,124 pediatric FFPE primary-diagnosis arrays (`187` 450K + `937` EPIC v1); BioGAPs `ME1_CNS_EPIC_EXTERNAL` strips 40 Sentrix IDs overlapping GSE90496/GSE109379, leaving `1,084` unique patients (`937` EPIC v1, `147` 450K) x `898,918` float32 beta probes (`3.024 GiB`, `[0.0, 0.9990]`, `9.42%` structural NaN from 450K probes absent on EPIC v1, `0` all-NaN, `0` zero-variance, SHA-256 `11a1813ed5d9...`).
- Use case: a pediatric neuropathologist classifies a newly diagnosed CNS tumour from FFPE DNA methylation at primary diagnosis; Sturm et al. prospectively integrated blinded reference neuropathology with DNA methylation profiling across >1,200 pediatric patients (`USE-1` direct diagnostic fit). Because `who_entity` comes from blinded reference neuropathology rather than unsupervised methylation clustering, this cohort cleanly avoids `SEL-4`. Collection: prospective multi-centre clinical cohort enrolled over time with no per-sample date or hospital ID in GEO (`Samples: Over Time`, `Time: Lost`), one tumour per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) because later patients at new hospitals are the target `[CLI.meets]`, no date or center column is released `[CLI.dated]`, and each patient appears once. Note `array_version` (`EPIC_v1` 937 vs `450K` 147) is available for cross-array shift evaluation (`BIO-CC`), though 2 platforms are too few for grouped CV (`SPLIT-33`).
- Siblings and duplicates: `cns_tumor_methylation_classification` (GSE90496, Capper 2018 reference, 2,801 patients), `cns_tumor_methylation_capper_val_gse109379` (GSE109379, 1,104 patients), `cns_tumor_methylation_charite_epic` (GSE289137, 687 patients), `cns_tumor_methylation_antwerp_epicv2` (GSE325845, 205 patients), and `crossnn_seq_methylation_gse289246` (GSE289246, 139 patients) are distinct CNS cohorts (`PROV-4`; 40 overlapping Sentrix IDs already removed by BioGAPs).
- Better data: `cns_tumor_methylation_classification` (GSE90496) is larger (`2,801`) across all ages, whereas GSE215240 uniquely provides prospective pediatric population-based EPIC v1 coverage with blinded pathology labels.
- Papers and pages: Sturm et al. 2023 (above); GEO GSE215240.
- Metric: paper evaluates diagnostic concordance and reclassification rates across integrated workflows rather than one ranked ML training loss -> fallback `log_loss` (`MET-5`, `MET-8`, `MET-11`, `BIO-MET`).
- Risks for /add-dataset: (1) **Unresolved histology class**: `30` rows carry literal `who_entity == "Descriptive diagnosis"` (non-definitive histology -> should be dropped or explicitly reviewed under `CLEAN-15`/`USE-1`); (2) **Severe `TP-8`/`BIO-TP5` long-tail**: across `80` `who_entity` classes (min=1, median=3.0, max=259), `32` are singletons, `38 < 3`, `46 < 5`, and `57 < 10` -> Stage 2 must apply `n >= 3` rare-class filtering (documented transparently) or WHO-family grouping to avoid `splits_class_missing`; (3) **Structural `9.42%` NaN & platform shift**: EPIC-only probes are 100% NaN on the 147 450K samples — audit whether `array_version` correlates with tumour subtype (`BIO-CC`, `LEAK-13`); (4) **Ultra-wide `898,918` cols (`3.02 GiB`)**: strictly requires `BIO-WIDE` float32 loading + zero-sampling leak scan + bounded-RAM probe (`CLEAN-22`).
- Priority: gap + (multiclass thin), use case + (prospective blinded pediatric neuropathology), source + (*Nat Med*, GEO), shape 0 (`1,084` rows, long class tail, 899k cols), risk - (32 singleton classes, 30 descriptive diagnoses, 450K/EPIC structural NaN).

## Reference

@article{sturm2023multiomic,
  title={Multiomic neuropathology improves diagnostic accuracy in pediatric neuro-oncology},
  author={Sturm, Dominik and Capper, David and Andreiuolo, Felipe and Gessi, Marco and K{\"o}lsche, Christian and Reinhardt, Annekathrin and Sievers, Philipp and Wefers, Annika K and Ebrahimi, Azadeh and Suwala, Abigail K and others},
  journal={Nature Medicine},
  volume={29},
  number={4},
  pages={917--926},
  year={2023},
  doi={10.1038/s41591-023-02255-1}
}
