---
unique_name: msk_chord_2024_somatic_cancer_type
name: MSK-CHORD Clinical-Genomic Pan-Cancer Targeted Sequencing Cohort (Jee et al., Nature 2024)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Random (IID)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: 2014-2022
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41586-024-08167-5
- https://www.cbioportal.org/study/summary?id=msk_chord_2024
- https://datahub.assets.cbioportal.org/msk_chord_2024.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 24,950 MSK-IMPACT patients across 5 major cancer families (Lung, Gastrointestinal, Breast, Prostate, Pancreas; including newer IMPACT505), downgraded to 2nd Tier due to 52% patient overlap (`13,015`) with broader 15-class `msk_met_2021_somatic_cancer_type` (`PROV-6`) and strong panel-era missingness shift (`seq_assay_id` vs cancer mix).
- Source: Jee et al., "Automated real-world data integration improves cancer outcome prediction", Nature 636:728-736 (2024; doi 10.1038/s41586-024-08167-5; cBioPortal `msk_chord_2024`, Open Academic Terms); BioGAPs `D1_MSK_CHORD_2024` (`24,950` unique patients × `1,515` features [`296` all-NaN + `203` zero-var cols], 5-class `harmonized_cancer_family` [min `3,096` Pancreas, max `7,769` Lung], `37.77%` NaN).
- Use case: somatic-panel tissue-of-origin classification across the 5 highest-prevalence solid tumor families (`USE-1`); fit approximate (5-family subset of known primaries at MSK). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center MSK, 1 tumor/patient); note `seq_assay_id` spans 5 assays (`IMPACT468`: 12,848; `IMPACT505`: 7,118; `IMPACT410`: 3,965; `IMPACT341`: 1,017; `IMPACT-HEME-400`: 2).
- Siblings and duplicates: **heavy `PROV-6` cross-release overlap** with `msk_met_2021_somatic_cancer_type` (`13,015` shared patients, 15 families) and `msk_impact_2017_somatic_cancer_type` (`4,261` shared patients, 19 families). Curator decides which MSK release ships (recommend `msk_met_2021` for 15-family breadth; `msk_chord_2024` adds `IMPACT505` and clinical NLP endpoints outside D1). External collections: BioGAPs.
- Better data: `msk_met_2021_somatic_cancer_type` covers 15 cancer families at comparable N (`25,775`).
- Papers and pages: Jee et al. 2024 (Nature, PMID 39506116).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) **Strong `Class-dependent Recording` panel-era missingness shortcut (`LEAK-13`)**: Breast share drops from `31.3%` in `IMPACT341` to `14.9%` in `IMPACT505`, while Pancreas jumps from `3.2%` to `15.4%` (`IMPACT-HEME-400` n=2 is 100% Prostate!) — because genes added in `IMPACT468`/`505` are NaN in `IMPACT341`/`410`, missingness pattern directly fingerprints panel era! Must drop `seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, `cancer_type`, IDs, `296` all-NaN and `203` zero-var cols, and quantify panel-missingness shortcut in Stage 2 probes; (2) `PROV-6` overlap with `msk_met_2021`.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (5-class subset, approx), source + (Nature 2024), shape + (24,950 patients), risk - (52% patient overlap with MSK-MET 2021, strong panel-era missingness confounding) -> 2nd Tier priority 2.

## Reference

@article{jee2024automated,
  title={Automated real-world data integration improves cancer outcome prediction},
  author={Jee, Justin and Fong, Christopher and Pichotta, Karl and Tran, Thinh Ngoc and Luthra, Anisha and Waters, Michele and Fu, Chenlian and Altoe, Mirella and Liu, Si-Yang and Maron, Steven B and Ahmed, Mehnaj and Kim, Susie and Park, Wungki and Chatila, Walid and Boe, Lior and Ho, George and Weiss, Jeremy and Zehir, Ahmet and Berger, Michael F and Solit, David B and Shah, Sohrab P and Schultz, Nikolaus and Riely, Gregory J},
  journal={Nature},
  volume={636},
  pages={728--736},
  year={2024},
  doi={10.1038/s41586-024-08167-5}
}
