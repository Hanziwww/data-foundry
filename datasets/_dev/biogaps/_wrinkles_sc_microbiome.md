# BioGAPs Wrinkles & Upstream Remediation Log — Single-Cell & Microbiome (`SC1`, `SC2`, `MICROBIOME`)

> **Owner**: `curator-sc-microbiome` (`32` Tier-A modules audited directly on raw parquet / `.h5ad` artifacts)
> **Purpose**: Actionable data, schema, provenance, target, and confounding issues discovered in BioGAPs Tier-A artifacts during TabArena/Data Foundry curation, for back-porting into `DATA_FOUNDRY_WRINKLES_AND_REMEDIATION.md`.

---

## Priority P0 — Critical Leakage, Confounding, or Provenance Bugs

### 1. `MICROBIOME` (All 16 modules): Direct Target Copy `study_condition` Shipped in Feature Table (`LEAK-10`)
- **Finding**: Every one of the 16 `MICROBIOME` parquets ships `study_condition` alongside `disease_label`, where `study_condition` (`CRC`/`control`, `IBD`/`control`, `T2D`/`control`, `cirrhosis`/`control`) is a 100% deterministic string copy of `disease_label`.
- **Remediation in BioGAPs**: Move `study_condition` into explicit excluded metadata or drop it from default model feature lists in `manifest.json` / loader helpers.

### 2. `MICROBIOME_IBD_NIELSENHB_2014`: 100%-Control Danish Cohort Pooled with Spanish Cases (`LEAK-14`)
- **Finding**: In the 318-row parquet (`82` IBD / `236` controls), `country == "DNK"` contains **177 healthy controls and 0 IBD cases**, while `country == "ESP"` contains **82 IBD cases and 59 controls**. Pooling `DNK` induces massive spurious demographic and geographic shortcuts (unfiltered `age_years` inverted AUROC = `0.774`, `bmi` inverted AUROC = `0.720`).
- **Evidence of Fix**: Filtering strictly to `country == "ESP"` (`n=141`: `82` IBD / `59` controls) completely eliminates BOTH country confounding AND demographic bias (`ESP` `age_years` AUROC = `0.516` [mean 40.56 vs 40.59 yr]; `bmi` AUROC = `0.439` [23.84 vs 24.61]).
- **Remediation in BioGAPs**: Restrict `MICROBIOME_IBD_NIELSENHB_2014` to `country == "ESP"` (or flag the `DNK` control-only block as an explicit P0 advisory).

### 3. `SC2_HCA_KIDNEY_ATLAS`: Near-Total Study & 10x Chemistry Confounding + Composite Unrelated Pathologies (`LEAK-14`/`LEAK-15`/`SEL-3`)
- **Finding**: Among `133` donors (`16` diseased / `117` normal), `10x 3' v3` holds **78 controls / 0 disease**, `10x 5' v1+v2` holds **10 disease / 0 controls**, `109/117` (`93.2%`) controls sit in 7 control-only studies, and `11/16` (`68.8%`) cases sit in 2 disease-only studies. Furthermore, `disease_binary` merges 3 unrelated diseases (8 transplant injury, 6 clear-cell renal carcinoma, 2 ANCA vasculitis), and only **13 donors (`5` cases / `8` controls)** sit in the 3 mixed studies. Raw UMI `libsize_auroc = 0.683`.
- **Remediation in BioGAPs**: Demote `SC2_HCA_KIDNEY_ATLAS` out of Tier-A supervised benchmarks (`No` in Data Foundry) or replace with a single-pathology kidney cohort (e.g., KPMP).

### 4. `SC2` (Systemic across 11 modules): Unnormalized Raw Integer UMI Pseudobulk Sums Leak Donor Cell Count (`libsize_auroc` up to `0.763`)
- **Finding**: All `SC2` parquets store `pb_ENSG*` as raw summed integer UMI counts across each donor's captured cells (`0` negatives, exact integers). Because total UMI sum scales linearly with `n_cells_donor`, raw `pb_*` sums leak case/control cell-capture depth:
  - `SC2_LBCL_LYMPHOMA_ATLAS` (`disease_binary`): **`libsize_auroc = 0.763`** (`n_cells_donor` AUROC `0.723`; controls median `2.06M` UMI vs LBCL `8.78M` UMI)
  - `SC2_ILD_LUNG_ATLAS`: **`libsize_auroc = 0.711`** (`n_cells_donor` AUROC `0.724`)
  - `SC2_HCA_KIDNEY_ATLAS`: **`libsize_auroc = 0.683`** (`n_cells_donor` AUROC `0.629`)
  - `SC2_STEPHENSON_2021`: **`libsize_auroc = 0.676`** (`n_cells_donor` AUROC `0.692`)
  - `SC2_AML_SCATLAS` (`disease_binary`): **`libsize_auroc = 0.639`**
