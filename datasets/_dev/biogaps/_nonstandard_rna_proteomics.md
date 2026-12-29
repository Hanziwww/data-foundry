# Non-Standard Tasks, Multi-Block Extensions & Excluded Modules — RNA, Proteomics & Multi-Omics (`R1`, `PR1`, `PR2`, `MO1`)

Structured specifications for every BioGAPs Tier-A module across tracks `R1` (17), `PR1` (9), `PR2` (5), and `MO1` (7) that exceeds Data Foundry v2's standard single-table single-target supervised tabular interface (`BIO-MULTI`, `BIO-CENS`, `BIO-TP5`), plus clear documentation of our curated v2 projections and excluded modules.

---

## 1. Track R1 — Small-N Cohorts (`BIO-TP5` Tier 2 & Tier 3) & Pooled 16-Cohort R1 LOCO Specification

Under the biomedical threshold policy (`BIO-TP5`, `N >= 40` unique patients AND `N_min >= 15` minority-class patients for standalone Stage-2 curation, guaranteeing `>= 5` minority rows per test fold in 3-fold CV), the 17 pre-treatment ICB response cohorts partition cleanly:

- **8 Tier-1 Standalone-Curated Cohorts** (`dataset.py` verified under `datasets/_dev/biogaps/`):
  `imvigor210_checkpoint_response` (`N=298, N_min=68`), `braun_2020_rcc_nivolumab_response` (`N=172, N_min=39`), `immotion150_rcc_atezolizumab_response` (`N=165, N_min=48`), `su2c_mark_nsclc_icb_2023` (`N=136, N_min=52`, grouped on 7 clinical cancer centers), `rose_urothelial_icb_gse176307` (`N=87, N_min=16`), `prat_pancancer_nanostring_icb_gse93157` (`N=65, N_min=20`), `gide_melanoma_checkpoint_response` (`N=41, N_min=19`), and `prince_2022_paad_icb_response` (`N=40, N_min=18`).
- **5 Tier-2 Cohorts (`TBD -> 2nd Tier`, `Too Small` standalone -> Pooled LOCO preferred, NO standalone `dataset.py`)**:
  1. `R1_GSE91061` (`gse91061_melanoma_nivolumab_response`): `N=49`, `10` responders / `39` non-responders (`N_min=10 < 15`, ~3.3/fold), `22,065` raw counts, SKCM anti-PD-1 (Riaz et al. 2017 *Cell*).
  2. `R1_KIM_2018_GASTRIC` (`kim_2018_gastric_pembrolizumab_prjeb25780`): `N=45`, `13` pos / `32` neg (`N_min=13 < 15`, ~4.3/fold), `36,668` raw counts, STAD anti-PD-1 (Kim et al. 2018 *Nat Med*).
  3. `R1_GSE165252` (`van_den_ende_eac_atezolizumab_gse165252`): `N=32`, `12` pos / `20` neg (`N < 40, N_min=12 < 15`, 4/fold), `35,406` DESeq2 normalized counts (mild `LEAK-30`), EAC neoadjuvant chemoradiotherapy + atezolizumab (van den Ende et al. 2021 *Clin Cancer Res*).
  4. `R1_GSE135222` (`jung_nsclc_icb_gse135222`): `N=27`, `8` pos / `19` neg (`N < 40, N_min=8 < 15`, 2.7/fold), `34,041` TPM (8,342 zero-var), NSCLC anti-PD-1/PD-L1 (Jung et al. 2019 *Nat Commun*).
  5. `R1_GSE78220` (`gse78220_melanoma_antipd1_response`): `N=26`, `14` pos / `12` neg (`N < 40, N_min=12 < 15`, 4/fold), `25,192` FPKM (20 unstranded / 6 stranded, `p=0.652`), SKCM anti-PD-1 (Hugo et al. 2016 *Cell*).
- **4 Tier-3 Cohorts (`No`, `Too Small` standalone under `TP-5` Must -> Held-out Pooled LOCO Folds ONLY, NO standalone `dataset.py`)**:
  6. `R1_VAN_ALLEN_2015_MELANOMA` (`van_allen_2015_melanoma_ipilimumab`): `N=41`, **`7` pos** / `34` neg (`N_min=7 < 8`, 2.3/fold), `34,041` TPM (8,546 zero-var), SKCM anti-CTLA-4 (Van Allen et al. 2015 *Science*).
  7. `R1_SNYDER_2017_BLCA` (`snyder_2017_urothelial_atezolizumab`): `N=21`, `7` pos / `14` neg (`N < 25, N_min=7 < 8`), `24,659` TPM, BLCA anti-PD-L1 (Snyder et al. 2017 *PLOS Med*).
  8. `R1_GSE126044` (`cho_nsclc_antipd1_gse126044`): `N=16`, `5` pos / `11` neg (`N < 25, N_min=5 < 8`, 1.7/fold), `18,667` raw counts, NSCLC anti-PD-1 (Cho et al. 2020 *Exp Mol Med*).
  9. `R1_GSE162137` (`phillips_ctcl_pembrolizumab_gse162137`): `N=14`, `7` pos / `7` neg (`N < 25, N_min=7 < 8`, 58.1% zero-var `32,920/56,657`), CTCL anti-PD-1 (Phillips et al. 2021 *Nat Commun*).

