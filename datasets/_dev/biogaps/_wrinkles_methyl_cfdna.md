# BioGAPs Back-Port Wrinkles & Remediation Ledger — Methylation, cfDNA, cfChIP & Splicing (`ME1`, `ME2`, `PARKED_CFCHIP`, `PARKED_SPLICING_PSI`)

This ledger records every verified data, schema, metadata, provenance, leakage, and split wrinkle discovered across all **30 BioGAPs Tier-A modules** owned by `curator-methyl-cfdna` during Data Foundry Stage 1 & Stage 2 curation, ordered by severity for upstream BioGAPs remediation.

---

## P0 — Critical Data Integrity, Duplicate & Leakage Defects (Fix Upstream Immediately)

### W-01. `ME1_EPIC_V2_FULL` is a 100% Byte/Value-Identical Duplicate of `ME1_GSE325845` (`PROV-4`, `PROV-6`, `PROV-12`)
- **Affected modules**: `ME1_EPIC_V2_FULL` (`me1_epic_v2_full.parquet`, `0.8559 GiB`) vs `ME1_GSE325845` (`me1_gse325845.parquet`, `0.8559 GiB`).
- **Measured evidence**:
  - Identical shape (`205 x 918,577`, `918,565` EPIC v2 CpG probes), `0` column-name differences, identical `205` `sample_id`s (`GSM9615439..`) in identical row order, identical `0.1385%` NaN, identical `19` zero-variance cols, and `max_abs_diff = 0.0` across sampled CpG probes. Only `dataset_id` and `cohort_split_role` differ.
  - Furthermore, BioGAPs's master registry erroneously lists `source_accession_or_url = "GEO:GSE325845 + GEO:GSE289137"` for `ME1_EPIC_V2_FULL`, yet `0` rows from `GSE289137` exist in the Parquet.
- **Data Foundry action**: Rejected `ME1_EPIC_V2_FULL` (`cns_tumor_methylation_antwerp_epicv2_duplicate`) as `No` (`Duplicate`).
- **Upstream BioGAPs fix**: Retire `ME1_EPIC_V2_FULL` (saving `0.856 GiB` redundant storage and eliminating duplicate module inflation) or genuinely build a combined EPIC v2 cohort joining the 132 EPIC v2 samples of `GSE289137` + 205 of `GSE325845`.

### W-02. `ME2_GSE163846` Has Broken Longitudinal Patient Linkage (`LEAK-17`) AND Severe Raw Library-Depth Confounding (`LEAK-14`, `LEAK-39`)
- **Affected module**: `ME2_GSE163846` (`aml_cfdna_5hmc_gse163846`, `164 x 57,446`).
- **Measured evidence**:
  - Official GEO `GSE163846` summary explicitly states `239` plasma samples from **`103` AML patients** and `81` controls. Yet BioGAPs ships **`122` AML rows** (`+ 42` controls) with `patient_id.nunique() == 164` (`repeat_draw_donors = 0`!).
  - Parsing `patient_id` prefixes reveals `BL` (`44` AML / `42` ctrl), `L` (`33` AML / `0` ctrl), and `3B` (`45` AML / `0` ctrl), with **`16` overlapping numeric patient numbers** between `BL` AML rows and `L` AML rows — proving ungrouped longitudinal/relapse AML draws will leak across train/test splits!
  - Unlike BioGAPs's CPM-normalized 5hmC modules (`GSE202988`, `GSE246110`, `row_sum_AUC = 0.502–0.524`), `ME2_GSE163846` stores raw unnormalized gene counts where total library depth (`row_sum`) separates AML (`med = 6.54M`) from controls (`med = 9.36M`) with **univariate AUROC = `0.762`** (`0.703` even inside `BL` alone!). Also contains `19,979` (`34.8%`) zero-variance columns.
- **Data Foundry action**: Marked `not added;` in Stage 2 with formal `## Review` issue.
- **Upstream BioGAPs fix**: Re-extract true patient IDs and longitudinal visit/treatment tags from Shao et al. (2022) supplement / GEO GSM metadata, enforce donor-level grouping (or restrict to pre-treatment baseline draws), apply strictly per-sample CPM normalization, and drop the `19,979` zero-variance columns.