- **Remediation in BioGAPs**: Document mandatory per-donor row-wise `log1p(CPM)` normalization (zero cross-donor leakage `LEAK-30`) in `SC2` baselines and `manifest.json` (and never pass `n_cells_donor` as a feature).

### 5. `SC2_AML_SCATLAS`: Default `disease_binary` Fatally Study/Assay-Confounded (`LEAK-14`/`LEAK-15`)
- **Finding**: On `disease_binary` (`159` AML / `48` normal), `36/48` (`75%`) of healthy controls sit in 4 healthy-only studies (`oetjen_2018` 22, `human_cell_atlas` 8, `caron_2020` 3, `setty_2019` 3), 12 studies (`80` donors) are 100% AML, and `10x 5'`, `Smart-seq2`, `SORT-seq` are 100% AML. Even on `eln_adverse_vs_favourable_binary` (`n=113`: `54` adverse / `59` favourable across 14 studies), 7 of the 14 studies (`17` donors, including `jiang_2020` with `0` adverse / `9` favourable on `10x 3' v2`) are 100% single-class and break leave-one-study-out ROC AUC evaluation.
- **Remediation in BioGAPs**: Promote `eln_adverse_vs_favourable_binary` grouped by `study` as the primary supervised clinical target, and restrict leave-one-study-out evaluation to the `7` mixed-class studies (`n=96`: `50` adverse / `46` favourable — shipped in Stage-2 `aml_scatlas_donor_pseudobulk`, eliminating `jiang_2020` `10x 3' v2` confounding and yielding `0` check errors).

### 6. `SC2_ILD_LUNG_ATLAS`: 100%-Confounded External Tissue Sources, `10x 5' v1` Chemistry, & 13 Single-Class Flowcells (`LEAK-14`/`LEAK-15`)
- **Finding**: Outside `Vanderbilt`, `shortcut_meta_sample_source == "DNA"` holds **19 controls / 0 ILD** and `"NTI"` holds **0 controls / 28 ILD**; additionally `shortcut_meta_assay == "10x 5' v1"` (`Habermann_2020`) holds **10 controls / 0 ILD**. Within the clean `Vanderbilt` `10x 5' v2` subset (`n=65`: `39` ILD / `26` controls across 18 flowcells), **13 of 18 flowcells (`22` donors) are 100% ILD-only** and cannot yield computable ROC AUC under leave-one-flowcell-out CV.
- **Remediation in BioGAPs**: Restrict primary supervised evaluation to `sample_source == "Vanderbilt"` & `assay == "10x 5' v2"`, group by `flowcell`, and drop the 13 ILD-only flowcells for clean leave-one-flowcell-out validation across the `5` mixed-class flowcells (`n=43`: `17` ILD / `26` controls — shipped in Stage-2 `natri_2024_ild_lung_donor_pseudobulk`).

### 7. `SC1_ANDERSON_2023_BRAIN_MULTIOME`: Wrong Journal and DOI in BioGAPs Metadata (`PROV-15`)
- **Finding**: BioGAPs registry/catalog cites *Nature Communications* with DOI `10.1038/s41467-023-36455-5` (an unrelated paper).
- **Verified Correction**: `GSE214979` is **Anderson, Rogers, Loupe, ..., Rizzardi (2023), *Cell Genomics* 3(3):100263, DOI `10.1016/j.xgen.2023.100263`** ("Single nucleus multiomics identifies ZEB1 and MAFB as candidate regulators of Alzheimer's disease-specific cis-regulatory elements").
- **Remediation in BioGAPs**: Correct journal and DOI in `biogaps_master_registry.csv`, `manifest.json`, and catalog metadata.

---

## Priority P1 — High-Impact Target, Selection, Batch, and QC Artifact Wrinkles

### 8. `SC2_ONEK1K_PBMC`: Multiplexing Pool Explains `R^2 = 0.234` of `age_years` (`LEAK-15`)
- **Finding**: `shortcut_meta_pool` (`75` pools, ~13 donors/pool) has pool mean ages spanning `46.9` to `79.9` years (`SD = 8.01 yr`), explaining **`R^2 = 0.234`** of the target `age_years`. Random donor splits leak pool batch shortcuts. Also ships direct target copies `shortcut_meta_age` and `older_adult_65plus_binary`.
- **Remediation in BioGAPs**: Switch `SC2_ONEK1K_PBMC` splits from IID to `UnseenGroup` grouped on `shortcut_meta_pool` (`75` pools).

