---
unique_name: covid_aki_somascan_gse225349
name: Paranjpe 2023 hospitalized COVID-19 & acute kidney injury plasma SomaScan v4 cohort (GSE225349)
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
- 'Target: Unknown'
- Many features
- Random (IID)
collections:
- BioGAPs
original_source: GOV Website
year: '2023'
collection_period: '2020'
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s43856-023-00307-8
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225349
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: hospitalized plasma SomaScan v4 proteomics cohort (N=571, 4,694 aptamers, zero z-score leak, Paranjpe et al. 2023 *Communications Medicine*), demoted to 2nd Tier due to a target/`SEL-7` tension: BioGAPs' default target `covid_positive` (489+/82-) has weak clinical utility when RT-PCR is the rapid gold standard, while the paper's true clinical focus `outcome_covid_aki` (187 AKI / 384 non-AKI) needs verification of concurrent vs incident AKI timing before Stage 2.
- Source: Paranjpe, Jayaraman, Su et al., "Proteomic characterization of acute kidney injury in patients hospitalized with SARS-CoV2 infection", *Communications Medicine* 3:81 (2023, DOI 10.1038/s43856-023-00307-8); NCBI GEO `GSE225349` (Mount Sinai Hospitalized COVID-19 Biobank, SomaScan v4). BioGAPs `PR1_GSE225349_COVID_AKI_SOMASCAN` as audited: 571 unique patients × 4,708 cols (4,694 log-scale SomaScan v4 aptamers + `clin_age`, `clin_sex`, `meta_baseline_day_offset`, `outcome_covid_aki`, `primary_target`). Default target `covid_positive`: 489 COVID+ (`1`, 85.6%), 82 COVID- (`0`, 14.4%); companion target `outcome_covid_aki`: 187 AKI (`1`, 32.7%; 184/489 in COVID+, 3/82 in COVID-), 384 non-AKI (`0`), 0% missing; both pass `BIO-TP5` Tier 1.
- Use case: (a) under `outcome_covid_aki` (recommended if confirmed incident/triage): an inpatient nephrologist/hospitalist stratifying hospitalized COVID-19 patients for stage 2/3 acute kidney injury risk and renal-protective management (`USE-1`); (b) under BioGAPs default `covid_positive`: predicting SARS-CoV-2 positivity from a costly 4,694-aptamer assay when RT-PCR is standard clinical care has weak decision utility (`USE-1`, `SEL-7`). Fit approximate (`Selection Bias`: hospitalized biobank enriched for COVID+ and AKI). Collection: hospitalized patients sampled during 2020 without calendar dates in GEO (`Samples: Over Time`, `Time: Lost`, `Target: Unknown` — timing of AKI relative to `meta_baseline_day_offset` 0..107 days unverified); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: single hospital system Mount Sinai discovery cohort, 1 row/patient; transfer to another hospital untested) because the model transfers to other hospitals (`[CLI.meets]` another site, `[PLACE.several]` no, `[PLACE.units]` no); open: verify whether `outcome_covid_aki` was diagnosed before or after blood draw (`SEL-7`, `LEAK-10`).
- Siblings and duplicates: `sinai_covid_olink_gse178399` (same parent Mount Sinai Biobank, different Olink Target 96 assay and in-hospital mortality target; note potential partial donor overlap, PROV-4/PROV-7); `aric_somascan_proteomics`, `ukb_ppp_olink_incident_disease` (gated/controlled, SEL-1). External collections: BioGAPs (`PR1_GSE225349_COVID_AKI_SOMASCAN`), NCBI GEO.
- Better data: none found for open-access SomaScan v4 hospitalized COVID-19 / AKI proteomics (checked GEO, Zenodo, PRIDE).
- Papers and pages: Paranjpe et al. 2023 *Communications Medicine* (characterizes tubular injury & inflammation pathways in COVID-AKI and links proteomic markers to post-discharge eGFR decline).
- Metric: paper reports differential abundance and pathway/AKI discrimination without a fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **CRITICAL target decision (`USE-1`, `SEL-7`)**: `covid_positive` fails strong clinical utility (RT-PCR is cheaper/faster), whereas `outcome_covid_aki` is the paper's actual focus — verify from paper/GEO whether AKI was incident after draw or already present at draw (note serum creatinine/cystatin-C aptamers in SomaScan will trivially detect concurrent AKI, `SEL-5`/`SEL-7`!); (2) **CRITICAL timing/leak column (`LEAK-10`)**: `meta_baseline_day_offset` ranges `0..107` days (`0..15` in AKI vs `0..107` in non-AKI!) -> MUST drop `meta_baseline_day_offset` and non-target `outcome_*` from `X`; (3) zero global z-score leak verified (`frac_z_like=0.0`, median mean 10.39, std 0.50). Open public GEO download.
- Priority: gap 0, use case 0 (`covid_positive` weak `USE-1`; `outcome_covid_aki` contingent on incident-vs-concurrent check), source + (*Communications Medicine* + GEO), shape + (N=571, 4,694 un-scaled SomaScan aptamers, 0% NA), risk - (`SEL-7` target timing uncertainty and `meta_baseline_day_offset` 0..107d spread).

