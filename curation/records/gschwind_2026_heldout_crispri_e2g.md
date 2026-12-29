---
unique_name: gschwind_2026_heldout_crispri_e2g
name: Gschwind et al. 2026 ENCODE-rE2G Held-Out Multi-Cell-Type CRISPRi Enhancer-Gene Screens
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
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
year: '2026'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41586-026-10781-4
- https://github.com/EngreitzLab/CRISPR_comparison
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 4,378 held-out CRISPRi enhancer-gene pairs (190 positives, 4.34%) spanning 8 screens and 5 human cell types (GM12878, HCT116, Jurkat, K562, WTC11) with 48 pre-joined chromatin and 3D-contact features from the ENCODE-rE2G Nature 2026 benchmark.
- Source: Gschwind et al., ENCODE-rE2G (Nature 2026, doi 10.1038/s41586-026-10781-4; CC BY 4.0 / ENCODE-IGVF Open Data); BioGAPs `CH1_GSCHWIND_2026` (`4,378` rows × `48` features + `13` metadata + binary `label`, `190` positives = `4.34%`, `5.02%` overall NaN / `9.64%` max col NaN, `22` chromosomes [21 with positives], `535` genes, `1,697` elements, `5` cell types, `8` screens).
- Use case: a functional-genomics team prioritizes causal enhancer-gene links across diverse human cell types from cell-type-matched epigenomic tracks before CRISPRi validation; fit approximate (8 heterogeneous published screens include both genome-wide TAP-seq and small targeted locus validations). Collection `Samples: No Time Dimension`, `Entities: Recur`; type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (group by `chrom`, 22 chromosomes, ensuring disjoint loci/genes across train and test; note 5 cell types / 8 screens have extreme positive-rate disparity so leave-cell-type-out has too few balanced groups under `[PLACE.several]`).
- Siblings and duplicates: distinct held-out companion to `encode_re2g_enhancer_gene_crispri` (`CH1_ENCSR998YDI`, 0 exact `(cell_type, element_id, gene_id)` overlaps verified) and `gasperini_2019_k562_crispri_e2g`. External collections: BioGAPs (`CH1_GSCHWIND_2026`), ENCODE-rE2G.
- Better data: none found (this is the 2026 ENCODE-rE2G multi-cell-type validation compendium).
- Papers and pages: Gschwind et al. 2026 (Nature, doi 10.1038/s41586-026-10781-4); EngreitzLab `CRISPR_comparison` repository.
- Metric: `average_precision` (AUPRC, ENCODE-rE2G primary evaluation criterion at `4.34%` positives; `MET-5`, `MET-9`, `BIO-MET`); inputs none.
- Risks for /add-dataset: (1) **Strong `Selection Bias` / screen ascertainment heterogeneity**: positive rates vary 128-fold across the 8 screens (`WTC11_DC_TAP` `15/1,921 = 0.78%`, `K562_DC_TAP` `12/1,252 = 0.96%` vs `Klann` `21/33 = 63.6%`, `Reilly` `8/8 = 100%`) -> MUST drop `screen_id`, `cell_type`, `reference`, `pair_id`, coordinates, and IDs (`LEAK-10`/`LEAK-33`) and audit whether feature scales fingerprint screen; (2) **7 exact duplicate feature pairs** (`re2g_element_overlap_flag == abc_element_overlap_flag`, `re2g_normalized_dnase_prom == abc_target_gene_promoter_activity_quantile == abc_normalized_dhs_prom`, `re2g_3d_contact == abc_hic_contact_pl_scaled_adj`, `re2g_abc_score == abc_score`, `abc_activity_base == abc_normalized_dhs`) must be deduplicated; (3) drop constant-when-nonnull `abc_target_gene_is_expressed` (`9.6%` NaN, `CLEAN-5`); (4) zero CRISPR readout columns verified; open CC BY 4.0 data.
- Priority: gap 0, use case + (multi-cell-type enhancer-gene prioritization), source + (Nature 2026 / ENCODE), shape + (4,378 rows, 22 chromosomes, 5 cell types), risk - (screen positive-rate heterogeneity, 7 duplicate feature pairs).

## Review

**Outcome:** added. Clean 4,378-pair multi-cell-type ENCODE-rE2G validation compendium across 5 human cell types and 22 chromosomes with zero task-probe flags and strong nonlinear lift over linear baselines; the AI recommends shipping it.

**Main points:** Keep all 8 screens pooled under chromosome blocking despite 128-fold positive-rate heterogeneity across screens (issue 1)?

**Record judgment:** valid `TBD -> Yes` (`Selection Bias` accurately marked for mixed unbiased TAP-seq and targeted validation screens).

**Issues for the curator:**

1. **Keep all 8 screens pooled under chromosome blocking despite screen ascertainment heterogeneity?**

   * **Problem:**
     - Positive rates vary 128-fold across the 8 constituent screens, from 0.78% in `WTC11_DC_TAP` (15/1,921) and 0.96% in `K562_DC_TAP` (12/1,252) up to 63.6% in `Klann` (21/33) and 100% in `Reilly` (8/8)[^1].
     - Dropping `screen_id` and `cell_type` prevents direct screen lookup, but targeted-locus screens may still differ in chromatin-feature distributions across the 22 chromosome folds[^2].
   * **Experiments:** Official chromosome-blocked probes show strong nonlinear lift and zero flags (0.0% cross-fold copies, missingness AUC 0.479):

     | Family | AUPRC | ROC AUC | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Dummy | 0.0446 | 0.500 | -- | 4.34% positive rate |
     | Single feature (`abc_score`) | 0.2590 | 0.833 | -- | Far below full models |
     | Linear | 0.4834 | 0.920 | -- | +0.224 AUPRC over single feature |
     | Random forest | 0.5765 | 0.930 | -- | +0.093 AUPRC over linear |
     | LightGBM | 0.5856 | 0.934 | +0.021 | Best family; beats dummy on 100% of 9 splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 8 screens pooled (implemented) | Ships the exact 4,378-pair Gschwind et al. (2026) held-out compendium grouped by `chrom` | Preserves the published Nature 2026 multi-cell-type benchmark across 5 cell types and 22 chromosomes; strong tree vs linear spread | Mixes unbiased TAP-seq screens with enriched targeted screens |
     | B | Restrict to unbiased DC-TAP screens | Keeps only `WTC11_DC_TAP` and `K562_DC_TAP` (3,173 rows, 27 positives = 0.85%) | Removes targeted-locus ascertainment bias | Leaves only 27 positives total (failing minimum minority-per-fold resolution) |

   * **Recommendation:** A, keeping the full published compendium with `screen_id` and `cell_type` withheld and `Selection Bias` documented. **Decision:** A or B?

   **Notes for the AI:** on B, filter `screen_id.isin(["WTC11_DC_TAP", "K562_DC_TAP"])` in `_clean()` and re-check `splits_test_minority_few` (`BIO-TP5`).

   [^1]: **USE-8** (Should): document ascertainment heterogeneity and mark `fit="approximate"` when pooled validation screens enrich positive rates relative to genome-wide screening.
   [^2]: **LEAK-33** (Must): drop study/screen/cell-type identifiers whose prevalence varies dramatically across sub-cohorts.

## Reference

@article{gschwind2026encode,
  title={An encyclopedia of enhancer-gene regulatory interactions in the human genome},
  author={Gschwind, Andreas R and Mualim, Kristy S and Karbalayghareh, Alireza and others},
  journal={Nature},
  year={2026},
  doi={10.1038/s41586-026-10781-4}
}
