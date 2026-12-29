# Non-Standard, Multi-Target, Bipartite, and Isolated Distillation Specifications — Genomics & Chemistry Tracks

This document records full non-standard task specifications, Data Foundry v2 capability gaps, anti-circularity isolation rules, and canonical projection rationales across the 7 BioGAPs tracks curated under the genomics and chemistry domain (`D1`, `GERMLINE_GENOTYPES`, `COMPOUND_DESCRIPTORS`, `PARKED_DRUG_RESPONSE`, `CH1`, `SEQ_VARIANTS`, `DISTILLATION`; 44 Tier-A modules total).

---

## 1. Reused Upstream TabArena v0.2 Definitions (3 Modules — Not Duplicated)

Per `PROV-4`, `PROV-6`, and `BIO-MOL`, these three BioGAPs modules map directly to already-curated upstream definitions in `datasets/_dev/tabarena-v0pt2/` and are **not duplicated** in `datasets/_dev/biogaps/`:

| BioGAPs ID | Track | Upstream v0.2 Definition | Parity & Delta Notes |
| :--- | :--- | :--- | :--- |
| `COMP_HIV_MOLECULENET` | `COMPOUND_DESCRIPTORS` | `datasets/_dev/tabarena-v0pt2/nci_aids_antiviral_screen/dataset.py` | Upstream builds directly from primary NCI DTP SD files (`42,682` compounds, stereo stripped, `Smiles(column="SMILES")`, Murcko scaffold split). BioGAPs uses MoleculeNet `HIV.csv` (`40,919` compounds, omitting ~1,763 structures) + 1,092 precomputed ECFP4/RDKit descriptors dropped under `CLEAN-24`. |
| `COMP_TDC_LIPOPHILICITY` | `COMPOUND_DESCRIPTORS` | `datasets/_dev/tabarena-v0pt2/astrazeneca_chembl_logd74/dataset.py` | Upstream builds directly from ChEMBL `CHEMBL3301363` (`4,190` compounds, restores 4 hydrate-repointed parents, drops 5 merged ambiguous pairs, `Smiles(column="SMILES")`, `scaffold_groups`). BioGAPs uses TDC/MoleculeNet `Lipophilicity.csv` (`4,102` compounds) + 1,092 precomputed descriptors dropped under `CLEAN-24`. |
| `SEQ_SPLICE_UCI_TABARENA` | `SEQ_VARIANTS` | `datasets/_dev/tabarena-v0pt2/splice/dataset.py` | Upstream curates the raw 60-base primate splice junction table cleanly. BioGAPs ships 272 engineered one-hot/dinucleotide features (`n=3,190`) and shares the exact 185 duplicate 60-bp sequences and 1 conflicting-label sequence (`LEAK-19`/`LEAK-20`). Contemporary human splice-site prediction is instead covered by `altssdb_human_splice_junctions` (`SEQ_SPLICE_JUNCTION_BENCHMARK`). |

---

## 2. Multi-Target Modules (`BIO-MULTI`: 5 Modules — Full Specs + Canonical Single-Target Projections)

Data Foundry v2 natively supports single-target tabular tasks (`binary_classification`, `multiclass_classification`, `regression`). Each of the 5 BioGAPs multi-target modules below is documented in full here AND paired with a clearly labeled, verified canonical single-target projection under `datasets/_dev/biogaps/<slug>/dataset.py` (dropping all sibling target columns and missing-target rows per `CLEAN-15`/`CLEAN-18`, and shipping canonical `SMILES` per `CLEAN-24` on molecule datasets).

