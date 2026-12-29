---
unique_name: rose_urothelial_icb_gse176307
name: Rose 2021 metastatic urothelial cancer anti-PD-1/PD-L1 pre-treatment bulk RNA-seq response (GSE176307)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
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
original_source: GOV Website
year: '2021'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41416-021-01488-6
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE176307
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: pre-treatment bulk RNA-seq of 87 metastatic urothelial carcinoma (BLCA) patients treated with anti-PD-1/PD-L1 therapy (16 responders / 71 non-responders; 58,259 TPM genes, 11,358 zero-var), passing updated `BIO-TP5` Tier 1 (`N=87 >= 40, N_min=16 >= 15`, ~5.3 positives/test fold), placed in 2nd Tier standalone because `imvigor210_checkpoint_response` is 3.4× larger for the same BLCA task while GSE176307 serves as an ideal independent validation cohort inside pooled R1 LOCO.
- Source: Rose et al., "Fibroblast growth factor receptor 3 alterations and response to immune checkpoint inhibition in metastatic urothelial cancer: a real world experience", *British Journal of Cancer* 125(9):1251-1260 (2021, DOI 10.1038/s41416-021-01488-6); NCBI GEO `GSE176307`. BioGAPs `R1_GSE176307` as audited: 87 unique pre-treatment (`timepoint='pre'`) patients × 58,270 cols (58,259 HGNC TPM genes, 0% missing, 11,358 zero-var -> 46,901 active genes). Target `responder` (CR 7 + PR 9 = 16 vs SD 4 + PD 67 = 71): 16 responders (`1`, 18.4%), 71 non-responders (`0`, 81.6%), 0% missing.
- Use case: a medical oncologist predicting anti-PD-1/PD-L1 objective response in metastatic urothelial cancer from pre-treatment tumor RNA-seq; fit direct (real-world clinical oncology cohort -> RECIST response; USE-1). Collection: real-world multi-center urothelial cohort without per-patient date or center column in GEO (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: no site column in GEO; external site transfer tested in pooled R1 LOCO); open: none.
- Siblings and duplicates: `imvigor210_checkpoint_response` (N=298 BLCA, 3.4× larger, PROV-7), `snyder_2017_urothelial_atezolizumab` (N=21 BLCA, Tier 3 `No`), `cri_iatlas_checkpoint_inhibitor`. External collections: BioGAPs (`R1_GSE176307`), NCBI GEO.
- Better data: `imvigor210_checkpoint_response` (N=298, 68 responders) is 3.4× larger for standalone urothelial ICB response; GSE176307 adds crucial real-world external validation in pooled R1 LOCO.
- Papers and pages: Rose et al. 2021 *Br J Cancer* (UNC real-world BLCA ICB cohort).
- Metric: paper evaluates RECIST response and survival without a fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (2) drop 11,358 (19.5%) zero-variance gene columns (`CLEAN-5`); (3) **Borderline minority count (`BIO-TP5` Tier 1)**: 16 positives -> ~5.3 positives/test fold in 3-fold CV (requires accepting `splits_test_minority_few` warning + multi-family signal verification `TP-2`); (4) zero global z-score leak verified (`frac_z_like=0.0`, median mean 3.98); `BIO-WIDE` protocol for 46,901 active genes. Open public GEO download.
- Priority: gap 0, use case + (real-world BLCA oncology decision), source + (*Br J Cancer* + GEO), shape 0 (N=87, 16 positives -> 5.3/fold), risk - (larger BLCA cohort `imvigor210_checkpoint_response` exists; high variance at 5.3 positives/fold).

## Review

**Outcome:** added. Real-world metastatic urothelial carcinoma ICB cohort (N=87, 16 responders) with strong cross-validated signal; curator weighs small minority count per fold.

**Main points:** Keep standalone Tier-1 cohort (5-6 responders/fold, strong Linear AUROC 0.707) or restrict to pooled R1 LOCO?

**Record judgment:** valid small-N oncology cohort. Clears Tier-1 floor (N=87 >= 40, N_min=16 >= 15) with zero leaks and strong Stage-B signal (Linear AUROC 0.707 vs 0.471 shuffled).

**Issues for the curator:**

1. **Keep `rose_urothelial_icb_gse176307` standalone despite having 5-6 responders per test fold?**

   * **Problem:**
     - With 87 patients and 16 responders (18.4%), each 3-fold test split holds 5-6 responders, triggering the low-minority-count check[^1].
     - Despite small N, Stage-B probes show strong reproducible signal (Linear AUROC 0.707 vs 0.471 shuffled; zero leaks).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep standalone (implemented) | ships N=87 real-world BLCA cohort with accepted minority warning | clears biomedical Tier-1 floor (`N_min >= 15`) with strong 0.707 signal | higher per-fold variance (5-6 positives/fold) |
     | B | Restrict to pooled R1 LOCO only | parks standalone definition as `2nd Tier` | evaluates all 87 patients together as one external test fold | loses standalone real-world BLCA cohort |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Should): biomedical small-N policy accepts Tier-1 prospective cohorts with N >= 40 and N_min >= 15 (>= 5 minority/fold).

## Reference

@article{rose2021urothelial,
  title={Fibroblast growth factor receptor 3 alterations and response to immune checkpoint inhibition in metastatic urothelial cancer: a real world experience},
  author={Rose, Tracy L and Weir, William H and Mayhew, Gregory M and Shibata, Yukiko and Eulitt, Patrick and Uronis, Joshua M and Zhou, Mi and Shah, Marni and Khalil, Dalia and Hayward, Michele C and others},
  journal={British Journal of Cancer},
  volume={125},
  number={9},
  pages={1251--1260},
  year={2021},
  doi={10.1038/s41416-021-01488-6}
}
