---
unique_name: tox21
name: nr_ahr_tox21, nr_ar_lbd_tox21, nr_ar_tox21, nr_aromatase_tox21, nr_er_tox21, nr_ppar_gamma_tox21, sr_are_tox21, sr_atad5_tox21, sr_hse_tox21, ...
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Non-IID (Grouped)
- Experimental Results
collections:
- ChemPile
- BioGAPs
original_source: GOV Website
year: '2014'
domain: chemistry & material science
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.3389/fenvs.2017.00003
- 'https://huggingface.co/datasets/jablonkagroup/chempile-lift/tree/main/<config> (configs: nr_ahr_tox21, nr_ar_lbd_tox21, nr_ar_tox21, nr_aromatase_tox21, nr_er_tox21, nr_ppar_gamma_tox21, sr_are_tox21, sr_atad5_tox21, sr_hse_tox21, sr_mmp_tox21, sr_p53_tox21) ; ChemNLP builder https://github.com/OpenBioML/chemnlp/tree/main/data/tabular/nr_ahr_tox21 ; original: https://tdcommons.ai/single_pred_tasks/tox/#tox21 ; https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz ; https://tripod.nih.gov/tox21/challenge/data.jsp'
- https://arxiv.org/abs/2505.12534
- '# the challenge''s own release: training, leaderboard and final evaluation sets'
- https://tripod.nih.gov/tox21/challenge/data.jsp
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 3: the Tox21 10K qHTS screen, a large public toxicity task with a named decision, a competition and a competition metric; the open points are which assay we ship and that four other records of this run hold the same source.
- Source: the Tox21 programme (NCATS, NIEHS/NTP, EPA, FDA) screened its Tox21 10K library by quantitative high-throughput screening and released the data for the Tox21 Data Challenge 2014 (https://tripod.nih.gov/tox21/challenge/, "Participants were to predict how compounds interfere with biochemical pathways using only chemical structure data"; "A collection of compounds independent of the Tox21 10K collection will be used as the test set"). As published for the challenge (Mayr et al., "DeepTox: Toxicity Prediction using Deep Learning", Front. Environ. Sci. 3:80, https://doi.org/10.3389/fenvs.2015.00080): a training set of 11,764 compounds, a leaderboard set of 296 and a final test set of 647 (structures only), over 12 assays — the nuclear receptor panel (NR-AhR, NR-AR, NR-AR-LBD, NR-Aromatase, NR-ER, NR-ER-LBD, NR-PPAR-gamma) and the stress response panel (SR-ARE, SR-ATAD5, SR-HSE, SR-MMP, SR-p53) — each a binary active/inactive call, sparsely filled. The MoleculeNet/DeepChem copy (`tox21.csv`) holds 7,831 compounds over the same 12 labels, and the ChemNLP per-assay tables about 6,000-8,000 labelled compounds each (`nr_ahr_tox21`: `num_points: 6549`, licence CC BY 4.0). Features as published: the SMILES only.
- Use case: a regulatory toxicologist or screening chemist decides which chemicals go on to the next (animal or confirmatory) test — the stated purpose of the Tox21 programme and of the challenge; fit approximate, since an in-vitro pathway call stands in for toxicity in vivo; regime grouped on the Bemis-Murcko scaffold, because the rows are exact structures and the programme's own test set is a compound collection independent of the training library (SPLIT-31 as amended 2026-10-26).
- Siblings and duplicates: four records of this same run end at the same source and the main session should merge them into one (PROV-4, PROV-6): `tox21_challenge` (the challenge files, from the Zotero sweep), `tox21_challenge_2014` (found as better data for `bioresponse`, with the challenge release, the DeepTox page and the ml-jku copy), `tox21_nr_ahr` and `tox21_sr_mmp` (TabBench-Bio, one assay each from `tox21.csv`). This record is the broadest cut (11 ChemPile configs, links to the challenge files, the DeepChem csv and TDC), so it is the natural survivor, with the others as `Duplicate`; the per-assay records would only be distinct tasks under PROV-7 if we ship several assays, which is a curator call. `bioresponse` (`Yes`, `Anonymized`) is the dataset the scouting proposed this one against. Precedents for a SMILES-only molecule task: `apistox`, `qsar_tid_11`, `qsar_oral_toxicity` (all `Yes`). External collections: ChemPile-LIFT (11 configs), ChemNLP, TabBench-Bio, TDC (`Tox21`), MoleculeNet/DeepChem.
- Better data: a candidate of the benchmark ChemPile; no new search this run.
- Papers and pages: the challenge release (tripod.nih.gov) and its editorial, Huang & Xia, Front. Environ. Sci. 5:3, 2017 (the record's DOI; it describes the 10K library as the training set and gives no split or metric); Huang et al., Front. Environ. Sci. 3:85, 2016 on the challenge; Mayr et al. 2016 (DeepTox, the winning entry) for the challenge's setup and metric; Huang et al. 2016 Nat Commun on the Tox21 10K profiling.
- Metric: ROC AUC, the challenge's own ranking metric: DeepTox (Front. Environ. Sci. 3:80, Results) uses "the area under the ROC curve (AUC)", which it describes as reflecting "how well a method can rank toxic compounds higher than non-toxic compounds", for the 12 subchallenges and the two panels. A competition's leaderboard metric, so deliberate (MET-4); inputs none, so it needs no extra column (MET-2). It also matches the binary fallback.
- Risks for /add-dataset: which assay (or assays) is the target — 12 labels over one compound cohort, each with its own labelled subset, and `Multi-target` only if several ship at once (CLEAN-18); the four sibling records above (PROV-4); which release to build from — the challenge files (12,060 training compounds plus the 296 and 647 evaluation sets, which the MoleculeNet cut drops) rather than the 7,831-row `tox21.csv` (PROV-8, PROV-15); the active share per assay (3-15%, so check the positives per scaffold-grouped fold, TP-5); duplicate structures and salt forms across the library, as in `qsar_oral_toxicity` (LEAK-19); one column as published, so the features come from the shared RDKit descriptor helper (`apistox` precedent).
- Priority: gap 0 (chemistry & material science, binary and grouped are not thin), use case + (the programme names the triage decision), source + (NCATS/NIEHS/EPA, a challenge and several papers), shape + (about 7,800-12,000 compounds per assay), risk - (four records of one source, and the target assay is not fixed).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through the benchmark ChemPile (https://arxiv.org/abs/2505.12534).
- as published: 7,831 compounds over 12 assays in tox21.csv, 5,800-8,000 labelled per assay (ChemNLP nr_ahr_tox21: 6,549); in ChemPile-LIFT 1,453,979 text prompts over 11 config(s); target: assay activity (1/0), one label per assay.
- Why: Classify whether a chemical is active in a Tox21 in-vitro assay (nuclear receptor or stress response pathway); the programme uses these calls to triage chemicals for further testing
- Notes: 11 configs of one source: the Tox21 10K library screened by qHTS, released for the Tox21 Data Challenge 2014 (NCATS/NIEHS/EPA). ChemPile-LIFT leaves out NR-ER-LBD, which ChemNLP has. Assays: NR-AhR, NR-AR, NR-AR-LBD, NR-Aromatase, NR-ER, NR-PPAR-gamma, SR-ARE, SR-ATAD5, SR-HSE, SR-MMP, SR-p53. The challenge release ...

**Assessment (AI, 2026-10-31):** cleanup flag of the data-scouting run: one Tox21 source in five records; `tox21` is the broadest cut (`tox21_challenge`, `tox21_challenge_2014`, `tox21_nr_ahr`, `tox21_sr_mmp`; PROV-4, PROV-6). The curator keeps one, or both as distinct tasks.

**BioGAPs Audit Note (AI, 2026-12-29):** Mapped to BioGAPs `COMP_TOX21_MULTITASK` (Track `COMPOUND_DESCRIPTORS`, MoleculeNet `tox21.csv.gz` [NIH NCATS Tox21 2014 Challenge], `n=7,459` unique compounds × `1,092` precomputed features alongside `canonical_smiles`, `inchikey`, `scaffold_id`; **`12` sparse binary toxicity targets `target_*`** [7 NR + 5 SR assays], values `{0.0, 1.0}` with `7.5%–26.0%` target missingness and positive rates `2.88%` [`target_nr_ppar_gamma`] to `16.08%` [`target_sr_are`]; `0` salt dots, `0` InChIKey-14 duplicates, `3,936` Murcko scaffolds, benzene `c1ccccc1` = `1,437` [`19.27%`, >10% -> singleton split under `scaffold_groups()`]). **BioGAPs registry wrinkle:** `biogaps_master_registry.csv` mislabels `COMP_TOX21_MULTITASK` as `multi_target_regression` when all 12 targets are strictly **binary multi-label classification**! Under `BIO-MULTI` & `BIO-MOL`, the full 12-assay multi-label specification is preserved separately (and a canonical single-assay projection such as `target_sr_mmp` [`n=5,537` observed, `15.89%` pos] or `target_nr_ahr` [`n=6,225` observed, `11.92%` pos], aligning with upstream sibling records `tox21_nr_ahr` and `tox21_sr_mmp`, using `Smiles(column="SMILES")`, `scaffold_groups()`, and Tox21 Challenge `roc_auc` [`MET-4`]).

## Review

**Outcome:** added. Built as a canonical single-assay projection (`nr_ahr_active`, n=6,225) at `datasets/_dev/biogaps/tox21/dataset.py` with canonical SMILES, scaffold grouping (splitting >10% bare benzene into singletons), and Challenge ROC-AUC; the AI recommends shipping it.

**Main points:** Confirm `nr_ahr_active` as the canonical Tox21 assay projection and confirm the BioGAPs/MoleculeNet cut versus the raw 2014 Challenge SDF files.

**Issues for the curator:**

1. **Keep the NR-AhR projection on the BioGAPs/MoleculeNet cut or rebuild from the raw 2014 Challenge SDFs?**

   * **Problem:**
     - BioGAPs ships the 12-assay MoleculeNet Tox21 cut (7,459 unique compounds, mislabeled as regression in the BioGAPs registry); this projection selects `nr_ahr_active` (n=6,225, 11.9% active)[^1].
     - The original NIH NCATS 2014 Challenge SDF archive includes additional leaderboard and final-test compounds not present in MoleculeNet's `tox21.csv`[^2].
   * **Experiments:**

     | Model | Scaffold ROC-AUC |
     |---|---|
     | Dummy | 0.500 |
     | Single feature | 0.759 |
     | Linear | 0.806 |
     | Selected linear | 0.836 |
     | LightGBM | 0.898 |
     | Random Forest | 0.901 |

     Group probe confirms scaffold blocking removes +0.015 IID optimism (best across groups Random Forest 0.901); task probe reports zero flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep NR-AhR BioGAPs projection (implemented) | Ships 6,225 salt-free canonical SMILES with scaffold splits and ROC-AUC | Strong non-linear signal (+0.095 trees over linear), zero bundle errors, full BioGAPs parity; full 12-assay spec preserved separately | Projects 12 assays onto one and uses MoleculeNet's 7,459-compound cut rather than raw SDFs |
     | B | Rebuild from raw NCATS Challenge SDFs | Recovers the 296 leaderboard and 647 test compounds from tripod.nih.gov | Primary challenge files with ~10% more compounds | Requires separate salt/duplicate cleaning from raw SDFs |

   * **Recommendation:** A for BioGAPs parity, or B if primary-source SDF reconstruction is preferred for TabArena v0.2. **Decision:** A or B?

   [^1]: **CLEAN-15**, **CLEAN-18**, and **SPLIT-31**: projecting a 12-assay binary table drops 1,234 rows missing NR-AhR and omits 11 sibling assays; `scaffold_groups` splits bare benzene (>10%) into singletons.
   [^2]: **PROV-8** and **PROV-13**: when a curated mirror drops original evaluation rows, rebuilding from the primary deposit is weighed against parity.
