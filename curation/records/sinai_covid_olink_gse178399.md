---
unique_name: sinai_covid_olink_gse178399
name: Mount Sinai hospitalized COVID-19 admission serum Olink Target 96 mortality cohort (GSE178399)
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
- Random (IID)
collections:
- BioGAPs
original_source: GOV Website
year: '2022'
collection_period: Apr 2020 - Jun 2020
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1126/scitranslmed.abn5168
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE178399
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: prospective Mount Sinai admission serum Olink Target 96 Inflammation cohort (N=288, 92 proteins + baseline age & asthma) predicting in-hospital mortality (48 deceased / 240 survived), a genuine hospital admission prognosis task, minus one point for confirmed upstream cohort-wide z-scoring (`LEAK-30`) in the GEO release.
- Source: Chen, Park, Del Valle, Merad et al., "A shift in lung macrophage composition is associated with COVID-19 severity and recovery", *Science Translational Medicine* 14(662):eabn5168 (2022, DOI 10.1126/scitranslmed.abn5168); NCBI GEO `GSE178399` (Mount Sinai COVID-19 Biobank). BioGAPs `PR1_GSE178399_SINAI_COVID_OLINK` as audited: 288 unique patients at first admission draw × 104 cols (92 Olink Inflammation proteins + `clin_age`, `clin_asthma` + IDs/target). Target `in_hospital_mortality`: 48 deceased (`1`, 16.7%), 240 survived (`0`), 0% missing; passes updated `BIO-TP5` Tier 1 (`N=288 >= 40, N_min=48 >= 15`).
- Use case: an admitting hospitalist assessing in-hospital mortality risk from admission serum inflammatory cytokines (Olink Target 96) and basic demographics to guide monitoring and early anti-inflammatory therapy; fit direct (prospective admission biobank -> in-hospital death; USE-1). Collection: hospitalized COVID-19 patients enrolled at one hospital (Mount Sinai, New York, spring 2020) without per-patient calendar admission dates in GEO (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 admission row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: single hospital Mount Sinai, 1 row/patient; transfer to another hospital untested) because the model transfers to other hospitals (`[CLI.meets]` another site, `[PLACE.several]` no, `[PLACE.units]` no); open: none.
- Siblings and duplicates: `filbin_2021_mgh_covid_olink`, `demichev_2022_covid_icu_proteomics` (distinct hospitals and panels, PROV-7); `covid_aki_somascan_gse225349` (also Mount Sinai Biobank, different SomaScan v4 assay and AKI/COVID+ target; note potential partial donor overlap across Mount Sinai biobank cohorts if both enter, PROV-4). External collections: BioGAPs (`PR1_GSE178399_SINAI_COVID_OLINK`), NCBI GEO.
- Better data: `filbin_2021_mgh_covid_olink` (N=383, 1,429 un-scaled Olink proteins, 0% z-score leak) is larger and un-scaled; `sinai_covid_olink_gse178399` remains a compact, targeted 92-protein panel benchmark.
- Papers and pages: Chen et al. 2022 *Sci Transl Med* (and Del Valle et al. 2020 *Nat Med* parent Mount Sinai cytokine program).
- Metric: paper analyzes cytokine associations and survival trajectories without a single fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **Confirmed upstream cohort-wide z-scoring (`LEAK-30`)**: across all 92 proteins, means IQR is `[-0.062, +0.067]` (median `-0.0077`) and stds IQR is `[0.925, 0.986]` (median `0.954`; `frac_z_like=12.0%`, `frac_zero_centered=33.7%`), reflecting z-scoring across the broader longitudinal GEO matrix before selecting baseline admission draws; un-scaled raw NPX is not released on GEO, so Stage 2 must declare `Potential leak, kept on purpose:` (weak scale-only transform without target leakage) and surface in `## Review` (`PROV-13`, `LEAK-30`); (2) drop ID/metadata cols (`sample_id`, `donor_id`, `gsm_accession`, `dataset_id`, `platform`, `specimen_type`, `batch_id`, `primary_target_*`). Open public GEO download.
- Priority: gap 0, use case + (direct hospital admission mortality prognosis), source + (*Sci Transl Med* + NCBI GEO), shape + (288 patients, 48 deaths, compact 94-feature matrix, 0% NA), risk - (confirmed upstream cohort-wide z-scoring `LEAK-30`).

## Review

**Outcome:** added. Hospitalized COVID-19 plasma Olink Target 96 severity cohort with documented upstream cohort-wide z-scoring; curator decides whether to keep alongside un-scaled MGH sibling.

**Main points:** Keep despite upstream cohort-wide z-scoring, or retire in favor of un-scaled `filbin_2021_mgh_covid_olink`?

**Record judgment:** valid clinical endpoint with upstream preprocessing caveat. Official task probe beats dummy on 100% of splits (RF AUROC 0.811, LightGBM 0.800, Linear 0.798 vs 1-feature 0.622; `no_spread`), but GEO releases only cohort-wide z-scored values.

**Issues for the curator:**

1. **Keep the cohort-wide z-scored Sinai Olink table or retire it in favor of un-scaled MGH Olink?**

   * **Problem:**
     - All 92 Olink proteins in the public GEO release were z-scored across the full cohort before release (means IQR [-0.062, +0.067], stds IQR [0.925, 0.986]), and raw un-scaled NPX is not available[^1].
     - Un-scaled sibling `filbin_2021_mgh_covid_olink` (N=383, 1,446 proteins) already covers COVID-19 Olink severity without upstream scaling.
   * **Background:** Official leak probes detected zero shared-unit leaks across 60 splits, and unsupervised z-scoring does not leak target labels directly, but it introduces mild train-test distributional coupling.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep with documented scaling caveat (implemented) | ships N=288 with explicit `Potential leak, kept on purpose` note | adds an independent Mount Sinai hospital cohort with strong RF signal | retains mild unsupervised global z-scoring from GEO |
     | B | Retire in favor of MGH sibling | sets record to `No` and relies on un-scaled `filbin_2021_mgh_covid_olink` | zero global-scaling compromise anywhere in PR1 | loses a second COVID-19 Olink clinical cohort |

   * **Recommendation:** A if mild unsupervised upstream scaling is acceptable with disclosure, else B. **Decision:** A or B?

   [^1]: **LEAK-30** (Must/Document): cohort-wide scaling computed before splitting must be fixed from raw files when available or explicitly disclosed for curator sign-off.

## Reference

@article{chen2022macrophage,
  title={A shift in lung macrophage composition is associated with COVID-19 severity and recovery},
  author={Chen, Steven T and Park, Matthew D and Del Valle, Diane Marie and Buckup, Mark and Tabachnikova, Alexandra and Thompson, Ryan C and Simons, Nicole W and Mouskas, Konstantinos and Lee, Brian and Geanon, Daniel and others},
  journal={Science Translational Medicine},
  volume={14},
  number={662},
  pages={eabn5168},
  year={2022},
  doi={10.1126/scitranslmed.abn5168}
}
