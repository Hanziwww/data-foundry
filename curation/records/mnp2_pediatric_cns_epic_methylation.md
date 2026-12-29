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

## Review

**Outcome:** added. Prospective pediatric neuro-oncology MNP 2.0 cohort (`GSE215240`, Sturm et al. 2023) built under `datasets/_dev/biogaps/mnp2_pediatric_cns_epic_methylation/dataset.py` with 1,010 unique pediatric patients, 898,918 EPIC v1/450K probes, and 41 blinded reference neuropathology WHO entities; the AI recommends shipping it after curator decision on platform-driven missingness across EPIC-only probes.

**Main points:** Confirm dropping 30 unresolved `Descriptive diagnosis` rows and 38 ultra-rare WHO entities (<3 cases) (issue 1), and decide whether to keep all 898,918 probes with 9.33% 450K/EPIC structural NaN or restrict to the shared 450K/EPIC intersection (issue 2)?

**Record judgment:** valid. Blinded prospective pediatric neuropathology labels resolve the unsupervised-clustering concern cleanly and two-family inside-fold probes beat shuffled labels substantially, but pooling 875 EPIC v1 and 135 450K arrays creates structural missingness gaps up to 0.4286 across 446,465 EPIC-only probes.

**Issues for the curator:**

1. **Confirm dropping 30 unresolved `Descriptive diagnosis` rows and 38 ultra-rare WHO entities (<3 cases, 44 rows)?**

   * **Problem:**
     - Thirty specimens carry the literal non-definitive histology label `Descriptive diagnosis` without a settled WHO entity[^1].
     - Thirty-eight of 79 definitive WHO entities have only 1 or 2 patients (44 rows) and cannot be stratified across 3-fold cross-validation, while 8 retained entities have 3 to 4 patients[^2].
   * **Experiments:** Inside-training-fold top-500 variance probes across 3 folds (`log_loss`, lower is better; full-column scan across 898,918 probes verified 0 all-NaN, 0 constant, 0 out-of-beta, 0 global z-scoring, and 22,203 strong lineage CpGs with ANOVA eta-squared >= 0.70):

     | Model family | Real log loss | Shuffled log loss |
     |---|---|---|
     | Regularized Logistic Regression | 1.2858 (+/- 0.0224) | 4.0667 (+/- 0.0702) |
     | Regularized LightGBM | 1.1994 (+/- 0.0166) | 3.0043 (+/- 0.0205) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop 30 descriptive diagnoses and 38 entities (<3 cases), accepting 8 rare classes (implemented) | retains 1,010/1,054 (95.8%) definitive pediatric tumours across 41 WHO entities | removes non-labels; zero empty folds; strong two-family signal | 8 rare entities hold 1 to 2 patients per test fold |
     | B | Tighten rare-class cutoff to >=5 cases | drops 8 more entities (27 rows), leaving 983 patients across 33 classes | removes the rare-class warning | discards clinically distinct pediatric entities (e.g., CNS Ewing, Astroblastoma, SEGA) |

   * **Recommendation:** A, retaining 95.8% of definitively diagnosed pediatric patients with zero empty folds. **Decision:** A or B?

   [^1]: **CLEAN-15** / **USE-1**: unresolved non-definitive diagnosis strings carry no valid ground-truth target entity and are dropped cleanly.
   [^2]: **TP-8** / **BIO-TP5**: entities with <3 cases cause empty 3-fold splits; the 8 entities with 3 to 4 cases are accepted with exact counts and two-family skill verified.

2. **Keep all 898,918 union probes (preserving 9.33% structural 450K/EPIC missingness), or restrict to the ~452k shared 450K/EPIC probes or the 875 EPIC-v1-only patients?**

   * **Problem:**
     - Full-column scanning revealed 446,465 EPIC-only probes (nearly half the matrix) with class-conditional missingness gaps >= 0.15 (up to 0.4286) because those probes are 100% missing on the 135 450K arrays and 450K share varies across tumour subtypes[^3].
     - Missingness-aware models can infer `array_version` from EPIC-only NaNs even though `array_version` is dropped from features[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 898,918 union probes with natural 9.33% NaN (implemented) | preserves all deposited EPIC v1 + 450K probes and all 1,010 patients | zero width-based pruning; keeps full pediatric cohort and EPIC v1 density | 446,465 probes expose array-version missingness gaps up to 0.43 across subtypes |
     | B | Restrict to the ~452k probes shared by both 450K and EPIC v1 | drops EPIC-only probes absent on 450K arrays | eliminates platform-driven missingness shortcuts while keeping all 1,010 patients | discards half of EPIC v1 probe coverage |
     | C | Restrict rows to the 875 EPIC v1 patients only | keeps all ~860k EPIC v1 probes on one uniform array generation | eliminates platform shift and structural missingness simultaneously | drops 135/1,010 (13.4%) pediatric patients |

   * **Recommendation:** B or C if the curator prefers zero platform-missingness shortcuts, otherwise A with explicit disclosure. **Decision:** A, B, or C?

   [^3]: **LEAK-13** / **BIO-CC**: platform-specific unmeasured probe blocks create class-conditional missingness whenever array platform mix differs across diagnostic entities.
   [^4]: **CLEAN-2** / **CLEAN-22**: natural platform NaNs remain un-imputed and full deposited probe width is retained unless the curator chooses cross-platform harmonization.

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
