---
unique_name: van_den_ende_eac_atezolizumab_gse165252
name: van den Ende 2021 esophageal adenocarcinoma atezolizumab pre-treatment RNA-seq response (GSE165252)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Too Small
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
collection_period: 2017-2019
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1158/1078-0432.CCR-20-4443
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165252
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1 (`Too Small`, `BIO-TP5` Tier 2): Phase 2 PERFECT trial pre-treatment bulk RNA-seq of 32 resectable esophageal adenocarcinoma (EAC) patients receiving neoadjuvant chemoradiotherapy + atezolizumab (12 responders / 20 non-responders; 35,406 `normalized_counts` genes); underpowered standalone (`N=32 < 40`, `N_min=12 < 15`, 4 positives/fold), **best used inside pooled multi-cohort R1 LOCO (`N=1,210`)**.
- Source: van den Ende et al., "Neoadjuvant chemoradiotherapy combined with atezolizumab for resectable esophageal adenocarcinoma: a single-arm phase II feasibility trial (PERFECT)", *Clinical Cancer Research* 27(12):3351-3359 (2021, DOI 10.1158/1078-0432.CCR-20-4443); NCBI GEO `GSE165252`. BioGAPs `R1_GSE165252` as audited: 32 unique pre-treatment (`timepoint='pre'`) patients × 35,417 cols (35,406 HGNC `normalized_counts` genes, 0% missing). Target `responder` (pathologic CR/responder 12 vs non-responder 20): 12 responders (`1`, 37.5%), 20 non-responders (`0`, 62.5%), 0% missing.
- Use case: an oncologist predicting pathologic complete response to neoadjuvant chemoradiotherapy + anti-PD-L1 atezolizumab in esophageal adenocarcinoma from pre-treatment tumor RNA-seq; fit approximate (single-arm neoadjuvant chemo-radiation + ICB combination; USE-1). Collection: single-arm Phase 2 trial NCT03087864 without per-patient date column (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 baseline row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped` standalone, though **pooled R1 LOCO `[L-PLACE.groups]` is strongly preferred** under `BIO-TP5` Tier 2); open: none.
- Siblings and duplicates: `imvigor210_checkpoint_response`, `braun_2020_rcc_nivolumab_response`, `su2c_mark_nsclc_icb_2023`. External collections: BioGAPs (`R1_GSE165252`), NCBI GEO.
- Better data: pooled BioGAPs R1 LOCO (`N=1,210` across 16 open RNA-seq cohorts) aggregates multi-trial ICB response; standalone, N=32 is too small for stable CV.
- Papers and pages: van den Ende et al. 2021 *Clin Cancer Res* (PERFECT trial).
- Metric: paper evaluates IFN-gamma signature vs pathologic response without a fixed clinical threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **`BIO-TP5` Tier 2 (`N=32 < 40`, `N_min=12 < 15`, `Too Small`)**: only 4 positives/test fold -> defer standalone `dataset.py` and include inside pooled R1 LOCO; (2) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (3) mild `LEAK-30` note: GEO matrix ships DESeq2 size-factor `normalized_counts` rather than raw integer counts (`frac_z_like=0.0`, median mean 401.1); (4) neoadjuvant chemoradiation+ICB pathologic-CR endpoint differs slightly from metastatic RECIST CR/PR (flag in pooled R1 LOCO `USE-5` note). Open public GEO download.
- Priority: gap 0, use case 0 (neoadjuvant chemo-radiation + ICB combo), source + (*Clin Cancer Res* + GEO), shape - (Tier 2: N=32, 12 positives), risk - (underpowered standalone and DESeq2 pre-normalized counts `LEAK-30`).

## Reference

@article{vandenende2021perfect,
  title={Neoadjuvant chemoradiotherapy combined with atezolizumab for resectable esophageal adenocarcinoma: a single-arm phase II feasibility trial (PERFECT)},
  author={van den Ende, Tom and de Clercq, Nienke C and van Berge Henegouwen, Mark I and Gisbertz, Suzanne S and Geijsen, Elisabeth D and Verhoeven, Rob H A and Meijer, Sybren L and Schokker, Sandor and Dings, Mark P G and Bergman, Jacques J G H M and others},
  journal={Clinical Cancer Research},
  volume={27},
  number={12},
  pages={3351--3359},
  year={2021},
  doi={10.1158/1078-0432.CCR-20-4443}
}