### W-03. `PARKED_CFCHIP_ZENODO_13766909` Has 1:1 `sex == 'unknown'` Control Confounding (`LEAK-13`) and On-/Post-Treatment Serial Draws (`USE-3`, `LEAK-17`)
- **Affected module**: `PARKED_CFCHIP_ZENODO_13766909` (`cfchip_sclc_subtyping`, `441 x 25,075`).
- **Measured evidence**:
  - `sex == 'unknown'` (`156/441` rows) maps 1:1 to `study_cohort == 'external_control_or_non_sclc'` (`100%` of all `49` healthy controls + `93` CRC + `14` NSCLC), while `F` (`125`) and `M` (`160`) are **`100%` cancer** (`0` controls)! `age_at_diagnosis` is `100%` null (`441/441`).
  - `timepoint` contains `Post-treatment` (`60`), `Disease-progression` (`39`), `Best-response` (`13`), `Ongoing-response` (`11`), `Natural-History` (`46`), alongside `Pre-treatment` (`116`) and `baseline_or_single` (`156`, containing 100% of all 49 controls).
- **Data Foundry action**: Dropped `sex`, `age_at_diagnosis`, `study_cohort`, and `timepoint` in `_clean()`, grouped strictly on `patient_id` (`226` unique donors), and surfaced post-treatment draw mixing (`123` draws) in `## Review`.
- **Upstream BioGAPs fix**: Drop 100%-null `age_at_diagnosis`, flag/drop `sex` from default feature sets, and add a `is_baseline_or_pretreatment` filter column so benchmarks can evaluate untreated diagnostic performance cleanly.

### W-04. `ME1_HANNON_SCZ_GSE84727` Has 5.8x Class-Dependent `age_years` Missingness (`LEAK-13`, `LEAK-39`)
- **Affected module**: `ME1_HANNON_SCZ_GSE84727` (`hannon_schizophrenia_methylation_gse84727`, `847 x 485,577`).
- **Measured evidence**: `age_years` is missing on **`154/414` (`37.2%`) schizophrenia cases vs `28/433` (`6.5%`) controls** — a 5.8x class-dependent recording gap! In sibling `ME1_HANNON_SCZ_GSE80417` (`675 x 483,636`), controls are **11 years younger** in median age (`31.0` vs `42.0`) and **44.1% male** vs **72.0% male** in cases (`Selection Bias`).
- **Data Foundry action**: Dropped `age_years` and `sex` from `X` in both schizophrenia `dataset.py` definitions and flagged residual blood smoking/medication/age/sex confounding in `## Review`.
- **Upstream BioGAPs fix**: Exclude `age_years`/`sex` from default model feature lists in `ME1_HANNON_SCZ_*` and document the 5.8x missingness leak in `ME1` curation notes.

### W-05. `PARKED_SPLICING_AMLCG_GSE146173` Pools Resistant-Disease Trial (`85.7%` Mortality) with Unselected Trial (`27.5%` Mortality) (`LEAK-13`, `Selection Bias`)
- **Affected module**: `PARKED_SPLICING_AMLCG_GSE146173` (`amlcg_splicing_psi_gse146173`, `240 x 80,984`).
- **Measured evidence**: GEO `overall_design` reveals `AMLCG-1999` (`n=38`) specifically enrolled **resistant-disease** AML patients — verified as **`30/35` (`85.7%`) 12-month mortality** (`3` censored) vs **`55/200` (`27.5%`)** (`2` censored) in unselected `AMLCG-2008` (`n=202`). Also literal `'NA'` strings appear in `eln2017` (`8` rows) and `mrc_risk` (`8` rows) alongside lowercase `'favorable'`.
- **Data Foundry action**: Dropped `study` from `X` (`LEAK-13`), coerced literal `'NA'` to `<NA>`, normalized case, and surfaced `AMLCG-2008`-only sensitivity in `## Review`.
- **Upstream BioGAPs fix**: Warn downstream users never to include `study` as a predictor, provide an `AMLCG-2008`-only split slice, and replace literal `'NA'` strings with true Parquet nulls.

