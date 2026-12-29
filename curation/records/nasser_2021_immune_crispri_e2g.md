---
unique_name: nasser_2021_immune_crispri_e2g
name: Nasser et al. 2021 Resting & Stimulated Immune Cell-State CRISPRi-FlowFISH Enhancer-Gene Benchmark
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Too Small
- Selection Bias
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Tiny Data
collections:
- BioGAPs
original_source: Github
year: '2021'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41586-021-03446-x
- https://github.com/EngreitzLab/ABC-GWAS-Paper
- https://raw.githubusercontent.com/EngreitzLab/ABC-GWAS-Paper/main/comparePredictorsToCRISPRData/comparisonRuns/AllCellTypes-ABC_comparison/experimentalData/experimentalData.AllCellTypes.txt
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: 409 CRISPRi-FlowFISH enhancer-gene pairs (39 positives, 9.54%) across 5 resting/stimulated immune cell states (BJAB, Jurkat, THP1), but spans only 4 chromosomes and 7 target genes with 42.7% NaN — too few independent loci for standalone grouped CV.
- Source: Nasser et al., "Genome-wide enhancer maps link risk variants to disease genes", Nature 593:238-243 (2021, doi 10.1038/s41586-021-03446-x; EngreitzLab `ABC-GWAS-Paper`, MIT); BioGAPs `CH1_NASSER_2021_IMMUNE_STIM` (`409` rows × `38` features + `13` metadata + binary `label`, `39` positives = `9.54%`, `4` chromosomes, `7` genes, `409` elements across 5 cell states [`BJAB`, `BJAB_anti-IgM_anti-CD40_4hr`, `Jurkat_anti-CD3_PMA_4hr`, `THP1`, `THP1_LPS_4hr`], `42.74%` overall NaN / `72.62%` max col NaN on `h3k27ac_signal`/`h3k4me_signal`/`ctcf_signal`).
- Use case: predict dynamic enhancer-gene regulation across immune stimulation states; fit approximate (only 7 selected immune loci). Collection `Samples: No Time Dimension`, `Entities: Recur`; type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (only `4` chromosomes [`chr10`: 393/409 = 96.1%, `chr16`: 8, `chr21`: 6, `chr1`: 2] and `7` genes -> fails the `enough-groups` check for 3-fold repeats under `SPLIT-33`, which is why BioGAPs restricts within-cohort CV to 2-fold and uses this primarily as a cross-cell-state external evaluation cohort!).
- Siblings and duplicates: `295/409` rows physically overlap BED intervals (`2` exact) with `encode_re2g_enhancer_gene_crispri` (which includes Nasser 2021 K562 rows; here non-K562 immune states). External collections: BioGAPs (`CH1_NASSER_2021_IMMUNE_STIM`).
- Better data: `gschwind_2026_heldout_crispri_e2g` (4,378 pairs, 22 chroms, 535 genes across 5 cell types including Jurkat & GM12878) is 10× larger and spans 22 chromosomes.
- Papers and pages: Nasser et al. 2021 (Nature, PMID 33828297).
- Metric: `average_precision` (AUPRC per Nasser 2021 / ENCODE-rE2G; `MET-5`, `BIO-MET`), noting `roc_auc` alternative at 9.54% positive rate; inputs none.
- Risks for /add-dataset: (1) **`Too Small` locus diversity (`4` chroms, `7` genes, `39` positives)** under `TP-5`/`SPLIT-33`/`BIO-TP5` Tier 2; (2) **6 exact duplicate feature pairs** + **4 constant-when-nonnull columns** (`promoter_is_ubiquitous_uniform`, `re2g_is_self_promoter`, `re2g_ubiquitous_expressed_gene`, `abc_target_gene_is_expressed`); (3) `42.7%` overall NaN (`72.6%` on raw ChIP signals, `58.4%` on rE2G block, mild `r=+0.054` NaN-label correlation); (4) zero CRISPR readout leakage verified; open MIT license.
- Priority: gap + (Github source thin, though biology/binary not), use case 0 (7 selected loci), source + (Nature 2021), shape 0 (`Tiny Data`, 4 chroms / 7 genes), risk - (only 4 chroms, 42.7% NaN, 4 constant & 6 duplicate cols) -> clamped to 1 for 2nd Tier.

## Review

**Outcome:** not added; too few independent genomic loci for valid grouped cross-validation. The 409-row immune stimulation CRISPRi screen concentrates 96.1% of pairs on `chr10` (89.2% on one gene, `PPIF`) and fails chromosome-blocked 3-fold splits with 14 single-class folds.

**Main points:** Leave out as unsplittable under locus-blocked cross-validation (keep for external cross-cell-state transfer only)?

**Record judgment:** valid `TBD -> 2nd Tier` (`Too Small`, `Selection Bias`). No standalone `dataset.py` was built because neither chromosome-blocked nor gene-blocked splits meet minimum minority-per-fold validity.

