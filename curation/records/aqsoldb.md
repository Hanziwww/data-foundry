---
unique_name: aqsoldb
name: 'AqSolDB: a curated reference set of aqueous solubility and 2D descriptors'
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Non-IID (Grouped)
- Expanding Science Catalogue
collections:
- BioGAPs
original_source: Other
year: '2019'
domain: chemistry & material science
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: One Table
source_links:
- https://doi.org/10.7910/DVN/OVHAW8
- https://doi.org/10.1038/s41597-019-0151-1
- https://tdcommons.ai/single_pred_tasks/adme/
- http://arxiv.org/abs/2608.18982
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source pages and papers, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 3: AqSolDB, 9,982 compounds with a measured aqueous solubility (LogS) merged from nine datasets, with reliability groups and 17 published 2D descriptors; the reference solubility set, which TDC scores by MAE on a scaffold split.
- Source: Sorkun, Khetan and Er 2019, "AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds", Sci Data 6:143 (doi 10.1038/s41597-019-0151-1, 2019-08-08); data on Harvard Dataverse (doi 10.7910/DVN/OVHAW8). The abstract: "we generated a new database of compounds, AqSolDB, by merging a total of nine different aqueous solubility datasets, curating the merged data, standardizing and validating the compound representation formats, marking with reliability labels, and providing 2D descriptors of compounds". As published (from the run's note, not re-checked): one table `curated-solubility-dataset.tab` (3.8 MB) with name, InChI, InChIKey, SMILES, LogS (mol/L), SD and count of repeated values, reliability group G1-G5 and 17 RDKit 2D descriptors.
- Use case: the paper names fields, not an actor or decision ("the aqueous solubility of compounds has a key role in various domains, including but not limited to drug discovery, paint, coating, and battery materials design"); the drug-discovery use (a medicinal chemist estimating LogS before a compound is made) is ours to state, as TDC frames it in its ADMET group; fit direct for that screen. Regime grouped on the Bemis-Murcko scaffold (SPLIT-31), as TDC splits.
- Siblings and duplicates: `tdc_aqsoldb` (TabBench-Bio's ECFP4 build of TDC's Solubility_AqSolDB file) is screened `No` (`Duplicate`, PROV-4) with this record as the survivor. Other compilations, not duplicates (PROV-4, another source): `somas_aqueous_solubility` (11,696 neutral organics, shares sources such as eChemPortal and Yalkowsky; the curator picks one of the two); `bigsoldb_2` and `drug_solubility_binary_solvent_mixtures` (other solvents, other tasks, PROV-7). ESOL (Delaney 2004, 1,128 compounds) is one of the nine sources per the run's note, so an ESOL record would be a cut of this one (PROV-6); none exists. External collections: TDC (Solubility_AqSolDB, ADMET benchmark group), TabBench-Bio (as `tdc_aqsoldb`), awesome-chemistry-datasets.
- Better data: from the awesome-chemistry-datasets list and the curator's Zotero collection (items 106, 247, 50, 71); no further search this round.
- Papers and pages: Sorkun et al. 2019 (the data, PMC6687799); TDC's ADME page and ADMET benchmark group; the arXiv paper in source_links (2608.18982) as a user, not read.
- Metric: TDC's ADMET benchmark group scores Solubility_AqSolDB by MAE on a scaffold split with 20% held out ("MAE is used for majority of benchmarks", tdcommons.ai/benchmark/admet_group/overview): the task definer's deliberate choice (MET-1, MET-5), `mae` on LogS; the paper defines no ML metric; inputs none.
- Risks for /add-dataset: SD, the count of measurements and the reliability group describe the label and are no features (they may filter rows, a choice to record); the 17 descriptors are computed from the structure (CLEAN-24); salts, inorganics and stereoisomers that collapse onto one 2D structure (LEAK-17); values merged across temperatures and methods (label noise, not a leak).
- Priority: gap 0 (chemistry & material science and regression are not thin), use case 0 (the paper names fields, not a decision), source +, shape + (9,982 compounds, 17 descriptors), risk 0.

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through the awesome-chemistry-datasets list (github.com/kjappelbaum/awesome-chemistry-datasets); the curator's Zotero collection, item 106: "Critical Assessment of ML models for ADMET Prediction in TDC leaderboards"; the curator's Zotero collection, item 247: "Monroe: A Molecular Foundation Model for In-Context Probabilistic Inference"; the curator's Zotero collection, item 50: "An Ensemble Model for Molecular Solubility Prediction Across Aqueous and Organic Solvents"; the curator's Zotero collection, item 71: "ICE-ID: A Novel Historical Census Data Benchmark Comparing NARS against LLMs, \& a ML ...".
- as published: 9,982 unique compounds in one table (curated-solubility-dataset.tab, 3.8 MB): identifiers, SMILES, LogS, SD and count of repeated measurements, reliability group G1-G5, 17 RDKit 2D descriptors; ...; target: experimental aqueous solubility LogS (mol/L) at about 25 C; access: open.
- Why: measured target, the de facto reference set (TDC Solubility_AqSolDB); reliability groups document repeat agreement | The standard curated aqueous solubility set (also TDC Solubility_AqSolDB); real measurements with a direct drug-discovery use. | The standard curated solubility set, documented merge and selection ...
- Adds: supersedes ESOL (item 76, its dataset G); covers salts and inorganics, unlike SOMAS. Reliability group and SD are not features | Covers ESOL (Delaney 2004, 1,128 compounds; one of its nine sources) at nearly 9x the size. Risks: the descriptors are computed from the structure, and the same compounds appear across the ...

**BioGAPs Audit Note (AI, 2026-12-29):** Mapped to BioGAPs `COMP_TDC_SOLUBILITY_AQSOLDB` (Track `COMPOUND_DESCRIPTORS`, TDC Harvard Dataverse `4259610` [Sorkun et al. 2019 AqSolDB], `n=9,081` unique compounds × `1,092` precomputed features alongside `canonical_smiles`, `inchikey`, `scaffold_id`; continuous `log_solubility` [logS in mol/L]: range `[-13.172, 2.138]`, p01 `-8.852`, median `-2.642`, p99 `1.066`, SD `2.333`, `0%` NaN, `0` salt dots, `0` InChIKey-14 duplicates, `4,290` Murcko scaffolds, `2,410` acyclic compounds keyed individually as `ACYCLIC::<ik14>`). **Wrinkle check (`SPLIT-31`):** Bare benzene `c1ccccc1` holds **`1,706` compounds (`18.79%`, >10% threshold!)**, which `scaffold_groups()` splits into singletons per `molecules.md`. Note TDC copy drops ~901 duplicate/invalid rows from raw AqSolDB (`9,982`) and omits AqSolDB's reliability-group column (`G1`–`G5`). **Stage 2 plan (`CLEAN-24`/`BIO-MOL`):** Ship `Smiles(column="SMILES")`, drop all `1,092` precomputed ECFP4/RDKit columns, group via `scaffold_groups()`, metric `mae` (TDC ADMET Solubility_AqSolDB benchmark criterion, `MET-4`/`MET-5`, noting `rmse` fallback option for human review).

## Review

**Outcome:** added. Built at `datasets/_dev/biogaps/aqsoldb/dataset.py` with 9,081 canonical SMILES, scaffold grouping (splitting the 18.79% bare benzene scaffold into singletons), and the `rmse` regression fallback; the AI recommends shipping it.

**Main points:** Keep the `rmse` regression fallback (aligned with `astrazeneca_chembl_logd74`) or adopt TDC's `mae`?

**Issues for the curator:**

1. **Score aqueous solubility (LogS) with the `rmse` fallback or TDC's `mae`?**

   * **Problem:**
     - Sorkun and colleagues (2019) publish AqSolDB as a reference database without prescribing one ML metric, whereas TDC scores `Solubility_AqSolDB` by MAE as a generic benchmark default[^1].
     - Upstream `astrazeneca_chembl_logd74` reversed TDC's MAE to the `rmse` fallback for the same reason[^2].
   * **Experiments:**

     | Model | Scaffold RMSE (LogS) |
     |---|---|
     | Dummy | 2.335 |
     | Single feature (MolLogP) | 1.531 |
     | Linear | 1.280 |
     | Selected linear | 1.207 |
     | Random Forest | 1.065 |
     | LightGBM | 0.979 |

     Group probe confirms scaffold grouping removes +0.021 IID R^2 optimism (best across groups LightGBM R^2 0.823); task probe reports zero flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | `rmse` fallback (implemented) | Scores LogS predictions by RMSE | Consistent with `astrazeneca_chembl_logd74`; penalizes large multi-log solubility misses strongly | Differs from TDC leaderboard's MAE |
     | B | `mae` from TDC | Declares `Metric.source("mae", ...)` citing TDC | Matches TDC ADMET Solubility_AqSolDB leaderboard directly | TDC states MAE is a generic benchmark-wide convention rather than a task-specific choice |

   * **Recommendation:** A, keeping `rmse` for consistency with `astrazeneca_chembl_logd74`. **Decision:** A or B?

   [^1]: **MET-5** and **MET-11**: a downstream benchmark's generic default metric is not treated as a deliberate task-specific choice when the primary source fixes none.
   [^2]: **Precedent (`astrazeneca_chembl_logd74`)**: Lennart (2026-11-30) replaced TDC's MAE with the `rmse` fallback on AstraZeneca logD7.4 because TDC chose MAE by convention.
