---
unique_name: beataml_ohsu_survival_multiomics
name: BeatAML 2.0 multi-center AML RNA-seq, somatic mutations & 12-month survival cohort (OHSU)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Many features
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: before 2022
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.ccell.2022.07.002
- https://datahub.assets.cbioportal.org/aml_ohsu_2022.tar.gz
- https://www.cbioportal.org/study/summary?id=aml_ohsu_2022
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: multi-center BeatAML 2.0 acute myeloid leukemia cohort (N=541 across 8 centers; 22,837 RNA-seq genes + 3,294 somatic mutation indicators + clinical baseline) predicting 12-month overall survival (`os_12m_event`), a genuine oncology prognosis decision with a natural center-grouped split, minus one point for 16.6% censoring attrition and wave-dependent administrative censoring.
- Source: Bottomly et al., "Integrative analysis of drug response and clinical outcome in acute myeloid leukemia", *Cancer Cell* 40(8):850-864 (2022, DOI 10.1016/j.ccell.2022.07.002; cBioPortal `aml_ohsu_2022`, ODbL attribution notice verified; license documented neutrally per EV-4). BioGAPs `MO1_BEATAML_OHSU` as audited: 2 blocks — `mo1_beataml.parquet` (541 patients × 22,889 cols: 22,837 log2 CPM/RPKM RNA genes + clinical/outcome metadata) and `mo1_beataml_mut.parquet` (508 × 3,296 somatic mutation counts). Target `os_12m_event`: 215 deceased (`1`), 236 alive past 12m (`0`), 90 `<NA>` (16.64% = 71 censored early + 19 missing -> 451 labeled; positive rate 47.7%).
- Use case: a hematologist-oncologist at AML diagnosis/acquisition estimating 12-month mortality risk from baseline bone-marrow/blood RNA-seq and clinical/cytogenetic workup to guide induction intensity and early transplant planning; fit approximate (16.6% right-censoring attrition before 12m under fixed-horizon projection; USE-1, BIO-CENS). Collection: multi-center cohort accrued across Waves 1–4 with no per-patient calendar diagnosis date in the table (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay` in raw BeatAML survival follow-up, projected to fixed 12m horizon; one row per patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup` on `center_id` / `tss`, 8 centers: sizes 255, 85, 62, 55, 37, 25, 11, 11) because the model transfers to another leukemia center (`[CLI.meets]` another site, `[PLACE.several]` yes); open: Centers 7 and 8 have only 11 patients each (and Center 7 has 45.5% missing `os_12m_event`), so grouped CV must aggregate small centers into folds keeping both classes present.
- Siblings and duplicates: `beataml2_ex_vivo_drug_response` (same parent study, different target: ex vivo small-molecule drug AUC/IC50 vs 12-month clinical overall survival; distinct task under PROV-7); `bullinger_aml_gene_expression_survival` (smaller older microarray AML cohort). External collections: BioGAPs (`MO1_BEATAML_OHSU`), cBioPortal (`aml_ohsu_2022`).
- Better data: none found for open-tier multi-center AML RNA-seq + somatic mutation survival (TCGA-LAML has n=200 without clinical/cytogenetic depth of BeatAML 2.0; checked GDC, cBioPortal, GEO).
- Papers and pages: Bottomly et al. 2022 *Cancer Cell* (BeatAML 2.0); Tyner et al. 2018 *Nature* (BeatAML 1.0, DOI 10.1038/s41586-018-0623-z).
- Metric: paper reports Cox C-index and Kaplan-Meier survival curves for continuous survival; for the fixed-horizon 12m binary projection no single threshold or cost matrix is fixed (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **Wave-dependent administrative censoring (`BIO-CENS` Step 0, `LEAK-24`)**: `Waves1+2` has 9.7% NA (30/350 early censored; 43.7% 12m mortality if naively dropped) whereas `Waves3+4` has 29.0% NA (36/176 early censored; 55.2% mortality) and `Both` has 33.3% NA (80.0% mortality, `chi2_p=3.33e-08`); `center_id` NA varies 3.5% (Center 1) to 45.5% (Center 7, `p=2.47e-13`) -> MUST drop `cohort` wave label from `X` and evaluate censoring bias in `## Review`; (2) strip `OS`, `OS.time`, `os_36m_event`, `censoring_status_os_12m`, `censoring_status_os_36m`, `modality_present_*`, constant col `non_aml_mdsmpn_specific_dx_at_acquisition`, and IDs (`LEAK-10`, `LEAK-41`, `CLEAN-5`); (3) 15 patients have `age_at_diagnosis < 18` (two at 0.0) despite BioGAPs calling this an "adult AML" cohort; (4) zero global z-scoring (`frac_z_like=0.0`, median gene mean 4.78); wide-omics `BIO-WIDE` memory protocol for 22,837 RNA features; secondary mutation block (508 × 3,294) documented separately for Stage 2. Open public download via cBioPortal (ODbL).
- Priority: gap 0, use case + (real oncology prognosis decision), source + (landmark BeatAML 2.0 multi-center study), shape + (451 labeled multi-center patients with 8 centers and zero z-score leakage), risk - (16.6% censoring attrition and wave-dependent censoring shift).

## Review

**Outcome:** added. Multi-center BeatAML 2.0 acute myeloid leukemia 12-month survival cohort (Clinical + 22,837 RNA-seq genes, grouped across 8 recruiting hospitals) with strong verified signal; recommended to ship.

**Main points:** Confirm 8-hospital grouped CV despite imbalanced center sizes (Center 1 = 54.5%) and 16.6% censoring attrition.

**Record judgment:** valid multi-center clinical multi-omics cohort. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed strong cross-hospital signal (Linear AUROC 0.742 vs 0.457 shuffled; LightGBM 0.762 vs 0.459).

**Issues for the curator:**

1. **Keep 8-hospital grouped CV (`center_id`) despite Center 1 holding 54.5% of labeled patients?**

   * **Problem:**
     - Center 1 contributes 246 of 451 labeled patients (54.5%), causing 8 of 60 grouped test folds to hold only tiny recruiting hospitals (smallest 6 patients / 2 deaths)[^1].
     - Features cluster strongly by recruiting hospital (57.6% same-hospital nearest neighbors vs 33.9% chance), so random IID CV would leak hospital batch and case-mix shortcuts[^2].
     - Dropping 90 early-censored/missing patients (16.6% attrition) shows higher missingness in Waves 3-4 (29.0% vs 9.7%), mitigated by dropping the `cohort` wave indicator[^3].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Grouped 3-fold CV on 8 hospitals (implemented) | holds whole `center_id` hospitals out; drops `cohort` wave flag | eliminates 57.6% hospital clustering shortcut; strong 0.762 LightGBM signal | Center 1 dominance creates unequal fold sizes (6-407 test rows) |
     | B | Stratified random IID CV with `center_id` non-feature | balances 150 test rows per fold | uniform fold sizes | leaks strong hospital batch/site clustering across folds |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Should): overall cohort has 215 deaths across 8 hospitals, with minority-count warning accepted to preserve hospital boundaries.
   [^2]: **SPLIT-6** (Must): real hospital clustering in features requires holding hospitals out intact.
   [^3]: **LEAK-24** (Must): wave-dependent censoring shift mitigated by dropping `cohort` and documenting native survival gap.

## Reference

@article{bottomly2022beataml,
  title={Integrative analysis of drug response and clinical outcome in acute myeloid leukemia},
  author={Bottomly, Daniel and Long, Nicola and Schultz, Anna Reister and Kurtz, Stephen E and Tognon, Cristina E and Johnson, Kara and Abel, Melissa and Agarwal, Anupriya and Avaylon, S and Benton, Erik and others},
  journal={Cancer Cell},
  volume={40},
  number={8},
  pages={850--864},
  year={2022},
  doi={10.1016/j.ccell.2022.07.002}
}
