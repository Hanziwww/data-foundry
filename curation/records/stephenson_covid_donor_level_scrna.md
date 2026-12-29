---
unique_name: stephenson_covid_donor_level_scrna
name: Stephenson 2021 COVID-19 single-cell multi-omics
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2021'
domain: medical & healthcare
source_links:
- https://doi.org/10.1038/s41591-021-01329-2
- https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-10026
- https://covid19cellatlas.org/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 1: COVID-19 severity from single-cell PBMC multi-omics of 130 patients at three UK centres, a cross-sectional discovery study whose severity is the patient's state at sampling; the donor-level table would be ours to build.
- Source: Stephenson et al. 2021, "Single-cell multi-omics analysis of the immune response in COVID-19", Nature Medicine 27:904-916 (doi 10.1038/s41591-021-01329-2): "single-cell transcriptome, surface proteome and T and B lymphocyte antigen receptor analyses of over 780,000 peripheral blood mononuclear cells from a cross-sectional cohort of 130 patients with varying severities of COVID-19", from Newcastle, Cambridge and UCL. ArrayExpress E-MTAB-10026 (released 17 Mar 2021): "hospitalised COVID-19 patient peripheral blood immune cells and healthy controls donors", "in response to SARS-CoV-2 infection or LPS challenge"; processed data there and at covid19cellatlas.org (also CELLxGENE and the HCA portal).
- Use case: a clinician triaging a COVID-19 patient by expected severity from a blood draw; the severity label is the clinical state at sampling (WHO-style asymptomatic to critical), so the label is known when the blood is taken (SEL-7 doubt: whether the label is the worst status over the illness, which would make it a forward task, is not checked); fit approximate. Collection: patients sampled during 2020 (over time), calendar dates not seen in the release; one moment per patient as far as read; type Clinical Study.
- Split: leaf [L-PLACE.groups] (Grouped · `UnseenGroup`, centre) when the use case meets another hospital ([CLI.meets] another site; three centres, [PLACE.several] yes, though three groups are few for the repeats); for later patients, [CLI.dated] unknown, else the Forced step. Open: whether a sampling date or days from symptom onset ships, whether some patients were sampled repeatedly, and the enough-groups check on three centres.
- Siblings and duplicates: `combat_covid_donor_level_scrna` (COMBAT, 124 donors, this run, same kind of task, other cohort), `perez_sle_donor_level_scrna` (same construction): no duplicate.
- Better data: Ren et al. 2021, Cell, "COVID-19 immune features revealed by a large-scale single-cell transcriptome atlas" (GEO GSE158055; 196 individuals, 171 with COVID-19, 284 samples, about 1.46 million cells, China 2020; counts from memory of the paper, not read today): more donors for the same severity task; no record.
- Papers and pages: Stephenson et al. 2021; the proposal (item 13) names it as cohort SC2.
- Metric: none for a prediction (a discovery study; the abstract read), so the fallback (`roc_auc` or multiclass `log_loss`; MET-8).
- Risks for /add-dataset: the target's definition and moment (SEL-7, USE-3); the donor table built from per-cell annotations made on the same profiles (LEAK-27); centre and severity are confounded (USE-8); LPS-challenged and control donors to drop or keep; ~130 patients (TP-5).
- Priority: gap 0, use case 0 (written by us), source + (Nature Medicine, ArrayExpress), shape - (130 patients), risk - (label moment, derived table, better data found).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- Stephenson 2021 COVID-19 single-cell multi-omics: SC2: severity; 130 patients, 3 centres; access: open (processed); raw EGA; the paper's use: Proposal only, no experiments: SC2 cohort; remarks: Data portal link not given in proposal.