### 9. `SC2_PSYCHAD_BRAIN_ATLAS`: 51 Pediatric `<18` `HBCC` Controls & 69-Row `target_control` Label Mismatch
- **Finding**: (a) `HBCC` contains **51 pediatric control donors (`<18` yr, down to age `0.0` yr!)** and `0` Alzheimer's cases, distorting age distributions across brain banks (`age_years` AUROC `0.678` full vs `0.639` adult `>=18`); (b) `target_control` disagrees with `disease_binary` on **69 rows** (`32` of `39` `Other_brain_disorder` rows have `target_control = 1.0`, while `37` `normal` rows have `target_control = 0.0`); (c) `ad_binary` cannot run 3-bank LOGO because `HBCC` has `0` AD cases.
- **Remediation in BioGAPs**: Filter `SC2_PSYCHAD_BRAIN_ATLAS` to adult donors (`>= 18` yr, `n=1,443`) for adult disorder classification, reconcile `target_control` against `disease_status`/`disease_binary`, and enforce `brain_bank` LOGO.

### 10. `SC2_STEPHENSON_2021`: 6 Ex-Vivo `LPS_90mins` Lab-Stimulated Controls Lumped into `disease_binary = 0` (`USE-7`/`CLEAN-11`)
- **Finding**: Six rows with `disease_status == "LPS_90mins"` (in-vitro lipopolysaccharide stimulation) are coded as `disease_binary = 0` alongside healthy/non-COVID clinical donors. Additionally, `shortcut_meta_centre == "Sanger"` holds `11` COVID / `0` controls.
- **Remediation in BioGAPs**: Drop all 6 `LPS_90mins` rows (`n=120 -> 114`) and document `Sanger` single-class centre imbalance.

### 11. `SC2_LBCL_LYMPHOMA_ATLAS`: Unsupervised `lymphomap_archetype` (`SEL-4`) & 15-Control `disease_binary` Trap
- **Finding**: `lymphomap_archetype` (`FMAC`/`LN`/`TEX`) is an unsupervised NMF/clustering TME label (`SEL-4` forbidden as supervised target); meanwhile `disease_binary` has only `15` reactive lymph-node controls (`6.6%`) and `libsize_auroc = 0.763`.
- **Remediation in BioGAPs**: Mark `lymphomap_archetype` strictly non-supervised (clustering-derived) and add `high_grade_or_other_lbcl` vs `dlbcl` (`n=212`: `39/173`, `libsize_auroc = 0.458`) as a clean clinical binary target.

### 12. `SC2` COVID-19 `SEL-7` Traps (`COMBAT`, `REN`, `YOSHIDA`) & `YOSHIDA` Library Batch Confounding
- **`SC2_COMBAT_COVID19`**: `covid_severe_binary` records severity *at blood draw* (used for sample selection -> fails `SEL-7`); `St_Georges` has `12` non-COVID / `2` COVID; prospective `Death28` from Zenodo `CBD-KEY-CLINVAR` is omitted.
- **`SC2_REN_2021_COVID_PBMC`**: `74/131` (`56.5%`) COVID donors were sampled during post-acute `convalescence` (`SEL-7`), `10X 3'` is `22` COVID / `0` controls (`LEAK-14`), 6 recruitment cities are 100% COVID, and `7,993` of `27,943` `pb_*` columns remain unmapped gene symbols rather than Ensembl IDs. Filtering to `10X 5'` + non-convalescent leaves `68` acute/control donors (`48/20`).
- **`SC2_YOSHIDA_2022_COVID`**: `15/29` (`51.7%`) positives are `PostCOVID19_*` convalescent/MIS-C (`SEL-7`; active-only leaves `14` positives, `BIO-TP5` Tier 2), AND **`14` of `21` 10x libraries in `shortcut_meta_library` are 100% single-class** (`6` `KM9166*` libraries hold `22/35` healthy controls with `0` COVID -> mandatory `library`-grouped CV; Stage-2 `probe group` empirically proved **`+0.125` AUC of library batch leakage** [IID LGBM `0.908` vs `library`-grouped `0.783`, across-library RF `0.808` / Linear `0.796`]).

### 13. `SC2_PEREZ_2022_SLE`: Severe Multiplexing Pool Confounding (`LEAK-15`)
- **Finding**: `shortcut_meta_pool == 1.0` holds **38 controls / 0 SLE**, and `Pool 2.0` holds **108 SLE / 12 controls (90% SLE)** (`Pool 3.0`: 19/7; `Pool 4.0`: 35/42).
- **Remediation in BioGAPs**: Drop 100%-control `Pool 1.0` (`n=261 -> 223`) and enforce 3-pool leave-one-pool-out grouped CV across `Pools 2, 3, 4` (shipped in Stage-2 `perez_sle_donor_level_scrna`: empirical `probe group` drops across-pool Linear to `0.752` / RF `0.712` [vs IID `0.985`] while preserving LightGBM `0.923`, IID-vs-grouped LGBM gap `+0.023`, Stage-B LGBM `0.939` / Linear `0.931` vs shuffled `0.468`/`0.465`).

