---
unique_name: cgga_glioma_rnaseq
name: Chinese Glioma Genome Atlas RNA-seq (CGGA)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Many features
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
collections:
- BioGAPs
original_source: Other
year: '2021'
domain: medical & healthcare
problem_type: Multiclass Classification
source_links:
- http://www.cgga.org.cn/
- https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8498921/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> Yes`, priority 3: 1,018 glioma RNA-seq profiles with WHO grade, histology, IDH and 1p/19q status and survival from one atlas, about 12 times the 85 samples of `gli_85`; the task (grade, IDH or survival) is still to be chosen.
- Source: Zhao, Zhang, ..., Chen and Jiang, "Chinese Glioma Genome Atlas (CGGA): A Comprehensive Resource with Functional Genomic Data from Chinese Glioma Patients", Genomics, Proteomics & Bioinformatics 2021 (doi 10.1016/j.gpb.2020.10.005, PMC8498921; the 2017 Scientific Data paper, PMC5349247, described 325 samples); portal http://www.cgga.org.cn/. As published (search result and the paper's abstract): mRNA sequencing of 1,018 samples in two batches (693 and 325), with clinical data (age, gender, chemoradiotherapy status, WHO grade, histological type, molecular markers, survival). The 325 batch: 109 grade II, 72 grade III, 144 grade IV, from several Chinese hospitals, 2004-2016.
- Use case: a neuropathologist or neurosurgeon grades and molecularly classifies a glioma (IDH, 1p/19q, grade) from its expression profile, or a clinician estimates survival; fit approximate (the labels are pathologic diagnoses made at the same time as the profile). Collection: surgical specimens of several hospitals over about 2004-2017 in two batches; no date per sample is known (`Samples: Over Time`, `Time: Lost`; the batch gives a coarse order); survival with a varying delay (`Target: Varying Delay`). Type Clinical Study.
- Split: leaf L-PLACE.groups (Grouped · `UnseenGroup`, the batch or the hospital) if the use case is another hospital and the portal names the hospital or batch ([CLI.meets], [PLACE.several]); else L-FORCED.random; open: whether the batch column or a hospital ships (the two batches are the natural two groups), the enough-groups check.
- Siblings and duplicates: `gli_85_glioma_expression` and `glioma_histology_expression` (small glioma expression sets, found for them), `glioma_grading_clinical_and_mutation_features`, `lgg_low_grade_glioma` (TCGA clinical); no CGGA record before this one. External collections: CGGA is widely used as a validation set for TCGA glioma models (not checked).
- Better data: found as better data for `gli_85_glioma_expression` and `glioma_histology_expression`.
- Papers and pages: Zhao et al. 2021, Zhao et al. Scientific Data 2017; the portal's download terms were not read (registration or terms of use unchecked).
- Metric: none found in the search results (the paper is a data resource), so the fallback `log_loss` for grade or `roc_auc` for IDH (MET-1, MET-8); inputs none.
- Risks for /add-dataset: the download page and terms (unchecked); the batch effect between the two sequencing batches (LEAK-15); the target choice (WHO grade is defined partly by IDH and histology columns that ship, a leak for grade, LEAK-10); the survival columns carry the label of a survival task; replicates of one patient (primary and recurrent glioma) may recur.
- Priority: gap + (multiclass), use case 0 (approximate), source + (GPB paper, atlas), shape + (1,018), risk - (target open, terms unchecked).

**Assessment (AI, 2026-12-01):** a candidate from the screening of the curator's Zotero collection "Data Sources - Domain Benchmarks", not screened yet. Found as better data for `gli_85_glioma_expression, glioma_histology_expression`: 1,018 glioma RNA-seq profiles with WHO grade, histology, IDH, 1p/19q and survival (Zhao et al. 2021).

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs `MO1_CGGA_GLIOMA` (N=1,018 unique glioma patients, 3 blocks: primary RNA `mo1_cgga_glioma.parquet` 1,018 × 23,271 genes, `mo1_cgga_meth.parquet` 151 × 27,578, `mo1_cgga_mut.parquet` 286 × 8,945; zero global z-score leak `frac_z_like=0.0`). BioGAPs primary task is fixed-horizon 12-month survival (`os_12m_event`: 257 deceased / 697 alive / 64 `<NA>` [6.29% = 16 early censored + 48 missing -> N=954 labeled, 26.9% pos], passing `BIO-CENS` cleanly under 15%). Measured wrinkles for Stage 2: (1) `mo1_cgga_meth.parquet` has 151 rows of which **only 26 overlap** the 1,018 RNA patients (125 unlinked); (2) `prs_type` mixes Primary (651, 17.1% 12m mort), Recurrent (333, 41.6%), and Secondary (30, 72.4%, `chi2_p=3.13e-21`, clinical-moment heterogeneity to document/check); (3) 2 sequencing cohorts (`mRNAseq_693` & `mRNAseq_325`, balanced `p=0.116`, too few groups for repeated group CV -> `[L-PLACE.random]` with cross-batch transfer check); (4) strip `OS`, `OS.time`, `os_36m_event`, `censoring_status_*`, `modality_present_*`, IDs (`LEAK-10`, `LEAK-41`). Auxiliary Meth/Mut blocks documented separately for Stage 2.

## Review

**Outcome:** added. Chinese Glioma Genome Atlas 12-month survival cohort (Clinical + 23,271 RNA-seq genes, N=954, low 6.3% censoring attrition) with strong verified signal; recommended to ship.

**Main points:** Confirm retaining `prs_type` (Primary/Recurrent/Secondary) in the binary 12-month survival cohort.

**Record fields that disagree with the definition:**

- `problem_type`: record `Multiclass Classification`, definition `Binary Classification`.

**Record judgment:** valid neuro-oncology cohort. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed strong signal (Linear AUROC 0.748 vs 0.448 shuffled; LightGBM 0.797 vs 0.443).

**Issues for the curator:**

1. **Retain all glioma presentation types (`prs_type`: Primary, Recurrent, Secondary) or restrict to Primary gliomas?**

   * **Problem:**
     - `prs_type` mixes Primary (613 labeled, 17.1% 12-month mortality), Recurrent (308, 41.6%), and Secondary (29, 72.4%) gliomas (chi2 p = 3.13e-21)[^1].
     - Presentation status is clinically known before surgery/resection and reflects the real neuro-oncology surgical population, while restricting to Primary alone would drop 36% of patients.
   * **Background:** Auxiliary CGGA methylation (`mo1_cgga_meth.parquet`) links to only 26/151 RNA patients and is excluded from the primary table; literal `'None'` strings in 5 clinical columns were converted to missing.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all presentations with `prs_type` feature (implemented) | N=954 patients across Primary/Recurrent/Secondary | full sample size; matches real surgical neuro-oncology referrals; LightGBM AUROC 0.797 | baseline hazard varies strongly across presentation strata |
     | B | Restrict strictly to Primary gliomas | drops 341 Recurrent/Secondary/NA rows (`n=613`) | homogeneous newly diagnosed cohort | loses 36% of cohort and drops 12-month deaths from 257 to 105 |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **USE-5** (Should): heterogeneous baseline clinical strata that are known at prediction time are retained when realistic and surfaced for sign-off.

## Reference

@article{zhao2021cgga,
  title={Chinese Glioma Genome Atlas (CGGA): a comprehensive resource with functional genomic data from Chinese glioma patients},
  author={Zhao, Zheng and Zhang, Ke-Nan and Wang, Qiangwei and Li, Guanzhang and Zeng, Fan and Zhang, Ying and Wu, Fan and Chai, Ruichao and Wang, Zheng and Zhang, Chuanbao and others},
  journal={Genomics, Proteomics \& Bioinformatics},
  volume={19},
  number={1},
  pages={1--12},
  year={2021},
  doi={10.1016/j.gpb.2020.10.005}
}
