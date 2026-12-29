---
unique_name: igvf_hff1_perturbseq_crispri_e2g
name: IGVF Gersbach Lab Human Foreskin Fibroblast (HFF-1) CRISPRi Perturb-seq Screen (IGVFDS3405NGXF)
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
- https://data.igvf.org/analysis-sets/IGVFDS3405NGXF/
- https://api.data.igvf.org/tabular-files/IGVFFI6296RCJK/@@download/IGVFFI6296RCJK.tsv.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: 1,506 CRISPRi Perturb-seq enhancer-gene pairs (32 positives, 2.12%) in human foreskin fibroblasts (HFF-1) across 22 chromosomes and 1,259 target genes, with lower missingness (16.9%) than HCASMC but only 32 positive pairs across 12 positive chromosomes.
- Source: IGVF Consortium, Gersbach Lab (Duke University, 2025, CC BY 4.0; `IGVFDS3405NGXF` / `IGVFFI6296RCJK.tsv.gz`); BioGAPs `CH1_IGVF_HFF1_PERTURBSEQ_2025` (`1,506` rows × `35` features + `13` metadata + binary `label`, `32` positives = `2.12%`, `22` chromosomes [12 with positives], `1,259` genes, `94` perturbed elements, `16.93%` overall NaN / `23.71%` max col NaN).
- Use case: prioritize regulatory enhancer-gene links in primary fibroblast lineage from baseline chromatin/Hi-C features before CRISPRi perturbation; fit direct for fibroblast E2G linking (approximate across other tissues). Collection `Samples: No Time Dimension`, `Entities: Recur`; type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (chromosome-blocked `chrom` across 22 chromosomes; `32` positives across 12 chromosomes -> ~10–11 positives/test fold in 3-fold CV, clearing `BIO-TP5` Tier 1 `N_min >= 15` / `>= 5` per fold, though tight on minority resolution).
- Siblings and duplicates: distinct fibroblast screen (`0` exact overlaps, `62` BED-interval overlaps with `encode_re2g_enhancer_gene_crispri`). External collections: BioGAPs (`CH1_IGVF_HFF1_PERTURBSEQ_2025`), IGVF.
- Better data: none found for HFF-1 fibroblast CRISPRi enhancer-gene screens.
- Papers and pages: IGVF Portal (`IGVFDS3405NGXF`, Gersbach Lab 2025).
- Metric: `average_precision` (AUPRC per ENCODE-rE2G / IGVF E2G standards at `2.12%` positives; `MET-9`, `BIO-MET`); inputs none.
- Risks for /add-dataset: (1) Only `32` positives across `94` unique perturbed elements and `12` positive chromosomes (`BIO-TP5` borderline -> verify per-fold positive counts >= 5 and beats shuffled labels `TP-2`); (2) **7 exact duplicate feature pairs** + **2 constant-when-nonnull columns** (`re2g_is_self_promoter`, `abc_target_gene_is_expressed`, `23.7%` NaN) must be cleaned (`CLEAN-5`); (3) mild missingness correlation with label (`r = -0.0605` on unmapped rE2G block -> check in Stage 2 `probe leak` that missingness alone is not an artefact); (4) zero CRISPR readout leakage verified; open CC BY 4.0.
- Priority: gap 0, use case + (fibroblast regulatory linking), source + (IGVF CC BY 4.0), shape 0 (only 32 positives across 94 elements), risk - (tight minority count, 7 duplicate cols, r=-0.06 NaN correlation).

## Review

**Outcome:** added. Built a clean 1,506-pair primary fibroblast (HFF-1) CRISPRi Perturb-seq definition with 27 deduplicated features and strong cross-chromosome signal (RF AUPRC 0.252 vs dummy 0.020 on 100% of splits), but tight minority resolution (32 positives across 12 chromosomes, minimum 2 per test fold) triggers `few_minority`; the AI recommends curator sign-off between shipping and parking in `2nd Tier`.

**Main points:** Accept 13 of 30 chromosome-blocked test folds having fewer than 10 positives (minimum 2, triggering `few_minority`) or park in `2nd Tier` (issue 1)?

**Record judgment:** consider `TBD -> 2nd Tier` (`Too Small` minority resolution) rather than `TBD -> Yes` due to `few_minority` (`min = 2` positives/fold).

**Issues for the curator:**

1. **Ship despite `few_minority` (32 total positives, minimum 2 positives per test fold)?**

   * **Problem:**
     - Only 32 positive enhancer-gene pairs exist across 12 of the 22 chromosomes, so 13 of 30 chromosome-blocked test folds hold fewer than 10 positives and the smallest fold drops to 2 positives[^1][^2].
     - Random splits inflate ROC AUC by +0.097 (0.847 IID vs 0.750 grouped), proving chromosome blocking cannot be relaxed.
   * **Experiments:** Despite tight fold counts, tree ensembles beat linear baselines by +0.114 skill (paired SE 0.033) and beat dummy on 100% of 30 splits:

     | Family | AUPRC | ROC AUC | IID vs grouped gap | Notes |
     |---|---|---|---|---|
     | Dummy | 0.0202 | 0.500 | -- | 2.12% positive rate |
     | Single feature (`re2g_num_tss_enh_gene`) | 0.1194 | 0.736 | -- | Strong single baseline |
     | Linear | 0.1753 | 0.777 | -- | Beats dummy on all splits |
     | LightGBM | 0.2154 | 0.796 | +0.097 | Large IID leakage confirms chrom grouping |
     | Random forest | 0.2519 | 0.834 | -- | Best family (+0.114 skill vs linear; 100% of splits) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship with `splits_test_minority_few` accepted (implemented) | Keeps the 1,506-pair primary fibroblast screen under chromosome blocking | Adds primary fibroblast biology; strong RF vs linear spread (+0.114) and 100% win rate over dummy | 13/30 folds below 10 positives and smallest fold drops to 2 positives (`few_minority`) |
     | B | Park in `2nd Tier` | Moves record to `TBD -> 2nd Tier` (`Too Small`) | Strictly enforces >=5 minority rows in every individual test fold | Loses primary HFF-1 fibroblast CRISPRi coverage |

   * **Recommendation:** B (park in `2nd Tier`) if strict >=5 positives in every test fold is enforced, or A if aggregate 30-split stability (RF +0.232 AUPRC, SE 0.031) suffices. **Decision:** A or B?

   **Notes for the AI:** on B, update the curation record suggestion to `TBD -> 2nd Tier` and add `Too Small` to `decision_markers`.

   [^1]: **TP-5** and **TP-8** (Must): `probe task` flags `few_minority` whenever any test fold drops below 5 minority rows (`Yes`: min 2 rows).
   [^2]: **BIO-TP5** (Should): Tier-1 biomedical cohorts require >=5 minority units per test fold; HFF-1 averages 10.7 positives/fold across 32 positives but dips to 2 on skewed chromosome partitions.

## Reference

@misc{igvf2025gersbach_hff1,
  title={IGVF Gersbach Lab Human Foreskin Fibroblast (HFF-1) CRISPRi Perturb-seq Screen (IGVFDS3405NGXF)},
  author={{Gersbach Lab} and {IGVF Consortium}},
  year={2025},
  howpublished={IGVF Data Portal, CC BY 4.0},
  url={https://data.igvf.org/analysis-sets/IGVFDS3405NGXF/}
}
