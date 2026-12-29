---
unique_name: clinvar_noncoding_regulatory_variants
name: NCBI ClinVar >=2-Star Non-Coding, Splice & UTR Regulatory Variant Pathogenicity (GRCh38)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Expanding Science Catalogue
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Revised Later'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
collection_period: 2013-2026
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1093/nar/gkx1153
- https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/variant_summary.txt.gz
- https://www.ncbi.nlm.nih.gov/clinvar/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 55,176 >=2-star ClinVar non-coding, splice, and UTR variants (12.55% pathogenic) across 2,268 genes, downgraded to 2nd Tier because canonical +/-1,2 splice-site ascertainment creates a massive near-trivial rule (`canonical_splice` 99.15% pathogenic vs `deep_intronic` 0.75% pathogenic -> must test `TP-4`/`SEL-5` single-feature ceiling in Stage 2!).
- Source: NCBI ClinVar (`variant_summary.txt.gz`, Landrum et al., NAR 46:D1062, 2018, Public Domain); BioGAPs `SEQ_CLINVAR_NONCODING_REGULATORY` (`55,176` GRCh38 >=2-star noncoding variants × `49` tabular features [intron offset, `is_canonical_splice_1_2`, `is_splice_region_3_8`, polypyrimidine zone, indel length deltas, GC/purine deltas, `regcls_*` one-hots], binary `is_pathogenic` [`6,923` pos = `12.55%` / `48,253` neg], `2,268` genes, `0%` NaN, `0` zero-var).
- Use case: clinical genetics non-coding/splice variant pathogenicity triage; fit approximate (`Selection Bias`: ClinVar noncoding submissions overwhelmingly concentrate pathogenic calls in canonical +/-1,2 splice dinucleotides [ACMG PVS1 rule] and benign calls in deep-intronic/UTR sites). Collection `Samples: Over Time`, `Time: Dated`, `Target: Revised Later`, `Entities: Recur`; type `Expanding Science Catalogue` (SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (group by `gene_symbol`, `2,268` groups — mandatory because `45.1%` of genes with `>=10` variants are 100% pure-0 or 100% pure-1!).
- Siblings and duplicates: distinct non-coding/splice variant set from `clinvar_missense_variant_pathogenicity` (missense) and `clinvar_coding_variant_pathogenicity` (`No`, gnomAD contrast); complements `altssdb_human_splice_junctions`. External collections: BioGAPs (`SEQ_CLINVAR_NONCODING_REGULATORY`).
- Better data: SpliceVarDB / non-canonical cryptic-splice benchmarks remove the trivial +/-1,2 PVS1 class.
- Papers and pages: Landrum et al. 2018 (NAR); Jaganathan et al. 2019 (Cell, SpliceAI).
- Metric: `roc_auc` (`MET-8`/`MET-9` binary fallback, noting `average_precision` secondary); inputs none.
- Risks for /add-dataset: (1) **CRITICAL `TP-4` / `SEL-5` Trivial-Rule Risk**: `canonical_splice` (`n=6,091`) is **`99.15%` pathogenic** (`6,039/6,091`), accounting for `87.2%` of all `6,923` positives, while `deep_intronic` (`37,028`) is `0.75%` and `utr_3prime` (`3,568`) is `0.31%`! Under `TP-4`/`SEL-5`, Stage 2 MUST measure the 1-feature `is_canonical_splice_1_2` rule vs full GBDT AND report residual signal on non-canonical (`splice_region` `7.66%` / `deep_intronic` `0.75%`) rows in `## Review` (watch out for `Trivial` retirement!); (2) **Exact column duplication**: `is_canonical_splice_1_2 == regcls_canonical_splice` and `is_splice_region_3_8 == regcls_splice_region`, plus categorical `reg_class` duplicates all 6 `regcls_*` -> deduplicate in `_clean()`; (3) group by `gene_symbol`, drop `variant_id`, `chrom`, `pos_grch38`, and audit `rel_chrom_pos`; (4) open `SEL-12` comparison vs SpliceAI; NCBI Public Domain.
- Priority: gap 0, use case 0 (ascertainment-dominated PVS1 split), source + (NCBI ClinVar), shape + (55,176 variants, 2,268 genes), risk - (99.15% canonical-splice near-trivial rule, 45.1% pure genes, duplicate splice-flag columns) -> 2nd Tier priority 2.

## Review

**Outcome:** added; recommended `No` (`Trivial` / `Selection Bias`) or restricting to non-canonical variants. Although the 55,176-row, 36-feature (`12` categorical, `24` numeric) gene-grouped definition passes all bundle checks cleanly, a single annotation feature (`intron_offset_signed`) reaches 0.982 ROC AUC versus 0.987 for full LightGBM because canonical +/-1,2 splice sites are 99.15% pathogenic (87.2% of all positives); however, genuine residual signal (0.903 ROC AUC) persists on the 49,085 non-canonical rows.

**Main points:** Keep full ClinVar non-coding archive despite the 0.982 single-feature ceiling, restrict to the 49,085 non-canonical variants (0.903 ROC AUC), or retire as near-trivial (issue 1)?

**Record judgment:** valid `TBD -> 2nd Tier` (`Selection Bias`), with a strong case to either filter out canonical +/-1,2 splice rows or retire as `Trivial`.

**Issues for the curator:**

1. **Keep the full archive despite the 0.982 single-feature splice-offset ceiling, drop canonical splice sites, or retire?**

   * **Problem:**
     - Canonical +/-1,2 splice-site variants (`n = 6,091`) are 99.15% pathogenic (`6,039/6,091`, representing 87.2% of all 6,923 positives) under clinical ACMG PVS1 rules, while deep-intronic (`37,028`) and 3' UTR (`3,568`) variants are 0.75% and 0.31% pathogenic[^1][^2].
     - Consequently, a single feature (`intron_offset_signed`) achieves 0.9822 ROC AUC against 0.9868 for all 36 features in LightGBM (a gap of only +0.0046 ROC AUC)[^1].
     - Excluding canonical +/-1,2 splice sites leaves 49,085 non-canonical variants (884 positives, 1.80%) on which gene-grouped LightGBM still reaches 0.9030 ROC AUC.
   * **Experiments:** Official gene-grouped probes (2,268 genes, 0.0% cross-fold copies) and targeted non-canonical ablations measure both the ceiling and residual signal:

     | Setting / Model | Rows | Positives | ROC AUC | Notes |
     |---|---|---|---|---|
     | Full archive: 1-feature `reg_class` (`canonical_splice`) | 55,176 | 6,923 (12.55%) | 0.9350 | Canonical +/-1,2 stratum alone |
     | Full archive: 1-feature `abs_intron_offset` | 55,176 | 6,923 (12.55%) | 0.9764 | Unsigned intron distance alone |
     | Full archive: 1-feature `intron_offset_signed` | 55,176 | 6,923 (12.55%) | 0.9822 | Best single feature (chosen 3/3 splits) |
     | Full archive: Linear (36 features) | 55,176 | 6,923 (12.55%) | 0.9723 | Below 1-feature tree on `intron_offset_signed` |
     | Full archive: Random forest (36 features) | 55,176 | 6,923 (12.55%) | 0.9846 | +0.0024 over 1-feature `intron_offset_signed` |
     | Full archive: LightGBM (36 features) | 55,176 | 6,923 (12.55%) | 0.9868 | +0.0046 over 1-feature; IID gap +0.005 |
     | Non-canonical subset only: LightGBM (excl. canonical +/-1,2) | 49,085 | 884 (1.80%) | 0.9030 | Strong non-trivial residual splicing/UTR signal |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep full 55,176-row archive (implemented) | Ships all >=2-star ClinVar non-coding variants with `reg_class` categorical and duplicate splice flags removed | Faithful to the published ClinVar non-coding table | Dominated by a 1-feature rule (0.982 vs 0.987 ROC AUC) reflecting ACMG PVS1 ascertainment |
     | B | Filter to non-canonical variants only | Drops the 6,091 canonical +/-1,2 rows (`reg_class == 'canonical_splice'`) and ships 49,085 rows (884 pos) | Removes the trivial PVS1 rule while retaining genuine 0.903 ROC AUC cryptic-splice/UTR prediction | Alters the published BioGAPs row count; still omits sequence context used by SpliceAI |
     | C | Retire (`No`, `Trivial` / `Selection Bias`) | Excludes from flagship benchmark | Strictly enforces single-feature triviality and rule-driven ascertainment standards | Loses non-canonical ClinVar variant coverage |

   * **Recommendation:** B (filter to non-canonical variants) or C (retire) rather than shipping the 0.982 single-feature ceiling as-is. **Decision:** A, B, or C?

   **Notes for the AI:** on B, filter `df = df[df["reg_class"] != "canonical_splice"]` in `_clean()`, then re-run `dataset check` and all three probes; on C, record `No` (`Trivial`, `Selection Bias`, `SEL-5`, `TP-4`). Also note `SEL-12` sequence-model comparison against SpliceAI.

   [^1]: **TP-4** (Should): flag tasks where a single feature nearly saturates full-model performance (`intron_offset_signed` 0.9822 vs full LightGBM 0.9868).
   [^2]: **SEL-5** (Must): labels driven overwhelmingly by an explicit clinical classification rule (ACMG PVS1 for +/-1,2 canonical splice dinucleotides) require stripping the rule-defined subset and verifying genuine residual signal.

## Reference

@article{landrum2018clinvar,
  title={ClinVar: improving access to variant interpretations and supporting evidence},
  author={Landrum, Melissa J and Lee, Jennifer M and Benson, Mark and others},
  journal={Nucleic Acids Research},
  volume={46},
  number={D1},
  pages={D1062--D1067},
  year={2018},
  doi={10.1093/nar/gkx1153}
}
