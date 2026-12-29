---
unique_name: delfi_ovarian_cancer_cfdna_2024
name: DELFI-Pro Plasma cfDNA Fragmentomics Ovarian Cancer Detection Cohort (Medina et al. 2024)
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
year: '2024'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1158/2159-8290.CD-24-0393
- https://github.com/cancer-genomics/delfipro2024
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: multi-continent ovarian cancer cfDNA fragmentomics diagnostic triage cohort (Medina et al. 2024 *Cancer Discovery*, DELFI-Pro, `n = 589` unique patients x `985` fragmentomic features, `0%` NaN, compact `3.1 MB`) including `252` clinically realistic **benign adnexal-mass controls** alongside `203` healthy controls.
- Source: Medina, Annapragada, Lof et al., "Early detection of ovarian cancer using cell-free DNA fragmentomes and protein biomarkers", *Cancer Discovery* 15(1):105-118 (2025; published online Sept 2024), https://doi.org/10.1158/2159-8290.CD-24-0393; open workflow at https://github.com/cancer-genomics/delfipro2024. (**Catalog provenance bug caught (`PROV-12`):** BioGAPs `datasets_catalog_expansion.yaml` mistakenly recorded PMID `39324599` [Thomas et al. 2025 *Dermatol Surg*]; corrected here to Medina et al. 2024 DOI `10.1158/2159-8290.CD-24-0393`.) BioGAPs `ME2_DELFI_OVARIAN_2024` ships `589` unique patients (`134` ovarian cancers [`22.8%` pos: 55 HGSOC, 19 endometrioid, 17 mucinous, 13 clear-cell, 9 LGSOC, etc.] vs `455` non-cancer [`252` benign adnexal mass + `203` healthy]) x `985` GC-corrected fragmentomic features (`0.0031 GiB`, `0.00%` NaN, `0` all-NaN, `0` zero-variance, `row_sum_AUC = 0.537`, SHA-256 `ac8043437c2b...`).
- Use case: gynecologic oncology blood triage distinguishing malignant ovarian cancer from benign adnexal masses and healthy screening controls prior to surgery (`USE-1`, `BIO-CC`); enriched case-control ratio (`22.8%`) and mixed benign/healthy controls give `fit='approximate'` (`Selection Bias`, `USE-8`). Collection: European (`n=477`: `94` cancer / `202` benign / `181` healthy, `19.7%` cancer) and US (`n=112`: `40` cancer / `50` benign / `22` healthy, `35.7%` cancer) cohorts accrued over time without per-sample dates (`Samples: Over Time`, `Time: Lost`), one sample per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `L-FORCED.random` (`Random (IID)` · `ForcedIIDFromTemporal`) for standalone CV (one sample per patient; 2 `collection_site` regions `Europe`/`US` are too few for grouped CV under `SPLIT-33`, serving as a BioGAPs OOD transfer split).
- Siblings and duplicates: `delfi_lucas_lung_cancer_cfdna_2021` (lung) and `delfi_liver_cancer_cfdna_2023` (liver) share the 985-feature DELFI schema on disjoint cohorts (`0` donor overlap, `PROV-4`/`PROV-7`).
- Better data: none in open cfDNA ovarian cancer fragmentomics.
- Papers and pages: Medina et al. 2024 (above); GitHub `delfipro2024`.
- Metric: paper evaluates DELFI-Pro primarily by ROC-AUC (with specificity/sensitivity at >99% specificity) -> `roc_auc` (`Metric.source` / `Metric.fallback`, `MET-5`, `MET-8`, `MET-9`, `BIO-MET`).
- Risks for /add-dataset: (1) **Omitted protein biomarkers (`USE-4`/`USE-6`)**: the published DELFI-Pro model combines fragmentomics with serum `CA125` and `HE4`, which are absent from the harmonized fragmentomics Parquet (fragmentome-only benchmark — state clearly in `fit_reason` and `README`); (2) **Region prevalence shift (`Selection Bias`, `BIO-CC`)**: `US` (`35.7%` cancer) vs `Europe` (`19.7%` cancer) — drop `collection_site`, `disease_state`, `tissue_of_origin`, `patient_id`, `sample_id` (`LEAK-10`, `LEAK-33`).
- Priority: gap 0, use case + (benign adnexal-mass controls, published ML model), source + (*Cancer Discovery*, reproducible GitHub), shape + (`589 x 985`, 0% NaN, compact), risk 0 (CA125/HE4 omitted, site prevalence shift).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/delfi_ovarian_cancer_cfdna_2024/dataset.py` (589 unique patients x 985 DELFI fragmentomic features); the AI recommends shipping it.

**Main points:** Keep fragmentome-only DELFI features without CA125 and HE4?

**Record judgment:** valid. Multi-continent ovarian cancer triage cohort including 252 benign adnexal-mass controls with clean multi-family signal (Stage B ROC-AUC 0.737 linear, 0.772 LightGBM vs 0.52–0.53 shuffled, zero warnings).

**Issues for the curator:**

1. **Ship the fragmentome-only matrix without CA125 and HE4 protein biomarkers?**

   * **Problem:**
     - The published DELFI-Pro classifier combines plasma cfDNA fragmentomics with serum CA125 and HE4 protein measurements, which are not shipped in the harmonized Parquet[^1].
     - Cancer prevalence differs between the US (35.7%) and European (19.7%) cohorts and controls mix benign adnexal masses (252) with healthy women (203)[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship 589-patient fragmentome-only table (implemented) | evaluates cfDNA fragmentomics cleanly with `collection_site` dropped | 589 unique patients; 252 benign adnexal controls; strong signal above chance without proteins | omits CA125/HE4; regional prevalence shift |
     | B | Hold at 2nd Tier until CA125/HE4 are joined from source repo | defers shipping to add two protein columns | closer to multimodal DELFI-Pro paper | delays clean liquid-biopsy benchmark; proteins not needed for fragmentome signal |

   * **Recommendation:** A, with `fit="approximate"` noting fragmentome-only scope. **Decision:** A or B?

   [^1]: **USE-4** / **USE-6**: when key clinical covariates are absent from the tabular deposit, document the omission honestly in `fit_reason`.
   [^2]: **USE-8** / **BIO-CC**: mixed benign + healthy controls and site prevalence shift warrant `fit="approximate"`.

## Reference

@article{medina2024early,
  title={Early detection of ovarian cancer using cell-free DNA fragmentomes and protein biomarkers},
  author={Medina, Jamie E and Annapragada, Akshaya V and Lof, Pien and Short, Sarah and Bartolomucci, Alessia L and Mathios, Dimitrios and Koul, Shashikant and Niknafs, Noushin and Noe, Michael and Foda, Zachariah H and others},
  journal={Cancer Discovery},
  volume={15},
  number={1},
  pages={105--118},
  year={2024},
  doi={10.1158/2159-8290.CD-24-0393}
}
