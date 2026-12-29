---
unique_name: altssdb_human_splice_junctions
name: ALTssDB Human Genome-Wide 5'/3' Alternative Splice-Junction Recognition & Usage Benchmark
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://zenodo.org/records/7030622
- https://doi.org/10.5281/zenodo.7030622
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 11,090 human GRCh38 alternative 5'/3' splice junctions across 6,706 genes with 155 biophysical, MaxEnt, exon/intron architecture, and local sequence features predicting high alternative splice-site usage (`high_alt_usage`, 5.60% positive) — a clean CC0 contemporary human genomics upgrade beyond the 1992 UCI `splice` dataset.
- Source: ALTssDB Human 5' & 3' Alternative Splice Sites (Zenodo `7030622`, doi 10.5281/zenodo.7030622, 2022, CC0 1.0 Universal); BioGAPs `SEQ_SPLICE_JUNCTION_BENCHMARK` (`11,090` human splice junctions × `155` features [MaxEnt constitutive/alternative/delta scores, exon/intron lengths, frame-preserving `mod3`, GC composition, dinucleotide and positional nucleotide indicators] + `8` metadata cols + `2` target cols [continuous `alt_usage_level` in `[0.001, 0.500]` and binary `high_alt_usage` = `(alt_usage_level >= 0.25)`, `621` positives = `5.60%`], `6,706` genes across `24` chromosomes, `6,919` 3'ss acceptors [`6.39%` pos] and `4,171` 5'ss donors [`4.29%` pos], only `3` NaNs total in `alt_exon_gc`, `0` zero-var).
- Use case: an RNA-biology or transcriptomics analyst predicts whether a candidate alternative 5'/3' splice junction exhibits substantial alternative isoform usage (`>=25%`) from exon/intron genomic architecture and MaxEnt splice-site strength in unseen genes; fit direct for splicing-architecture modeling. Collection `Samples: No Time Dimension`, `Entities: Recur` (multiple splice junctions per gene across `6,706` genes); type `Experimental Results` (RNA-seq transcriptome-quantified splice usage database, SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (group by `gene_symbol`, `6,706` gene groups, so multiple alternative splice sites from the same gene never straddle train/test).
- Siblings and duplicates: modern human GRCh38 RNA-seq complement (`PROV-7`) to 1992 UCI `splice` (`Yes`, 3,190 primate GenBank sequences, 3-class EI/IE/N) and `clinvar_noncoding_regulatory_variants`. External collections: BioGAPs (`SEQ_SPLICE_JUNCTION_BENCHMARK`).
- Better data: none found as a clean CC0 tabular alternative-splice-site usage benchmark with architectural + MaxEnt features.
- Papers and pages: ALTssDB Zenodo 7030622 (2022); Yeo & Burge 2004 (J Comput Biol, MaxEntScan).
- Metric: `roc_auc` (`MET-8`/`MET-9` binary fallback, noting `average_precision` secondary at `5.60%` positives); inputs none.
- Risks for /add-dataset: (1) **BioGAPs registry task-type bug**: `biogaps_master_registry.csv` labels `primary_task_type = multiclass_classification` for strictly binary `high_alt_usage` (`0`/`1`) -> Stage 2 ships **`Binary Classification`**! (2) **Direct target leak column**: `alt_usage_level` deterministically defines `high_alt_usage >= 0.25` (max when 0 = `0.248`, min when 1 = `0.250`) -> MUST drop `alt_usage_level` (`LEAK-10`; note continuous `alt_usage_level` regression as an alternative framing under `USE-5`); (3) Drop `site_id`, `chrom`, `strand` (duplicated by `is_plus_strand`), `start_pos`, `end_pos`, `splice_site_class` (duplicated by `is_donor_5ss`); (4) check `maxent_delta` single-feature baseline (`TP-4`) and note SpliceAI sequence-model context (`SEL-12`); (5) keep `3` NaNs in `alt_exon_gc` un-imputed (`CLEAN-2`); CC0 1.0.
- Priority: gap 0, use case + (alternative splicing architecture prediction), source + (Zenodo 7030622 CC0), shape + (11,090 junctions, 6,706 gene groups, 155 biophysical+sequence features), risk - (registry task-type bug, thresholded binary target from continuous usage, MaxEnt single-feature check).

## Review

**Outcome:** added. Clean 11,090-junction human GRCh38 alternative splicing benchmark with 102 features (`25` categorical incl. `strand`, `splice_site_class`, and 18 positional nucleotide categories + `77` biophysical/MaxEnt numeric) grouped on 6,706 host genes (0 check errors, 0 check warnings, 0.820 ROC AUC beating single-feature `maxent_delta` 0.727); the AI recommends shipping it.

**Main points:** Keep binary `high_alt_usage` (>=25% usage threshold) or switch to continuous `alt_usage_level` regression (issue 1), and confirm `roc_auc` vs `average_precision` at 5.60% prevalence (issue 2)?

**Record judgment:** valid `TBD -> Yes`.

**Issues for the curator:**

1. **Keep binary `high_alt_usage` (>=25% usage) or frame as continuous `alt_usage_level` regression?**

   * **Problem:**
     - The raw table contains continuous `alt_usage_level` in `[0.001, 0.500]` and the binary indicator `high_alt_usage` defined identically as `alt_usage_level >= 0.25` (5.60% positive)[^1].
     - Shipping binary `high_alt_usage` requires dropping `alt_usage_level` to eliminate deterministic leakage, whereas continuous regression retains full usage resolution[^2].
   * **Experiments:** Official gene-grouped probes confirm genuine multi-feature lift beyond `maxent_delta` with zero leakage (missingness AUC 0.500, exact cross-fold copies 0.1%):

     | Family | ROC AUC | vs Dummy | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Dummy | 0.500 | +0.000 | -- | 5.60% positive rate |
     | Single feature (`maxent_delta` / `exon_size_delta`) | 0.727 | +0.227 | -- | MaxEnt / exon-size baseline |
     | Random forest | 0.813 | +0.313 | -- | +0.086 over single feature |
     | LightGBM | 0.815 | +0.315 | -0.008 | No gene-prior inflation |
     | Linear | 0.820 | +0.320 | -- | Best family; beats dummy on 100% of splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Binary `high_alt_usage` (implemented) | Ships binary classification (`No`/`Yes`) and drops `alt_usage_level` | Matches the BioGAPs primary target name and cleanly fixes the registry task-type bug; strong 0.820 ROC AUC | Discards continuous variation below and above the 25% cutoff; narrow untuned family spread |
     | B | Continuous `alt_usage_level` regression | Ships regression on `alt_usage_level` (`rmse`) and drops `high_alt_usage` | Preserves full continuous splice-usage signal without an arbitrary 0.25 threshold | Changes `problem_type` from the screening record |

   * **Recommendation:** A (or add a companion `_reg` framing if continuous usage regression is desired). **Decision:** A or B?

   **Notes for the AI:** on B, set `target = "alt_usage_level"`, `problem_type = "regression"`, drop `high_alt_usage`, update `metric` to `Metric.fallback(...)` (`rmse`), and re-run `dataset check` and probes.

   [^1]: **USE-5** (Should): avoid arbitrary binarization of a continuous target unless the threshold matches a clear domain convention; document the alternative regression framing.
   [^2]: **LEAK-10** (Must): drop any column that deterministically defines or records the target (`alt_usage_level >= 0.25` reproduces `high_alt_usage` with 100% accuracy).

2. **Keep `roc_auc` fallback or switch to `average_precision` at 5.60% prevalence?**

   * **Problem:**
     - The binary target has 5.60% positives (621 of 11,090 junctions), and ALTssDB defines no single benchmark metric[^1].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | `roc_auc` fallback (implemented) | Uses binary classification fallback `roc_auc` | Complies with default binary ranking policy when the source names no metric and prevalence exceeds 5% | Weights recall across the full operating range rather than top-ranked hits alone |
     | B | `average_precision` | Switches to `Metric.from_context("average_precision", ...)` | Emphasizes top-ranked high-usage alternative junctions | Not prescribed by the source publication |

   * **Recommendation:** A, keeping the standard `roc_auc` fallback. **Decision:** A or B?

   [^1]: **MET-8** and **MET-9** (Should): class imbalance alone does not replace `roc_auc` with `average_precision` without a source primary criterion and extreme rare-hit actionability.

## Reference

@dataset{altssdb2022zenodo,
  title={ALTssDB: Human 5' and 3' Alternative Splice Sites Database},
  author={{ALTssDB Authors}},
  year={2022},
  publisher={Zenodo},
  doi={10.5281/zenodo.7030622},
  url={https://zenodo.org/records/7030622}
}
