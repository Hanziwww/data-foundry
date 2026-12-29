---
unique_name: igvf_gersbach_mhc_crispri_e2g
name: IGVF Gersbach Lab 3-Lineage chr6 MHC Locus CRISPRi Perturb-seq Screen (K562, WTC11, WTC11-NSC)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2025'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://data.igvf.org/analysis-sets/IGVFDS7132YVKO/
- https://api.data.igvf.org/tabular-files/IGVFFI4093WUVB/
- https://api.data.igvf.org/tabular-files/IGVFFI9490RJAU/
- https://api.data.igvf.org/tabular-files/IGVFFI4766SRSA/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 57,343 CRISPRi enhancer-gene pairs (272 positives, 0.47%) across 3 cell lineages (K562, WTC11, WTC11 Neural Stem Cells), but confined to a single genomic locus (chr6 MHC region: 581 elements × 70 genes), preventing disjoint locus-blocked within-cohort CV.
- Source: IGVF Consortium, Gersbach Lab (Duke University, 2025, CC BY 4.0; IGVF accessions `IGVFDS7132YVKO` / tabular files `IGVFFI4093WUVB`, `IGVFFI9490RJAU`, `IGVFFI4766SRSA`); BioGAPs `CH1_IGVF_GERSBACH_MHC_MULTICELL` (`57,343` rows × `35` epigenomic/ABC/rE2G features + `13` metadata + binary `label`, `272` positives = `0.47%` [`K562`: 33/18,097 = 0.18%; `WTC11`: 136/18,774 = 0.72%; `WTC11_NSC`: 103/20,472 = 0.50%], `33.62%` overall NaN / `47.07%` max col NaN, `1` chromosome [`chr6`], `70` genes, `581` elements).
- Use case: predict cell-type-specific enhancer-gene regulatory links at the immune-disease-critical chr6 MHC locus; fit approximate (single dense MHC locus with extreme `0.47%` positive rate; primarily designed as an external cross-study transfer test set from genome-wide K562 screens). Collection `Samples: No Time Dimension`, `Entities: Recur` (each element tested against up to 70 genes across 3 cell types); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (gene-grouped `gene_id` across 70 genes leaves shared enhancer `element_id` across train/test, whereas 1 chromosome and only 3 cell types cannot form 3-fold locus-disjoint repeats -> BioGAPs leaves within-cohort blocked CV empty and uses cross-study shifts `CH1_ENCSR998YDI -> MHC`); open: whether gene-grouped CV with shared-element overlap caveat is acceptable for standalone Stage 2 or if this belongs strictly as an external transfer evaluation set.
- Siblings and duplicates: distinct IGVF MHC screen (`0` exact overlaps with `encode_re2g_enhancer_gene_crispri` and `gasperini_2019_k562_crispri_e2g`; `1,525` BED-interval overlaps at MHC). External collections: BioGAPs (`CH1_IGVF_GERSBACH_MHC_MULTICELL`), IGVF Portal.
- Better data: genome-wide screens `gasperini_2019_k562_crispri_e2g` and `gschwind_2026_heldout_crispri_e2g` cover 22–23 chromosomes and support clean chromosome-blocked evaluation.
- Papers and pages: IGVF Data Portal (`data.igvf.org`, Gersbach Lab MHC Perturb-seq release 2025).
- Metric: `average_precision` (AUPRC per ENCODE-rE2G / IGVF E2G standards at `0.47%` positives; `MET-9`, `BIO-MET`); inputs none.
- Risks for /add-dataset: (1) **Single bipartite locus (`chr6` MHC)** — no chromosome blocking possible and grouping by `gene_id` still shares `581` elements across folds (`LEAK-17`/`SPLIT-24` open review issue!); (2) extreme imbalance (`0.47%`, `272` positives total) and high missingness (`33.6%` overall, `47.1%` on rE2G/ABC block); (3) **7 exact duplicate feature pairs** + constant-when-nonnull `abc_target_gene_is_expressed` (`CLEAN-5`); (4) zero CRISPR readout leakage verified; open CC BY 4.0 IGVF data.
- Priority: gap 0, use case + (MHC regulatory fine-mapping), source + (IGVF Consortium CC BY 4.0), shape 0 (single locus breaks disjoint locus CV despite 57k rows), risk - (single-locus bipartite overlap, 0.47% imbalance, 33.6% NaN, 7 duplicate columns).

## Review

**Outcome:** added. Built a 57,343-row, 28-feature definition grouped on the 70 chr6 MHC target genes (`gene_id`) with zero check errors and zero cross-fold feature copies; the AI recommends keeping it in `2nd Tier` pending curator sign-off on the single-locus shared-element caveat.

