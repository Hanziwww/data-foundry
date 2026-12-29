---
unique_name: delfi_liver_cancer_cfdna_2023
name: DELFI Plasma cfDNA Fragmentomics Hepatocellular Carcinoma Surveillance Cohort (Foda et al. 2023)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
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
original_source: Github
year: '2023'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1158/2159-8290.CD-22-0659
- https://github.com/cancer-genomics/reproduce_liver_final
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: high-risk liver-cancer surveillance cfDNA fragmentomics cohort (Foda et al. 2023 *Cancer Discovery*, `n = 433` unique patients x `985` GC-corrected fragmentomic features, `0%` NaN, compact `2.3 MB`) where `88%` of controls are clinically relevant **high-risk chronic liver disease patients** (HBV, HCV, cirrhosis) across well-balanced US & Hong Kong cohorts.
- Source: Foda, Annapragada, Boyapati et al., "Detecting liver cancer using cell-free DNA fragmentomes", *Cancer Discovery* 13(3):616-631 (2023), https://doi.org/10.1158/2159-8290.CD-22-0659; open workflow at https://github.com/cancer-genomics/reproduce_liver_final. (**Catalog provenance bug caught (`PROV-12`):** BioGAPs `datasets_catalog_expansion.yaml` mistakenly recorded PMID `36409644` [Wood et al. 2022 *Urogynecology*]; corrected here to Foda et al. 2023 DOI `10.1158/2159-8290.CD-22-0659`.) BioGAPs `ME2_DELFI_LIVER_2023` ships `433` unique patients (`167` HCC [`38.6%` pos] vs `266` non-cancer [`92` HBV, `84` cirrhosis, `58` HCV, `32` healthy]) x `985` features (`0.0023 GiB`, `0.00%` NaN, `0` all-NaN, `0` zero-variance, SHA-256 `26ca0d955ad5...`).
- Use case: hepatology surveillance blood test detecting hepatocellular carcinoma (HCC) in high-risk cirrhosis / viral-hepatitis patients (`USE-1`, `BIO-CC`); strong clinical control relevance (234/266 controls are HBV/HCV/cirrhosis), though HCC prevalence (`38.6%`) is enriched far above annual surveillance incidence (`Selection Bias`, `fit='approximate'`, `USE-8`). Collection: US discovery (`n=208`: `75` HCC / `133` high-risk controls [`36.1%` HCC]) and Hong Kong validation (`n=225`: `92` HCC / `133` controls [`40.9%` HCC]) accrued over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), one sample per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) for standalone CV (one sample per patient; 2 `collection_site` values are too few for `UnseenGroup` CV under `SPLIT-33`, though `US -> HongKong` is an excellent BioGAPs OOD transfer split).
- Siblings and duplicates: `delfi_lucas_lung_cancer_cfdna_2021` (lung) and `delfi_ovarian_cancer_cfdna_2024` (ovarian) share the 985-feature DELFI schema on disjoint cancer cohorts (`0` donor overlap, `PROV-4`/`PROV-7`).
- Better data: none in open cfDNA liver cancer surveillance (`GSE112679` lost its diagnosis labels in 2023).
- Papers and pages: Foda et al. 2023 (above); GitHub `reproduce_liver_final`.
- Metric: paper evaluates HCC detection primarily via ROC-AUC (with sensitivity at 80% specificity) -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `MET-9`, `BIO-MET`).
- Risks for /add-dataset: (1) **Site-specific control etiology shift (`BIO-CC`)**: while overall HCC prevalence is well balanced (`36.1%` US vs `40.9%` HK), `US_HighRisk_Discovery` has `58` HCV / `0` healthy controls whereas `HongKong_Validation` has `0` HCV / `32` healthy controls — drop `collection_site`, `disease_state`, `tissue_of_origin`, `patient_id`, `sample_id` (`LEAK-10`, `LEAK-33`); (2) Note `row_sum_AUC = 0.729` reflects global genome-wide fragmentation/aneuploidy z-score shift (biological cfDNA signal, not unnormalized read depth); (3) Clinical covariates & serum AFP are omitted in the harmonized fragmentomics Parquet (`USE-4`/`USE-6`).
- Priority: gap 0, use case + (high-risk cirrhosis/HBV/HCV controls, published ML model), source + (*Cancer Discovery*, reproducible GitHub), shape + (`433 x 985`, 0% NaN, compact), risk 0 (case-control enrichment, US/HK etiology mix).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/delfi_liver_cancer_cfdna_2023/dataset.py` (433 unique patients x 985 DELFI fragmentomic features); the AI recommends shipping it.

**Main points:** Keep pooled US + Hong Kong cohorts with `fit="approximate"`?

**Record judgment:** valid. High-risk HCC surveillance cohort (88% HBV, HCV, or cirrhosis controls) with balanced US/HK prevalence and strong multi-family signal (Stage B ROC-AUC 0.939 linear, 0.938 LightGBM vs 0.45–0.52 shuffled, zero warnings).

**Issues for the curator:**

1. **Pool US discovery and Hong Kong validation cohorts despite differing control etiologies?**

   * **Problem:**
     - Both sites have balanced HCC prevalence (36.1% US vs 40.9% Hong Kong), but US controls include 58 HCV and zero healthy donors whereas Hong Kong includes zero HCV and 32 healthy donors[^1].
     - Serum AFP and clinical liver-function labs from the paper are omitted from this fragmentome-only matrix[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship pooled 433-patient fragmentome table (implemented) | retains both international cohorts with `collection_site` dropped | 433 patients with 88% high-risk cirrhosis/HBV/HCV controls; clean 0-warning bundle | two sites are too few for grouped CV; omits serum AFP |
     | B | Drop the 32 healthy Hong Kong controls (n=401) | restricts strictly to cirrhosis and viral hepatitis controls | pure high-risk surveillance control group | removes 32 validated samples; slight site imbalance |

   * **Recommendation:** A, keeping the full published 433-patient cohort with `fit="approximate"`. **Decision:** A or B?

   [^1]: **BIO-CC** / **SPLIT-33**: two sites are too few for leave-one-site-out CV; site-specific etiology shifts are documented transparently.
   [^2]: **USE-4** / **USE-6**: omitted clinical markers (AFP) are declared in `fit_reason`.

## Reference

@article{foda2023detecting,
  title={Detecting liver cancer using cell-free DNA fragmentomes},
  author={Foda, Zachariah H and Annapragada, Akshaya V and Boyapati, Kavya and Bruhm, Daniel C and Vulpescu, Nicholas A and Medina, Jamie E and Mathios, Dimitrios and Cristiano, Stephen and Niknafs, Noushin and Luu, Harry T and others},
  journal={Cancer Discovery},
  volume={13},
  number={3},
  pages={616--631},
  year={2023},
  doi={10.1158/2159-8290.CD-22-0659}
}