### Recommended Multi-Cohort Pooled R1 RNA-seq LOCO Benchmark Specification (Data Foundry Meta-Cohort Extension)
- **Population**: All **16 pre-treatment RNA-seq cohorts** pooled (`N = 1,210` unique patients: `340` responders / `870` non-responders; excluding NanoString `R1_GSE93157` which measures only 725 targeted probes, or offering a secondary 17-cohort `N=1,275` view over the `727` shared genes).
- **Feature space**: Exact inner intersection of **17,367 harmonized HGNC gene symbols** across all 16 RNA-seq cohorts, **per-sample rank / within-sample `log1p`-TPM-equivalent normalization** (zero cross-sample `LEAK-30` leakage while harmonizing `raw_counts`, `tpm`, `fpkm`, `log2_tpm`, `upper_quartile_log2_norm`, and `normalized_counts` scales!) plus known baseline clinical covariates `cancer_type` and `therapy_class` (strictly dropping `recist_raw`, `expression_unit`, `strand_protocol`, `cohort_id`, and IDs).
- **Split protocol**: `GroupedSplits(kind="leave_one_group_out")` on `cohort_id` (16 unseen-trial folds, leaf `L-PLACE.groups`). Every single one of the 16 held-out trials contains both responders (`5..68`) and non-responders (`7..230`), turning all 9 Tier-2/Tier-3 cohorts into zero-leakage external clinical trial validation folds!
- **Endpoint harmonization caveat (`USE-5`)**: 15 cohorts use metastatic RECIST `CR/PR` vs `SD/PD`; `R1_GSE165252` uses neoadjuvant chemoradiation+ICB pathologic CR, which must be flagged in cross-cohort score aggregation (`mean_group_roc_auc` across cohorts or pooled macro-cohort AUROC).

---

## 2. Track PR2 — Cross-Modality Multi-Thousand-Target Proteogenomics (`5` Modules, `BIO-MULTI`)

All 5 PR2 modules natively define **multi-block, multi-thousand-target continuous regression** (`RNA + CNA -> Proteome + Phosphoproteome`) with high natural mass-spectrometry missingness (`28%–83%` NaN across target proteins/phosphosites) and zero global z-scoring (`frac_z_like = 0.0` across all 5 modules). Because Data Foundry v2 supports a single scalar target, we provide BOTH: (a) the full structured cross-modality specification below for future multi-output benchmarks, AND (b) clearly labeled representative single-target oncology biomarker `dataset.py` projections in `datasets/_dev/biogaps/<slug>/`.

