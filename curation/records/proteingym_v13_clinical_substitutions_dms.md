---
unique_name: proteingym_v13_clinical_substitutions_dms
name: ProteinGym v1.3 Human Clinical DMS Substitutions Benchmark (Notin et al., NeurIPS 2023)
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
- https://marks.hms.harvard.edu/proteingym/ProteinGym_v1.3/DMS_ProteinGym_substitutions.zip
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 102,057 experimental human missense DMS variants across 36 clinical proteins from ProteinGym v1.3; shipping standardized binary `dms_score_bin` (57.38% positive) solves the incompatible cross-assay continuous scale problem, while open `SEL-12` dominance of protein language models on ProteinGym keeps it 2nd Tier.
- Source: Notin et al., "ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design", NeurIPS 2023 Datasets & Benchmarks (v1.3, Marks Lab / OATML, CC BY 4.0); BioGAPs `SEQ_PROTEINGYM_CLINICAL_DMS` (`102,057` variants across `36` human clinical proteins/assays × `153` physicochemical/window/protein features + `9` metadata cols; TWO target cols: continuous `dms_score` [assay means `-8.21` to `+2.78`, SD `0.096` to `3.053`!] and binary `dms_score_bin` [`58,560` pos = `57.38%`, per-assay pos rate `0.205–0.850`]; `0%` NaN, `0` zero-var).
- Use case: predict whether a missense substitution in a human disease-associated protein preserves or disrupts protein fitness (`dms_score_bin`) to prioritize clinical VUS; fit approximate (tabular sequence-window descriptors omit MSA/evolutionary couplings used by pLMs). Collection `Samples: No Time Dimension`, `Entities: Recur` (`6,831` `gene_pos_key` sites across `36` proteins); type `Expanding Science Catalogue` (SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (group by `gene_symbol`/`uniprot_id`, `36` protein groups, so protein-constant `prot_*` features cannot fingerprint assay identity; open: position-blocked within-protein `gene_pos_key` for filling unmeasured sites of known proteins).
- Siblings and duplicates: **partial `PROV-6` overlap** with `mavedb_human_multiassay_variants` (shares ~7 human assays like BRCA1/CALM1/MSH2/PTEN/TPMT/UBE2I/VKORC1) and `brca1_variant_effect_evo2` (`No`, SEL-12); distinct from `proteingym_v13_indels_dms` (indels across 4 taxa, `PROV-7`). External collections: BioGAPs.
- Better data: ProteinGym v1.3 is the standard curated DMS compendium (217 assays total; BioGAPs selects the 36 human clinical assays).
- Papers and pages: Notin et al. 2023 (NeurIPS 2023, ProteinGym).
- Metric: `roc_auc` on `dms_score_bin` (ProteinGym binary clinical classification reports AUROC/MCC; `MET-5`/`MET-8`), OR `mean_group_pearsonr` (`MET-18`, cf. ProteinGym per-assay Spearman) if framed as regression on `dms_score`; inputs none for binary `dms_score_bin`.
- Risks for /add-dataset: (1) **BioGAPs registry task-type bug**: `biogaps_master_registry.csv` labels `primary_task_type = continuous_regression` while naming binary `primary_target_name = dms_score_bin`! Stage 2 ships `dms_score_bin` as **`Binary Classification`** and **drops `dms_score`** (`LEAK-10` direct target leak!), cleanly avoiding the `-8.21`..`+2.78` raw-scale chaos; (2) **Open `SEL-12` sequence-model check (`brca1_variant_effect_evo2` precedent)**: zero-shot pLMs (ESM2, TranceptEVE, VenusREM) dominate ProteinGym leaderboards — Stage 2 must document this honestly in `## Review` for human curators; (3) drop `variant_id`, `dms_id`, `uniprot_id`, `selection_type` (assay metadata), `wt_aa`, `mut_aa`, `gene_pos_key`, `aa_pos` (duplicate of `aa_pos_num`), and audit `prot_*` protein-level constants under `gene_symbol` grouping; (4) `PROV-6` overlap with `mavedb_human_multiassay_variants`; CC BY 4.0.
- Priority: gap 0, use case + (clinical variant-effect classification), source + (NeurIPS 2023 ProteinGym CC BY 4.0), shape + (102,057 variants, 36 protein groups, 153 features), risk - (open SEL-12 pLM dominance, registry task-type bug, MaveDB overlap) -> 2nd Tier priority 2.

## Reference

@inproceedings{notin2023proteingym,
  title={ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design},
  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and van Niekerk, Lood and Paul, Steffanie and Spinner, Han and Rollins, Nathan J and Shaw, Ada and Orenbuch, Rose and Weitzman, Ruben and Frazer, Jonathan and Dias, Mafalda and Franceschi, Dinko and Gal, Yarin and Marks, Debora S},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks},
  year={2023},
  doi={10.48550/arXiv.2312.01241}
}