### W-06. `ME2_GSE97923` & `ME2_GSE97932` Are Single-Class Cancer-Only Deposits with Excel-Mangled Probe Names (`SEL-3`, `LEAK-14`, `PROV-12`)
- **Affected modules**: `ME2_GSE97923` (`773/773` COAD, `29.87%` NaN, `19` all-NaN cols) and `ME2_GSE97932` (`654/654` LUNC, `25.19%` NaN, `12` all-NaN cols).
- **Measured evidence**: Both have `n_classes = 1`, `positive_rate = 1.0`, `0` controls, no linked publication (`PROV-8`), and **`12` Excel-date-corrupted probe column names** (`cpg_Oct_65`, `cpg_Oct_66`, `cpg_Oct_86`, `cpg_Oct_87`, `cpg_Nov_62`, `cpg_Nov_63`, `cpg_Jan_24`, `cpg_Apr_07`, `cpg_Apr_08`, `cpg_Jun_11`, etc.). Pairing them confounds `COAD` vs `LUNC` 1:1 with separate GEO deposits (`LEAK-14`/`LEAK-39`).
- **Data Foundry action**: Rejected `ME2_GSE97932` (`No`, `Duplicate`) and marked `ME2_GSE97923` `not added;`.
- **Upstream BioGAPs fix**: Remove standalone single-class evaluation slots from `ME2` registry or relocate both to a clearly labeled exploratory/deprecated appendix.

---

## P1 — Significant Assay Confounding, Preprocessing, and Label-Purity Wrinkles

### W-07. `ME1_HANNUM_GSE40279` Parity Delta vs TabArena's Verified `gse40279_methylation_age` (`LEAK-30`, `LEAK-33`, `PROV-13`)
- **Measured evidence**: BioGAPs `ME1_HANNUM_GSE40279` (`656 x 473,034`) retains (1) the authors' all-sample KNN-imputed beta values (`0.00%` NaN, whereas TabArena rebuilds from BeadStudio signal intensities restoring **`430,448` imputed cells [`0.139%`]** to `<NA>`), (2) `ethnicity` (exact 1:1 coarsening of `plate`, `LEAK-33`), and (3) `sample_id`/`study_center` splits instead of holding out all `9` assay `plate`s (`UnseenGroup`, plate age means `38.5–76.2` yr).
- **Upstream BioGAPs fix**: Adopt TabArena's BeadStudio NaN-restoration mask, drop `ethnicity` from features, and make `plate` the primary group split key.

### W-08. `PARKED_CFCHIP_GSE243474` Mixes Three ChIP Antibodies with Unequal Cancer Rates + Cross-Assay Donor Overlap (`LEAK-14`, `PROV-7`)
- **Measured evidence**: Pools `H3K4me3` (`578` rows: `513` pos / `46` neg / `19` `<NA>` `post_BMT` = `91.8%` pos, `40` healthy donors), `H3K27ac` (`309` rows: `300` pos / `9` neg = `97.1%` pos, `9` healthy donors), and `PanH3ac` (`79` rows: `67` pos / `12` neg = `84.8%` pos, `9` healthy donors). Also shares **`82` overlapping donor-roots** (`AMP11`, `BC287`, etc.) with `ME2_GSE243474` (MeDIP-seq).
- **Data Foundry action**: Restricted `gse243474_plasma_cfchip_profiles` cleanly to `H3K4me3` (`559` labeled rows / `437` unique donors), dropped `19` `<NA>` `post_BMT` rows (`CLEAN-15`), and grouped on `patient_id`.
- **Upstream BioGAPs fix**: Provide antibody-stratified default views (`H3K4me3` primary) and add a cross-assay `canonical_donor_root` table linking `ME2_GSE243474` and `PARKED_CFCHIP_GSE243474`.

### W-09. `ME2_GSE275598` 3.5x Illumina Sequencer Control-Prevalence Shift (`LEAK-14`, `LEAK-39`)
- **Measured evidence**: `GPL24676` (NovaSeq 6000) holds `52` tumours / `5` controls (`8.8%` ctrl) vs `GPL34284` (NovaSeq X Plus) holding `25` tumours / `11` controls (`30.6%` ctrl). Feature matrix values start at `1.0` (`[1.0, 18.193]`).
- **Data Foundry action**: Dropped `sequencing_platform` from `X` (`LEAK-33`) and surfaced the 3.5x sequencer shift in `## Review`.
- **Upstream BioGAPs fix**: Keep `sequencing_platform` out of default predictors and add a `NovaSeq6000 -> NovaSeqXPlus` sensitivity audit in `ME2` reports.

