---
unique_name: igvf_hcasmc_tapseq_crispri_e2g
name: IGVF Quertermous Lab Coronary Artery Smooth Muscle (HCASMC-hTERT) CRISPRi TAP-seq Screen (IGVFDS8572NQGC)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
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
- https://data.igvf.org/analysis-sets/IGVFDS8572NQGC/
- https://api.data.igvf.org/tabular-files/IGVFFI1168JUYR/@@download/IGVFFI1168JUYR.tsv.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: 1,637 CRISPRi TAP-seq enhancer-gene pairs (50 positives, 3.05%) in primary coronary artery smooth muscle cells (HCASMC-hTERT) across 22 chromosomes, adding vascular non-cancer biology beyond K562, with 50% natural missingness in the rE2G/ABC block.
- Source: IGVF Consortium, Quertermous Lab (Stanford University, 2025, CC BY 4.0; `IGVFDS8572NQGC` / `IGVFFI1168JUYR.tsv.gz`); BioGAPs `CH1_IGVF_HCASMC_TAPSEQ_2025` (`1,637` rows × `35` features + `13` metadata + binary `label`, `50` positives = `3.05%`, `22` chromosomes [14 with positives], `401` genes, `323` elements, `50.00%` overall NaN / `70.01%` max col NaN on unmapped rE2G/ABC columns).
- Use case: rank candidate coronary-artery-disease GWAS enhancers to target genes in vascular smooth muscle cells from epigenomic/3D-contact features prior to CRISPRi TAP-seq; fit direct for vascular smooth muscle regulatory linking (approximate for non-vascular tissues). Collection `Samples: No Time Dimension`, `Entities: Recur`; type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (chromosome-blocked `chrom` across 22 chromosomes; `50` positives across 14 positive chromosomes -> ~16 positives/test fold in 3-fold CV, clearing `BIO-TP5` Tier 1 `N_min >= 15` / `>= 5` positives per fold).
- Siblings and duplicates: distinct vascular cell-type screen (`0` exact overlaps, only `29` BED-interval overlaps with `encode_re2g_enhancer_gene_crispri`). External collections: BioGAPs (`CH1_IGVF_HCASMC_TAPSEQ_2025`), IGVF.
- Better data: none found for HCASMC vascular smooth muscle CRISPRi enhancer-gene links.
- Papers and pages: IGVF Portal (`IGVFDS8572NQGC`, Quertermous Lab 2025).
- Metric: `average_precision` (AUPRC per ENCODE-rE2G / IGVF E2G standards at `3.05%` positives; `MET-9`, `BIO-MET`); inputs none.
- Risks for /add-dataset: (1) **50.0% overall NaN (`70.0%` NaN on rE2G/ABC block)** — natural unmapped enhancer missingness (`|r(NaN, label)| < 0.05` verified, must stay un-imputed per `CLEAN-2`); (2) **8 exact duplicate feature pairs** (the 7 standard CH1 duplicates plus `abc_powerlaw_contact == abc_hic_pseudocount`) must be deduplicated; (3) **3 constant-when-nonnull columns** (`element_length_bp` = 300 bp constant, `re2g_is_self_promoter`, `abc_target_gene_is_expressed`) must be dropped (`CLEAN-5`); (4) `50` positives across `14` chromosomes may trigger `splits_test_minority_few` on some folds (`BIO-TP5`); (5) zero CRISPR readout leakage verified; open CC BY 4.0.
- Priority: gap 0, use case + (CAD/vascular enhancer-gene prioritization), source + (IGVF CC BY 4.0), shape 0 (50 positives, 50% NaN across 35 features), risk - (70% missing rE2G block, 8 duplicate cols, 3 constant cols).

## Review

**Outcome:** added. Clean 1,637-pair vascular smooth muscle (HCASMC-hTERT) TAP-seq screen across 22 chromosomes with 25 deduplicated features, clearing the minimum 5-positive-per-fold floor (`min = 6`) and beating dummy on 100% of 30 splits; the AI recommends shipping it.

**Main points:** Confirm shipping with 70.0% natural unmapped rE2G/ABC block missingness and `no_spread` across untuned model families (issue 1)?

**Record judgment:** valid `TBD -> Yes`.

**Issues for the curator:**

1. **Ship despite 70.0% natural rE2G/ABC missingness and low untuned family spread?**

   * **Problem:**
     - 1,146 of 1,637 pairs (70.0%) lack ABC/rE2G element overlap (`no_overlap`), leaving 17 of 25 features missing on those rows[^1].
     - With 50 positives across 14 positive chromosomes, 4 of 30 chromosome-blocked test folds hold 6-9 positives (minimum 6), and untuned families score closely on ROC AUC (`no_spread` flag)[^2][^3].
   * **Experiments:** All three model families beat dummy on 100% of 30 chromosome-blocked splits with zero missingness leakage (`probe leak` missingness AUC 0.526):

     | Family | AUPRC | ROC AUC | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Dummy | 0.0320 | 0.500 | -- | 3.05% positive rate |
     | Single feature (`tss_distance`/`signed_tss_offset`) | 0.1216 | 0.701 | -- | Distance baseline |
     | LightGBM | 0.1509 | 0.746 | +0.024 | Best ROC AUC; smallest test fold = 6 pos |
     | Linear | 0.1641 | 0.744 | -- | Competitive on both metrics |
     | Random forest | 0.1720 | 0.736 | -- | Best AUPRC (+0.140 over dummy, 100% of splits) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship as built (implemented) | Keeps all 1,637 HCASMC pairs with natural missingness un-imputed and chromosome blocking | Adds primary vascular smooth muscle biology beyond K562; clears >=5 positives/fold floor; beats dummy on 100% of splits | High 70% block missingness and narrow untuned ROC AUC spread |
     | B | Park in 2nd Tier | Holds out of flagship tier pending tuned benchmarks | Focuses flagship tier on denser screens (`gasperini`, `gschwind`) | Drops non-cancer vascular smooth muscle CRISPRi coverage |

   * **Recommendation:** A, shipping as a realistic high-missingness primary-cell regulatory genomics task that cleanly clears the minority-per-fold floor. **Decision:** A or B?

   [^1]: **CLEAN-2** (Must): preserve natural block missingness without pre-imputation.
   [^2]: **BIO-TP5** (Should): Tier-1 biomedical cohorts require >=40 units and >=15 minority units (>=5 per 3-fold test split); HCASMC holds 50 positives with minimum 6 per fold.
   [^3]: **TP-3** (Should): check whether untuned `no_spread` reflects small sample size or genuinely flat family rankings.

## Reference

@misc{igvf2025quertermous_hcasmc,
  title={IGVF Quertermous Lab Coronary Artery Smooth Muscle (HCASMC-hTERT) CRISPRi TAP-seq Screen (IGVFDS8572NQGC)},
  author={{Quertermous Lab} and {IGVF Consortium}},
  year={2025},
  howpublished={IGVF Data Portal, CC BY 4.0},
  url={https://data.igvf.org/analysis-sets/IGVFDS8572NQGC/}
}