| BioGAPs ID | DF Slug | Units (`N`) | Input Blocks (`X`) | Native Multi-Output Targets (`Y`) | Natural Target NaN | Recommended Group Key | Stage 2 v2 Single-Target Projection (`dataset.py`) |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| `PR2_CPTAC_PDC_GDC` | `cptac_protein_phosphosite_from_rna` | `1,028` primary tumors (`10` cancers) | RNA `60,669` (`1,027` non-null) + CNA `60,603` (`1,013` non-null) | TMT Proteome `15,094` + Phospho `126,662` (`141,756` targets) | `36.0%` prot / `83.3%` phospho | `cohort` (`10` cancers) or `tmt_plex_prot` (`189` plexes) | `N=1,027`, `57,616` active RNA -> `erbb2_protein_abundance` (0% NaN), `cohort`-grouped (`L-EXP.kind`; LGB RMSE `1.177` vs `1.277` shuf) |
| `PR2_PROCAN_DEPMAPSANGER_DIA` | `procan_depmapsanger_dia_proteogenomics` | `940` cell lines (`28` lineages) | RNA `19,193` (`698` non-null; **242 missing RNA!**) + CNA `38,590` (`939` non-null) | SWATH/DIA-MS Proteome `8,497` | `38.7%` | `cohort` (`27` RNA-paired lineages); **301 lines shared with CCLE!** | `N=696`, `19,184` active RNA -> `vim_protein_abundance` (`VIM`, 0.3% NaN), `cohort`-grouped (`L-EXP.kind`; LGB RMSE `1.839` vs `4.001` shuf) |
| `PR2_CCLE_DEPMAP_TMT` | `ccle_depmap_tmt_proteogenomics` | `373` cell lines (**366 unique `patient_id`s**, 7 pairs!) | RNA `19,193` (`370` non-null) + CNA `38,590` (`373` non-null) | TMT10-MS3 Proteome `12,755` | `28.0%` | `cohort` (`22` lineages; verified all 7 same-patient pairs stay within same `cohort`) | `N=370`, `19,166` active RNA -> `erbb2_protein_abundance` (0% NaN), `cohort`-grouped (`L-EXP.kind`; LGB RMSE `0.971` vs `1.304` shuf) |
| `PR2_CPTAC_PBTA_PEDIATRIC_BRAIN` | `cptac_pbta_pediatric_brain_proteogenomics` | `196` pediatric CNS tumors (`9` histologies) | RNA `60,325` (`194` non-null) + CNA `27,217` (`184` non-null) | TMT11 Proteome `7,154` + Phospho `6,137` (`13,291` targets) | `15.5%` prot / `78.4%` phospho | `tmt_plex_prot` (`23` TMT11 plexes) | `N=194`, `53,867` active RNA -> `mapk1_protein_abundance` (0% NaN), `tmt_plex_prot`-grouped (`L-EXP.kind`; Lin RMSE `0.433` vs `1.008` shuf) |
| `PR2_CPTAC_SKCM_DISCOVERY` | `cptac_skcm_melanoma_proteogenomics` | `163` melanomas (`10` countries, `78` Primary / `83` Met) | RNA `15,053` (`162` non-null) + CNA `33,244` (`163` non-null) | TMT18 Prot `13,275` + DIA Prot `11,347` + Phospho `75,959` (`100,581` targets) | `47.4%` phospho | `tmt_plex_prot` (`11` TMT18 plexes) | `N=162`, `15,053` active RNA -> `egfr_protein_abundance` (0% NaN), `tmt_plex_prot`-grouped (`L-EXP.kind`; LGB RMSE `0.426` vs `0.746` shuf) |

### Native Cross-Modality Evaluation Protocol (Data Foundry v3 Capability Gap)
- **Primary metric**: Per-target Pearson `r` (and Spearman `rho`) computed across held-out test samples on observed (non-NaN) entries for every target with `>= 20` non-null test observations, summarized by median & IQR across targets (following Yang et al. 2020 *Cell Systems* NCI-CPTAC DREAM Proteogenomics Challenge), plus masked RMSE.
- **Cross-platform transfer guardrail (`PROV-4`)**: Any bidirectional CCLE-TMT <-> ProCan-DIA transfer benchmark MUST exclude the **301 overlapping cancer cell lines** from training when evaluating on the partner platform.
- **Missing-block handling (`M_G3`)**: Models operating on full multi-block `PR2_PROCAN_DEPMAPSANGER_DIA` must natively handle block-wise RNA absence (`242/940` cell lines have `has_rna=False` while retaining 38,590 CNA features).

---

## 3. Track MO1 — Multi-Block Omics, 450K Methylation Shards & Native Censored Survival (`7` Modules)

Every MO1 module ships a verified Data Foundry v2 `dataset.py` on its **primary aligned Clinical + RNA-seq (or ATAC-seq) block** with strict `BIO-CENS` Step 0 administrative cutoffs and zero survival/modality-flag leakage. The table below documents the **auxiliary modality blocks** and **native time-to-event survival `(time, event)` capability gap** outside single-table Data Foundry v2:

