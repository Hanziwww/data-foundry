---
unique_name: gastric_cancer_cfdna_5hmc_gse246110
name: Fu 2024 Gastric Cancer Matched Case-Control Plasma cfDNA 5hmC Cohort (GSE246110)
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
year: '2024'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1007/s10120-024-01493-7
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246110
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: matched case-control plasma cfDNA 5hmC-Seal study for gastric cancer (`50` gastric cancer vs **`48` benign gastric disease** + `2` healthy controls, Fu et al. 2024 *Gastric Cancer*, `n = 100` x `19,100` CPM-normalized genes); outstanding clinical control relevance (`48/50` benign gastric controls) and clean CPM (`row_sum_AUC = 0.524`), placed in 2nd Tier solely due to compact sample size (`n = 100`, `p/N = 191`, `BIO-TP5` Tier 1).
- Source: Fu, Jiang, Wu et al., "Genome-wide 5-hydroxymethylcytosines in circulating cell-free DNA as noninvasive diagnostic markers for gastric cancer", *Gastric Cancer* 27(4):735-746 (2024), https://doi.org/10.1007/s10120-024-01493-7 (PMID 38584223; follow-up *PLoS One* 2025 PMID 41264656); GEO GSE246110 (First Hospital of Jilin University, China). BioGAPs `ME2_GSE246110` ships `100` unique patients (`50` gastric cancer / `50` controls [`48` benign gastric disease + `2` healthy], `50.0%` pos) x `19,100` float32 CPM-normalized gene counts (`0.013 GiB`, `0.00%` NaN, `0` all-NaN, `1,493` zero-variance cols droppable under `CLEAN-5`, `row_sum = 1,000,000.0`, `row_sum_AUC = 0.524`, SHA-256 `69d46b5cb00f...`).
- Use case: non-invasive blood triage distinguishing gastric cancer from benign gastric disease prior to endoscopy (`USE-1`, `BIO-CC`); `48/50` controls having benign gastric disease makes this one of the cleanest clinical diagnostic control groups in ME2, though 1:1 matched case-control sampling yields `fit='approximate'` (`Selection Bias`, `USE-8`). Collection: single-hospital matched case-control cohort accrued over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), one sample per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) — single site, unique donors (`100/100`), no date column; repeated 3-fold CV (`20x3`, `SPLIT-33`) leaves ~17 minority controls/test fold (`BIO-TP5` Tier 1 eligible).
- Siblings and duplicates: `cfdna_5hmc_cancer_detection` (GSE89570, Li 2017 — note Fu et al. used GSE89570 as external test set!), `pancancer_cfdna_5hmc_gse202988` (GSE202988), `gi_cancer_cfdna_medip_gse186575` (GSE186575, MeDIP). No duplicate (`PROV-4`).
- Better data: `pancancer_cfdna_5hmc_gse202988` (`n=524`) is larger but uses healthy controls rather than benign gastric disease.
- Papers and pages: Fu et al. 2024 *Gastric Cancer* (above); Fu et al. 2025 *PLoS One* (`10.1371/journal.pone.0335654`).
- Metric: paper evaluates diagnostic model primarily via ROC-AUC (`0.95` train / `0.87` val / `0.90` ext test) -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `BIO-MET`).
- Risks for /add-dataset: (1) **Small cohort (`BIO-TP5`)**: `n = 100` (`50+/50-`), high-variance regime with `p/N = 191` (`19,100` features); (2) **Matched case-control `Selection Bias`** (`50%` prevalence, `USE-8`); (3) `1,493` zero-variance columns to drop via `CLEAN-5`; drop `sample_id`, `patient_id`, `tissue_of_origin`, `disease_state`, `collection_site`.
- Priority: gap 0, use case + (48/50 benign gastric disease controls, published ML model), source + (*Gastric Cancer*, GEO), shape - (`n=100`, `p=19,100`), risk 0 (clean CPM, small `n`).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/gastric_cancer_cfdna_5hmc_gse246110/dataset.py` (100 unique patients x 17,607 non-constant CPM 5hmC genes); the AI recommends reviewing whether compact `n=100` fits 2nd Tier or main inclusion.

**Main points:** Accept compact `n=100` matched benign-control cohort despite high `p/N`?

**Record judgment:** valid 2nd Tier candidate. Clinically strong control group (48/50 benign gastric disease) with clean CPM normalization (`row_sum_AUC = 0.524`) and high multi-family signal (Stage B ROC-AUC 0.961 linear, 0.965 LightGBM vs 0.38–0.49 shuffled).

**Issues for the curator:**

1. **Keep or park at 2nd Tier given compact sample size (`n=100`, `p=17,607`)?**

   * **Problem:**
     - The cohort has 50 gastric cancers and 50 controls (16–17 controls per test fold in 3-fold CV), clearing minimum minority-fold requirements while remaining compact relative to 17,607 gene features[^1].
     - Seventeen sparse low-count gene pairs across distinct genes share identical vectors over 100 samples[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep at 2nd Tier with full 17,607 genes (implemented) | ships definition under BioGAPs with accepted sparse-duplicate warning | clinically realistic benign gastric controls; strong signal; zero depth leak | compact `n=100` gives higher split variance |
     | B | Promote to main Tier-1 candidate | raises record suggestion to `Yes` | adds rare benign-control GI liquid biopsy | small single-hospital sample size |

   * **Recommendation:** A, keeping `TBD -> 2nd Tier` for human review. **Decision:** A or B?

   [^1]: **BIO-TP5** / **TP-5**: `N_min = 50 >= 15` clears the Tier-1 biomedical floor (16–17 minority rows per test fold).
   [^2]: **CLEAN-22**: distinct genomic loci are not dropped solely because sparse counts coincide in a compact sample.

## Reference

@article{fu2024genome,
  title={Genome-wide 5-hydroxymethylcytosines in circulating cell-free DNA as noninvasive diagnostic markers for gastric cancer},
  author={Fu, Yingli and Jiang, Jing and Wu, Yanhua and Cao, Donghui and Jia, Zhifang and others},
  journal={Gastric Cancer},
  volume={27},
  number={4},
  pages={735--746},
  year={2024},
  doi={10.1007/s10120-024-01493-7}
}
