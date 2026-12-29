---
unique_name: su2c_mark_nsclc_icb_2023
name: SU2C-MARK 2023 advanced NSCLC anti-PD-1/PD-L1 pre-treatment bulk RNA-seq response (Ravi et al.)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Tiny Data
- Many features
- Random (IID)
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: 2012-2019
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41588-023-01355-5
- https://zenodo.org/records/7625517
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: largest open-access pre-treatment NSCLC checkpoint-inhibitor bulk RNA-seq cohort (SU2C-MARK consortium, N=136: 52 responders / 84 non-responders; 56,165 raw gene counts, CC-BY-4.0 Zenodo), cleanly passing updated `BIO-TP5` Tier 1 (`N=136, N_min=52 >= 15`, ~17 positives/fold in 3-fold CV) with zero global z-scoring.
- Source: Ravi, Hellmann, Arniella et al., "Genomic and transcriptomic analysis of checkpoint blockade response in advanced non-small cell lung cancer", *Nature Genetics* 55(5):807-819 (2023, DOI 10.1038/s41588-023-01355-5); Zenodo `10.5281/zenodo.7625517` (CC-BY-4.0). BioGAPs `R1_SU2C_MARK_NSCLC_2023` as audited: 136 unique pre-treatment (`timepoint='pre'`) patients × 56,176 cols (56,165 HGNC raw counts, 0% missing). Target `responder` (CR 8 + PR 44 = 52 vs SD 39 + PD 45 = 84): 52 responders (`1`, 38.2%), 84 non-responders (`0`, 61.8%), 0% missing.
- Use case: a thoracic oncologist selecting anti-PD-1/PD-L1 immunotherapy for advanced NSCLC from pre-treatment tumor RNA-seq; fit direct (multi-institution clinical oncology cohort -> RECIST response; USE-1). Collection: multi-institution SU2C-MARK retrospective/prospective NSCLC cohort with no per-patient date column in BioGAPs parquet (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: institution codes are embedded as prefixes inside `sample_id`, e.g., `SU2CLC-CLE-`, worth auditing in Stage 2 for `[L-PLACE.groups]` multi-center grouping! Otherwise random 3-fold CV standalone and trial-level external fold in pooled R1 LOCO); open: check `sample_id` center prefixes in Stage 2 (`SPLIT-24`, `LEAK-14`).
- Siblings and duplicates: `jung_nsclc_icb_gse135222` (N=27 NSCLC, Tier 2) and `cho_nsclc_antipd1_gse126044` (N=16 NSCLC, Tier 3 `No`) — SU2C-MARK is 5×–8.5× larger in NSCLC (PROV-7); `imvigor210_checkpoint_response`, `cri_iatlas_checkpoint_inhibitor`. External collections: BioGAPs (`R1_SU2C_MARK_NSCLC_2023`), Zenodo.
- Better data: found as better standalone NSCLC ICB data for `jung_nsclc_icb_gse135222` and `cho_nsclc_antipd1_gse126044`; also feeds pooled BioGAPs R1 LOCO (`N=1,210`).
- Papers and pages: Ravi et al. 2023 *Nature Genetics* (PMID 37024582; harmonizes WES + RNA-seq across 393 NSCLC patients, 136 with pre-treatment RNA-seq + RECIST).
- Metric: paper reports RECIST response and immunophenotype signatures without a single fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (2) check whether institution prefixes embedded in `sample_id` (e.g., `CLE`, `DFCI`, `MSK`, `MGH`, `MDA`) allow true multi-center grouping `[L-PLACE.groups]` (and test site-by-response balance, `LEAK-14`); (3) zero global z-score leak verified (`100%` integer raw counts, `frac_z_like=0.0`, library-size `p>0.11`); `BIO-WIDE` memory protocol for 56,165 genes. Open CC-BY-4.0 Zenodo download.
- Priority: gap 0, use case + (real thoracic oncology treatment decision), source + (*Nature Genetics* 2023 + CC-BY-4.0 Zenodo), shape + (N=136, well-balanced 52 responders, 100% raw counts), risk - (compact N=136 and wide p=56,165; check institution prefixes in Stage 2).

## Review

**Outcome:** added. Multi-center advanced NSCLC immunotherapy RNA-seq cohort (N=136) grouped cleanly across 7 clinical cancer centers parsed from sample IDs; recommended to ship.

**Main points:** Confirm grouping by the 7 recruiting cancer centers parsed from `sample_id`.

**Record fields that disagree with the definition:**

- `required_split`: record `Random (IID)`, definition `Grouped`.

**Record judgment:** valid multi-center oncology cohort. Parsing `SU2CLC-<CENTER>-...` recovers 7 real cancer centers (`CLE`, `COL`, `DFC`, `MDA`, `MGH`, `MSK`, `UCD`), all containing both classes (0/60 folds missing a class), with verified cross-hospital signal (Full-matrix L2 AUROC 0.554, RF 0.538, beating 0.5 on 73% of unseen-hospital folds).

**Issues for the curator:**

1. **Confirm grouping splits on the 7 recruiting cancer centers extracted from `sample_id`?**

   * **Problem:**
     - The harmonized parquet omits an explicit hospital column, but `sample_id` prefixes encode 7 real recruiting cancer centers with 6 to 37 patients each[^1].
     - Holding out whole centers produces modest group-size imbalance (MGH 27.2%, DFC 25.0%, smallest folds holding 5-9 responders) while directly testing cross-hospital generalization[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Group by the 7 clinical centers (implemented) | stratified grouped 3-fold CV across 7 hospitals | tests true unseen-hospital deployment; 0/60 single-class folds | minor fold-size imbalance (`MGH` 27.2%) |
     | B | Random stratified IID CV | ignores center prefixes | equal 17-18 responders per fold | leaks hospital-specific RNA-seq batch and patient mix across train and test |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **SPLIT-6** (Must): real recruiting hospital groups present in the data should be held out intact.
   [^2]: **TP-5** (Should): smallest grouped test folds retain >= 5 responders, clearing the biomedical Tier-1 floor.

## Reference

@article{ravi2023su2cmark,
  title={Genomic and transcriptomic analysis of checkpoint blockade response in advanced non-small cell lung cancer},
  author={Ravi, Arvind and Hellmann, Matthew D and Arniella, Monica B and Holton, Mark and Freeman, Samuel S and Naranbhai, Vivek and Stewart, Chip and Leshchiner, Ignaty and Kim, Jaegil and Akiyama, Yo and others},
  journal={Nature Genetics},
  volume={55},
  number={5},
  pages={807--819},
  year={2023},
  doi={10.1038/s41588-023-01355-5}
}
