---
unique_name: crossnn_seq_methylation_gse289246
name: crossNN Sequencing-Based Brain and Pan-Cancer Methylome Cohort (Nanopore + WGBS, GSE289246)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Too Small
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
- Many class
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2025'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Multiclass Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s43018-025-00976-5
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE289246
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: cross-platform sequencing methylome cohort (Yuan et al. 2025 *Nat Cancer*, `n = 139` tumours x `428,799` 450K-mapped CpGs across Nanopore MinION/PromethION and WGBS); valuable as an OOD cross-technology test set for array classifiers, but severely underpowered and platform-confounded as a standalone multiclass benchmark (`TP-5`, `TP-8`, `Class-dependent Recording`).
- Source: Yuan, Jugas, Pokorna, ..., Euskirchen et al., "crossNN is an explainable framework for cross-platform DNA methylation-based classification of tumors", *Nature Cancer* 6(7):1283-1294 (2025), https://doi.org/10.1038/s43018-025-00976-5 (PMID 40481322); GEO GSE289246 (submitted 2025-02-10, Charite Berlin; raw FASTQ/BAM withheld for privacy, processed methylated allele frequencies released). BioGAPs `ME1_CROSSNN_SEQ_GSE289246` maps sequencing calls onto the `428,799` 450K CpG space (`139` samples [`68` MinION, `49` PromethION, `22` WGBS NovaSeq], all frozen, `0.126 GiB`, `[0.0, 1.0]`, **`71.45%` natural NaN**, `6` all-NaN cols, `23,576` zero-variance cols, SHA-256 `15974c8f2e0c...`).
- Use case: intraoperative or rapid cross-platform tumour classification from low-pass Nanopore or WGBS sequencing (`USE-1` real clinical use case, but designed as a **zero-shot OOD test cohort** for models trained on array reference sets like GSE90496 rather than standalone training). Collection: retrospective multi-centre surgical specimens sequenced on three distinct technologies without per-sample dates (`Samples: Over Time`, `Time: Lost`); type `Clinical Study` (`SPLIT-34`).
- Split: `Grouped (NON-IID)` by sequencing platform (`3` platforms) is structurally motivated by cross-technology deployment, **but breaks under severe platform-by-class confounding** (below) and tiny class counts (`BIO-TP5`).
- Siblings and duplicates: `cns_tumor_methylation_charite_epic` (GSE289137, array validation cohort of the same crossNN paper, `PROV-7` distinct modality/samples); `cns_tumor_methylation_classification` (GSE90496).
- Better data: `cns_tumor_methylation_classification` (2,801) and `mnp2_pediatric_cns_epic_methylation` (1,084) for standalone multiclass methylation classification.
- Papers and pages: Yuan et al. 2025 (above); GEO GSE289246.
- Metric: paper reports accuracy/precision/AUC with reject threshold -> fallback `log_loss` (`MET-5`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Extreme `TP-5`/`TP-8` sparsity**: `139` samples across `28` mixed CNS + pan-cancer WHO entities (`12` singletons, `18 < 3`, `22 < 5`, `24 < 10`, median=2.0, max=48 GBM); only 6 classes have `>= 5` samples! (2) **Severe `Class-dependent Recording` (`LEAK-14`/`LEAK-39`, `BIO-CC`)**: tumour type is heavily confounded with sequencing technology (`Meningioma`: `15` MinION / `1` PromethION / `0` WGBS; `NSCLC Adenocarcinoma`: `11` MinION / `0` / `0`; `Glioblastoma, IDH-wildtype`: `8` MinION / `22` PromethION / `18` WGBS; `Pilocytic astrocytoma`: `1` / `6` / `0`) — missingness rate and sequencing depth vary sharply across MinION/PromethION/WGBS and leak tumour class directly! (3) **Extreme `71.45%` missingness** + `6` all-NaN + `23,576` zero-variance columns (`CLEAN-5`, `BIO-WIDE`).
- Priority: gap + (multiclass), use case 0 (OOD transfer set, poor standalone fit), source + (*Nat Cancer*, GEO), shape - (`n=139`, 28 classes, 71.45% NaN), risk - (severe platform-by-class confounding, 18 classes < 3).

## Review

**Outcome:** not added; cross-technology external test cohort unsuitable for standalone cross-validation. The 139 frozen tumour profiles carry 71.45% missingness across 28 classes and exhibit near-one-to-one confounding between tumour entity and sequencing platform.

**Main points:** Keep exclusively as an external OOD test set for the CNS array reference?

**Issues for the curator:**

1. **Keep strictly as an external cross-technology test set rather than a standalone benchmark?**

   * **Problem:**
     - Eighteen of the 28 classes have fewer than three samples, leaving only 115 rows across 10 classes with four classes at exactly three samples each[^1].
     - Tumour type is heavily confounded with sequencing platform across MinION, PromethION, and WGBS: NSCLC (11/11), melanoma (3/3), SCLC (3/3), schwannoma (3/3), and meningioma (15/16) come almost exclusively from MinION, while glioblastoma spans all three platforms[^2].
     - Global feature missingness is 71.45% with sharp coverage differences across platforms, turning standalone cross-validation into a sequencing-platform classifier.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as standalone (implemented) | retains this cohort only as a cross-technology external test set for `cns_tumor_methylation_classification` | prevents platform-confounded standalone evaluation and respects minimum class sizes | no standalone single-table folder |
     | B | Build 10-class standalone subset (n=115) | drops 18 rare classes and splits 115 rows | adds a standalone Nanopore/WGBS folder | four classes have 1 test sample per fold; severe platform-by-class confounding |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** / **TP-8** (Must): classes with only one sample per test fold cannot support reliable evaluation.
   [^2]: **LEAK-14** / **LEAK-39** (Must): class-dependent recording where tumour types map to distinct sequencing technologies leaks the target through platform coverage and missingness.

## Reference

@article{yuan2025crossnn,
  title={crossNN is an explainable framework for cross-platform DNA methylation-based classification of tumors},
  author={Yuan, Dongsheng and Jugas, Robin and Pokorna, Petra and Sterba, Jaroslav and Slaby, Ondrej and Schmid, Simone and Siewert, Christin and Osberg, Brendan and Capper, David and Zeiner, Pia S and others},
  journal={Nature Cancer},
  volume={6},
  number={7},
  pages={1283--1294},
  year={2025},
  doi={10.1038/s43018-025-00976-5}
}
