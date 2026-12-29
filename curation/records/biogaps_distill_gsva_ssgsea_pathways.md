---
unique_name: biogaps_distill_gsva_ssgsea_pathways
name: 'BioGAPs Distillation Teacher: GSVA / ssGSEA MSigDB Hallmark Pathway Activity Scores (R1 RNA-seq & NanoString)'
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- No Good Target / Scientific Discovery
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Non-IID (Grouped)
- Multi-target
- Many features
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
- https://doi.org/10.1186/1471-2105-14-7
- https://www.gsea-msigdb.org/gsea/msigdb
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `SEL-5`, `BIO-DISTILL`): isolated BioGAPs distillation-teacher module whose targets (`gsva_*` / `ssgsea_*` for 50 MSigDB Hallmark + 4 ICB gene sets) are deterministic rank/KS enrichment formulas computed from the input RNA-seq matrix, while the underlying observed `responder` outcome is already curated in Track `R1` (`PROV-6`).
- Source: Hänzelmann, Castelo & Guinney, "GSVA: gene set variation analysis for microarray and RNA-seq data", BMC Bioinformatics 14:7 (2013; doi 10.1186/1471-2105-14-7) + MSigDB Hallmark v2024.1 (CC BY 4.0) computed fold-safely across 14 R1 pre-treatment ICB RNA-seq cohorts (`1,034` patients × `17,384` genes; `gsva_ssgsea_r1_rnaseq_inputs.parquet` + `19,646` fold-target rows) and cross-platform NanoString (`1,099` patients × `727` genes).
- Why out (`SEL-5`, `PROV-6`, `BIO-DISTILL`): Per BioGAPs Anti-Circularity Rules 1–5, GSVA/ssGSEA scores are isolated distillation teachers and MUST NEVER be mixed into observed-outcome tasks. Predicting GSVA or ssGSEA directly from the full 17,384-gene expression table is a deterministic formula target (`SEL-5`), and re-targeting to the observed clinical `responder` label duplicates BioGAPs Track `R1` (`PROV-6`). The full cross-platform distillation specification is preserved separately.
- Split: leave-one-cohort-out across `14` R1 cohorts (fold-calibrated teacher targets); not applicable as a standalone Data Foundry v2 task.
- Siblings and duplicates: observed BioGAPs `R1_*` ICB RNA-seq cohorts cover the exact same 1,034 patients for observed clinical `responder` prediction (`PROV-6`). External collections: BioGAPs (`GSVA_SSGSEA` / `TEACHER_GSVA_SSGSEA`).
- Better data: none sought (rejected as deterministic pathway formula under `SEL-5`/`BIO-DISTILL`).
- Papers and pages: Hänzelmann et al. 2013 (BMC Bioinformatics); Liberzon et al. 2015 (Cell Syst, MSigDB Hallmark).
- Metric: per-pathway teacher fidelity inside BioGAPs distillation track only.
- Risks for /add-dataset: rejected under `SEL-5`, `PROV-6`, & `BIO-DISTILL`; strictly isolated as a non-standard distillation specification.

## Review

**Outcome:** not added; excluded from Data Foundry v2 supervised definitions as a deterministic pathway-enrichment formula teacher whose underlying observed clinical response cohorts are already curated in Track `R1`, with the full distillation specification preserved in `datasets/_dev/biogaps/_nonstandard_genomics_chem.md`.

**Main points:** Confirm excluding `GSVA_SSGSEA` as a deterministic formula teacher and duplicate of Track `R1`.

**Issues for the curator:**

1. **Confirm excluding `biogaps_distill_gsva_ssgsea_pathways` as a deterministic formula teacher duplicating Track `R1`?**

   * **Problem:**
     - Predicting `gsva_*` or `ssgsea_*` scores across 50 MSigDB Hallmark and 4 ICB gene sets directly from the 17,384-gene RNA-seq matrix targets a deterministic rank/KS enrichment formula rather than an observed biological outcome[^1].
     - Re-targeting the 14 pooled ICB RNA-seq cohorts (`1,034` patients) or cross-platform NanoString cohort (`1,099` patients) to clinical `responder` duplicates the observed `R1` immunotherapy benchmarks already curated in Data Foundry[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep excluded as `No` (implemented) | keeps GSVA/ssGSEA strictly in the isolated distillation specification | upholds formula-target exclusion, teacher isolation, and zero duplication with Track `R1` | no standalone v2 container for cross-platform pathway distillation |
     | B | Build a single-pathway cross-platform distillation task | predicts one Hallmark GSVA score from reduced NanoString genes | tests cross-platform pathway approximation | target remains an analytical formula rather than an independent observed endpoint |

   * **Recommendation:** A, keeping `biogaps_distill_gsva_ssgsea_pathways` excluded as `No`. **Decision:** A or B?

   [^1]: **SEL-5**: deterministic formulas computed from the input features are excluded from supervised benchmark tasks.
   [^2]: **PROV-6** and BioGAPs anti-circularity isolation: the observed clinical `responder` cohorts already ship in Track `R1`, and analytical teacher scores stay isolated from observed tasks.

## Reference

@article{hanzelmann2013gsva,
  title={GSVA: gene set variation analysis for microarray and RNA-seq data},
  author={H{\"a}nzelmann, Sonja and Castelo, Robert and Guinney, Justin},
  journal={BMC Bioinformatics},
  volume={14},
  pages={7},
  year={2013},
  doi={10.1186/1471-2105-14-7}
}
