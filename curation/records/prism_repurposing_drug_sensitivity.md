---
unique_name: prism_repurposing_drug_sensitivity
name: 'PRISM Repurposing 20Q2 secondary screen: cell-line sensitivity to related drugs (Broad / DepMap)'
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 1
tags:
- Multi-target
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: Unknown
domain: biology & life sciences
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://figshare.com/articles/dataset/PRISM_Repurposing_20Q2_Dataset/20564034
- https://doi.org/10.6084/m9.figshare.20564034.v1
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-02):** `TBD -> Yes`, priority 1: the Broad's PRISM secondary screen, 1,448 compounds in an 8-point dose response on 489 cancer cell lines, with the area under the curve as a measured target and DepMap's omics as features; `Yes` holds for one drug's sensitivity as in `cell_model_passports_creammist_ic50`, while the multi-target form (the drugs of one mechanism) is 2nd Tier by the `nantucket_sound_sea_duck_aerial_survey_counts` precedent; fewer than 1,000 cell lines and a join to DepMap keep the priority low.
- Source: Broad DepMap, S. Corsello, M. Kocak, T. Golub, "PRISM Repurposing 20Q2 Dataset", figshare, posted 23 August 2022 (DOI 10.6084/m9.figshare.20564034.v1), CC BY 4.0; the paper is Corsello et al., "Discovering the anticancer potential of non-oncology drugs by systematic viability profiling", Nature Cancer 2020 (preprint DOI 10.1101/730119). As published (figshare description and the secondary-screen readme): "1,448 compounds screened against 489 cell lines in an 8-step, 4-fold dilution, starting from 10uM", and "192 oncology compounds (152 of them are technical redo's ...) are screened against 770 cell lines" as screen `MTS010`, "recommended ... when available"; files: replicate-level and collapsed log-fold changes, dose-response curve parameters (AUC, IC50 and the fit), cell-line info (`depmap_id`, tissue, STR profiling) and treatment info (`moa`, `target`, SMILES, phase). The primary screen: 5,274 compounds at one dose on 578 or 562 lines.
- Multi-target set: the AUC of the drugs that share one mechanism (`moa`, for example the MEK inhibitors) for one cell line. Their sensitivities co-move through the shared target, so a joint model borrows strength and the joint matters for selectivity (which drug of the class suits this line); per-target prediction suffices for one drug's response.
- Use case: the paper profiles non-oncology drugs for anticancer activity and models sensitivity from cell-line features to find the biomarkers that predict response; the actor (a drug-discovery team choosing the cancers to test a compound in) is our reading. Fit approximate: cell lines stand in for tumours. Collection: a designed screen, no time recorded; cell lines recur across compounds and doses; type `Experimental Results`.
- Split: leaf [L-EXP.random] (Random · `Timeless`) because [EXP.meets] a new cell line of the kinds held and [EXP.repeated] one row per line in a one-drug table; open: whether the use case is a lineage the data does not hold ([L-EXP.kind] on `primary_tissue`).
- Siblings and duplicates: `cell_model_passports_creammist_ic50` (`TBD -> Yes`, Sanger GDSC IC50 integrated by CREAMMIST, another screen and assay: a sibling, PROV-7); `beataml2_ex_vivo_drug_response` (`TBD -> Yes`, patient specimens). GDSC and CTRP screen many of the same cell lines with other assays. External collections: not checked.
- Better data: DepMap 24Q2 PRISM Repurposing (Repurposing-1M and Repurposing-300: 1,522 compounds at 2.5 µM for 5 days on 906 cell lines, 859 passing QC; https://forum.depmap.org/t/announcing-the-24q2-release/3312), a newer release of the same source (PROV-6) with about 1.8 times the cell lines but one dose, a coarser measure than the dose-response AUC; for the curator, no point taken off.
- Papers and pages: the figshare record and readmes; Corsello et al. 2020; the processing code at https://github.com/broadinstitute/repurposing and https://github.com/broadinstitute/prism_data_processing.
- Metric: none found as one ranked criterion (figshare description, readme; the paper not read in full); the fallback `rmse` on the chosen drug's AUC.
- Risks for /add-dataset: the features are not in this release (DepMap expression, mutation and copy-number files joined by `depmap_id`, a separate download with its own terms); lines failing STR profiling; `MTS010` redo rows against the original compound rows (one compound, two screens); IC50 undefined where the curve stays above 50% (prefer AUC); which drug or mechanism group to ship; a wide shape (hundreds of lines against thousands of genes).
- Priority: gap 0 (biology & life sciences 13), use case 0 (the paper names discovery, not a decision), source + (Nature Cancer paper, readmes, code), shape 0 (489 cell lines, or 770 for `MTS010`, under 1,000), risk - (the DepMap join).

**BioGAPs Audit Note (AI, 2026-12-29):** Mapped to BioGAPs `PARKED_DRUG_PRISM_SECONDARY_AUC` (Track `PARKED_DRUG_RESPONSE`, Broad PRISM Repurposing 19Q4 Secondary Multi-Dose AUC [Figshare `9393293`, CC BY 4.0] joined to DepMap 24Q4 Multi-Omics [Figshare `27993248`, CC BY 4.0; zero GDSC!], `n=98,552` cell-line × drug pairs = `480` cell lines from **`473` unique `patient_id`** × `232` drugs [`210` Murcko scaffolds], `483` features [100 `expr_*`, 50 `mut_*`, 50 `cna_*`, 50 `prot_*`, 50 `crispr_*`, 5 `has_*_block`, 128 `ecfp4_*`, 50 `rdkit_*`] + `canonical_smiles`; continuous `viability_auc` in `[0.013, 2.493]`, median `0.986`, `6.77%` overall NaN / `47.97%` max col NaN on proteomics). **Key wrinkles found for Stage 2:** (1) **`1,352` same-patient multi-cell-line drug pairs** (`480` cell lines from `473` patients) -> MUST group by `patient_id` (not `depmap_id`) for patient-disjoint evaluation (`LEAK-17`), while documenting bipartite cold-start tradeoff (`patient_id` vs `scaffold_id`, `BIO-MOL`/`SPLIT-3`) in `## Review`; (2) **`2` constant zero-variance columns** (`has_mut_block`, `has_cna_block` = `1.0` everywhere) and remaining `has_*_block` missingness indicators leave under `CLEAN-5`/`CLEAN-22`; (3) **`CLEAN-24`/`BIO-MOL`**: ship `canonical_smiles` via `Smiles(column="SMILES")` and drop the `178` precomputed `ecfp4_*`/`rdkit_*` columns (keeping DepMap multi-omics + tumor `lineage`/`primary_disease` known clinically, while dropping `pair_id`, `screen_source`, `depmap_id`, `cell_line_name`, `drug_id`, `drug_name`, `inchikey`, `scaffold_id`); (4) BioGAPs uses PRISM 19Q4 Secondary (`n=98,552` curated 232-drug slice) vs upstream record's 20Q2 link — note version delta.

## Review

**Outcome:** added. The Broad PRISM 19Q4 secondary 8-point dose-response viability screen joined to DepMap 24Q4 multi-omics (`98,552` pairs across `473` donor patients and `232` drugs) is defined at `datasets/_dev/biogaps/prism_repurposing_drug_sensitivity/dataset.py` with `0` bundle errors; the AI recommends keeping it in 2nd Tier alongside `ctrp_v2_cell_line_drug_response` because drug-identity main effects dominate cell-line-selective variance (`one_feature` flag) and the table is bipartite across patients and scaffolds.

**Main points:** Confirm patient-grouped bipartite framing despite the `one_feature` drug-mean effect (issue 1), and confirm the BioGAPs PRISM 19Q4 232-drug multi-omics slice versus PRISM 20Q2 or a single-drug slice (issue 2).

**Record judgment:** The screening record leaves `required_split` empty and tags `Multi-target` (envisioning per-MOA multi-target AUC), whereas the BioGAPs build ships long-format single-target `viability_auc` across `(patient, SMILES)` pairs grouped on `patient_id` (`Grouped (NON-IID)`) to block `1,352` same-patient sibling-line leaks.

**Issues for the curator:**

1. **Keep the pooled patient-grouped `(patient, SMILES)` framing despite the `one_feature` drug-mean effect, or switch to scaffold grouping / drug-centered residuals?**

   * **Problem:**
     - Under donor `patient_id` grouping (473 patients across 480 cell lines), the same 232 drugs appear in every fold, so a single continuous molecular descriptor uniquely keys each drug's population-mean potency and triggers the task probe's `one_feature` flag[^1].
     - Group probing shows donor blocking removes +0.111 R² of cell-line memorization optimism across the 1,352 same-patient sibling-line pairs, yet Random Forest improves RMSE only modestly over a single molecular descriptor (0.2212 vs 0.2225)[^2].
     - Standard 1D grouping cannot simultaneously hold out both unseen patients and unseen chemical scaffolds (`210` Murcko scaffolds) without discarding off-diagonal test pairs[^3].
   * **Experiments:**

     | Model | Patient-grouped RMSE (lower is better) |
     |---|---|
     | Dummy | 0.3006 |
     | Linear | 0.4759 |
     | LightGBM | 0.2228 |
     | Selected linear | 0.2226 |
     | Single feature (`SMILES__rdkit_BertzCT` / `Kappa3`) | 0.2225 |
     | Random Forest | 0.2212 |

     Leak probe reports all-features R² 0.4261 vs top single molecular descriptors `SMILES__rdkit_BertzCT` (0.4416), `Chi0n` (0.4415), and `Ipc_log10` (0.4415); group probe confirms split gap +0.111 (best across groups Random Forest R² 0.432).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep patient-grouped pooled `(patient, SMILES)` table in 2nd Tier (implemented) | ships all 98,552 pairs grouped by `patient_id` with canonical SMILES and 300 DepMap multi-omics features | closes 1,352 same-patient leaks, preserves full BioGAPs parity, and directly complements `ctrp_v2_cell_line_drug_response` (which shows strong non-linear interaction without `one_feature`) | drug-mean variance dominates overall RMSE (`one_feature` flag) and unseen scaffolds are untested |
     | B | Regroup on Bemis-Murcko `scaffold` (210 groups) | evaluates unseen chemical scaffolds across characterized cell lines | eliminates drug-ID lookup (`one_feature`) and tests chemical generalization | leaks cell-line multi-omics across train and test folds |
     | C | Restrict to a single drug or drug-centered residual AUC | isolates pure cell-line biomarker selectivity | removes drug-mean confounding completely | departs from the BioGAPs pooled `PARKED_DRUG_PRISM_SECONDARY_AUC` benchmark (and single-drug N drops to 480 cell lines) |

   * **Recommendation:** A (keep in 2nd Tier while shipping `ctrp_v2_cell_line_drug_response` as the primary Tier-1 drug-response benchmark), or B/C if scaffold cold-start or single-drug selectivity is preferred. **Decision:** A, B, or C?

   [^1]: **TP-4** and **CLEAN-24**: when the same 232 unique SMILES recur across 480 cell lines, a single continuous RDKit descriptor partitions rows by drug identity and recovers each drug's mean AUC.
   [^2]: **LEAK-17** and **SPLIT-3**: grouping on donor `patient_id` rather than `depmap_id` prevents sibling cell lines from straddling train and test folds.
   [^3]: **SPLIT-31**: unseen chemical scaffolds remain an orthogonal cold-start axis documented in `_nonstandard_genomics_chem.md`.

2. **Retain the BioGAPs PRISM 19Q4 232-drug secondary slice or rebuild from the newer PRISM 20Q2 release?**

   * **Problem:**
     - BioGAPs builds from Broad PRISM Repurposing 19Q4 Secondary Screen (Figshare 9393293, curated 232-drug multi-dose slice joined to DepMap 24Q4 multi-omics with zero GDSC overlap) whereas the reconciled upstream record links PRISM 20Q2 (1,448 compounds plus MTS010 redos)[^1].
     - Dropping 178 precomputed fingerprints and 5 `has_*_block` indicators (including 2 constant columns `has_mut_block` and `has_cna_block`) leaves 300 baseline DepMap features with 48.0% natural proteomics missingness preserved un-imputed[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep BioGAPs 19Q4 curated multi-omics slice (implemented) | ships 98,552 pairs with zero-copy BioGAPs parity and verified DepMap 24Q4 join | clean 0-error build with zero GDSC leakage and full BioGAPs parity | uses 19Q4 232-drug subset rather than full 1,448-compound 20Q2 secondary screen |
     | B | Rebuild from raw PRISM 20Q2 Figshare release | adds ~1,200 extra compounds and `MTS010` redos | broader compound coverage matching upstream record links | requires bespoke MTS010 deduplication, STR-QC filtering, and multi-table DepMap join |

   * **Recommendation:** A for BioGAPs parity in 2nd Tier; B if a curator wants full 20Q2 compound breadth. **Decision:** A or B?

   [^1]: **PROV-6** and **PROV-8**: document release version deltas (`19Q4` vs `20Q2`) transparently when curating from a harmonized benchmark mirror.
   [^2]: **CLEAN-2**, **CLEAN-5**, and **CLEAN-22**: omit constant or synthetic missingness-block flags while leaving natural missing assay values un-imputed.
