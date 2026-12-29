---
unique_name: ames_mutagenicity_hansen
name: Benchmark data set for in silico prediction of Ames mutagenicity (Hansen et al.)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Non-IID (Grouped)
- Expanding Science Catalogue
collections:
- BioGAPs
original_source: Other
year: '2009'
domain: chemistry & material science
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1021/ci900161g
- https://doc.ml.tu-berlin.de/toxbenchmark/
- https://tdcommons.ai/single_pred_tasks/tox/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source pages and papers, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 2: Hansen et al.'s 2009 Ames benchmark, 6,512 compounds with a per-compound source and reference, fixed CV folds and AUC as the declared criterion; the same task as `ames_mutagenicity` (Xu et al. 2012, 7,617 compounds), which is larger and newer and probably overlaps it, so the curator keeps one (PROV-6).
- Source: Hansen, Mika, Schroeter, Sutter, ter Laak, Steger-Hartmann, Heinrich and Müller 2009, "Benchmark Data Set for in Silico Prediction of Ames Mutagenicity", J Chem Inf Model 49:2077-2081 (doi 10.1021/ci900161g); data at doc.ml.tu-berlin.de/toxbenchmark: version 2, 6,512 compounds, online since April 2009 (version 1, 7,090 compounds, November 2008). As published: CSV or Excel with CAS number, source, activity (0/1), a steroid flag, World Drug Index name, canonical SMILES and reference; a SMILES file and an SD file. The abstract: "a new unique public Ames mutagenicity data set comprising about 6500 nonconfidential compounds (available as SMILES strings and SDF) together with their biological activity". The merged sources (CCRIS, Kazius/Bursi, Helma, Feng, VITIC, GeneTox) are from the run's note; the page's source pages were not opened.
- Use case: a toxicologist or medicinal chemist decides, before the bacterial reverse-mutation assay, which compounds to test or drop (as on `ames_mutagenicity`). The abstract compares three commercial tools with four machine-learning methods and names no actor; the full text is paywalled (ACS) and was not read, so the use case is ours to state; fit direct for that screening decision. Regime grouped on the Bemis-Murcko scaffold (SPLIT-31), as for `ames_mutagenicity`; the benchmark's own split, one run of 5-fold CV with "a static portion excluded from the test set" in every training set, is a claim (SPLIT-5).
- Siblings and duplicates: `ames_mutagenicity` (ChemPile; Xu et al. 2012, 7,617 compounds, TDC AMES 7,255; `TBD -> Yes`, priority 4) is the same task, and its screening says Xu's compilation "largely absorbed" Hansen's. Xu's abstract names no sources and its supplement (ci300400a_si_001.xls) was not opened, so the overlap is unmeasured: count it by InChIKey and let the curator keep one (PROV-6). `tdc_ames` (TabBench-Bio) links this record's DOI, but TDC cites its AMES file to Xu 2012, so it is a processed copy of `ames_mutagenicity`'s source, not of this one. `carcinogens_lagunin` is another endpoint (PROV-7). External collections: the TU Berlin benchmark page; awesome-chemistry-datasets.
- Better data: from the awesome-chemistry-datasets list and the curator's Zotero collection (item 93); no further search this round.
- Papers and pages: Hansen et al. 2009 (the data); Xu et al. 2012 (the larger compilation, doi 10.1021/ci300400a).
- Metric: the benchmark page says its models were optimized for "the AUC" and "For comparable results we recommend to use the same optimization criterion": the publisher's one deliberate choice (MET-5), `roc_auc`, which is also the fallback; inputs none.
- Risks for /add-dataset: the overlap with `ames_mutagenicity` (PROV-6), counted before either is built; conflicting labels across the merged sources, and salts or stereoisomers that collapse onto the same 2D descriptors (LEAK-17); features are computed from the SMILES (CLEAN-24); `source` and `reference` are provenance columns, not features.
- Priority: gap 0 (chemistry & material science and binary classification are not thin), use case 0 (no actor or decision in what could be read), source +, shape + (6,512 compounds), risk - (the larger, overlapping `ames_mutagenicity`).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through the awesome-chemistry-datasets list (github.com/kjappelbaum/awesome-chemistry-datasets); the curator's Zotero collection, item 93: "A Comparative Study to Benchmark Cross-Project Defect Prediction Approaches".
- as published: 6,512 compounds in version 2 (April 2009; version 1 had 7,090) with the Ames result, CAS and SMILES, compiled from CCRIS, Kazius/Bursi, Helma, Feng, VITIC and GeneTox; download page offers CSV and ...; target: Ames test result: mutagen or non-mutagen; access: open.
- Why: a measured regulatory endpoint whose prediction is written into a guideline, so the decision is explicit
- Adds: no mutagenicity task in the benchmark. Checks: overlap and label conflicts between the merged sources, and whether Xu 2012 is a version of the same compilation (PROV-6) or its own record

