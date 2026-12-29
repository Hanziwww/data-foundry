---
unique_name: cns_tumor_methylation_capper_val_gse109379
name: Capper 2018 Prospective Clinical Validation CNS Tumour Methylation Cohort (GSE109379)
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
year: '2018'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/nature26000
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE109379
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: prospective diagnostic validation cohort of Capper et al. 2018 *Nature* (`n = 1,104` FFPE/frozen CNS tumours x `42,383` 450K probes) carrying **pre-methylation blinded WHO 2016 pathological diagnoses** from Supplementary Table 4 — cleanly resolving `SEL-4`.
- Source: Capper, Jones, Sill et al., "DNA methylation-based classification of central nervous system tumours", *Nature* 555(7697):469-474 (2018), https://doi.org/10.1038/nature26000 (PMID 29539639); GEO GSE109379 ("[validation set]", sub-series of GSE109381, submitted 2018-01-18, DKFZ). BioGAPs `ME1_GSE109379` parses `GSE109379_processed_data.txt.gz` joined to `capper2018_suppl_table4.xlsx` (`1,104` samples [`1,094` FFPE / `10` frozen, all 450K] x `42,383` float32 beta probes in `[1.1e-5, 0.99999]`, `0.245 GiB`, `0.002%` NaN, `0` all-NaN, `0` zero-variance, SHA-256 `cb64ec728544...`).
- Use case: a neuropathologist classifies a prospective clinical CNS tumour specimen from its 450K methylation profile; crucially, BioGAPs's `who_entity` (`50` classes, `0` control tissue) is sourced from *pre-methylation* WHO 2016 histopathology (Capper Sup Table 4) rather than methylation clusters (`SEL-4` resolved: measured `who_entity == capper_who_mapped_entity` is only `49.9%` overall and `78.5%` on the 702 non-ambiguous rows, reflecting genuine ~12-21% clinical discordance between histology and methylation!). Fit direct (`USE-1`). Collection: prospective clinical routine cases accrued over time without per-sample dates in GEO (`Samples: Over Time`, `Time: Lost`), one sample per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) because later diagnostic patients are the target `[CLI.meets]` and no date or hospital center column is released `[CLI.dated]`. Also serves as the canonical prospective external validation cohort for `cns_tumor_methylation_classification` (GSE90496).
- Siblings and duplicates: `cns_tumor_methylation_classification` (GSE90496, Capper 2018 reference set of 2,801 patients, sibling sub-series of GSE109381 — disjoint patients, `PROV-4` not duplicate); `mnp2_pediatric_cns_epic_methylation` (GSE215240), `cns_tumor_methylation_charite_epic` (GSE289137), `cns_tumor_methylation_antwerp_epicv2` (GSE325845).
- Better data: `cns_tumor_methylation_classification` (GSE90496) has `2,801` patients and full `428,799` probes, but GSE109379 has cleaner pre-methylation prospective histopathology labels.
- Papers and pages: Capper et al. 2018 (above); GEO GSE109379.
- Metric: paper reports misclassification error, multiclass AUC, and multiclass Brier score side by side -> fallback `log_loss` (`MET-5`, `MET-8`, `MET-11`, `BIO-MET`).
- Risks for /add-dataset: (1) **Reduced `42,383`-probe GEO deposit (`PROV-12`/`LEAK-31`)**: `GSE109379_processed_data.txt.gz` contains only `42,383` CpG probes (vs `428,799` in GSE90496); verify whether these are Capper's pre-filtered informative probes (a pre-selection done on GSE90496 reference, acceptable for external transfer from GSE90496 but must be documented as an upstream feature subset on standalone CV); (2) **Severe `TP-8`/`BIO-TP5` long-tail**: across `50` WHO classes (min=1, median=3.0, max=300), `13` are singletons, `24 < 3`, `27 < 5`, and `35 < 10` -> Stage 2 requires `n >= 3` thresholding or WHO-family aggregation; (3) `402` rows carry `is_ambiguous_mapping = True` (relevant only when mapping to Capper classes, not to `who_entity`); (4) `42,383` cols -> `BIO-WIDE` protocol.
- Priority: gap + (multiclass thin), use case + (true prospective pre-methylation WHO labels), source + (*Nature*, GEO), shape 0 (`1,104` rows, 24 classes < 3), risk 0 (GEO 42k probe subset, long class tail).

## Reference

@article{capper2018dna,
  title={DNA methylation-based classification of central nervous system tumours},
  author={Capper, David and Jones, David T W and Sill, Martin and Hovestadt, Volker and Schrimpf, Daniel and Sturm, Dominik and Koelsche, Christian and Sahm, Felix and Chavez, Lukas and Reuss, David E and others},
  journal={Nature},
  volume={555},
  number={7697},
  pages={469--474},
  year={2018},
  doi={10.1038/nature26000}
}
