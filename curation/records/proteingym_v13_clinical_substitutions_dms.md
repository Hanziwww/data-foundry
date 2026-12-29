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

## Review

**Outcome:** added. Built a clean 102,057-variant, 111-feature (`9` categorical, `102` numeric) binary classification definition (`dms_score_bin`) grouped on 36 human clinical proteins with continuous `dms_score` strictly dropped (0 check errors, 0 unaccepted warnings, 0 task-probe flags, RF ROC AUC 0.633 vs linear 0.577); the AI recommends keeping in `2nd Tier` pending curator decisions on binary vs continuous regression framing and sequence-modality policy.

**Main points:** Keep binary `dms_score_bin` (`roc_auc`) or switch to continuous `dms_score` regression (`mean_group_pearsonr`) (issue 1), and accept tabular DMS features alongside zero-shot protein language models (issue 2)?

**Record judgment:** valid `TBD -> 2nd Tier`.

**Issues for the curator:**

1. **Keep binary `dms_score_bin` (`roc_auc`) or re-frame as continuous `dms_score` regression (`mean_group_pearsonr`)?**

   * **Problem:**
     - The raw table ships both continuous `dms_score` (assay means -8.21 to +2.78) and ProteinGym's per-assay binarized `dms_score_bin` (57.38% positive, per-assay rates 20.5%-85.0%)[^1].
     - Pooled binary `roc_auc` across unseen proteins (RF 0.633, LightGBM 0.624, 0 flags) is mildly penalized by cross-protein positive-rate variation (mean per-protein AUROC 0.646), while continuous `dms_score` under within-protein `mean_group_pearsonr` reaches +0.188 in untuned LightGBM[^2].
   * **Experiments:** Official protein-grouped probes (36 proteins, 0.0% cross-fold copies) confirm massive IID leakage (+0.227 gap) and clean multi-family signal with strong tree-vs-linear spread (+0.111 skill, SE 0.032):

     | Framing / Family | Metric | Score | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Binary `dms_score_bin`: Dummy | `roc_auc` | 0.500 | -- | 57.38% positive |
     | Binary `dms_score_bin`: Single feature | `roc_auc` | 0.607 | -- | `delta_kd_hydro` / `blosum62_score` |
     | Binary `dms_score_bin`: Linear | `roc_auc` | 0.577 | -- | +0.077 over dummy |
     | Binary `dms_score_bin`: LightGBM | `roc_auc` | 0.624 | +0.227 | Proves IID score is inflated by protein leakage |
     | Binary `dms_score_bin`: Random forest | `roc_auc` | 0.633 | -- | Best binary family; 0 flags; 100% > dummy |
     | Binary `dms_score_bin`: LightGBM (within-protein) | mean per-protein AUROC | 0.646 | -- | Only +0.042 above pooled LGBM |
     | Continuous `dms_score`: LightGBM | `mean_group_pearsonr` | +0.188 | -- | Alternative continuous DMS framing |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Binary `dms_score_bin` + `roc_auc` (implemented) | Ships binary classification (`No`/`Yes`) and strictly drops `dms_score` | Avoids cross-assay continuous scale chaos; zero probe flags; strong nonlinear tree-vs-linear spread (+0.111) | Binarized cutoffs discard fine-grained fitness ordering; per-assay positive rates vary 20.5%-85.0% |
     | B | Continuous `dms_score` + `mean_group_pearsonr` | Ships regression on `dms_score` and drops `dms_score_bin` | Preserves continuous fitness ordering and cancels assay scales via within-protein correlation | Raw `dms_score` MSE training suffers from cross-assay scale variance (same wrinkle as MaveDB) |

   * **Recommendation:** A, keeping binary `dms_score_bin` (`roc_auc`) where zero probe flags and strong nonlinear family spread already hold cleanly. **Decision:** A or B?

   **Notes for the AI:** on B, switch `target = "dms_score"`, `problem_type = "regression"`, drop `dms_score_bin`, declare `Metric.from_context("mean_group_pearsonr", inputs={"group": "gene_symbol"}, ...)` with `grouping.context = "all_rows"`, and re-run checks/probes.

   [^1]: **LEAK-10** (Must): strictly drop continuous `dms_score` when shipping `dms_score_bin` (and vice versa) because the binary target is thresholded directly from the continuous score.
   [^2]: **MET-18** and **BIO-MET** (Should): consider `mean_group_pearsonr` whenever cross-assay scale shifts dominate continuous multi-protein DMS targets.

2. **Keep tabular DMS descriptors despite zero-shot protein language model dominance on ProteinGym?**

   * **Problem:**
     - Zero-shot protein language models (such as ESM2, TranceptEVE, and VenusREM) operating directly on raw amino-acid sequences and MSAs dominate ProteinGym leaderboards far above tabular sequence-window descriptors (0.633 ROC AUC)[^1].
     - Seven of the 36 proteins also overlap `mavedb_human_multiassay_variants`[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` (implemented) | Ships the 36-protein human clinical ProteinGym benchmark for tabular-vs-pLM comparison | Largest clean human clinical DMS table (102k variants, 0 flags, strong tree vs linear spread) | Tabular descriptors omit MSA and sequence-native representations that pLMs exploit |
     | B | Retire for source modality | Moves record to `No` (`Wrong Domain / Source Modality`) | Enforces strict sequence-modality separation (`brca1_variant_effect_evo2` precedent) | Drops the primary clinical ProteinGym benchmark from BioGAPs |

   * **Recommendation:** A (keep in `2nd Tier` for BioGAPs portfolio completeness) unless sequence-modality policy excludes all tabular ProteinGym benchmarks. **Decision:** A or B?

   [^1]: **SEL-12** (Must): sequence-native problems where tabular features lag far behind sequence models require explicit curator sign-off (precedent: `brca1_variant_effect_evo2`).
   [^2]: **PROV-6** (Should): document overlap across sibling DMS repositories (`mavedb_human_multiassay_variants`).

## Reference

@inproceedings{notin2023proteingym,
  title={ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design},
  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and van Niekerk, Lood and Paul, Steffanie and Spinner, Han and Rollins, Nathan J and Shaw, Ada and Orenbuch, Rose and Weitzman, Ruben and Frazer, Jonathan and Dias, Mafalda and Franceschi, Dinko and Gal, Yarin and Marks, Debora S},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks},
  year={2023},
  doi={10.48550/arXiv.2312.01241}
}