**Assessment (AI, 2026-10-31):** cleanup flag of the data-scouting run: overlapping Ames compilations (Xu 2012 and Hansen 2009) (`ames_mutagenicity`; PROV-6). The curator keeps one, or both as distinct tasks.

**BioGAPs Audit Note (AI, 2026-12-29):** Mapped to BioGAPs `COMP_TDC_AMES_MUTAGENICITY` (Track `COMPOUND_DESCRIPTORS`, TDC Harvard Dataverse `4259564` [Hansen et al. 2009], `n=6,715` unique compounds × `1,092` precomputed features alongside `canonical_smiles`, `inchikey`, `scaffold_id`; binary `ames_mutagenic`: `3,629` pos [`54.04%`] / `3,086` neg, `0%` NaN, `0` salt dots, `0` InChIKey-14 duplicates, `2,738` Murcko scaffolds with `1,164` acyclic compounds individually keyed as `ACYCLIC::<ik14>`). **Wrinkle check (`SPLIT-31`):** The bare benzene scaffold `c1ccccc1` holds **`1,098` compounds (`16.35%`, >10% threshold!)** — per `molecules.md` and `SPLIT-31`, `scaffold_groups()` splits scaffolds >10% into singleton groups so benzene does not create an oversized fold. **Stage 2 plan (`CLEAN-24`/`BIO-MOL`):** Ship `Smiles(column="SMILES")`, drop all `1,092` precomputed ECFP4/RDKit columns, group via `scaffold_groups()`, metric `roc_auc` (Hansen 2009 & TDC criterion, `MET-5`). Note overlap with `ames_mutagenicity` (Xu et al. 2012, `7,617` compounds; `PROV-6` curator choice).

## Review

**Outcome:** added. Built at `datasets/_dev/biogaps/ames_mutagenicity_hansen/dataset.py` with canonical SMILES and scaffold grouping (breaking the 16.35% bare benzene scaffold into singletons); the AI recommends keeping it as the primary Ames mutagenicity benchmark unless consolidated with Xu 2012.

**Main points:** Keep this 6,715-compound Hansen/TDC Ames mutagenicity build or consolidate into `ames_mutagenicity` (Xu 2012)?

**Issues for the curator:**

1. **Keep this Hansen/TDC Ames cut or consolidate into Xu et al. (2012)?**

   * **Problem:**
     - The BioGAPs TDC AMES table delivers 6,715 salt-free, 2D-unique compounds (54.0% mutagenic) with clean scaffold splits after breaking bare benzene (16.35%) into singletons[^1].
     - Upstream screening also tracks `ames_mutagenicity` (Xu et al. 2012, 7,617 compounds), which heavily overlaps Hansen 2009[^2].
   * **Experiments:**

     | Model | Scaffold ROC-AUC |
     |---|---|
     | Dummy | 0.500 |
     | Single feature | 0.635 |
     | Linear | 0.763 |
     | Selected linear | 0.818 |
     | LightGBM | 0.870 |
     | Random Forest | 0.871 |

     Group probe confirms scaffold blocking removes +0.027 IID optimism (best across groups Random Forest 0.871); task probe reports zero flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship Hansen/TDC Ames (implemented) | Keeps the 6,715-compound build with canonical SMILES and ROC-AUC | Verified 0-error build with strong model spread (+0.108 trees over linear) and BioGAPs parity | Roughly 900 fewer compounds than Xu 2012 |
     | B | Consolidate into `ames_mutagenicity` (Xu 2012) | Replaces this build once Xu 2012 is ingested from its supplement | Slightly larger compound set | Requires building from Xu 2012 supplement and re-checking duplicates |

   * **Recommendation:** A, shipping this verified build while marking `ames_mutagenicity` as an overlapping sibling. **Decision:** A or B?

   [^1]: **SPLIT-31** and **CLEAN-24**: scaffolds above 10% of rows are broken into singletons by `scaffold_groups`, and structures ship as canonical SMILES.
   [^2]: **PROV-6**: curators keep one representative when two literature compilations cover overlapping compounds for the same endpoint.
