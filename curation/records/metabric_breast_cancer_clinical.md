---
unique_name: metabric_breast_cancer_clinical
name: METABRIC breast cancer cohort, clinical data (Curtis et al. 2012; cBioPortal brca_metabric)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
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
year: '2012'
domain: medical & healthcare
problem_type: Binary Classification
source_links:
- https://doi.org/10.1038/nature10983
- https://www.cbioportal.org/study/summary?id=brca_metabric
- https://doi.org/10.1038/ncomms11479
- https://doi.org/10.1038/s41586-019-1007-8
- '# the curator''s Zotero item 67: TCGA BRCA clinical data, not METABRIC; related work (PROV-12)'
- https://arxiv.org/abs/2507.06243
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 2: the clinical records of the METABRIC cohort (2,509 primary breast tumours on cBioPortal, with overall and relapse-free survival and cause of death), framed as death within five years of diagnosis from what is known after surgery; a well-documented cohort, with expression-derived subtype columns and treatment columns to settle.
- Source: Curtis et al., "The genomic and transcriptomic architecture of 2,000 breast tumours reveals novel subgroups", Nature 486, 2012 (doi 10.1038/nature10983); extended by Pereira et al., Nat Commun 7:11479, 2016 ("2,433 primary breast tumours that have copy number aberration (CNA), gene expression and long-term clinical follow-up data") and Rueda et al., Nature 2019 (doi 10.1038/s41586-019-1007-8, relapse). As served: cBioPortal study `brca_metabric` ("Targeted sequencing of 2509 primary breast tumors with 548 matched normals", public; allSampleCount 2509), 36 clinical attributes, among them age at diagnosis, breast surgery, cellularity, chemotherapy, hormone and radio therapy, ER (IHC) and status, PR, HER2, grade, histological subtype, inferred menopausal state, laterality, positive lymph nodes, NPI, tumour size and stage, `COHORT`, `OS_MONTHS`, `OS_STATUS`, `RFS_MONTHS`, `RFS_STATUS`, `VITAL_STATUS`, and the expression-derived `CLAUDIN_SUBTYPE`, `INTCLUST`, `THREEGENE` (cBioPortal API).
- Use case: an oncologist, after surgery and pathology, estimates the prognosis to decide on adjuvant therapy; fit approximate: the METABRIC papers are discovery studies and name no decision (USE-8). Target: death within 60 months of diagnosis from `OS_MONTHS` and `OS_STATUS`, dropping patients censored earlier; death of disease from `VITAL_STATUS` is the alternative (USE-5, the curator's choice). Regime IID (one patient per row), or grouped by `COHORT` (the contributing tumour banks; SPLIT-26), to decide at /add-dataset.
- Siblings and duplicates: `haberman_survival` (`No`: Trivial, Outdated, 306 patients) and `ljubljana_breast_cancer` (`Yes`, BeyondArena, recurrence after surgery, 286 patients), the tasks this would extend; `rotterdam_breast_cancer`, `seer_breast_cancer_5y_survival` and `seer_breast_cancer_survival` (no verdict yet) are other sources of the same task (PROV-4); `brca_breast_cancer` (`No`: PAM50 labels from clustering, SEL-4) is the precedent for the subtype columns. No other record links `brca_metabric` or nature10983. External collections: pycox (`metabric`, 1,904 patients, a survival benchmark; its README).
- Better data: found as better data for `haberman_survival` and `ljubljana_breast_cancer`, and in the curator's Zotero collection (item 67); no further search this round. Item 67 (arXiv 2507.06243, Hasan et al. 2025) is about other data: "This study utilizes The Cancer Genome Atlas (TCGA) breast cancer clinical dataset to develop ML models for predicting the likelihood of undergoing chemotherapy or hormonal therapy" (abstract), so its link is marked as related work (PROV-12).
- Papers and pages: Pereira et al. 2016 (abstract via Crossref); Curtis et al. 2012 and Rueda et al. 2019 (not read); the cBioPortal study page and API (read).
- Metric: none found for a five-year classification (the source papers are discovery studies; pycox scores survival models by concordance, another problem type), so the fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: `CLAUDIN_SUBTYPE` (PAM50 and claudin-low), `INTCLUST` (integrative clusters) and `THREEGENE` come from expression clustering or classifiers (SEL-4 is about such labels as targets; as features, keep or drop them by what is measured at the prediction point, USE-3); `NPI` is a fixed formula of size, grade and nodes (a redundant feature); chemotherapy, hormone and radio therapy are chosen after the prognosis the task makes (USE-4: drop, unless the task is the prognosis under the planned treatment); censoring before 60 months (LEAK-22 to LEAK-26); the full METABRIC data is controlled access, but the clinical table is public on cBioPortal.
- Priority: gap 0 (medical and binary are not thin), use case 0 (no decision named by the source), source + (Nature papers and a public portal), shape + (about 2,500 patients, mixed clinical features, a cohort column), risk - (expression-derived and post-decision columns, a target to build under censoring).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through better data for `haberman_survival`, `ljubljana_breast_cancer`; the curator's Zotero collection, item 67: "A Machine Learning Framework for Breast Cancer Treatment Classification Using a Novel ...".
- as published: 2,509 primary breast tumours on cBioPortal (study API: allSampleCount 2509, 1,980 with expression). Clinical columns: age at diagnosis, tumour size and stage, grade, positive lymph nodes, ...; target: death (or death of disease) within 5 years of diagnosis, from overall survival months and status, with patients censored before 5 years dropped; access: open.
- Why: Same task as haberman_survival (5-year survival after breast cancer surgery). Age and positive nodes are among the features, and all clinical features are known at surgery. | the same target as ljubljana_breast_cancer (recurrence events after breast-cancer surgery) with features of the same kind, nearly column for ...
- Adds: About 1,900-2,500 patients against 306, and more recent diagnoses. Adds receptor status, grade, size and treatment. Also has a cause of death, so breast-cancer death can be told apart from other deaths. Could replace or sit beside the Rotterdam hit, which is closer in setting. Leave the PAM50 and expression-derived ...

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `MO1_METABRIC_CBIOPORTAL` (N=1,980 unique breast cancer patients, 3 blocks: primary RNA `mo1_metabric.parquet` 1,980 × 20,384 genes + clinical, `mo1_metabric_cna.parquet` 1,980 × 22,542, `mo1_metabric_mut.parquet` 1,866 × 175; ODbL attribution notice verified, EV-4; zero global z-score leak `med_mean=6.17`). BioGAPs primary task is fixed-horizon 12-month progression-free interval (`pfi_12m_event`: 89 progressed / 1,868 event-free / 23 `<NA>` [1.16% = 22 early censored + 1 missing -> N=1,957 labeled, 4.55% pos], cleanly below 15% `BIO-CENS` threshold; `os_12m_event` has only 30 positives). Measured wrinkles for Stage 2: (1) 5 site cohorts (`tss`: `METABRIC_COHORT_1..5`, sizes 763/521/288/238/170, balanced `p=0.585`) support true site-grouped evaluation `[L-PLACE.groups]`; (2) drop constant cols (`sex`, `cancer_type`, `sample_type`, `type`), strip all survival/time/censoring columns (`LEAK-10`, `LEAK-41`), normalize typo `er_ihc='Positve'` -> `'Positive'`; (3) flag RNA-derived molecular cluster columns (`intclust`, `claudin_subtype`, `threegene`) to avoid collinearity/circularity with the 20,384 expression features; (4) added missing `SPLIT-34` collection tags (`Clinical Study`, `Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`) to resolve `0 collection types` ahead of Wave 2.

## Review

**Outcome:** added. Multi-center METABRIC breast cancer 12-month progression-free interval cohort (Clinical + 20,384 genes, 5-site leave-one-site-out, 1.16% censoring attrition); recommended to ship.

**Main points:** Confirm leave-one-site-out across the 5 METABRIC cohorts and dropping RNA-derived molecular cluster labels.

**Record judgment:** valid landmark multi-center oncology cohort. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed strong leave-one-site-out signal (Linear AUROC 0.691 vs 0.466 shuffled; LightGBM 0.679 vs 0.500).

**Issues for the curator:**

1. **Keep RNA-derived molecular cluster labels (`intclust`, `claudin_subtype`, `threegene`) dropped?**

   * **Problem:**
     - `intclust`, `claudin_subtype`, and `threegene` are post-hoc transcriptomic/integrative clustering labels derived from the same gene expression matrix shipped in `X`[^1].
     - Dropping them prevents circularity and collinearity with the 20,384 gene expression features while keeping routine pathology (ER/PR/HER2, grade, stage, lymph nodes, tumor size, NPI).
   * **Background:** Five balanced recruiting cohorts (`METABRIC_COHORT_1..5`, chi2 p=0.585, 8-32 progression events each) support clean leave-one-site-out evaluation; typo `er_ihc='Positve'` was fixed and `her2_snp6='UNDEF'` set to missing.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Drop RNA-derived clusters (implemented) | uses 20,384 genes plus routine baseline pathology | avoids derived-cluster circularity; forces models to learn from raw expression + clinical inputs | omits published IntClust summaries |
     | B | Keep `intclust`, `claudin_subtype`, `threegene` | adds 3 molecular cluster labels as features | aligns with clinical-only METABRIC benchmarks | leaks whole-cohort unsupervised clustering derived from the same RNA matrix |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **SEL-4** and **LEAK-30** (Should): post-hoc cohort-derived cluster labels built from the shipped omics matrix are omitted.

## Reference

@article{curtis2012metabric,
  title={The genomic and transcriptomic architecture of 2,000 breast tumours reveals novel subgroups},
  author={Curtis, Christina and Shah, Sohrab P and Chin, Suet-Feung and Turashvili, Gulisa and Rueda, Oscar M and Dunning, Mark J and Speed, Doug and Lynch, Andy G and Samarajiwa, Shamith and Yuan, Yinyin and others},
  journal={Nature},
  volume={486},
  number={7403},
  pages={346--352},
  year={2012},
  doi={10.1038/nature10983}
}