## Review

**Outcome:** added. Hospitalized COVID-19 plasma SomaScan 5K cohort retargeted from weak-utility `covid_positive` to clinical acute kidney injury (`outcome_covid_aki`); recommended to ship.

**Main points:** Confirm retargeting to `outcome_covid_aki` within hospitalized COVID-19 patients (N=489) and dropping `meta_baseline_day_offset`.

**Record judgment:** valid after target remediation. Retargeting resolves the weak RT-PCR diagnostic target (`covid_positive`) and eliminates the `meta_baseline_day_offset` timing leak (0-15d in AKI vs 0-107d in non-AKI); official probes confirm zero flags and true multivariate signal (LightGBM AUROC 0.650, Linear 0.649, RF 0.645 vs 1-feature 0.534, beating dummy on 100% of splits).

**Issues for the curator:**

1. **Confirm retargeting from `covid_positive` to `outcome_covid_aki` within the 489 COVID-positive patients?**

   * **Problem:**
     - BioGAPs' default target `covid_positive` (489+ vs 82-) duplicates cheap RT-PCR testing with low clinical utility[^1].
     - Restricting to hospitalized COVID-19 patients and predicting `outcome_covid_aki` (184 AKI / 305 non-AKI) matches the original Paranjpe 2023 clinical endpoint with real signal (L2 AUROC 0.670 vs 0.472 shuffled) and near-chance canonical renal markers (Cystatin-C 0.507, NGAL 0.512, KIM-1 0.497)[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Target `outcome_covid_aki` in COVID+ patients (implemented) | N=489, 4,694 SomaScan aptamers + demographics (4,696 features), `meta_baseline_day_offset` dropped | clinically meaningful prognostic AKI target; verified free of trivial Cystatin-C/NGAL shortcut | differs from BioGAPs default `covid_positive` column |
     | B | Keep BioGAPs default `covid_positive` | N=571 classifying COVID+ vs COVID- | matches raw BioGAPs default target | weak clinical utility versus rapid RT-PCR |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **USE-1** and **SEL-7** (Must): clinical prediction targets must serve a real decision rather than replicating an existing gold-standard test.
   [^2]: **LEAK-10** (Must): `meta_baseline_day_offset` reflects hospital-course timing differences and is dropped.

## Reference

@article{paranjpe2023covidaki,
  title={Proteomic characterization of acute kidney injury in patients hospitalized with SARS-CoV2 infection},
  author={Paranjpe, Ishan and Jayaraman, Pushkala and Su, Chen-Yang and Zhou, Shan and Chen, Steven and Thompson, Ryan and Del Valle, Diane Marie and Kenigsberg, Ephraim and Zhao, Shan and Jaladanki, Suraj K and others},
  journal={Communications Medicine},
  volume={3},
  pages={81},
  year={2023},
  doi={10.1038/s43856-023-00307-8}
}
