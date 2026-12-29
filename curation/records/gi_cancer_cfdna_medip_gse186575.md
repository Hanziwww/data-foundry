---
unique_name: gi_cancer_cfdna_medip_gse186575
name: Tao 2023 Gastrointestinal Cancer Plasma cfDNA MeDIP-seq Cohort (GSE186575)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1016/j.xcrm.2023.101281
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE186575
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: single-centre plasma cfDNA MeDIP-seq cohort for gastrointestinal cancers (`35` gastric + `32` colorectal vs `31` healthy controls, Tao et al. 2023 *Cell Rep Med*, `n = 98` x `58,288` CPM-normalized features); clean CPM normalization (`row_sum_AUC = 0.517`) and unique donors, downgraded to 2nd Tier by small sample size (`n = 98`, `31` controls -> `BIO-TP5` Tier 1 borderline) and healthy-control `Selection Bias`.
- Source: Tao, Xing, Zuo et al., "Cell-free multi-omics analysis reveals potential biomarkers in gastrointestinal cancer patients' blood", *Cell Reports Medicine* 4(11):101281 (2023), https://doi.org/10.1016/j.xcrm.2023.101281 (PMID 37992683); GEO GSE186575 (sub-series of GSE186607, Tsinghua University / Peking University First Affiliated Hospital). BioGAPs `ME2_GSE186575` ships `98` unique patients (`67` GI cancer [`35` STAD, `32` CRC, `68.4%` pos] vs `31` healthy controls) x `58,288` float32 CPM-normalized features (`0.044 GiB`, `0.00%` NaN, `0` all-NaN, `0` zero-variance, per-sample `row_sum = 1,000,000.0`, `row_sum_AUC = 0.517`, SHA-256 `ea2d7017f946...`).
- Use case: non-invasive blood detection of gastric/colorectal cancer (`USE-1`, `BIO-CC`); cases vs healthy controls from one Beijing hospital (`68.4%` prevalence -> `Selection Bias`, `fit='approximate'`, `USE-8`). Collection: single-centre case-control cohort recruited over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), one sample per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) — single site (`PKU_Beijing`), unique donors (`98/98`), no date column. Repeated 3-fold CV (`20x3`, `SPLIT-33`) leaves ~10 controls/test fold (`BIO-TP5` Tier 1 eligible).
- Siblings and duplicates: `gse243474_cfdna_medip_profiles` (301 MeDIP) and `cfmedip_plasma_cancer_detection` (93 pediatric cfMeDIP) are distinct MeDIP cohorts (`PROV-4`). Paired cfRNA sub-series lives in GSE186607 (not in this track).
- Better data: `gastric_cancer_cfdna_5hmc_gse246110` has benign GI controls (though 5hmC, `n=100`); `pancancer_cfdna_5hmc_gse202988` (`n=524`) is larger.
- Papers and pages: Tao et al. 2023 (above); GEO GSE186575.
- Metric: paper evaluates multi-omic cancer detection via ROC-AUC -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Small cohort (`BIO-TP5`, `TP-5`)**: `n = 98` (`31` controls -> ~10/fold under 3-fold CV, high variance); keep binary `cancer_status` rather than 3-way `tissue_of_origin`; (2) **Case-control `Selection Bias` (`BIO-CC`, `USE-8`)**: healthy controls only (`0` benign GI disease controls), single hospital; (3) Ultra-wide `58,288` features (`p/N = 595` -> `BIO-WIDE` protocol); (4) Drop `sample_id`, `patient_id` (contains `CRC`/`STAD` prefix! `LEAK-33`), `tissue_of_origin`, `disease_state`, `collection_site`.
- Priority: gap 0, use case 0 (healthy-only controls, approximate fit), source + (*Cell Rep Med*, GEO), shape - (`n=98`, `p=58,288`), risk 0 (clean CPM, small `n`).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/gi_cancer_cfdna_medip_gse186575/dataset.py` (98 unique patients x 58,288 CPM plasma MeDIP-seq regions); the AI recommends keeping at 2nd Tier due to compact `n=98` and healthy-only controls.

**Main points:** Keep at 2nd Tier as a compact single-hospital cfMeDIP cohort?

**Record judgment:** valid 2nd Tier candidate. Clean CPM normalization (`row_sum_AUC = 0.517`), deterministic shuffling removes raw GEO class ordering, and both model families beat shuffled labels cleanly (Stage B ROC-AUC 0.721 linear, 0.737 LightGBM vs 0.49–0.50 shuffled).

**Issues for the curator:**

1. **Keep binary GI cancer detection at 2nd Tier (`n=98`, `31` controls)?**

   * **Problem:**
     - The cohort has 67 GI cancers (35 gastric, 32 colorectal) and 31 healthy controls (10–11 controls per test fold) across 58,288 genomic regions (`p/N = 595`)[^1].
     - All controls are healthy volunteers from one hospital rather than benign GI disease patients[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep binary target at 2nd Tier (implemented) | evaluates GI cancer vs healthy controls with 10–11 controls per test fold | clears minimum minority-fold floor; clean CPM; verified signal | small sample size; healthy-only controls |
     | B | Leave out as too small / redundant | excludes GSE186575 | avoids high-variance `n=98` estimates | loses the only open GI cfMeDIP-seq cohort |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **BIO-TP5** / **TP-5**: `N_min = 31 >= 15` clears the Tier-1 standalone biomedical floor (10–11 controls per test fold).
   [^2]: **USE-8** / **BIO-CC**: healthy-only case-control design warrants `fit="approximate"` and `Selection Bias`.

## Reference

@article{tao2023cell,
  title={Cell-free multi-omics analysis reveals potential biomarkers in gastrointestinal cancer patients' blood},
  author={Tao, Yuhuan and Xing, Shaozhen and Zuo, Shuai and Bao, Pengfei and Jin, Yunfan and Li, Yu and Li, Yingchao and Wu, Ying and Chen, Si and Wang, Xiaoqing and others},
  journal={Cell Reports Medicine},
  volume={4},
  number={11},
  pages={101281},
  year={2023},
  doi={10.1016/j.xcrm.2023.101281}
}
