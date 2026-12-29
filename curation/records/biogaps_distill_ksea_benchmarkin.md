---
unique_name: biogaps_distill_ksea_benchmarkin
name: 'BioGAPs Distillation Teacher: KSEA Kinase Activity & benchmarKIN Phosphoproteomics Perturbation Gold Standards'
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2017'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://zenodo.org/records/14824013
- https://doi.org/10.5281/zenodo.14824013
- https://doi.org/10.1186/s12859-017-1511-2
- https://doi.org/10.1038/s41587-020-0445-z
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: isolated BioGAPs KSEA distillation module (`SEL-5` excludes predicting analytical `ksea_*` enrichment z-scores), while the independent experimental kinase-perturbation gold standard (`is_perturbed_kinase`: `109/5,571` Hernandez; `11,830` Hijazi) sits in relational multi-table form across only `94`/`118` phosphoproteomics conditions × `34k`/`12k` phosphosites + `54,829` kinase-substrate edges (`Needs extensive data wrangling`).
- Source: benchmarKIN (Müller-Dott et al., Zenodo `14824013`, doi 10.5281/zenodo.14824013, CC BY 4.0) aggregating Hernandez-Armenta et al., BMC Bioinformatics 18:106 (2017; doi 10.1186/s12859-017-1511-2) and Hijazi et al., Nature Biotechnology 38:493-502 (2020; doi 10.1038/s41587-020-0445-z) + OmniPath enzyme-substrate network; BioGAPs `DISTILLATION/KSEA_BENCHMARKIN` (`ksea_hernandez_perturbation_eval.parquet`: `5,571` condition×kinase pairs [`94` conditions × `166` kinases, `109` perturbed = `1.96%`]; `ksea_hijazi_tyrosine_perturbation_eval.parquet`: `11,830` pairs [`118` conditions]; raw phosphosite matrices `94 × 34,654` & `118 × 12,802`; `ksea_substrate_libraries.parquet`: `54,829` edges).
- Use case: infer which protein kinases were pharmacologically/genetically perturbed from global phosphoproteomics log2-fold-change profiles and curated kinase-substrate biology (`USE-1`, `BIO-DISTILL`); fit approximate (relational bipartite condition × kinase graph structure; teacher `ksea_*` columns cannot serve as inputs or targets under Anti-Circularity Rule 1 & `SEL-5`). Collection `Samples: No Time Dimension`, `Entities: Recur` (`94`/`118` conditions and `166` kinases recur); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (condition-blocked `condition_id` or study-blocked `pmid` [`24` PMIDs] or kinase-blocked `kinase`; note cell-line transfer `HL-60 -> MCF-7` in Hijazi).
- Siblings and duplicates: strictly isolated under BioGAPs `DISTILLATION` Rules 1–5; no overlapping phosphoproteomics kinase-perturbation record in Data Foundry. External collections: BioGAPs (`KSEA_BENCHMARKIN`).
- Better data: benchmarKIN Zenodo 14824013 is the canonical open benchmark for kinase-activity inference.
- Papers and pages: Hernandez-Armenta et al. 2017 (BMC Bioinform); Hijazi et al. 2020 (Nat Biotechnol); Müller-Dott et al. (saezlab/benchmarKIN).
- Metric: `roc_auc` or `average_precision` on `is_perturbed_kinase` (benchmarKIN evaluates AUROC/AUPRC per condition; `MET-5`/`MET-9`); inputs none (or `condition_id` group for within-condition ranking).
- Risks for /add-dataset: (1) **STRICT ANTI-CIRCULARITY (`BIO-DISTILL`, `SEL-5`)**: in `ksea_hernandez_perturbation_eval.parquet`, ALL 7 continuous predictors (`ksea_zscore`, `ksea_mean`, `ksea_median`, `ksea_wilcox_z`, `ksea_ulm_t`, `ksea_zscore_omnipath`, `ksea_ulm_t_omnipath`) are isolated teacher scores -> dropping them leaves only `n_substrates_*` & `substrate_sd_log2fc` unless raw phosphosite matrices (`94 × 34,654`) are joined with `ksea_substrate_libraries.parquet` (heavy relational/graph engineering -> preserved separately as a non-standard relational benchmark rather than forced into a leaky teacher-score table!); (2) `cell_line` and `drug` columns are empty strings `''` in Hernandez parquet; (3) only `94`/`118` independent experimental conditions; open CC BY 4.0.
- Priority: gap 0, use case + (kinase perturbation inference), source + (Zenodo 14824013 CC BY 4.0), shape 0 (94/118 conditions, relational graph join required once teacher scores removed), risk - (strict teacher-score exclusion leaves heavy multi-table graph wrangling) -> 2nd Tier priority 1.

## Reference

@article{hernandez2017benchmarking,
  title={Benchmarking substrate-based kinase activity inference using phosphoproteomic data},
  author={Hernandez-Armenta, Claudia and Ochoa, David and Gon{\c{c}}alves, Emanuel and Saez-Rodriguez, Julio and Beltrao, Pedro},
  journal={BMC Bioinformatics},
  volume={18},
  pages={106},
  year={2017},
  doi={10.1186/s12859-017-1511-2}
}