### 2.1 `COMP_CHEMBL_KINASE_MULTI` (`chembl_8kinase_pic50_multitask`)
- **Native Task**: Sparse multi-target regression (`pIC50` across 8 human oncology kinases: `pic50_egfr` [3,434], `pic50_abl1` [2,028], `pic50_braf` [3,636], `pic50_src` [3,372], `pic50_cdk2` [1,953], `pic50_jak2` [4,059], `pic50_kdr` [3,739], `pic50_flt3` [3,497]; `23,261` unique salt-free compounds, `82.6%–91.6%` missing per target, range `2.30–11.00`).
- **Native Representation & Splits**: `Smiles(column="SMILES")` (drop 1,092 precomputed ECFP4/RDKit descriptors under `CLEAN-24`), grouped by Bemis-Murcko scaffolds (`9,143` groups, largest scaffold `1.59%`).
- **Native Metric**: Masked per-target macro-averaged `rmse` / `r2` across observed `(compound, kinase)` entries.
- **Canonical v2 Projection Built**: `datasets/_dev/biogaps/chembl_8kinase_pic50_multitask/dataset.py` projects onto the most populated kinase (`pic50_jak2`, CHEMBL2971, `n=4,059`, `rmse`, `Smiles`, `scaffold_groups`).
- **Capability Gap & Sibling Note**: Native sparse masked multi-target regression (or long-format `(SMILES, kinase_id)` multi-task learning) is a Data Foundry v3 capability gap. Overlaps upstream `chembl36_kinase_bioactivity` (507 kinases, `PROV-6`).

### 2.2 `COMP_SIDER_MULTITASK` (`onsides_adverse_drug_events`)
- **Registry Correction**: BioGAPs's master registry mislabels `COMP_SIDER_MULTITASK` as `multi_target_regression`; all 27 `target_*` columns are strictly **binary multi-label classification** `{0.0, 1.0}` with 2–17 NaNs per column (positive rates `1.50%` [`target_product_issues`] to `93.31%` [`target_skin_and_subcutaneous_tissue_disorders`]).
- **Native Task**: 27-label binary MedDRA System Organ Class (SOC) adverse drug reaction prediction across `1,337` unique marketed drugs from SIDER 4 (Kuhn et al. 2016) via MoleculeNet `sider.csv.gz`.
- **Native Metric**: Macro-averaged per-SOC `roc_auc` across all 27 binary labels (masked for missing entries).
- **Canonical v2 Projection Built**: `datasets/_dev/biogaps/onsides_adverse_drug_events/dataset.py` projects onto `hepatobiliary_disorders` (`target_hepatobiliary_disorders`, `n=1,328`, `713` positives = `53.69%`, `roc_auc`, `Smiles`, `scaffold_groups`).
- **Capability Gap**: Native 27-label sparse binary multi-label classification; upstream record also notes newer OnSIDES (2025, 4,097 ingredients) as a larger replacement candidate.

### 2.3 `COMP_TOX21_MULTITASK` (`tox21`)
- **Registry Correction**: BioGAPs's master registry mislabels `COMP_TOX21_MULTITASK` as `multi_target_regression`; all 12 `target_*` columns (7 Nuclear Receptor + 5 Stress Response pathways) are strictly **binary multi-label classification** `{0.0, 1.0}` with `7.5%–26.0%` sparse missingness and positive rates `2.88%` (`target_nr_ppar_gamma`) to `16.08%` (`target_sr_are`).
- **Native Task**: 12-assay sparse binary toxicity pathway screening across `7,459` unique compounds (NIH NCATS Tox21 2014 Data Challenge via MoleculeNet `tox21.csv.gz`). Bare benzene (`c1ccccc1`, `19.27%`) exceeds 10% and is split into singletons by `scaffold_groups` (`SPLIT-31`).
- **Native Metric**: Challenge-official macro-averaged `roc_auc` across the 12 assays (masked per assay).
- **Canonical v2 Projection Built**: `datasets/_dev/biogaps/tox21/dataset.py` projects onto `nr_ahr_active` (`target_nr_ahr`, `n=6,225` observed, `742` positives = `11.92%`, `roc_auc`, `Smiles`, `scaffold_groups`), aligning with upstream sibling record `tox21_nr_ahr`.

