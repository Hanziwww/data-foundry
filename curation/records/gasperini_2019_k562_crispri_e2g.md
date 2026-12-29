---
unique_name: gasperini_2019_k562_crispri_e2g
name: Gasperini et al. 2019 At-Scale K562 CRISPRi Perturb-seq Enhancer-Gene Screen (GSE120861)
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
year: '2019'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.cell.2018.11.029
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE120861
- https://ftp.ncbi.nlm.nih.gov/geo/series/GSE120nnn/GSE120861/suppl/GSE120861_all_deg_results.at_scale.txt.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 78,378 K562 CRISPRi enhancer-gene pairs (670 confirmed regulatory links, 0.85% positive) with 35 pre-joined chromatin, 3D-contact, and ABC/rE2G epigenomic features across 23 chromosomes, the largest single genome-wide CRISPRi enhancer-gene screen.
- Source: Gasperini et al., "A Genome-wide Framework for Mapping Gene Regulation via Cellular Genetic Screens", Cell 176(1-2):377-390.e19 (2019; online 2019-01-03; doi 10.1016/j.cell.2018.11.029; GEO GSE120861, `GSE120861_all_deg_results.at_scale.txt.gz`, Open Access); BioGAPs `CH1_GASPERINI_2019_K562` joins K562 epigenomic/ABC/rE2G predictors (`78,378` rows × `35` features + `13` metadata + binary `label`, `670` positives = `0.85%`, `10.34%` overall NaN / `14.22%` max col NaN, `23` chromosomes [all 23 with positives], `10,494` genes, `5,720` candidate enhancer elements).
- Use case: a functional-genomics researcher or GWAS fine-mapping team ranks candidate non-coding enhancer-gene pairs from baseline epigenomic assays (DNase/ATAC, H3K27ac, Hi-C contact, TSS distance) to prioritize experimental CRISPRi validation or nominate causal GWAS target genes; fit approximate (K562 leukemia cell line stands in for primary tissues, and candidate enhancers were pre-selected by H3K27ac/DHS marks). Collection `Samples: No Time Dimension`, `Entities: Recur` (elements and genes recur across cis pairs within 1 Mb); type `Experimental Results` (designed Perturb-seq screen, SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (hold out whole chromosomes `chrom` or bipartite locus-gene clusters so neither enhancers nor target genes straddle train/test; `[EXP.meets]` unseen genomic loci -> `[EXP.kind-key]` yes, 23 chromosomes); open: cross-cell-type generalization is untested within K562.
- Siblings and duplicates: `encode_re2g_enhancer_gene_crispri` (`CH1_ENCSR998YDI`, `TBD -> 2nd Tier`, `10,356` K562 pairs) integrates a `5,299`-row filtered subset of Gasperini 2019 alongside Nasser 2021 and Schraivogel 2020 — BioGAPs's BED audit finds `44,786` physical BED-interval overlapping rows between the two tables (`PROV-6` partial overlap: Gasperini at-scale is 7.6× larger across 10,494 genes vs 2,113, curator decides whether both or one enters); `gschwind_2026_heldout_crispri_e2g` and IGVF CH1 modules are distinct screens/cell types. External collections: BioGAPs (`CH1_GASPERINI_2019_K562`), ENCODE-rE2G.
- Better data: `encode_re2g_enhancer_gene_crispri` (harmonized K562 multi-screen training set) and `gschwind_2026_heldout_crispri_e2g` (multi-cell-type held-out benchmark) are companion sets from the same field; no larger single-cell-type CRISPRi at-scale screen found.
- Papers and pages: Gasperini et al. 2019 (Cell, PMID 30612741); Fulco et al. 2019 (Nat Genet, ABC model); Gschwind et al. 2026 (Nature, ENCODE-rE2G).
- Metric: `average_precision` (AUPRC/PR-AUC) per ENCODE-rE2G / Fulco et al. 2019 / Gschwind et al. 2026, which explicitly rank enhancer-gene predictors by AUPRC on top-ranked hits at `<1%` positive rate (`MET-5`, `MET-9`, `BIO-MET`); inputs none.
- Risks for /add-dataset: (1) **Zero CRISPR readout leakage verified** (`EffectSize`, `pValue`, `Significant` absent); (2) **5 exact duplicate feature pairs** must be deduplicated in `_clean()` (`re2g_element_overlap_flag == abc_element_overlap_flag`, `re2g_normalized_dnase_prom == abc_normalized_dhs_prom`, `re2g_3d_contact == abc_hic_contact_pl_scaled_adj`, `re2g_abc_score == abc_score`, `abc_activity_base == abc_normalized_dhs`); (3) **`abc_target_gene_is_expressed` is constant `1.0` when non-null** (`14.2%` NaN -> drop as pure missingness indicator, `CLEAN-5`); (4) drop `pair_id`, `dataset_id`, `cell_type`, `screen_id`, `reference`, `chromStart`, `chromEnd`, `startTSS`, `endTSS`, `element_id`, `gene_id`, `gene_ensembl_id` (`LEAK-33`); (5) check whether unsupervised biophysical `abc_score` alone matches GBDTs (`TP-4`; univariate `|r|=0.270`, unlikely trivial); (6) natural `10.3%` NaN (unmapped ABC/rE2G rows) has `|r| < 0.05` with `label`; open GEO download via BioGAPs warehouse.
- Priority: gap 0, use case + (direct regulatory-genomics prioritization), source + (Cell 2019 + GEO), shape + (78,378 rows, 23 chromosome groups), risk - (BED overlap with ENCSR998YDI, 5 duplicate columns).

## Review

**Outcome:** added. Clean 78,378-pair K562 genome-wide CRISPRi enhancer-gene screen across 23 chromosomes with 29 deduplicated features, zero task-probe flags, and strong cross-chromosome signal; the AI recommends shipping it.

**Main points:** Confirm keeping alongside `encode_re2g_enhancer_gene_crispri` despite partial Gasperini K562 subset overlap (issue 1)?

**Record judgment:** valid `TBD -> Yes`.

**Issues for the curator:**

1. **Keep the full 78,378-pair at-scale screen alongside `encode_re2g_enhancer_gene_crispri`?**

   * **Problem:**
     - `encode_re2g_enhancer_gene_crispri` incorporates a 5,299-row filtered subset of Gasperini 2019 K562 pairs that physically overlap loci in this 78,378-row at-scale screen[^1].
     - The two tables differ substantially in size (78,378 vs 10,356 pairs), gene coverage (10,494 vs 2,113 genes), positive prevalence (0.85% vs 4.55%), and feature set (29 vs 40 features).
   * **Experiments:** Official chromosome-blocked probes confirm clean learnability with zero flags and zero cross-fold copies:

     | Family | AUPRC | ROC AUC | vs Dummy AUPRC | Notes |
     |---|---|---|---|---|
     | Dummy | 0.0087 | 0.500 | +0.000 | 0.85% positive rate |
     | Single feature (`tss_distance`/`abc_score`) | 0.0901 | 0.816 | +0.081 | Beats dummy |
     | LightGBM | 0.1405 | 0.864 | +0.132 | Best ROC AUC; IID-grouped gap +0.011 |
     | Linear | 0.1556 | 0.864 | +0.147 | Best AUPRC; beats dummy on 100% of splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep standalone (implemented) | Ships the full 78,378-pair at-scale screen | Largest single genome-wide CRISPRi screen (10,494 genes); zero task-probe flags | Overlaps the 5,299-row Gasperini subset in `encode_re2g_enhancer_gene_crispri` |
     | B | Drop in favor of ENCSR998YDI | Retires this record as overlapping | Zero K562 overlap across CH1 datasets | Discards 7.6x more pairs and 8,381 additional target genes |

   * **Recommendation:** A, keeping the full at-scale screen (7.6x larger and cleaner task spread with zero flags). **Decision:** A or B?

   [^1]: **PROV-6** (Should): document partial overlap between sibling screens from the same publication so curators can balance coverage against redundancy.

## Reference

@article{gasperini2019genome,
  title={A Genome-wide Framework for Mapping Gene Regulation via Cellular Genetic Screens},
  author={Gasperini, Molly and Hill, Andrew J and McFaline-Figueroa, Jos{\'e} L and Martin, Beth and Kim, Seungsoo and Zhang, Melissa D and Jackson, Dana and Leith, Anh and Schreiber, Jacob and Noble, William S and Trapnell, Cole and Ahituv, Nadav and Shendure, Jay},
  journal={Cell},
  volume={176},
  number={1-2},
  pages={377--390.e19},
  year={2019},
  doi={10.1016/j.cell.2018.11.029}
}