### W-10. `ME2_GSE89570` 1:1 Hospital-to-Organ/Healthy Confounding & Unnormalized Read Counts (`LEAK-33`, `LEAK-39`)
- **Measured evidence**: Hospital prefixes embedded in `patient_id` (`SHZ` 90/90 healthy, `HXG` 34/34 pancreas, `HXJ` 46/46 thyroid, `SHD` 25/25 liver, `MAC` 5/5 US colon, `MAZ` 6/6 US healthy) leak organ/healthy status 1:1. Raw total counts have median `6.64M` pos vs `5.38M` neg (`row_sum_AUC = 0.576`).
- **Data Foundry action**: Dropped `patient_id`, applied strictly per-sample CPM normalization (`LEAK-30`-clean), dropped `1,420` zero-variance genes, and disclosed residual hospital-batch confounding in `## Review`.
- **Upstream BioGAPs fix**: Opaque-hash `patient_id` (stripping hospital prefix), apply per-sample CPM to match `GSE202988`/`GSE246110`, and document irremovable hospital confounding.

### W-11. `ME1_GSE140686` Residual `SEL-4` Label Concordance (`1.000`) & Cross-Array Imbalance (`450K` vs `EPIC v1`)
- **Measured evidence**: Unlike `ME1_GSE90496` (`who == capper_mapped`: `0.675` all / `0.974` non-ambiguous) and `ME1_GSE109379` (`0.499` all / `0.785` non-ambiguous), `ME1_GSE140686` has `who == capper_mapped == 1.000` across all `1,505` rows (meaning Koelsche 2021 cluster-designated category-2/4 classes remain 1:1 tied to `who_entity`). Also strong array-version skew across sarcoma subtypes (e.g. Leiomyosarcoma `5` 450K vs `76` EPIC v1) and whole-cohort `removeBatchEffect` in GEO processed betas (`LEAK-30`).
- **Upstream BioGAPs fix**: Annotate Koelsche category-1 vs category-2/3/4 status in `ME1_GSE140686` metadata (mirroring `is_ambiguous_mapping` in `ME1_GSE90496`) and document IDAT rebuild as future enhancement.

### W-12. `ME1_CNS_EPIC_EXTERNAL` Contains `30` `"Descriptive diagnosis"` Unresolved-Histology Rows (`CLEAN-15`, `USE-1`)
- **Measured evidence**: `30/1,084` rows carry literal `who_entity == "Descriptive diagnosis"` (non-definitive histology), plus `32` singleton classes (`38 < 3`) and `9.42%` structural 450K-vs-EPIC NaN (`147` 450K / `937` EPIC v1).
- **Upstream BioGAPs fix**: Flag `is_descriptive_diagnosis` (or exclude from primary WHO classification target) so models are not penalized for unresolved histology labels.

### W-13. `ME1_CROSSNN_SEQ_GSE289246` Severe Sequencing-Platform-by-Class Confounding (`LEAK-14`) & `71.45%` NaN
- **Measured evidence**: `NSCLC` (`11/11`), `Melanoma` (`3/3`), `SCLC` (`3/3`), `Schwannoma` (`3/3`), and `Meningioma` (`15/16`) come almost entirely from `MinION`, vs `GBM` (`8` MinION / `22` PromethION / `18` WGBS). Also `6` all-NaN and `23,576` zero-variance columns.
- **Upstream BioGAPs fix**: Restrict `ME1_CROSSNN_SEQ_GSE289246` strictly to zero-shot OOD external-test evaluation from `ME1_GSE90496` (never standalone IID CV).