### 14. `SC1_NIAID_FLU_PBMC_CITE` & `SC1_HAO_2021_PBMC_CITE`: `1,236` `DOUBLET` Cells & Isotype Control ADTs
- **Finding**: `SC1_NIAID_FLU_PBMC_CITE` retains **`1,236` rows labeled `obs['cell_type'] == 'DOUBLET'`** (technical multiplet QC artifacts) plus `4` mouse/rat isotype control antibodies (`*isotype_PROT`); `SC1_HAO_2021_PBMC_CITE` retains `4` rat isotype controls (`Rat-IgG1-1`, `Rat-IgG2b`, `Rat-IgG1-2`, `Rag-IgG2c`).
- **Remediation in BioGAPs**: Filter out `DOUBLET` cells before modeling and separate negative-control isotype antibodies from biological ADT targets.

### 15. `MICROBIOME_CRC_METACYC_PATHWAYS`: Group-Proxy Metadata (`LEAK-33`) & 19 Bitwise-Identical HUMAnN3 Pathway Aliases (`CLEAN-5`)
- **Finding**: (a) `sequencing_platform == "IlluminaNextSeq"` maps **100% (`60/60`)** to `GuptaA_2019`, and `country` maps nearly 1:1 to `study_name` (`8` countries across `10` studies) — both must be dropped whenever grouping by `study_name`; (b) **19 `pw_*` columns are 100% bitwise-identical duplicates** of other MetaCyc pathways across all `1,340` samples (e.g., `pw_ILEUSYN_PWY == pw_VALSYN_PWY`, `pw_PWY_7220 == pw_PWY_7222`, `pw_PWY_6122 == pw_PWY_6277` across all 1,340 rows; `pw_PWY_5855/5856/5857/6708` identical across 689 rows) because HUMAnN3 assigns identical abundances to MetaCyc variant/superpathways sharing the same reaction chain. Deduplicated cleanly in Stage 2 (`549 -> 547 active -> 528 unique`).

---

## Priority P2 — Schema Hygiene, Compositional Sparsity, and Epidemiological Caveats

1. **Zero-variance schema padding (`CLEAN-5`)**:
   - Single-study `MICROBIOME` parquets retain `375`–`768` (`34.7%`–`71.0%`) all-zero species columns out of `1,081` (`GuptaA_2019` has `71.0%` all-zero; `HMP2_2019` `65.4%`); `SC2_YOSHIDA_2022_COVID` retains `6,408` (`19.8%`) all-zero genes; `SC2_COMBAT_COVID19` retains `5,714` (`15.2%`); `SC2_ONEK1K_PBMC` retains `4,959` (`14.0%`). Document that these exist for cross-cohort alignment and should be dropped inside single-cohort standalone pipelines.
2. **Demographic & medication confounding in `MICROBIOME`**:
   - `MICROBIOME_CRC_GUPTAA_2019` (`n=60`): severe age imbalance (`age_years` AUROC = `0.803`, mean 59.8 vs 41.5 yr) and BMI shift (`0.701`).
   - `MICROBIOME_T2D_QINJ_2012` (`n=344`) & `MICROBIOME_T2D_KARLSSONFH_2013` (`n=96`): strong unrecorded metformin treatment confounding (Forslund et al. 2015 *Nature*); `QinJ_2012` age AUROC = `0.734`; `KarlssonFH_2013` is 100% 68–71-year-old European women (`sex` constant) with `9` heterogeneous birth-country codes (`84` `SWE` + `12` sparse immigrant entries).
   - `MICROBIOME_CIRRHOSIS_QINN_2014` (`n=237`): hospital case-control age shift (`age_years` AUROC = `0.698`) and lactulose/rifaximin/antibiotic medication effects.
   - `MICROBIOME_IBD_HMP2_2019` (`n=130`): `79.2%` positive rate (PR-AUC uninformative per `MET-9`), `36.9%` missing `bmi`, and omitted hospital site IDs.
3. **`SC2` `comp_*` cell-type proportion columns (`LEAK-27`)**:
   - All `SC2` parquets ship `comp_*` proportions derived from reference cell-type clustering/annotations on the same single-cell profiles alongside `pb_ENSG*`. While cell-type composition is legitimately measurable at deployment by running the same annotation pipeline on a new donor's scRNA-seq sample, curators should audit gene-only vs gene+composition performance where annotation pipelines use cohort-level clustering (`LEAK-27`).
4. **Cross-module donor overlap (`SC1` BMMC & `MICROBIOME` CRC)**:
   - `SC1_GSE194122_CITE` and `SC1_OPENPROBLEMS_BMMC_MULTIOME` share `9/10` bone marrow donors; `MICROBIOME_CRC_METACYC_PATHWAYS` shares `100%` (`1,340/1,340`) of subjects with the 10 individual `MICROBIOME_CRC_*` species tables.
