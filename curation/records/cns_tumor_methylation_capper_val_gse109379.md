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

## Review

**Outcome:** added. Prospective clinical validation cohort of Capper et al. (2018) (`GSE109379`) built under `datasets/_dev/biogaps/cns_tumor_methylation_capper_val_gse109379/dataset.py` with 1,069 unique CNS tumour patients, 42,383 Illumina 450K CpG probes, and 26 blinded pre-methylation WHO 2016 histopathological classes; the AI recommends shipping it as a multiclass neuropathology benchmark alongside its reference cohort.

**Main points:** Keep the rare-class floor at 3 samples with 3 rare classes accepted (issue 1), and accept the reduced 42,383-probe GEO deposit as published (issue 2)?

**Record judgment:** valid. Independent pre-methylation WHO 2016 histopathology from Supplementary Table 4 resolves the unsupervised-clustering concern cleanly (`who_entity == capper_who_mapped_entity` is 49.9% overall and 78.5% on non-ambiguous mappings), and two-family inside-fold probes confirm strong biological signal well above shuffled controls.

**Issues for the curator:**

1. **Keep the rare-class filter at 3 cases per WHO entity, or tighten to 5 or aggregate to WHO families?**

   * **Problem:**
     - Twenty-four of 50 raw WHO entities have only 1 or 2 patients (35 rows total) and cannot be stratified across 3-fold cross-validation[^1].
     - Three retained entities have 3 to 4 patients (`Medulloblastoma, NOS` = 4, `Choroid plexus carcinoma` = 3, `Paraganglioma` = 3), triggering the rare-class warning despite appearing in every fold[^2].
   * **Experiments:** Inside-training-fold top-500 variance probes across 3 folds (`log_loss`, lower is better; full-column scan found 0 missing/constant/out-of-bounds probes and 473 biologically strong lineage CpGs with ANOVA eta-squared >= 0.70):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 0.7844 (+/- 0.0252) | 3.5811 (+/- 0.0929) |
     | Regularized LightGBM | 0.9510 (+/- 0.0214) | 2.6926 (+/- 0.0922) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop entities with <3 cases and accept the 3-to-4-case warning (implemented) | retains 1,069/1,104 (96.8%) patients across 26 WHO entities | preserves every splittable clinical entity; zero empty folds | 3 rare entities hold 1 to 2 patients per test fold |
     | B | Drop entities with <5 cases | removes 3 more entities (10 rows), leaving 1,059 patients across 23 classes | eliminates the rare-class warning entirely | discards clinically valid rare CNS tumours |
     | C | Aggregate labels into coarser WHO tumour families | merges rare entities into parent families | higher counts per class | departs from entity-level clinical neuropathology reporting |

   * **Recommendation:** A, retaining 96.8% of prospective patients with zero empty folds. **Decision:** A, B, or C?

   [^1]: **TP-8** / **BIO-TP5**: classes with fewer than 3 samples cannot populate all 3 folds (`splits_class_missing` error) and must be dropped or merged transparently.
   [^2]: **TP-5** / **BIO-TP5**: rare classes of 3 to 4 samples raise a warning accepted when exact counts and multi-family signal above shuffled labels are verified.

2. **Ship the 42,383-probe GEO processed matrix as published, or rebuild all 450K probes from raw IDATs?**

   * **Problem:**
     - NCBI GEO `GSE109379_processed_data.txt.gz` ships 42,383 CpG probes rather than the full 485,577-probe Illumina 450K array[^3].
     - If this subset reflects Capper et al.'s reference-derived informative probe panel from GSE90496, standalone cross-validation operates on a pre-narrowed feature set[^4].
   * **Background:** Full-column scanning confirms zero leakage within GSE109379 itself (0.002% natural missingness, betas in `[0.00001, 0.99999]`, zero global z-scoring, and only 1 probe `cg27219662` with a 0.40 missingness gap across small classes).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship the 42,383-probe GEO deposit as published (implemented) | uses the exact deposited matrix with provenance documented | zero label leakage within GSE109379; compact 0.25 GiB table | narrower than the full 450K array |
     | B | Rebuild ~450K probes from raw GEO IDATs | requires downloading and processing 1,104 raw IDAT pairs | full-array parity with GSE90496 | heavy raw IDAT pipeline outside the BioGAPs Tier-A Parquet |

   * **Recommendation:** A, shipping the deposited matrix with explicit provenance disclosure. **Decision:** A or B?

   [^3]: **PROV-12**: upstream feature subsets in published deposits must be verified and documented transparently.
   [^4]: **LEAK-31**: feature selection must not read test labels; selection done on the disjoint reference cohort GSE90496 does not peek at GSE109379 labels.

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