**Main points:** Accept `gene_id` grouping on the single chr6 MHC locus despite shared perturbed elements across folds (issue 1), and keep `cell_type` dropped despite 20.3% unmapped cross-lineage duplicate rows (issue 2)?

**Record judgment:** valid `TBD -> 2nd Tier` (`Selection Bias`).

**Issues for the curator:**

1. **Accept `gene_id` grouping on the single chr6 MHC locus despite shared perturbed elements?**

   * **Problem:**
     - All 57,343 pairs sit in one dense locus (`chr6` MHC), so chromosome blocking is impossible and only 3 cell lineages exist.
     - Grouping on the 70 target genes (`gene_id`) yields >=66 positives per fold and 0.0% cross-fold exact copies, but the 581 perturbed MHC enhancers still appear in both train and test paired with different target genes[^1].
   * **Experiments:** Official gene-grouped probes show strong cross-gene learnability with zero task-probe flags:

     | Family | AUPRC | ROC AUC | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Dummy | 0.0048 | 0.500 | -- | 0.47% positive rate |
     | Single feature (`signed_tss_offset`) | 0.1231 | 0.813 | -- | Distance baseline |
     | LightGBM | 0.1007 | 0.823 | +0.020 | Untuned GBDT overfits 0.47% imbalance |
     | Random forest | 0.1377 | 0.806 | -- | Beats single feature on AUPRC |
     | Linear | 0.1943 | 0.846 | -- | Best family; beats dummy on 100% of splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep grouped on `gene_id` (implemented) | Ships 57,343 pairs across 70 target-gene groups with explicit bipartite caveat | Adds dense immune MHC locus across 3 lineages; >=66 positives/fold and 0.0% cross-fold copies | 581 cis elements recur across train and test genes |
     | B | Park as external transfer only | Retires standalone CV definition | Eliminates single-locus bipartite element overlap | Loses the 3-lineage MHC screen as a standalone task |

   * **Recommendation:** A (in 2nd Tier), or B if strict disjoint-element splitting is required across all enhancer-gene tasks. **Decision:** A or B?

   [^1]: **LEAK-17** and **SPLIT-24** (Must): recurring biological entities should not straddle train/test splits; bipartite element-by-gene screens confined to one chromosome cannot block both axes simultaneously.

2. **Keep `cell_type` excluded despite 20.3% unmapped cross-lineage duplicate rows?**

   * **Problem:**
     - 47.1% of pairs (`26,989` rows) have `re2g_element_class == "no_overlap"`, leaving all lineage-specific rE2G/ABC columns missing.
     - With `cell_type` excluded, the same unmapped `(element_id, gene_id)` pair tested in K562, WTC11, and WTC11-NSC produces 11,636 exact duplicate rows (20.3%) and 66 conflicting labels (0.12%)[^1][^2].
   * **Background:** Including `cell_type` reduces duplicate rows from 11,636 to 0, but exposes a 4x lineage base-rate shift (`K562` 0.18% vs `WTC11` 0.72%) that breaks epigenomic-only generalization across cell types. Under `gene_id` grouping, 0.0% of test rows have an exact feature copy in train.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Exclude `cell_type` (implemented) | Keeps strictly chromatin/distance features and retains all 57,343 observations | Forces epigenomic generalization; 0.0% cross-fold copies under `gene_id` grouping | Leaves 20.3% within-gene duplicate rows on unmapped pairs |
     | B | Include `cell_type` as a categorical feature | Adds 3-level lineage column (`K562`, `WTC11`, `WTC11_NSC`) | Eliminates all 11,636 duplicate rows and 66 label conflicts | Lets models exploit lineage base-rate priors rather than chromatin features |

   * **Recommendation:** A, keeping purely epigenomic features with zero cross-fold copies verified. **Decision:** A or B?

   **Notes for the AI:** on B, remove `"cell_type"` from `METADATA_DROP`, add `"cell_type"` to `CATEGORICAL_FEATURES`, remove `dataset_duplicate_rows` from `accepted_check_warnings`, and re-run `dataset check` and probes.

   [^1]: **LEAK-33** (Must): withhold study/lineage identifiers when cross-lineage base-rate differences act as shortcuts rather than biological chromatin predictors.
   [^2]: **CLEAN-2** (Must): keep natural unmapped-element missingness un-imputed rather than fabricating baseline signals.

## Reference

@misc{igvf2025gersbach_mhc,
  title={IGVF Gersbach Lab 3-Lineage MHC Locus CRISPRi Perturb-seq Screen (IGVFDS7132YVKO)},
  author={{Gersbach Lab} and {IGVF Consortium}},
  year={2025},
  howpublished={IGVF Data Portal, CC BY 4.0},
  url={https://data.igvf.org/analysis-sets/IGVFDS7132YVKO/}
}
