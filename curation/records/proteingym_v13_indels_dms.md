---
unique_name: proteingym_v13_indels_dms
name: ProteinGym v1.3 Multi-Taxon Protein Indel DMS Benchmark (Notin et al., NeurIPS 2023)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Expanding Science Catalogue
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.48550/arXiv.2312.01241
- https://proteingym.org/
- https://marks.hms.harvard.edu/proteingym/ProteinGym_v1.3/DMS_ProteinGym_indels.zip
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 32,447 experimental protein insertion/deletion (indel) DMS variants across 66 assays (64 unique proteins across Human, Eukaryote, Prokaryote, Virus) from ProteinGym v1.3; shipping binary `dms_score_bin` (38.29% pos) fixes the cross-assay scale mismatch and registry task-type bug, with open `SEL-12` comparison against pLMs keeping it 2nd Tier.
- Source: Notin et al., ProteinGym v1.3 Indels (NeurIPS 2023, Marks Lab / OATML, CC BY 4.0); BioGAPs `SEQ_PROTEINGYM_INDELS_DMS` (`32,447` indel variants × `75` indel-segment/flank/global-composition features + `7` metadata cols; `66` `dms_id` assays across `64` unique `uniprot_id` proteins and `4` taxa [Eukaryote 9,358, Prokaryote 8,429, Virus 7,716, Human 6,944]; continuous `dms_score` [assay means `-4.64` to `+0.37`, SD `0.002` to `3.411`!] and binary `dms_score_bin` [`12,423` pos = `38.29%`, per-assay pos rate `0.066–0.802`]; `0%` NaN, `0` zero-var).
- Use case: predict whether an in-frame insertion or deletion preserves protein function/stability in protein engineering and variant interpretation; fit approximate (tabular segment/flank descriptors omit 3D structure & MSA). Collection `Samples: No Time Dimension`, `Entities: Recur` (`5,036` sites across `64` proteins); type `Expanding Science Catalogue` (SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (group by `uniprot_id` [`64` groups, NOT `dms_id` since 2 proteins have 2 assays each!], preventing protein-level memorization).
- Siblings and duplicates: distinct indel benchmark from `proteingym_v13_clinical_substitutions_dms` (substitutions only, `PROV-7`). External collections: BioGAPs (`SEQ_PROTEINGYM_INDELS_DMS`).
- Better data: ProteinGym v1.3 Indels is the standard public indel DMS benchmark.
- Papers and pages: Notin et al. 2023 (NeurIPS 2023, ProteinGym).
- Metric: `roc_auc` on `dms_score_bin` (`MET-5`/`MET-8`), noting `mean_group_pearsonr` (`MET-18`) if framed as continuous regression on `dms_score`; inputs none.
- Risks for /add-dataset: (1) **BioGAPs registry task-type bug**: `biogaps_master_registry.csv` labels `continuous_regression` for binary `dms_score_bin` -> ship `dms_score_bin` as **`Binary Classification`** and drop `dms_score` (`LEAK-10`); (2) **Group by `uniprot_id` (64 proteins)**, NOT `dms_id` (66 assays, `LEAK-17`); drop `variant_id`, `dms_id`, `gene_symbol`, `gene_pos_key`, `selection_type` (assay metadata), and evaluate whether `taxon` is legitimate or proxy; (3) **Open `SEL-12` sequence-model check** against zero-shot pLMs (Tranception, PoET, ESM) on ProteinGym Indels; CC BY 4.0.
- Priority: gap 0, use case + (protein indel fitness classification), source + (NeurIPS 2023 ProteinGym CC BY 4.0), shape + (32,447 indels, 64 protein groups, 75 features), risk - (open SEL-12 pLM check, registry task-type bug, mixed taxa/assay types) -> 2nd Tier priority 2.

## Reference

@inproceedings{notin2023proteingym,
  title={ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design},
  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and others},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks},
  year={2023},
  doi={10.48550/arXiv.2312.01241}
}