### 2.4 `GERMLINE_MAGE_731_EQTL` (`mage_731_cis_eqtl_genotypes`)
- **Native Task**: Multi-target cis-eQTL / GReX (TWAS) regression predicting `300` normalized lymphoblastoid cell-line (LCL) gene expression targets (`y_expr_*`, 0% missing) from `23,086` target-agnostic physically thinned GRCh38 autosomal SNPs (`int8` dosages `{0, 1, 2}`, 0% NaN) across `719` globally diverse 1000 Genomes donors (`26` populations, `5` superpopulations, `657` `family_id` kinship clusters; Taylor et al., Nature 2024). Auxiliary artifact `cis_gene_snp_map.parquet` maps each eGene to its local cis-window SNPs.
- **Native Splits & Metric**: Kinship-blocked CV (`family_id`, `657` clusters) and leave-one-superpopulation-out (`5` continental groups) for cross-ancestry GReX portability; evaluated by median/mean per-gene `r2`, `pearsonr`, and `rmse` across all 300 eGenes.
- **Canonical v2 Projection Built**: `datasets/_dev/biogaps/mage_731_cis_eqtl_genotypes/dataset.py` projects onto `y_expr_ERAP2` (classic trans-ancestry cis-eQTL benchmark gene, SD=`1.084`, strongest cis-SNP `|r|=0.875` at `chr5:96.89–96.93 Mb`), keeping all `23,086` genome-wide SNPs, grouping by `family_id`, and omitting 299 sibling eGenes + 17 sequencing batches.
- **Capability Gap**: Native 300-target multi-output regression and per-target feature-masking (`cis_gene_snp_map.parquet` cis-window conditioning).

### 2.5 `GERMLINE_GEUVADIS_462_EQTL` (`geuvadis_462_cis_eqtl_genotypes`)
- **Native Task**: Companion 300-eGene LCL cis-eQTL multi-target regression across `443` donors (`354` EUR, `89` YRI; `353` `family_id` kinship clusters; `7` European sequencing labs; Lappalainen et al., Nature 2013) on the identical harmonized `23,086`-SNP panel (`21` monomorphic SNPs dropped -> `23,065` polymorphic SNPs) and 300 `y_expr_*` targets.
- **External Transfer Protocol**: `138/443` donors/families (`31.2%`) overlap MAGE (`is_mage_donor_or_family_overlap`); cross-study transfer (`MAGE -> Geuvadis` and `Geuvadis -> MAGE`) MUST exclude all overlapping donors/families from evaluation folds.
- **Canonical v2 Projection Built**: `datasets/_dev/biogaps/geuvadis_462_cis_eqtl_genotypes/dataset.py` projects onto matching `y_expr_ERAP2` (SD=`1.325`), dropping the 21 constant SNPs and 7 sequencing-lab batch labels, grouped by `family_id`.

---

## 3. Isolated Distillation Teacher Modules (`BIO-DISTILL` Anti-Circularity Rules 1–5: 6 Modules)

Per BioGAPs Anti-Circularity Rules 1–5 and Data Foundry `SEL-5`:
1. **Strict Isolation**: Teacher scores (`chromvar_*`, `gsva_*`, `ssgsea_*`, `rule_*`, `hrdetect_teacher_*`, `chord_teacher_*`, `clock_*`, `ksea_*`) MUST NEVER enter any observed-outcome task as features or headline supervised labels.
2. **Formula-Only Teachers Excluded (`No`)**: Three modules have purely deterministic formula targets (or duplicate already-curated observed tasks) with no novel independent biological ground truth — they are **not built** as `dataset.py` definitions and remain strictly isolated here.
3. **Independent Biological Ground-Truth Projections**: Two modules (`HRDETECT_PILOT`, `EPIGENETIC_CLOCKS`) uniquely ship independent biological ground-truth labels on strictly non-teacher-training cohorts; verified non-circular `dataset.py` projections are built **with 100% of teacher columns stripped**. One relational module (`KSEA_BENCHMARKIN`) remains documented here without a tabular `dataset.py` because removing its 7 teacher columns leaves a relational phosphosite-to-substrate graph task requiring heavy bespoke engineering on only 94–118 conditions.

