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

## Review

**Outcome:** added. Built a 32,447-variant, 75-feature binary indel DMS definition (`dms_score_bin`) grouped on 64 unique proteins (`uniprot_id`, 0 check errors, 0 unaccepted warnings, 0.0% cross-fold copies), but cross-protein positive-rate shifts compress pooled binary ROC AUC to 0.576 whereas within-protein AUROC is 0.711 and continuous `mean_group_pearsonr` reaches +0.429; the AI recommends considering a switch to continuous `dms_score` (`mean_group_pearsonr`) or keeping in `2nd Tier`.

**Main points:** Switch from pooled binary `dms_score_bin` (0.576 pooled ROC AUC) to continuous `dms_score` regression under `mean_group_pearsonr` (+0.429 correlation) (issue 1), and confirm dropping `taxon` plus sequence-modality status (issue 2)?

**Record judgment:** valid `TBD -> 2nd Tier`.

**Issues for the curator:**

1. **Keep binary `dms_score_bin` (`roc_auc`, 0.576 pooled) or switch to continuous `dms_score` (`mean_group_pearsonr`, +0.429)?**

   * **Problem:**
     - Per-assay binary positive rates vary widely across the 64 proteins (6.6% to 80.2%), and 21 protein-constant wild-type composition features shift predicted base rates across unseen proteins.
     - Pooling binary predictions across unseen test proteins compresses ROC AUC down to 0.576 (LightGBM, `no_spread` flag), even though the same model achieves 0.711 mean per-protein AUROC (0.721 without protein constants) and +0.429 `mean_group_pearsonr` on continuous `dms_score`[^1][^2].
     - Random IID splits inflate binary ROC AUC by +0.358 (0.930 IID vs 0.572 grouped), proving strict `uniprot_id` protein blocking is non-negotiable[^3].
   * **Experiments:** Official protein-grouped probes (`uniprot_id`, 64 proteins across 66 assays, 0.0% cross-fold exact copies) and companion within-protein measurements show the sharp contrast between pooled binary AUROC and within-protein ranking:

     | Framing / Family | Metric | Score | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Binary `dms_score_bin`: Dummy | `roc_auc` | 0.500 | -- | 38.29% positive |
     | Binary `dms_score_bin`: Single feature | `roc_auc` | 0.479 | -- | Worse than chance pooled across proteins |
     | Binary `dms_score_bin`: Linear | `roc_auc` | 0.510 | -- | High cross-protein variance (SD 0.074) |
     | Binary `dms_score_bin`: Random forest | `roc_auc` | 0.564 | -- | Beats dummy |
     | Binary `dms_score_bin`: LightGBM | `roc_auc` | 0.576 | +0.358 | Beats dummy on 100% of splits (`no_spread`) |
     | Binary `dms_score_bin`: LightGBM (within-protein) | mean per-protein AUROC | 0.711 | -- | Jumps to 0.721 when `wt_aa_frac_*`/`wt_seq_len` dropped |
     | Continuous `dms_score`: LightGBM | `mean_group_pearsonr` | +0.429 | -- | Strong cross-protein indel ranking signal |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Binary `dms_score_bin` + `roc_auc` (implemented) | Ships binary classification (`No`/`Yes`) and drops `dms_score` | Matches the BioGAPs primary target name and fixes the registry task-type bug; 100% win rate over dummy | Cross-protein base-rate shifts collapse pooled ROC AUC from 0.711 within-protein to 0.576 pooled (`no_spread`) |
     | B | Continuous `dms_score` + `mean_group_pearsonr` | Ships regression on continuous `dms_score` scored by mean within-protein Pearson correlation | Cancels cross-protein base-rate and scale shifts, recovering strong +0.429 cross-protein signal | Changes `problem_type` to regression; requires `context="all_rows"` and `groups_test_groups_few` acceptance |

   * **Recommendation:** B (switching to continuous `dms_score` with `mean_group_pearsonr`) for much stronger within-protein signal (+0.429 vs 0.576 pooled binary AUROC), or A if strict parity with `proteingym_v13_clinical_substitutions_dms` binary framing is preferred. **Decision:** A or B?

   **Notes for the AI:** on B, set `target = "dms_score"`, `problem_type = "regression"`, drop `dms_score_bin`, declare `Metric.from_context("mean_group_pearsonr", inputs={"group": "uniprot_id"}, ...)` with `grouping.context = "all_rows"`, update the curation record `problem_type` to `Regression`, and re-run `dataset check` and probes.

   [^1]: **MET-18** and **BIO-MET** (Should): use within-group ranking (`mean_group_pearsonr`) when cross-protein assay scales and cutoffs confound pooled cross-protein comparisons.
   [^2]: **TP-3** (Should): untuned `no_spread` on pooled binary ROC AUC reflects cross-protein threshold noise rather than absence of biological signal (0.711 within-protein AUROC).
   [^3]: **LEAK-17** (Must): grouping on `uniprot_id` (64 proteins) rather than `dms_id` (66 assays) blocks both dual-assay proteins (`CAPSD_AAV2S`, `S22A1_HUMAN`) and eliminates +0.358 IID leakage.

2. **Keep `taxon` dropped and accept tabular indel descriptors alongside zero-shot protein language models?**

   * **Problem:**
     - `taxon` (4 broad domains: Eukaryote 47.2%, Prokaryote 37.4%, Human 34.7%, Virus 31.6% positive) is dropped so models rely purely on sequence/biophysical indel features rather than domain-level assay composition.
     - Zero-shot sequence/MSA protein language models (Tranception, PoET, ESM) remain an open modality benchmark comparison on ProteinGym Indels[^1].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` without `taxon` (implemented) | Ships 75 pure indel sequence/flank/composition features across 64 proteins | Pure biophysical indel predictors without broad taxonomic assay-rate shortcuts | Tabular descriptors omit 3D structure and MSA features; drops known organism domain |
     | B | Add `taxon` as a categorical feature | Retains the 4-level `taxon` column | Available at prediction time for any known protein | Can shift pooled binary base rates by assay domain mix |
     | C | Retire for source modality | Moves record to `No` (`Wrong Domain / Source Modality`) | Strictly separates sequence-native DMS tasks from tabular benchmarks | Removes the only multi-taxon indel DMS dataset from BioGAPs |

   * **Recommendation:** A (keep in `2nd Tier`, especially if combined with continuous `mean_group_pearsonr` under issue 1). **Decision:** A, B, or C?

   **Notes for the AI:** on B, remove `"taxon"` from `LEAK_AND_METADATA_DROP`, add `categorical=["taxon"]` in `_feature_types`, and re-run checks/probes.

   [^1]: **SEL-12** (Must): document sequence-native model alternatives on ProteinGym DMS benchmarks (`brca1_variant_effect_evo2` precedent).

## Reference

@inproceedings{notin2023proteingym,
  title={ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design},
  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and others},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks},
  year={2023},
  doi={10.48550/arXiv.2312.01241}
}