| BioGAPs ID | DF Slug | Shipped v2 Primary Block (`dataset.py`) | Auxiliary Blocks Not Shipped in Primary v2 (`BIO-MULTI`) | Native Survival / Censoring Gap (`BIO-CENS`) |
| :--- | :--- | :--- | :--- | :--- |
| `MO1_TCGA_GDC_CDR` | `tcga_multiomics_pfi_survival` | Clinical + RNA (`19,570` active genes, `19,594` features), `N=8,004` (`dx_year <= 2012`), `pfi_12m_event`, `tss`-grouped (564 sites) | `mo1_tcga_cna.parquet` (`11,048 x 59,284`), `mo1_tcga_meth.parquet` 27K (`10,879 x 27,578`), `mo1_tcga_mut.parquet` (`10,098 x 18,952`), `mo1_tcga_rppa.parquet` (`7,806 x 487`), plus **`mo1_tcga_meth_full_450k_shards/` (20 shards, `17.4 GiB`)** | Native `(PFI.time, PFI)`, `(OS.time, OS)`, `(DSS.time, DSS)`, `(DFI.time, DFI)` with Cox C-index / IPCW Brier score; handles 16.5% early censoring & TCGA-LAML (`OS` endpoint) without dropping censored rows. |
| `MO1_TARGET_GDC_PEDIATRIC` | `target_gdc_pediatric_survival_multiomics` | Clinical + RNA (`19,575` active genes, `19,588` features), `N=2,385` (`dx_year <= 2014`), `os_36m_event`, temporal 3-year gap | `mo1_target_mut.parquet` (`2,310 x 8,797`), `mo1_target_mirna.parquet` (`2,185 x 1,881`), `mo1_target_meth.parquet` (`919 x 27,578`), `mo1_target_cna.parquet` (`458 x 59,104`) | Native `(OS.time, OS)` & `(EFS.time, EFS)` Cox/IPCW survival retains 2015–2016 enrollments and lost-to-follow-up rows cleanly. |
| `MO1_BEATAML_OHSU` | `beataml_ohsu_survival_multiomics` | Clinical + RNA (`22,837` genes, `22,874` features), `N=451`, `os_12m_event`, `center_id`-grouped (8 sites) | `mo1_beataml_mut.parquet` (`508 x 3,294` somatic mutations) | Native `(OS.time, OS)` avoids 16.6% attrition (and 29.0% NA in `Waves3+4`). |
| `MO1_CGGA_GLIOMA` | `cgga_glioma_rnaseq` | Clinical + RNA (`23,271` genes, `23,280` features), `N=954`, `os_12m_event` | `mo1_cgga_mut.parquet` (`286 x 8,945`, 231 overlap RNA); `mo1_cgga_meth.parquet` (`151 x 27,578` — **only 26/151 overlap RNA**, 125 unlinked!) | Native `(OS.time, OS)` retains 6.3% missing/early-censored rows. |
| `MO1_METABRIC_CBIOPORTAL` | `metabric_breast_cancer_clinical` | Clinical + RNA (`20,384` genes, `20,402` features), `N=1,957`, `pfi_12m_event`, leave-one-site-out (5 cohorts) | `mo1_metabric_cna.parquet` (`1,980 x 22,542`), `mo1_metabric_mut.parquet` (`1,866 x 175`) | Native `(PFI.time, PFI)` / `(RFS.time, RFS)` / `(OS.time, OS)` captures long-horizon (>12m) ER+ breast cancer recurrences. |
| `MO1_SCANB_BREAST_GSE96058` | `scan_b_breast_cancer_gse96058` | Clinical + RNA (`28,601` active genes, `28,612` features), `N=3,249`, `os_36m_event` | Single block (`GSE96058` + `GSE202203` RFI extension) | Native `(OS.time, OS)` & `(RFI.time, RFI)` avoids 48% early censoring on `pfi_36m_event`. |
| `MO1_TCGA_ATAC_AWG` | `tcga_atac_seq_tumours` | `562,709` `float32` ATAC peaks -> 22 normalized `cancer_type` classes (`N=401`, `CESC` n=2 dropped) | Links 403/403 patients to `MO1_TCGA_GDC_CDR` (`pfi_12m_event`: 58 pos / 278 neg / 67 NA) as an optional 6th epigenetic block | Native joint multi-omics ATAC + RNA + Clinical survival on the 403-tumor intersection. |

---

## 4. Track PR1 — Excluded Module (`No`, `SEL-7` / `USE-2` Red Line)

- **`PR1_HTP_TRISOME_OLINK_HT` (`htp_trisome_down_syndrome_olink`)**: **Excluded (`No`, `No Good Target / Scientific Discovery`, `Class-dependent Recording`)**.
  - **Rationale**: Target `trisomy21_karyotype` (`638` Down syndrome vs `297` euploid controls, ages 0.6–68.9 yr, Zenodo `10.5281/zenodo.20046326`) is a congenital chromosomal karyotype known from birth; predicting Down syndrome from 5,401 plasma Olink Explore HT proteins violates the zero-compromise `SEL-7`/`USE-2` red line (directly matching retired precedent `mice_protein_trisomy_discriminant`), compounded by direct target leak `meta_ds_subtype`, severe 13-site confounding (`chi2 p = 5.91e-26`), and `clin_height_cm` shortcut (`r = -0.488`).
  - **Future scientific reuse**: Remains valuable for pathway discovery or if future HTP releases link prospective clinical comorbidity outcomes within T21 (e.g., incident autoimmune thyroiditis or Alzheimer's progression, `PROV-7`).
