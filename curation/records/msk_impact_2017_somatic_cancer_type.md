---
unique_name: msk_impact_2017_somatic_cancer_type
name: MSK-IMPACT Clinical Sequencing Pan-Cancer Cohort (Zehir et al., Nat Med 2017)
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
- Many class
collections:
- BioGAPs
original_source: Other
year: '2017'
collection_period: 2014-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nm.4333
- https://www.cbioportal.org/study/summary?id=msk_impact_2017
- https://datahub.assets.cbioportal.org/msk_impact_2017.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 10,117 MSK-IMPACT patients across 19 harmonized cancer families (min class 18 Thymus) on IMPACT341/410, downgraded to 2nd Tier because 73% of its patients (`7,382`) are superseded inside the newer, 2.5× larger `msk_met_2021_somatic_cancer_type` (`PROV-6`).
- Source: Zehir et al., "Mutational landscape of metastatic cancer revealed from prospective clinical sequencing of 10,000 patients", Nature Medicine 23(6):703-713 (2017; doi 10.1038/nm.4333; cBioPortal `msk_impact_2017`, Open Academic Terms); BioGAPs `D1_MSK_IMPACT_2017` (`10,117` unique patients × `1,515` union-panel features [`681` all-NaN + `2` zero-var cols -> ~832 active features], 19-class `harmonized_cancer_family` [min `18` Thymus, max `1,644` Lung], `47.32%` NaN across union).
- Use case: targeted-panel tissue-of-origin classification across 19 cancer families (`USE-1`); fit approximate (`Selection Bias`, tertiary cancer center known primaries). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center MSK, 1 tumor/patient); 2 panel versions (`IMPACT410`: 7,461, `IMPACT341`: 2,656).
- Siblings and duplicates: **73% patient overlap (`7,382`) with `msk_met_2021_somatic_cancer_type`** and `4,261` with `msk_chord_2024_somatic_cancer_type` (`PROV-6` earlier release of the same MSK-IMPACT program, though retaining 4 extra rare families like Thymus/Adrenal absent from MSK-MET 2021). External collections: BioGAPs.
- Better data: `msk_met_2021_somatic_cancer_type` (`n=25,775`, newer IMPACT468, larger per-class counts).
- Papers and pages: Zehir et al. 2017 (Nat Med, PMID 28481359).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) `PROV-6` heavy patient overlap with MSK-MET 2021; (2) `681` union-padding all-NaN cols + `2` zero-var cols to drop (`CLEAN-5`); (3) panel-version missingness shift (`IMPACT341` vs `IMPACT410`: Breast `15.8%` vs `11.0%`, Gynecologic `8.6%` vs `4.7%` -> `Class-dependent Recording`, drop `seq_assay_id`/`gene_panel`/`dna_panel_genes_measured`/`cancer_type`/IDs); (4) smallest class `Thymus` n=18 (`6`/fold in 3-fold CV, clears `BIO-TP5` `>=15`).
- Priority: gap + (`Multiclass Classification` thin), use case 0 (approx), source + (Nat Med 2017), shape + (10,117 patients, 19 classes), risk - (73% overlap with newer MSK-MET 2021, 681 all-NaN cols, panel shift) -> 2nd Tier priority 2.

## Reference

@article{zehir2017mutational,
  title={Mutational landscape of metastatic cancer revealed from prospective clinical sequencing of 10,000 patients},
  author={Zehir, Ahmet and Benayed, Ryma and Shah, Ronak H and Syed, Aijazuddin and Middha, Sumit and Kim, Hyunjae R and Srinivasan, Preethi and Gao, Jianjiong and Chakravarty, Debyani and Devlin, Sean M and others},
  journal={Nature Medicine},
  volume={23},
  number={6},
  pages={703--713},
  year={2017},
  doi={10.1038/nm.4333}
}
