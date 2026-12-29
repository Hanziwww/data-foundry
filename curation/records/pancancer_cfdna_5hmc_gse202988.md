---
unique_name: pancancer_cfdna_5hmc_gse202988
name: Shao 2024 Multi-Cancer Plasma cfDNA 5hmC-Seal Cohort (GSE202988)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE202988
- https://doi.org/10.3390/cells13040298
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: largest clean open-access genome-wide plasma cfDNA 5hmC-Seal multi-cancer cohort (`n = 524` unique patients x `28,760` CPM-normalized gene features across 5 major solid cancers + controls, Shao & Li, Houston Methodist, GEO GSE202988), with verified `row_sum = 1,000,000` (`row_sum_AUC = 0.502`, zero library-depth leak) and no hospital-prefix confounding.
- Source: GEO GSE202988 ("Cell-free DNA 5-hydroxymethylcytosine as a marker for common cancer detection", submitted 2022-05-13, public 2024-02-28, Jianming Shao & Zejuan Li, Houston Methodist Hospital; linked PubMed 38391911: Shao et al., *Cells* 13(4):298, 2024, https://doi.org/10.3390/cells13040298). GEO summary mentions 384 cancer patients (6 types incl. bladder) + 221 controls (605 total); BioGAPs `ME2_GSE202988` retains `524` QC-passing unique patients (`343` cancer [`65.5%` pos: Prostate 125, Breast 62, Lung 57, Kidney 54, Colorectal 45] vs `181` non-cancer controls) x `28,760` float32 CPM-normalized gene features (`0.078 GiB`, `0.00%` NaN, `0` all-NaN, `1,091` zero-variance cols droppable under `CLEAN-5`, `row_sum = 1,000,000.0`, `row_sum_AUC = 0.502`, SHA-256 `c0b8a8136ddf...`).
- Use case: minimally invasive multi-cancer early detection (and optional tissue-of-origin classification) from plasma cfDNA 5hmC (`USE-1`, `BIO-CC`); diagnosed cancer cases vs non-cancer controls (`65.5%` cancer prevalence -> `Selection Bias`, `fit='approximate'`, `USE-8`). Collection: single-institution clinical case-control cohort collected over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), one sample per patient (`524/524` unique); type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) — single site (`GSE202988_MultiCancer_5hmC`), unique donors, no date or batch column released in GEO.
- Siblings and duplicates: `cfdna_5hmc_cancer_detection` (GSE89570, Li 2017, China/US, 412 plasma with 1:1 hospital confounding), `aml_cfdna_5hmc_gse163846` (same Houston Methodist lab, AML, `PROV-7` disjoint cancer/cohort), `gastric_cancer_cfdna_5hmc_gse246110` (Fu 2024, Jilin, `n=100`).
- Better data: strongest clean open genome-wide 5hmC liquid biopsy cohort (`GSE112679` lost labels; `GSE263030` PLCO masks labels behind NCI CDAS).
- Papers and pages: Shao et al. 2024 *Cells* (linked on GEO, covers lung subset); GEO GSE202988.
- Metric: paper/GEO evaluates cancer detection via ROC-AUC -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Case-control `Selection Bias` (`BIO-CC`, `USE-8`)**: `65.5%` cancer prevalence vs healthy controls; (2) **Drop `patient_id` (`LEAK-33`)**: encodes organ prefix (`CR_`, `BR_`, etc.); also drop `sample_id`, `tissue_of_origin`, `disease_state`, `collection_site`; (3) **Cohort subset provenance (`PROV-12`)**: document why BioGAPs retains `524` of the `605` GEO samples (bladder cancer / QC filtering); (4) `1,091` zero-variance cols (`CLEAN-5`) and `28,760` cols (`BIO-WIDE`).
- Priority: gap 0, use case + (multi-cancer liquid biopsy, clean CPM), source 0 (GEO + linked lung paper), shape + (`524` rows, `181` controls), risk 0 (case-control enrichment, single institution).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/pancancer_cfdna_5hmc_gse202988/dataset.py` (524 unique patients x 27,669 non-constant CPM 5hmC genes); the AI recommends shipping it.

**Main points:** Confirm binary pan-cancer detection vs 6-way organ classification?

**Record judgment:** valid. Cleanest large open-access plasma 5hmC cohort (524 unique donors, zero library-depth leak `row_sum_AUC = 0.502`, zero warnings, Stage B ROC-AUC 0.888 linear / 0.836 LightGBM vs 0.49–0.52 shuffled).

**Issues for the curator:**

1. **Target binary cancer detection (`cancer_status`) or 6-way `tissue_of_origin`?**

   * **Problem:**
     - Binary cancer detection (343 cancers across 5 solid organs vs 181 controls) directly matches multi-cancer early detection with 60 controls per test fold and zero rare-class issues[^1].
     - Six-way organ classification (`control` 181, `Prostate` 125, `Breast` 62, `Lung` 57, `Kidney` 54, `Colorectal` 45) is also feasible at 15–18 rows per test fold for the smallest cancer class.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Binary `cancer_status` (implemented) | predicts cancer presence vs non-cancer | matches primary BioGAPs ME2 task and DELFI/cfMeDIP binary liquid biopsy benchmarks; zero class-imbalance fragility | aggregates five distinct solid tumour types |
     | B | Multiclass 6-way `tissue_of_origin` | predicts control or specific cancer organ | tests multi-class tissue-of-origin localization | mixes sex-specific cancers (prostate, breast) into one multiclass target without sex covariate |

   * **Recommendation:** A, keeping sex-specific organ confounding out of the target. **Decision:** A or B?

   [^1]: **BIO-CC** / **USE-1**: binary multi-cancer detection matches the stated clinical screening/diagnostic use case cleanly.

## Reference

@article{shao2024cell,
  title={Cell-free DNA 5-hydroxymethylcytosine signatures for lung cancer prognosis},
  author={Shao, Jianming and Olsen, Randall J and Kasparian, Saro and He, Chuan and Bernicker, Eric H and Li, Zejuan},
  journal={Cells},
  volume={13},
  number={4},
  pages={298},
  year={2024},
  doi={10.3390/cells13040298}
}