**BioGAPs Audit Note (AI, 2026-12-29):** Maps to BioGAPs `SC2_STEPHENSON_2021` (`sc2_stephenson_2021_donor_summary.parquet`, CELLxGENE collection `ddfad306-714d-4cc0-9985-d9072820c530`, `120` unique UK baseline donors across 3 centres [`Ncl` 62, `Cambridge` 47, `Sanger` 11] x `24,302` columns: `24,245` exact integer raw-UMI Ensembl pseudobulk genes `pb_ENSG*` [59 zero-variance] + `46` `comp_*` cell-type proportions summing to 1.0). **Critical wrinkles audited:** (1) `disease_binary` (86 COVID vs 34 non-COVID) pools **6 ex-vivo `LPS_90mins`-stimulated healthy PBMC samples** (laboratory perturbation, not clinical patients!) alongside 23 `Healthy` and 5 `Non_covid` (`USE-7`/`CLEAN-11`: `LPS_90mins` rows must be dropped in clinical Stage 2 framing, leaving n=114 [86 vs 28] or `covid_vs_healthy_binary` n=109 [86 vs 23]); (2) `shortcut_meta_centre == "Sanger"` holds **11 COVID / 0 controls (100% COVID)** (`Class-dependent Recording`, `Selection Bias`), so naive 3-centre LOGO fails on Sanger (`splits_test_single_class`); (3) strong library-size / cell-count shift on raw summed UMIs (`libsize_auroc = 0.676`, `n_cells_donor` AUROC = 0.692 — per-donor `log1p`-CPM normalization required to neutralize cell-count confounding); (4) `covid_severe_binary` (25 severe/critical vs 61 mild/moderate/asymptomatic) reflects contemporaneous severity at sampling (`SEL-7`), and `comp_*` proportions carry `LEAK-27` annotation-circularity caution; drop `shortcut_meta_*`, `n_cells_donor`, and secondary labels.

## Review

**Outcome:** added. UK multi-centre COVID-19 PBMC donor pseudobulk definition (`datasets/_dev/biogaps/stephenson_covid_donor_level_scrna/dataset.py`, 114 clinical donors x 24,231 features after removing 6 ex-vivo `LPS_90mins` lab controls, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm dropping the 6 ex-vivo `LPS_90mins` lab-stimulated rows (`n=120 -> 114`) and weigh `Sanger` single-class centre confounding (11 COVID / 0 controls) plus near-ceiling discrimination (~0.98 AUC).

**Record judgment:** cleanly de-artifacted `TBD -> 2nd Tier` cohort (`Stage-A` 0 leaks across all 24,231 columns; `Stage-B` full-gene Linear ROC AUC 0.985 / LGBM 0.971 vs shuffled 0.524 / 0.485; `probe task` 2,000-gene sample `selected_linear` 0.986, Linear 0.973, RF 0.953, LGBM 0.930 vs single-feature 0.653; `probe leak` 0.0% exact copies; `probe hidden-groups` 0 hits).

**Issues for the curator:**

1. **Keep `stephenson_covid_donor_level_scrna` (`n=114`, `LPS_90mins` dropped) as `2nd Tier` despite `Sanger` single-class centre imbalance and near-ceiling AUC (~0.98)?**

   * **Problem:**
     - Removing 6 in-vitro `LPS_90mins` lab-stimulated samples fixes a real BioGAPs data artifact, leaving 114 clinical donors (86 COVID / 28 controls, 9 controls per test fold)[^1].
     - The `Sanger` centre holds 11 COVID / 0 controls (preventing 3-centre LOGO without dropping Sanger), and acute antiviral interferon signatures separate COVID-19 from healthy blood near ceiling (~0.98 AUC) while PCR diagnoses infection directly[^2].
   * **Experiments:**

     | Evaluation (IID 3-fold CV, ROC AUC) | Linear | Selected Linear | RandomForest | LightGBM | Shuffled / Single feature |
     |---|---|---|---|---|---|
     | Full-gene `BIO-WIDE` Stage-B (top-2k inside fold) | 0.985 | — | — | 0.971 | 0.524 / 0.485 (shuf) |
     | Official `probe task` (2,000 random genes, 3 splits) | 0.973 | 0.986 | 0.953 | 0.930 | 0.653 (single feature) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `n=114` (`LPS_90mins` dropped) in `2nd Tier` (implemented) | Ships 114 clinical donors with `log1p`-CPM neutralizing `libsize_auroc=0.676` | Removes lab-artifact controls and library-size leak; 0 hidden groups | `Sanger` 11/0 centre unblocked; near-ceiling AUC (~0.98); PCR exists |
     | B | Also drop 11 `Sanger` donors and run 2-centre LOGO (`Cambridge` vs `Ncl`) | Restricts to the 2 mixed UK centres (`n=103`) | Eliminates single-class centre | Only 2 centres (`Cambridge` has only 11 controls) |
     | C | Fold into pooled 4-cohort COVID-19 LOCO benchmark | Evaluates cross-study transfer across COMBAT, Stephenson, Ren, Yoshida | Solves small-N and single-centre limits | Drops standalone Stephenson entry |

   * **Recommendation:** A (and C as a pooled multi-cohort extension). **Decision:** A, B, or C?

   [^1]: **USE-7** / **CLEAN-11** (Must): laboratory perturbation controls (`LPS_90mins`) must not be mixed with clinical donors.
   [^2]: **LEAK-15** / **TP-3** (Must/Should): single-class centre imbalance and near-ceiling separation reduce standalone benchmark value.