| BioGAPs ID | DF Slug | Wave 1 Verdict | Built `dataset.py`? | Isolation & Ground-Truth Rationale |
| :--- | :--- | :---: | :---: | :--- |
| `CHROMVAR` | `biogaps_distill_chromvar_motifs` | `No` | **No** | Deterministic GC-bias-corrected ATAC motif deviation formula over 250 JASPAR 2024 motifs (500 fold-calibrated target cols across TCGA ATAC `403` patients & BMMC Multiome `69,249` cells; 52 zero-var). No independent ChIP-seq ground truth (`SEL-5`); underlying ATAC cohorts already covered in `MO1`/`SC1` (`PROV-6`). |
| `GSVA_SSGSEA` | `biogaps_distill_gsva_ssgsea_pathways` | `No` | **No** | Deterministic rank/KS pathway enrichment formulas over 50 MSigDB Hallmark + 4 ICB gene sets across 14 R1 ICB RNA-seq cohorts (`1,034 × 17,384`) and cross-platform NanoString (`1,099 × 727`). Violates `SEL-5` as a formula target, and observed `responder` duplicates Track `R1` (`PROV-6`). |
| `MEPS_RULE_PHENOTYPES` | `biogaps_distill_meps_rule_phenotypes` | `No` | **No** | Six Year-1 ICD-10-CM + Multum Rx deterministic boolean computable-phenotype rules across `34,573` MEPS Panels 23–27 adults (`SEL-5`). Even after stripping definitional codes (`nonrule_inputs`), concurrent Year-1 chronic disease diagnoses fail `SEL-7`, while prospective Year-2 utilization (`gold_y2_any_inpatient_or_er`) duplicates `meps_total_healthcare_expenditure` and `meps_icd10_rx_timelines_utilization` (`PROV-6`). |
| `KSEA_BENCHMARKIN` | `biogaps_distill_ksea_benchmarkin` | `TBD -> 2nd Tier` (prio 1) | **No** | Independent experimental perturbation ground truth (`is_perturbed_kinase`: `109/5,571` Hernandez across `94` conditions × `166` kinases; `11,830` Hijazi across `118` conditions), BUT **all 7 continuous columns** in `ksea_hernandez_perturbation_eval.parquet` (`ksea_zscore`, `ksea_mean`, `ksea_median`, `ksea_wilcox_z`, `ksea_ulm_t`, `ksea_zscore_omnipath`, `ksea_ulm_t_omnipath`) are isolated analytical teacher scores. Stripping them requires joining raw phosphosite log2FC matrices (`94 × 34,654` / `118 × 12,802`) with `ksea_substrate_libraries.parquet` (`54,829` OmniPath edges) — preserved here as a relational graph-enrichment benchmark rather than shipping a leaky teacher-score table (`Needs extensive data wrangling`). |
| `HRDETECT_PILOT` | `biogaps_distill_hrdetect_brca` | `TBD -> 2nd Tier` (prio 2) | **Yes (non-circular projection)** | Builds strictly on `hrdetect_pilot_independent_eval.parquet` (`n=495`, verified `0` HRDetect training samples across 5 cohorts) targeting independent genetic `brca_biallelic_status` (`76/495 = 15.35%`) using ONLY the 25 harmonized somatic mutational-signature/SV features. Strips all 20 teacher/outcome/survival columns AND 18 SCAN-B-only columns (100% NaN in Davies cohorts). Auxiliary `chord_pancancer_independent_wgs.parquet` (`5,420` total / `3,523` non-training WGS tumors, `60` BRCA biallelic) is documented as a pan-cancer WGS transfer companion sharing HMF+PCAWG donors with `cuplr_wgs_tissue_of_origin`. |
| `EPIGENETIC_CLOCKS` | `biogaps_distill_epigenetic_clocks` | `TBD -> 2nd Tier` (prio 2) | **Yes (non-circular projection)** | Joins `epigenetic_clocks_blood_geo_beta_inputs.parquet` (`3,530 × 22,821` CpG float32 betas) exclusively to observed chronological `age_years` (`14.0–103.0` yrs, 0 NaN) and `sex` across 6 independent GEO blood cohorts (`450K`, `EPIC_v1`, `EPIC_v2`), strictly excluding all 122 Horvath/Hannum training cohorts (0 overlap with v0.2 `gse40279_methylation_age`) and loading ZERO of the 10 `clock_*` teacher columns. Evaluated leave-one-cohort-out (`mae` in years). |

---

## 4. Bipartite Two-Axis & Single-Locus Non-Standard Split Structures

