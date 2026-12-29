---
unique_name: biogaps_distill_chromvar_motifs
name: 'BioGAPs Distillation Teacher: chromVAR JASPAR 2024 TF Motif Accessibility Deviation (SC1 BMMC & TCGA ATAC)'
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- No Good Target / Scientific Discovery
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Multi-target
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/nmeth.4401
- https://doi.org/10.1093/nar/gkad1059
- https://jaspar.elixir.no/
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `SEL-5`, `BIO-DISTILL`): isolated BioGAPs distillation-teacher module whose targets (`chromvar_dev_*` / `chromvar_z_*` for 250 JASPAR 2024 TF motifs) are deterministic GC-bias-corrected formulas computed directly from the input ATAC-seq peak matrices, with zero independent experimental TF-binding ground truth.
- Source: Schep et al., "chromVAR: inferring transcription-factor-associated accessibility from single-cell epigenomic data", Nature Methods 14:975-978 (2017; doi 10.1038/nmeth.4401) + JASPAR 2024 CORE Vertebrates (Rauluseviciute et al., NAR 2024, doi 10.1093/nar/gkad1059, CC BY 4.0) computed over TCGA ATAC-seq (403 patients, `MO1_TCGA_ATAC_AWG`) and Open Problems BMMC Multiome (`GSE194122`, `69,249` cells); BioGAPs `DISTILLATION/CHROMVAR` (`chromvar_tcga_atac_fold_targets.parquet`: `4,030` fold-rows = 10 folds × 403 patients × `500` motif deviation/z-score target cols, `52` zero-var, plus BMMC fold-target tables).
- Why out (`SEL-5`, `USE-2`, `BIO-DISTILL`): Per BioGAPs Anti-Circularity Rules 1–5, `CHROMVAR` is strictly isolated as a teacher-distillation benchmark — teacher scores must NEVER enter observed-outcome tasks as features or headline labels. Under Data Foundry `SEL-5`, predicting a deterministic analytical formula (`chromVAR` deviation over ATAC peak counts + JASPAR PWM matches) from the same peak matrix is a rule-defined target, not an observed outcome or expert annotation, and no independent experimental ChIP-seq/TF-activity endpoint ships in this module; the full distillation protocol is preserved separately as a non-standard benchmark.
- Split: fold-calibrated targets stored per donor/site fold (`chromvar_fold_background_params.parquet`); not applicable as a standalone Data Foundry v2 task.
- Siblings and duplicates: underlying observed ATAC cohort is covered in `tcga_atac_seq_tumours` and BioGAPs `MO1`/`SC1` tracks (`PROV-6` if re-targeted to cancer_type/cell_type, which also violates Rule 1). External collections: BioGAPs (`CHROMVAR` / `TEACHER_CHROMVAR`).
- Better data: none sought (rejected as deterministic formula teacher under `SEL-5`/`BIO-DISTILL`).
- Papers and pages: Schep et al. 2017 (Nat Methods); Rauluseviciute et al. 2024 (NAR, JASPAR 2024).
- Metric: teacher fidelity (Pearson/Spearman per motif) inside BioGAPs distillation track only; not a standalone supervised Data Foundry task.
- Risks for /add-dataset: rejected under `SEL-5` & `BIO-DISTILL`; strictly isolated as a non-standard distillation specification.

## Review

**Outcome:** not added; excluded from Data Foundry v2 supervised definitions as a deterministic formula distillation teacher without independent biological ground truth, while its full multi-target distillation specification is preserved in `datasets/_dev/biogaps/_nonstandard_genomics_chem.md`.

**Main points:** Confirm excluding `CHROMVAR` as a formula-derived distillation teacher rather than creating a supervised definition.

**Issues for the curator:**

1. **Confirm excluding `biogaps_distill_chromvar_motifs` as a deterministic formula distillation teacher?**

   * **Problem:**
     - Every target column (`500` fold-calibrated `chromvar_dev_*` and `chromvar_z_*` columns across `250` JASPAR 2024 motifs, including `52` zero-variance columns) is a deterministic GC-bias-corrected formula computed directly from the input ATAC-seq peak matrices with zero independent ChIP-seq ground truth[^1].
     - Re-targeting the underlying TCGA ATAC (`403` patients) or BMMC Multiome (`69,249` cells) cohorts to observed cell-type or cancer-type labels would duplicate already-curated `MO1`/`SC1` records and violate BioGAPs teacher isolation[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep excluded as `No` (implemented) | leaves `CHROMVAR` strictly in the non-standard distillation specification | enforces formula-target exclusion, teacher isolation, and zero duplication with `MO1`/`SC1` | no standalone Data Foundry v2 container |
     | B | Build a single-motif distillation projection | trains on one deterministic `chromVAR` motif score | exposes a distillation task in v2 | violates the deterministic formula-target rule |

   * **Recommendation:** A, keeping `biogaps_distill_chromvar_motifs` excluded as `No`. **Decision:** A or B?

   [^1]: **SEL-5**: deterministic analytical formulas computed directly from the input matrix are excluded as supervised benchmark targets.
   [^2]: **PROV-6** and BioGAPs anti-circularity isolation: underlying observed ATAC cohorts already ship in `MO1`/`SC1`, and teacher scores stay strictly isolated from observed tasks.

## Reference

@article{schep2017chromvar,
  title={chromVAR: inferring transcription-factor-associated accessibility from single-cell epigenomic data},
  author={Schep, Alicia N and Wu, Beijing and Buenrostro, Jason D and Greenleaf, William J},
  journal={Nature Methods},
  volume={14},
  pages={975--978},
  year={2017},
  doi={10.1038/nmeth.4401}
}