### W-14. `ME1_JOHANSSON_GSE87571` Unblocked NSPHS Family Pedigree Kinship (`LEAK-17`) & Clock Contamination (`LEAK-9`)
- **Measured evidence**: NSPHS (Uppsala) is a family-based pedigree cohort of isolated northern Swedish communities (~150–200 extended families), but family/pedigree IDs and assay plates are absent from GEO `GSE87571` (BioGAPs `cohort_shift_group` uses `sex` only). Also widely included in public multi-cohort epigenetic clock training sets (`Zhang 2019`, `AltumAge`, `cAge`).
- **Upstream BioGAPs fix**: Document hidden pedigree relatedness and published-clock contamination in `ME1` benchmark caveats (mirroring TabArena's outside-model clause on `gse40279_methylation_age`).

---

## P2 — Catalog Metadata Bugs, Constant/All-NaN Columns & Schema Hygiene

### W-15. Wrong PubMed IDs in `datasets_catalog_expansion.yaml` for DELFI Liver & Ovarian (`PROV-12`)
- **Measured evidence**:
  - `ME2_DELFI_LIVER_2023` lists PMID `36409644` = *Wood et al. (2022) Urogynecology ("Midurethral Sling")* instead of **Foda et al. (2023) *Cancer Discovery* (`10.1158/2159-8290.CD-22-0659`)**!
  - `ME2_DELFI_OVARIAN_2024` lists PMID `39324599` = *Thomas et al. (2025) Dermatologic Surgery ("Full-Thickness Skin Grafts")* instead of **Medina et al. (2024) *Cancer Discovery* (`10.1158/2159-8290.CD-24-0393`)**!
- **Data Foundry action**: Corrected both DOIs and BibTeX entries in Stage 1 records and Stage 2 `dataset.py` files.
- **Upstream BioGAPs fix**: Patch both PMIDs/DOIs in `datasets_catalog_expansion.yaml` and master registry.

### W-16. Unremoved All-NaN & Zero-Variance Columns, Literal `'NA'` Strings, and `ME1` Long-Tail Singletons (`CLEAN-5`, `TP-8`)
- **All-NaN columns present in BioGAPs Parquets**: `ME1_GSE289137` (`56`), `ME2_GSE97923` (`19`), `ME2_GSE97932` (`12`), `ME1_CROSSNN_SEQ_GSE289246` (`6`).
- **Zero-variance columns present**: `ME2_GSE163846` (`19,979` / `34.8%`), `ME1_CROSSNN_SEQ_GSE289246` (`23,576`), `ME2_GSE246110` (`1,493`), `ME2_GSE89570` (`1,420`), `PARKED_CFCHIP_GSE243474` (`1,135`), `ME2_GSE243474` (`1,133`), `ME2_GSE202988` (`1,091`), `PARKED_CFCHIP_ZENODO_13766909` (`73`), `PARKED_SPLICING_TCGA_PANCAN_2018` (`24`), `ME1_GSE325845` (`19`).
- **Literal `'NA'` string sentinels (not Parquet nulls)**: `PARKED_SPLICING_TCGA_PANCAN_2018` `ajcc_stage` (`2,634` rows); `PARKED_SPLICING_AMLCG_GSE146173` `eln2017` (`8` rows) & `mrc_risk` (`8` rows).
- **`ME1` multiclass `< 3` unsplitable rare WHO classes (`TP-8`)**: `ME1_GSE90496` (`4/66`), `ME1_GSE109379` (`24/50`), `ME1_GSE289137` (`19/53`), `ME1_GSE325845` (`18/26`), `ME1_GSE140686` (`25/101`), `ME1_CNS_EPIC_EXTERNAL` (`38/80`). All cleanly handled in Stage 2 with transparent pre/post accounting in `_decisions()` and `## Review`.
- **`ME1_GSE109379` 42,383-probe GEO subset (`PROV-12`/`LEAK-31`)**: GEO `GSE109379_processed_data.txt.gz` holds `42,383` CpG probes (vs `428,799` in `ME1_GSE90496`); document clearly that this is the author-deposited processed subset rather than full 450K IDAT extraction.
- **`ME1_LIU_RA_GSE42861` missing BeadChip/scan_date batch metadata (`LEAK-15`)**: Liu et al. (2013) documented assay run-date case/control imbalance, but BioGAPs's Parquet does not preserve BeadChip barcode or IDAT `scan_date` columns (unlike `ME1_VENTHAM_IBD_GSE87648`, which preserves `scan_date` and proved near-perfect `54.0%` vs `53.7%` balance!).
- **`ME2_DELFI_LUCAS_2021` 4 repeat-draw patients & omitted clinical covariates**: BioGAPs Parquet has `796` rows / `792` unique `patient_id`s (handled via `Grouping(on="patient_id")`), and all 3 DELFI Parquets omit paper clinical/protein markers (`CA125`, `HE4`, `AFP`, `CEA`, smoking).
- **PyArrow wide-Parquet reader stall (`BIO-WIDE`)**: Default `pq.read_table(path)` with multithreaded `pre_buffer=True` hangs `>180s` on `918,577`-column EPIC v2 Parquets on Windows, whereas `pq.read_table(path, use_threads=False, pre_buffer=False)` completes in ~39s. Recommend updating BioGAPs's own wide-Parquet loader defaults to match `_biogaps_utils.load_biogaps_parquet()`.

### W-17. Stage-2 Full-Column (`BIO-WIDE` Stage A) Discoveries Across ME1 Arrays & Splicing (`CLEAN-5`, `LEAK-13`, `PROV-12`)
- **MNP 2.0 (`ME1_CNS_EPIC_EXTERNAL`) 446,465-probe platform missingness gap (P1)**: Pooling `875` EPIC v1 + `135` 450K arrays after filtering leaves `9.33%` NaN across `446,465` EPIC-only probes whose class-conditional missingness gaps reach `0.4286` (trees can partially infer `array_version` even after dropping it; surfaced in `## Review`).
- **Charite (`ME1_GSE289137`) 70,371-probe EPIC v1/v2 missingness gap (P1)**: Pooling `533` EPIC v1 + `127` EPIC v2 arrays yields `3.26%` NaN with `70,371` probes showing `miss_gap >= 0.15` (up to `1.00` across small subtypes) alongside `56` all-NaN probes dropped under `CLEAN-5`.
- **Sarcoma (`ME1_GSE140686`) WHO label-harmonization synonym split (P1)**: Reference/validation harmonization leaves `'Pleomorphic liposarcoma'` (`4`) and `'Liposarcoma (pleomorphic)'` (`3`) as two separate classes (the only two classes `< 5` after dropping `< 3` classes; kept unmerged verbatim and surfaced in `## Review`), plus `557` probes with `miss_gap >= 0.15`.
- **Antwerp EPIC v2 (`ME1_GSE325845`) 21 constant/all-NaN probes + 1,783 FFPE missingness-gap probes + 804 `nv` somatic probes (P2)**: Row filtering (`205 -> 178`) increases constant/all-NaN probes from `19 -> 21` (dropped dynamically), `1,783` probes show FFPE subtype missingness gaps up to `0.766`, and `804` `nv` somatic-variant probes ship alongside `cg`/`ch` probes.
- **Blood 450K GEO deposits retain 63–65 `rs` SNP genotyping probes (P2)**: `ME1_VENTHAM_IBD_GSE87648` (`63 rs`), `ME1_HANNON_SCZ_GSE80417` (`65 rs`), `ME1_LIU_RA_GSE42861` (`65 rs`), and `ME1_HANNON_SCZ_GSE84727` (`65 rs`) retain Illumina `rs` genotyping control probes alongside `cg`/`ch` probes (`ME1_JOHANSSON_GSE87571` has `0 rs`).
- **`ME1_GSE90496` control drop clears all singletons + 1 lowercase unresolved label (P2)**: Dropping `119` `is_control_tissue` rows removes all 4 singletons so `61/61` tumour WHO entities have `n >= 3` (`2,682` tumours total); `3` rows carry lowercase `'pediatric diffuse astrocytoma (unresolved status)'` (surfaced in `## Review`).
- **`PARKED_SPLICING_TCGA_PANCAN_2018` literal `'NA'` TCGA TSS hospital code (`TCGA-NA-*`, P2)**: `7` UCS patients carry valid NCI GDC Tissue Source Site code `'NA'` (University of Kansas Medical Center), triggering `dataset_missing_value_label` unless prefixed (`"TSS_NA"` applied cleanly in Stage 2).
- **`PARKED_SPLICING_AMLCG_GSE146173` expression-driven LeafCutter missingness (`351` junctions `miss_gap >= 0.15`, max `0.316`, P2)**: Verified even *within* unselected `AMLCG-2008` alone (`psi_cl28385_7_*` NaN `0.579` in 12m survivors vs `0.255` in 12m deaths), confirming biological blast gene-expression missingness rather than purely trial batch; baseline clinical/mutation predictors alone achieve `0.712` AUROC while unweighted 81k-PSI integration degrades naive models to `0.555`, making it a genuinely hard high-dimensional multimodal task.
- **Sparse identical-vector locus collisions (`dataset_duplicate_columns`, P2)**: Sparse finite-`n` sequencing/promoter matrices contain coincident column pairs (`ME2_GSE246110` 17 pairs, `ME2_GSE89570` 2 pairs, `ME2_GSE186575` 88 pairs, `ME2_GSE243474` 3 `chrY` pairs, `PARKED_CFCHIP_GSE243474` 6 `chr21`/`chrY` pairs, `PARKED_CFCHIP_ZENODO_13766909` 167 overlapping/read-through RefSeq promoter pairs, `PARKED_SPLICING_AMLCG_GSE146173` 2 complementary LeafCutter cluster introns) — all documented and accepted cleanly under `CLEAN-22`.