### 4.1 Bipartite Cell-Line × Drug Screens (`PARKED_DRUG_RESPONSE`: 3 Modules)
- **Modules**: `PARKED_DRUG_CTRP_V2` (`ctrp_v2_cell_line_drug_response`, `144,010` pairs = `821` patients × `200` drugs / `190` scaffolds), `PARKED_DRUG_PRISM_PRIMARY_LFC` (`prism_repurposing_primary_screen_lfc`, `110,226` pairs = `554` patients × `200` drugs / `179` scaffolds), `PARKED_DRUG_PRISM_SECONDARY_AUC` (`prism_repurposing_drug_sensitivity`, `98,552` pairs = `473` patients × `232` drugs / `210` scaffolds).
- **Capability Gap (Two-Axis / Double-Cold-Start Grouping)**: Data Foundry v2 `Grouping(on=...)` supports single-axis group blocking (`SPLIT-3`). All 3 definitions implement **unseen-patient grouping (`patient_id`)**, which closes the `1,352`–`2,341` same-patient multi-cell-line drug-pair leak (`LEAK-17`) and directly simulates precision-oncology biomarker prediction for an unseen patient's tumor across approved/repurposing drugs.
- **Orthogonal Evaluation Regimes (Deferred to Data Foundry v3 / BioGAPs Native Protocol)**:
  1. **Unseen-drug cold start**: group by `scaffold_id` (179–210 Bemis-Murcko scaffolds) to evaluate novel-compound potency on characterized cell panels.
  2. **Double cold start (unseen patient × unseen scaffold)**: checkerboard 2D block holdout where neither donor patient nor drug scaffold appears in training (cannot be represented by a single 1D partition in v2 without discarding off-diagonal cells).

### 4.2 Single-Locus & Ultra-Low-Locus Enhancer-Gene Screens (`CH1`: 2 Modules)
- **`CH1_NASSER_2021_IMMUNE_STIM` (`nasser_2021_immune_crispri_e2g`) — NOT BUILT AS `dataset.py` (`not added;`)**:
  - `n=409` CRISPRi-FlowFISH pairs (`39` positives = `9.54%`) across `5` resting/stimulated immune states (`BJAB`, `Jurkat`, `THP1`), `7` target genes, and only `4` chromosomes — with **`393/409` (`96.1%`) rows concentrated on `chr10` alone** (`chr16`: 8 rows / 3 pos, `chr21`: 6 rows / 5 pos, `chr1`: 2 rows / 2 pos).
  - Chromosome-grouped 3-fold CV fails non-acceptable `splits_test_single_class` on `14/60` folds (`chr1` is 100% positive), and gene-grouped CV across only `7` genes leaves severe element-locus concentration and tiny minority counts (`BIO-TP5` Tier 2 `Too Small`). Preserved strictly as an external cross-cell-state transfer evaluation cohort for models trained on `encode_re2g_enhancer_gene_crispri` / `gasperini_2019_k562_crispri_e2g`.
- **`CH1_IGVF_GERSBACH_MHC_MULTICELL` (`igvf_gersbach_mhc_crispri_e2g`) — BUILT WITH BIPARTITE CAVEAT**:
  - `n=57,343` pairs (`272` positives = `0.47%`) across 3 lineages (`K562`, `WTC11`, `WTC11_NSC`), confined entirely to a **single genomic locus (`chr6` MHC: 581 elements × 70 genes)**.
  - Chromosome blocking is impossible (1 chromosome); the v2 `dataset.py` groups on `gene_id` (`70` gene groups), which prevents target-gene leakage while leaving candidate enhancer elements (`581` `element_id`s) shared across folds. Surfaced explicitly in `## Review` so human curators decide whether to retain as gene-grouped standalone or reserve exclusively as an external cross-study transfer cohort from genome-wide K562 screens.

### 4.3 Multi-Assay DMS Within-Protein Ranking (`SEQ_VARIANTS`: 3 Modules)
- **`SEQ_MAVEDB_HUMAN_MULTIASSAY` (`mavedb_human_multiassay_variants`)**: 15 genes/assays whose raw experimental scales span means from `-2.77` (`MSH2`) to `+6.32` (`MAPK1`). Evaluated via `MET-18` `mean_group_pearsonr` (`inputs={"group": "gene_symbol"}`, `context="all_rows"`) rather than pooled `rmse`, matching Data Foundry's `huesken_sirna_efficacy` precedent.
- **`SEQ_PROTEINGYM_CLINICAL_DMS` & `SEQ_PROTEINGYM_INDELS_DMS`**: Shipped as binary classification on `dms_score_bin` (strictly dropping `dms_score` to prevent `LEAK-10`), with the continuous `dms_score` + `MET-18` `mean_group_pearsonr` (or within-assay Spearman) framing documented as Option B in `## Review` alongside the open `SEL-12` zero-shot pLM comparison.