**Issues for the curator:**

1. **Leave out as a standalone benchmark due to unsplittable locus concentration?**

   * **Problem:**
     - Chromosome-blocked 3-fold splits (20 repeats x 3 folds) fail with 14 single-class test folds because `chr1` has only 2 rows (both positive) while `chr10` holds 393 of 409 rows (96.1%).
     - Gene-blocked splits across the 7 genes leave 365 of 409 rows (89.2%) in `PPIF` and produce test folds with as few as 1 positive and 1 negative row (training on only 44 rows when `PPIF` is held out)[^1][^2].
     - Grouping by the 5 immune cell states would place the same `PPIF` locus on both sides of every fold[^3].
   * **Background:** Measured locus breakdown of the 409 pairs (39 positives, 9.54%) across chromosomes and genes:

     | Grouping candidate | Groups | Largest group | Positives per group range | 20x3 split outcome |
     |---|---|---|---|---|
     | `chrom` | 4 | `chr10` (393 / 96.1%) | 2 to 29 (`chr1`: 2/2 pos) | 14/60 single-class test folds (error) |
     | `gene_id` | 7 | `PPIF` (365 / 89.2%) | 0 to 28 (`IL2RA`: 0/26, `IL10`: 2/2) | 0 single-class; min 1 pos / 1 neg per test fold |
     | `cell_type` | 5 | `Jurkat_anti-CD3_PMA_4hr` (98) | 5 to 10 | Leaks `PPIF` (68-78 rows/state) across all folds |

     In addition, 295 of 409 pairs overlap physical BED intervals with `encode_re2g_enhancer_gene_crispri`, and the companion `gschwind_2026_heldout_crispri_e2g` benchmark covers 4,378 pairs across 22 chromosomes and 5 cell types[^4].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out (implemented) | No standalone definition; track for external transfer only | Avoids broken single-class folds and 1-positive test splits; covered at 10x scale by `gschwind_2026_heldout_crispri_e2g` | Loses stimulated immune cell-state perturbation as a standalone table |
     | B | Add grouped by `gene_id` | Builds a 7-gene grouped definition | Retains immune-stimulation pairs in the collection | 89.2% of rows in one gene (`PPIF`); test folds drop to 1 positive and 44 training rows |

   * **Recommendation:** A, leave out as a standalone benchmark and retain only as an external cross-study transfer evaluation set. **Decision:** A or B?

   **Notes for the AI:** on B, build `datasets/_dev/biogaps/nasser_2021_immune_crispri_e2g/dataset.py` grouped on `gene_id`, dropping `promoter_is_ubiquitous_uniform`, `re2g_is_self_promoter`, `re2g_ubiquitous_expressed_gene`, `abc_target_gene_is_expressed` (`CLEAN-5`) plus 6 duplicate feature columns, and accept `groups_test_groups_few`, `groups_largest_share_high`, and `splits_test_minority_few`.

   [^1]: **TP-5** (Must): every test fold must hold enough minority units for a stable score; single-positive folds fall below the minimum floor.
   [^2]: **SPLIT-33** and **BIO-TP5** (Must): chromosome-grouped splits trigger unacceptable `splits_test_single_class` errors (14/60 folds), and gene-grouped splits drop to 1 minority row/test fold (below the Tier-1 floor of 5 minority units/fold).
   [^3]: **LEAK-17** (Must): recurring genomic loci cannot straddle train and test splits when the use case generalizes to unseen regulatory loci.
   [^4]: **PROV-6** (Should): substantial physical locus overlap with `encode_re2g_enhancer_gene_crispri`, while `gschwind_2026_heldout_crispri_e2g` spans 22 chromosomes.

## Reference

@article{nasser2021genome,
  title={Genome-wide enhancer maps link risk variants to disease genes},
  author={Nasser, Joseph and Bergman, Drew T and Fulco, Charles P and Guckelberger, Philine and Doughty, Benjamin R and Patwardhan, Tejal A and Jones, Thouis R and Nguyen, Tung H and Ulirsch, Jacob C and Lekschas, Fritz and Mualim, Kristy and Natri, Heini M and Weeks, Elle M and Munson, Glen and Kane, Michael and Kang, Helen Y and Cui, Ang and Ray, John P and Eisenhaure, Thomas M and Collins, Ryan L and Dey, Kushal and Pfister, Hanspeter and Price, Alkes L and Epstein, Charles B and Kundaje, Anshul and Xavier, Ramnik J and Daly, Mark J and Huang, Hailiang and Finucane, Hilary K and Hacohen, Nir and Lander, Eric S and Engreitz, Jesse M},
  journal={Nature},
  volume={593},
  pages={238--243},
  year={2021},
  doi={10.1038/s41586-021-03446-x}
}
