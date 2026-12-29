# BioGAPs × TabArena/data-foundry Deterministic Reconciliation Matrix

> **Generated UTC**: `2026-12-29T08:29:38Z` | **BioGAPs Modules**: `168 / 168` (`22` tracks) | **Data Foundry Records Scanned**: `2,736` | **TabArena v0.2 Folders Scanned**: `193`

## 1. Executive Summary

### By Match Status

| Match Status | Count | Meaning & Wave 1 / Wave 2 Action |
| :--- | :---: | :--- |
| `EXISTS_IN_V0PT2` | **8** | Already built in `datasets/_dev/tabarena-v0pt2/`. **Wave 1**: preserve human-verified fields, add `BioGAPs` to `collections`, append dated BioGAPs audit note. **Wave 2**: reuse upstream definition (do NOT duplicate identically). |
| `EXISTS_RECORD_ONLY` | **46** | Screening record exists in `curation/records/`, not yet in `tabarena-v0pt2/`. **Wave 1**: preserve existing fields/verdicts, add `BioGAPs` to `collections`, append dated BioGAPs audit note. **Wave 2**: build under `datasets/_dev/biogaps/<slug>/` if compatible & passing policy. |
| `NEW_CANDIDATE` | **114** | No exact source+task record in upstream `curation/records/`. **Wave 1**: create `curation/records/<df_unique_name>.md` (`checked_by: [AI (UNVERIFIED)]`, `collections: [BioGAPs]`). **Wave 2**: build under `datasets/_dev/biogaps/<slug>/` if compatible & passing policy. |
| **TOTAL** | **168** | Zero missing modules, zero duplicate `df_unique_name`s, zero collisions with existing upstream slugs. |

### By Data Foundry v2 Compatibility

| `df_compatibility` | Count | Wave 2 Handling |
| :--- | :---: | :--- |
| `STANDARD_V2` | **127** | Direct single-target `binary_classification`, `multiclass_classification`, or `regression` `dataset.py`. |
| `FIXED_HORIZON_BINARY` | **10** | Fixed-horizon binary projection (`BIO-CENS`: drop early-censored `<NA>` rows under `CLEAN-15`, drop follow-up time columns under `LEAK-10`). |
| `NON_STANDARD_PROJECTION` | **31** | Full spec in `_nonstandard_*.md` + clean verified single-target/fixed-horizon projection `dataset.py` where scientifically valid (`CL2`/`PARKED_SPLICING_PSI` fixed-horizon binary, canonical single-target projections for multi-target/cross-modality; strict isolation for `DISTILLATION`). |

### By Curator Owner

| Owner | Tracks | Total | `EXISTS_IN_V0PT2` | `EXISTS_RECORD_ONLY` | `NEW_CANDIDATE` | `STANDARD_V2` | `FIXED_HORIZON_BINARY` | `NON_STANDARD_PROJECTION` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `curator-clinical` | CL1, CL2, CL3, EHR_CODES_TIMELINES | **24** | 4 | 9 | 11 | 12 | 4 | 8 |
| `curator-genomics-chem` | CH1, COMPOUND_DESCRIPTORS, D1, DISTILLATION, GERMLINE_GENOTYPES, PARKED_DRUG_RESPONSE, SEQ_VARIANTS | **44** | 3 | 10 | 31 | 33 | 0 | 11 |
| `curator-methyl-cfdna` | ME1, ME2, PARKED_CFCHIP, PARKED_SPLICING_PSI | **30** | 1 | 11 | 18 | 28 | 0 | 2 |
| `curator-rna-proteomics` | MO1, PR1, PR2, R1 | **38** | 0 | 10 | 28 | 27 | 6 | 5 |
| `curator-sc-microbiome` | MICROBIOME, SC1, SC2 | **32** | 0 | 6 | 26 | 27 | 0 | 5 |

## 2. Exact Upstream Matches (`EXISTS_IN_V0PT2` & `EXISTS_RECORD_ONLY`)

| BioGAPs ID | Track | Owner | Status | `df_unique_name` | Upstream Suggestion | Upstream `checked_by` | Compatibility | Match Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CH1_ENCSR998YDI` | `CH1` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `encode_re2g_enhancer_gene_crispri` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact ENCODE ENCSR998YDI ENCODE-rE2G K562 CRISPRi enhancer-gene training set |
| `CL1_CHALLENGE_2012` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `physionet_challenge_2012_icu_mortality` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact PhysioNet Challenge 2012 URL (physionet.org/content/challenge-2012/1.0.0/) & in-hospital mortality task |
| `CL1_DIABETES_130_HOSPITALS` | `CL1` | `curator-clinical` | `EXISTS_IN_V0PT2` | `diabetes_130_us` | `Yes` | Lennart, Andrej | `STANDARD_V2` | Exact UCI 296 / DOI 10.24432/C5230J Strack et al. 2014 30-day readmission task (in tabarena-v0pt2) |
| `CL1_ELAIA1_MULTICENTER_AKI` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `elaia1_aki_progression` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Dryad DOI 10.5061/dryad.4f4qrfj95 ELAIA-1 14-day AKI progression/dialysis/death task |
| `CL1_PHYSIONET_2019_HOSP_A` | `CL1` | `curator-clinical` | `EXISTS_IN_V0PT2` | `sepsis_prediction` | `Yes` | Lennart, Andrej | `STANDARD_V2` | Exact PhysioNet Challenge 2019 (physionet.org/content/challenge-2019/1.0.0/); upstream v0.2 sepsis_prediction_1m pools Hosp A & B hourly |
| `CL1_VITALDB_OPEN` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `vitaldb_postoperative_icu_admission` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact PhysioNet VitalDB v1.0.0 & postoperative ICU admission target |
| `CL2_ACTG175_HIV_RCT` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `aids_clinical_trials_group_175` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact UCI 890 ACTG 175 4-arm HIV RCT (Hammer et al. 1996 NEJM) |
| `CL2_FLCHAIN_LONGITUDINAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `flchain_mortality` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact CRAN survival::flchain Olmsted County serum free light chain mortality cohort (Dispenzieri 2012) |
| `CL2_IST_STROKE_RCT` | `CL2` | `curator-clinical` | `EXISTS_IN_V0PT2` | `international_stroke_trial_outcome` | `TBD -> Yes` | AI (UNVERIFIED), Andrej | `FIXED_HORIZON_BINARY` | Exact Edinburgh DataShare DOI 10.7488/ds/104 International Stroke Trial (IST-1) 6-month outcome (in tabarena-v0pt2) |
| `CL2_PBCSEQ_TRIAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `pbcseq` | `TBD -> Yes` | Lennart | `NON_STANDARD_PROJECTION` | Exact Mayo Clinic PBC sequential longitudinal RCT (CRAN survival::pbcseq; human-reviewed by Lennart; cf. cirrhosis_patient_survival_prediction baseline) |
| `CL2_ROTTERDAM_BREAST_TRIAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `rotterdam_breast_cancer` | `TBD -> Yes` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact CRAN survival::rotterdam Rotterdam Tumor Bank primary breast cancer cohort (Royston & Altman 2013) |
| `CL2_SUPPORT2_MULTICENTER` | `CL2` | `curator-clinical` | `EXISTS_IN_V0PT2` | `2_month_survival_rate_prediction` | `Yes` | Lennart, Andrej | `NON_STANDARD_PROJECTION` | Exact UCI 880 SUPPORT2 5-hospital critically ill survival cohort (in tabarena-v0pt2) |
| `CL3_MEPS_LONGITUDINAL` | `CL3` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `meps_total_healthcare_expenditure` | `TBD -> 2nd Tier` | Andrej | `STANDARD_V2` | Exact AHRQ MEPS 2-year longitudinal panels healthcare utilization/expenditure (reviewed by Andrej) |
| `COMP_BBBP_CLINICAL` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `bbbp_martins` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Martins et al. 2012 / MoleculeNet BBBP blood-brain barrier penetration benchmark |
| `COMP_HIV_MOLECULENET` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `nci_aids_antiviral_screen` | `Yes` | Lennart, Andrej | `STANDARD_V2` | Exact NCI DTP AIDS Antiviral Screen / MoleculeNet HIV inhibition benchmark (in tabarena-v0pt2) |
| `COMP_SIDER_MULTITASK` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `onsides_adverse_drug_events` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact SIDER 4 (sider.csv.gz / MoleculeNet 27-SOC adverse drug reactions; upstream record holds SIDER + OnSIDES) |
| `COMP_TDC_AMES_MUTAGENICITY` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `ames_mutagenicity_hansen` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Hansen et al. 2009 / Harvard Dataverse 4259564 TDC Ames mutagenicity benchmark |
| `COMP_TDC_CYP3A4_INHIBITION` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `cyp450_inhibition_aid1851` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Veith et al. 2009 / PubChem AID 1851 / Harvard Dataverse 4259582 CYP3A4 inhibition panel |
| `COMP_TDC_LIPOPHILICITY` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `astrazeneca_chembl_logd74` | `Yes` | Andrej | `STANDARD_V2` | Exact AstraZeneca ChEMBL logD pH 7.4 lipophilicity benchmark (in tabarena-v0pt2) |
| `COMP_TDC_SOLUBILITY_AQSOLDB` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `aqsoldb` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Sorkun et al. 2019 AqSolDB / Harvard Dataverse 4259610 aqueous solubility logS benchmark |
| `COMP_TOX21_MULTITASK` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `tox21` | `TBD -> Yes` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact NIH NCATS Tox21 12-assay nuclear receptor & stress toxicity benchmark |
| `D1_CUPLR_WGS_ZENODO` | `D1` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `cuplr_wgs_tissue_of_origin` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Nguyen et al. 2022 CUPLR Hartwig+PCAWG WGS tissue-of-origin cohort (Zenodo) |
| `EHR_CDC_NHAMCS_ED_CODES` | `EHR_CODES_TIMELINES` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `nhamcs_ed_hospitalization` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact CDC/NCHS NHAMCS Emergency Department visits predicting hospitalization/ICU admission |
| `GERMLINE_1KGP_HGDP_ANCESTRY` | `GERMLINE_GENOTYPES` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `gnomad_hgdp_1kg_genotypes` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact gnomAD v3.1.2 HGDP+1kGP continental ancestry genotype callset |
| `ME1_GSE140686` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `sarcoma_methylation_classification` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE140686 Koelsche et al. 2021 sarcoma DNA methylation classification cohort |
| `ME1_GSE289137` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_charite_epic` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE289137 Charite FFPE CNS tumor EPIC v1/v2 methylation cohort |
| `ME1_GSE325845` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_antwerp_epicv2` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE325845 Antwerp FFPE CNS tumor EPIC v2 methylation cohort |
| `ME1_GSE90496` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_classification` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE90496 Capper et al. 2018 CNS tumor 450K methylation reference cohort |
| `ME1_HANNUM_GSE40279` | `ME1` | `curator-methyl-cfdna` | `EXISTS_IN_V0PT2` | `gse40279_methylation_age` | `Yes` | Andrej | `STANDARD_V2` | Exact GEO GSE40279 Hannum et al. 2013 whole-blood 450K methylation chronological age (in tabarena-v0pt2) |
| `ME1_LIU_RA_GSE42861` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `gse42861_rheumatoid_arthritis_methylation` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE42861 Liu et al. 2013 rheumatoid arthritis 450K blood methylation cohort |
| `ME2_GSE243474` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `gse243474_cfdna_medip_profiles` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE243474 Baca et al. 2023 plasma cfMeDIP profiles |
| `ME2_GSE275598` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfmedip_plasma_cancer_detection` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE275598 pediatric brain tumor plasma cfMeDIP-seq cohort |
| `ME2_GSE89570` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfdna_5hmc_cancer_detection` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE89570 Li et al. 2017 plasma cfDNA 5hmC-Seal cancer detection cohort |
| `ME2_GSE97923` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfdna_targeted_methylation_gse97923` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE97923 targeted cfDNA bisulfite methylation COAD cohort (upstream record also lists GSE97932) |
| `MICROBIOME_CIRRHOSIS_QINN_2014` | `MICROBIOME` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `gut_microbiome_liver_cirrhosis` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Qin et al. 2014 Nature (curatedMetagenomicData) stool species-abundance liver cirrhosis cohort |
| `MO1_CGGA_GLIOMA` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `cgga_glioma_rnaseq` | `TBD -> Yes` | AI (UNVERIFIED) | `FIXED_HORIZON_BINARY` | Exact Chinese Glioma Genome Atlas (CGGA) 1,018-patient glioma RNA-seq survival cohort |
| `MO1_METABRIC_CBIOPORTAL` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `metabric_breast_cancer_clinical` | `TBD -> Yes` | AI (UNVERIFIED) | `FIXED_HORIZON_BINARY` | Exact cBioPortal METABRIC primary breast cancer cohort (BioGAPs includes baseline clinical + RNA/CNA/mutation blocks) |
| `MO1_SCANB_BREAST_GSE96058` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `scan_b_breast_cancer_gse96058` | `TBD -> Yes` | AI (UNVERIFIED) | `FIXED_HORIZON_BINARY` | Exact GEO GSE96058 SCAN-B 3,273-patient primary breast cancer RNA-seq survival cohort |
| `MO1_TCGA_ATAC_AWG` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `tcga_atac_seq_tumours` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Corces et al. 2018 TCGA ATAC-seq pan-cancer chromatin accessibility cohort |
| `MO1_TCGA_GDC_CDR` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `tcga_multiomics_pfi_survival` | `TBD -> Yes` | AI (UNVERIFIED) | `FIXED_HORIZON_BINARY` | Exact TCGA PanCanAtlas GDC open-tier multi-omics + TCGA-CDR (DOI 10.1016/j.cell.2018.02.052) PFI survival task |
| `PARKED_CFCHIP_ZENODO_13766909` | `PARKED_CFCHIP` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfchip_sclc_subtyping` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Zenodo 13766909 / DOI 10.1172/JCI202151 Fialkoff & Friedman SCLC plasma cfChIP-seq cohort |
| `PARKED_DRUG_PRISM_SECONDARY_AUC` | `PARKED_DRUG_RESPONSE` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `prism_repurposing_drug_sensitivity` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Broad DepMap PRISM Repurposing 20Q2 secondary 8-point dose-response AUC screen |
| `PARKED_SPLICING_TCGA_PANCAN_2018` | `PARKED_SPLICING_PSI` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `tcga_splicing_psi` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact Kahles et al. 2018 TCGA PanCanAtlas alternative splicing PSI matrix |
| `PR2_CPTAC_PDC_GDC` | `PR2` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `cptac_protein_phosphosite_from_rna` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact CPTAC PDC+GDC multi-cohort proteogenomics RNA/CNA -> proteome/phosphoproteome task |
| `R1_GIDE_2019_PRJEB23709` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gide_melanoma_checkpoint_response` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact ENA PRJEB23709 Gide et al. 2019 melanoma anti-PD-1/CTLA-4 response cohort |
| `R1_GSE78220` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gse78220_melanoma_antipd1_response` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE78220 Hugo et al. 2016 melanoma anti-PD-1 response cohort |
| `R1_GSE91061` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gse91061_melanoma_nivolumab_response` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE91061 Riaz et al. 2017 CheckMate 038 melanoma nivolumab response cohort |
| `R1_IMVIGOR210` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `imvigor210_checkpoint_response` | `TBD -> Yes` | AI (UNVERIFIED) | `STANDARD_V2` | Exact IMvigor210CoreBiologies Mariathasan et al. 2018 urothelial anti-PD-L1 response cohort |
| `SC1_GSE194122_CITE` | `SC1` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `neurips2021_bmmc_modality_prediction` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `NON_STANDARD_PROJECTION` | Exact GEO GSE194122 NeurIPS 2021 OpenProblems BMMC single-cell CITE-seq modality prediction |
| `SC2_COMBAT_COVID19` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `combat_covid_donor_level_scrna` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact Zenodo 6120249 / DOI 10.1016/j.cell.2022.01.012 COMBAT COVID-19 donor-level scRNA blood atlas |
| `SC2_PEREZ_2022_SLE` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `perez_sle_donor_level_scrna` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact CELLxGENE collection 436154da-bcf1-4130-9c8b-120ff9a888f2 Perez et al. 2022 SLE PBMC donor-level cohort |
| `SC2_REN_2021_COVID_PBMC` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `ren_covid_pbmc_atlas_gse158055` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact GEO GSE158055 Ren et al. 2021 COVID-19 PBMC single-cell atlas |
| `SC2_STEPHENSON_2021` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `stephenson_covid_donor_level_scrna` | `TBD -> 2nd Tier` | AI (UNVERIFIED) | `STANDARD_V2` | Exact DOI 10.1038/s41591-021-01329-2 Stephenson et al. 2021 COVID-19 multi-center PBMC donor-level cohort |
| `SEQ_SPLICE_UCI_TABARENA` | `SEQ_VARIANTS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `splice` | `Yes` | Lennart, Andrej | `STANDARD_V2` | Exact UCI Molecular Biology Primate Splice-Junction Gene Sequences (in tabarena-v0pt2) |

## 3. Complete 168-Module Assignment Table

| # | BioGAPs ID | Track | Owner | Status | `df_unique_name` | `df_compatibility` | `N` | `p` | Wide/Small | Related Upstream |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| 1 | `CH1_ENCSR998YDI` | `CH1` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `encode_re2g_enhancer_gene_crispri` | `STANDARD_V2` | 10,356 | 48 | - | - |
| 2 | `CH1_GASPERINI_2019_K562` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `gasperini_2019_k562_crispri_e2g` | `STANDARD_V2` | 78,378 | 35 | - | - |
| 3 | `CH1_GSCHWIND_2026` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `gschwind_2026_heldout_crispri_e2g` | `STANDARD_V2` | 4,378 | 48 | - | `encode_re2g_enhancer_gene_crispri` |
| 4 | `CH1_IGVF_GERSBACH_MHC_MULTICELL` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `igvf_gersbach_mhc_crispri_e2g` | `STANDARD_V2` | 57,343 | 35 | - | - |
| 5 | `CH1_IGVF_HCASMC_TAPSEQ_2025` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `igvf_hcasmc_tapseq_crispri_e2g` | `STANDARD_V2` | 1,637 | 35 | - | - |
| 6 | `CH1_IGVF_HFF1_PERTURBSEQ_2025` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `igvf_hff1_perturbseq_crispri_e2g` | `STANDARD_V2` | 1,506 | 35 | - | - |
| 7 | `CH1_NASSER_2021_IMMUNE_STIM` | `CH1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `nasser_2021_immune_crispri_e2g` | `STANDARD_V2` | 409 | 38 | - | - |
| 8 | `CL1_CHALLENGE_2012` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `physionet_challenge_2012_icu_mortality` | `STANDARD_V2` | 11,825 | 194 | - | - |
| 9 | `CL1_DIABETES_130_HOSPITALS` | `CL1` | `curator-clinical` | `EXISTS_IN_V0PT2` | `diabetes_130_us` | `STANDARD_V2` | 69,973 | 47 | - | - |
| 10 | `CL1_ELAIA1_MULTICENTER_AKI` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `elaia1_aki_progression` | `STANDARD_V2` | 6,030 | 48 | - | - |
| 11 | `CL1_PHYSIONET_2019_HOSP_A` | `CL1` | `curator-clinical` | `EXISTS_IN_V0PT2` | `sepsis_prediction` | `STANDARD_V2` | 13,814 | 175 | - | - |
| 12 | `CL1_PHYSIONET_2019_HOSP_B` | `CL1` | `curator-clinical` | `NEW_CANDIDATE` | `sepsis_prediction_hospital_b_duplicate` | `STANDARD_V2` | 12,917 | 175 | - | `sepsis_prediction` |
| 13 | `CL1_VITALDB_OPEN` | `CL1` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `vitaldb_postoperative_icu_admission` | `STANDARD_V2` | 6,090 | 110 | - | - |
| 14 | `CL1_VITALDB_POSTOP_KDIGO_AKI` | `CL1` | `curator-clinical` | `NEW_CANDIDATE` | `vitaldb_postoperative_kdigo_aki` | `STANDARD_V2` | 4,045 | 200 | - | `vitaldb_postoperative_icu_admission`, `vitaldb_inhospital_mortality` |
| 15 | `CL2_ACTG175_HIV_RCT` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `aids_clinical_trials_group_175` | `NON_STANDARD_PROJECTION` | 2,139 | 20 | - | - |
| 16 | `CL2_AIDS_CD4_LONGITUDINAL` | `CL2` | `curator-clinical` | `NEW_CANDIDATE` | `aids_ddi_ddc_cd4_longitudinal_rct` | `NON_STANDARD_PROJECTION` | 403 | 28 | - | - |
| 17 | `CL2_FLCHAIN_LONGITUDINAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `flchain_mortality` | `NON_STANDARD_PROJECTION` | 7,874 | 8 | - | - |
| 18 | `CL2_GBSG2_TRIAL` | `CL2` | `curator-clinical` | `NEW_CANDIDATE` | `gbsg2_breast_cancer_rct` | `NON_STANDARD_PROJECTION` | 686 | 9 | - | - |
| 19 | `CL2_IST3_STROKE_RCT` | `CL2` | `curator-clinical` | `NEW_CANDIDATE` | `ist3_acute_stroke_alteplase_trial` | `FIXED_HORIZON_BINARY` | 3,035 | 54 | - | `international_stroke_trial_outcome` |
| 20 | `CL2_IST_STROKE_RCT` | `CL2` | `curator-clinical` | `EXISTS_IN_V0PT2` | `international_stroke_trial_outcome` | `FIXED_HORIZON_BINARY` | 19,435 | 27 | - | - |
| 21 | `CL2_PBCSEQ_TRIAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `pbcseq` | `NON_STANDARD_PROJECTION` | 290 | 68 | - | `cirrhosis_patient_survival_prediction` |
| 22 | `CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL` | `CL2` | `curator-clinical` | `NEW_CANDIDATE` | `prothro_cirrhosis_prednisone_rct` | `NON_STANDARD_PROJECTION` | 395 | 15 | - | - |
| 23 | `CL2_ROTTERDAM_BREAST_TRIAL` | `CL2` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `rotterdam_breast_cancer` | `NON_STANDARD_PROJECTION` | 2,982 | 10 | - | - |
| 24 | `CL2_SUPPORT2_MULTICENTER` | `CL2` | `curator-clinical` | `EXISTS_IN_V0PT2` | `2_month_survival_rate_prediction` | `NON_STANDARD_PROJECTION` | 9,105 | 30 | - | - |
| 25 | `CL3_CDC_BRFSS_SURVEY` | `CL3` | `curator-clinical` | `NEW_CANDIDATE` | `brfss_2019_2021_cvd_survey` | `STANDARD_V2` | 832,603 | 35 | - | `brfss_2023_chronic_conditions`, `cdc_diabetes_health_indicators` |
| 26 | `CL3_MEPS_LONGITUDINAL` | `CL3` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `meps_total_healthcare_expenditure` | `STANDARD_V2` | 23,330 | 44 | - | `meps_health_expenditure` |
| 27 | `CL3_NHANES_1999_2018_LMF` | `CL3` | `curator-clinical` | `NEW_CANDIDATE` | `nhanes_1999_2018_mortality_lmf` | `FIXED_HORIZON_BINARY` | 52,287 | 186 | - | `nhanes_cvd_mortality` |
| 28 | `CL3_NHIS_LMF_MORTALITY` | `CL3` | `curator-clinical` | `NEW_CANDIDATE` | `nhis_2006_2015_mortality_lmf` | `FIXED_HORIZON_BINARY` | 290,447 | 51 | - | `nhis_2023_adult_chronic_conditions` |
| 29 | `COMP_BBBP_CLINICAL` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `bbbp_martins` | `STANDARD_V2` | 1,923 | 1,092 | - | - |
| 30 | `COMP_CHEMBL_KINASE_MULTI` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `chembl_8kinase_pic50_multitask` | `NON_STANDARD_PROJECTION` | 23,261 | 1,092 | - | `chembl36_kinase_bioactivity` |
| 31 | `COMP_HIV_MOLECULENET` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `nci_aids_antiviral_screen` | `STANDARD_V2` | 40,919 | 1,092 | - | - |
| 32 | `COMP_SIDER_MULTITASK` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `onsides_adverse_drug_events` | `NON_STANDARD_PROJECTION` | 1,337 | 1,092 | - | - |
| 33 | `COMP_TDC_AMES_MUTAGENICITY` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `ames_mutagenicity_hansen` | `STANDARD_V2` | 6,715 | 1,092 | - | `ames_mutagenicity`, `tdc_ames` |
| 34 | `COMP_TDC_CYP3A4_INHIBITION` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `cyp450_inhibition_aid1851` | `STANDARD_V2` | 12,087 | 1,092 | - | `tdc_cyp3a4_veith` |
| 35 | `COMP_TDC_LIPOPHILICITY` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `astrazeneca_chembl_logd74` | `STANDARD_V2` | 4,102 | 1,092 | - | - |
| 36 | `COMP_TDC_SOLUBILITY_AQSOLDB` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `aqsoldb` | `STANDARD_V2` | 9,081 | 1,092 | - | `tdc_aqsoldb` |
| 37 | `COMP_TOX21_MULTITASK` | `COMPOUND_DESCRIPTORS` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `tox21` | `NON_STANDARD_PROJECTION` | 7,459 | 1,092 | - | - |
| 38 | `D1_BROAD_DFCI_MIXED_2018` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `broad_dfci_mixed_solid_wes_2018` | `STANDARD_V2` | 246 | 1,515 | - | - |
| 39 | `D1_CUPLR_WGS_ZENODO` | `D1` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `cuplr_wgs_tissue_of_origin` | `STANDARD_V2` | 7,043 | 4,131 | - | - |
| 40 | `D1_MET500_MICH_2017` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `met500_metastatic_cancer_wes_2017` | `STANDARD_V2` | 417 | 1,515 | - | - |
| 41 | `D1_MSK_CHORD_2024` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `msk_chord_2024_somatic_cancer_type` | `STANDARD_V2` | 24,950 | 1,515 | - | - |
| 42 | `D1_MSK_IMPACT_2017` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `msk_impact_2017_somatic_cancer_type` | `STANDARD_V2` | 10,117 | 1,515 | - | - |
| 43 | `D1_MSK_MET_2021` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `msk_met_2021_somatic_cancer_type` | `STANDARD_V2` | 25,775 | 1,515 | - | - |
| 44 | `D1_ORIGIMED_CHINA_PANCAN_2022` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `origimed_china_pancan_2022_somatic` | `STANDARD_V2` | 10,074 | 1,515 | - | - |
| 45 | `D1_POG570_BCGSC_2020` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `pog570_bcgsc_2020_somatic_cancer_type` | `STANDARD_V2` | 525 | 1,515 | - | - |
| 46 | `D1_TCGA_PANCAN_MC3_PANEL` | `D1` | `curator-genomics-chem` | `NEW_CANDIDATE` | `tcga_pancan_mc3_somatic_cancer_type` | `STANDARD_V2` | 10,106 | 1,515 | - | `tcga_pancancer_tumor_type` |
| 47 | `CHROMVAR` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_chromvar_motifs` | `NON_STANDARD_PROJECTION` | 4,030 | 500 | - | - |
| 48 | `EPIGENETIC_CLOCKS` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_epigenetic_clocks` | `NON_STANDARD_PROJECTION` | 3,530 | 14 | - | `gse40279_methylation_age` |
| 49 | `GSVA_SSGSEA` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_gsva_ssgsea_pathways` | `NON_STANDARD_PROJECTION` | 1,034 | 17,384 | - | - |
| 50 | `HRDETECT_PILOT` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_hrdetect_brca` | `NON_STANDARD_PROJECTION` | 495 | 58 | - | - |
| 51 | `KSEA_BENCHMARKIN` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_ksea_benchmarkin` | `NON_STANDARD_PROJECTION` | 5,571 | 14 | - | - |
| 52 | `MEPS_RULE_PHENOTYPES` | `DISTILLATION` | `curator-genomics-chem` | `NEW_CANDIDATE` | `biogaps_distill_meps_rule_phenotypes` | `NON_STANDARD_PROJECTION` | 34,573 | 24 | - | `meps_total_healthcare_expenditure` |
| 53 | `EHR_CDC_NAMCS_AMB_CODES` | `EHR_CODES_TIMELINES` | `curator-clinical` | `NEW_CANDIDATE` | `namcs_ambulatory_imaging_codes` | `STANDARD_V2` | 31,368 | 818 | - | - |
| 54 | `EHR_CDC_NHAMCS_ED_CODES` | `EHR_CODES_TIMELINES` | `curator-clinical` | `EXISTS_RECORD_ONLY` | `nhamcs_ed_hospitalization` | `STANDARD_V2` | 86,833 | 690 | - | `nhamcs_ed_death_after_triage` |
| 55 | `EHR_MEPS_ICD10_RX_TIMELINES` | `EHR_CODES_TIMELINES` | `curator-clinical` | `NEW_CANDIDATE` | `meps_icd10_rx_timelines_utilization` | `STANDARD_V2` | 34,573 | 469 | - | `meps_total_healthcare_expenditure` |
| 56 | `GERMLINE_1KGP_HGDP_ANCESTRY` | `GERMLINE_GENOTYPES` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `gnomad_hgdp_1kg_genotypes` | `STANDARD_V2` | 4,091 | 23,086 | WIDE>20k | `biogeographical_ancestry_prediction` |
| 57 | `GERMLINE_GEUVADIS_462_EQTL` | `GERMLINE_GENOTYPES` | `curator-genomics-chem` | `NEW_CANDIDATE` | `geuvadis_462_cis_eqtl_genotypes` | `NON_STANDARD_PROJECTION` | 443 | 23,086 | WIDE>20k | - |
| 58 | `GERMLINE_MAGE_731_EQTL` | `GERMLINE_GENOTYPES` | `curator-genomics-chem` | `NEW_CANDIDATE` | `mage_731_cis_eqtl_genotypes` | `NON_STANDARD_PROJECTION` | 719 | 23,086 | WIDE>20k | - |
| 59 | `ME1_CNS_EPIC_EXTERNAL` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `mnp2_pediatric_cns_epic_methylation` | `STANDARD_V2` | 1,084 | 898,918 | WIDE>20k | - |
| 60 | `ME1_CROSSNN_SEQ_GSE289246` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `crossnn_seq_methylation_gse289246` | `STANDARD_V2` | 139 | 428,799 | WIDE>20k | - |
| 61 | `ME1_EPIC_V2_FULL` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `cns_tumor_methylation_antwerp_epicv2_duplicate` | `STANDARD_V2` | 205 | 918,565 | WIDE>20k | `cns_tumor_methylation_antwerp_epicv2` |
| 62 | `ME1_GSE109379` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `cns_tumor_methylation_capper_val_gse109379` | `STANDARD_V2` | 1,104 | 42,383 | WIDE>20k | `cns_tumor_methylation_classification` |
| 63 | `ME1_GSE140686` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `sarcoma_methylation_classification` | `STANDARD_V2` | 1,505 | 408,768 | WIDE>20k | - |
| 64 | `ME1_GSE289137` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_charite_epic` | `STANDARD_V2` | 687 | 426,357 | WIDE>20k | - |
| 65 | `ME1_GSE325845` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_antwerp_epicv2` | `STANDARD_V2` | 205 | 918,565 | WIDE>20k | - |
| 66 | `ME1_GSE90496` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cns_tumor_methylation_classification` | `STANDARD_V2` | 2,801 | 428,799 | WIDE>20k | - |
| 67 | `ME1_HANNON_SCZ_GSE80417` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `hannon_schizophrenia_methylation_gse80417` | `STANDARD_V2` | 675 | 483,636 | WIDE>20k | `gse147221_schizophrenia_methylation` |
| 68 | `ME1_HANNON_SCZ_GSE84727` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `hannon_schizophrenia_methylation_gse84727` | `STANDARD_V2` | 847 | 485,577 | WIDE>20k | `gse147221_schizophrenia_methylation` |
| 69 | `ME1_HANNUM_GSE40279` | `ME1` | `curator-methyl-cfdna` | `EXISTS_IN_V0PT2` | `gse40279_methylation_age` | `STANDARD_V2` | 656 | 473,034 | WIDE>20k | - |
| 70 | `ME1_JOHANSSON_GSE87571` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `johansson_methylation_age_gse87571` | `STANDARD_V2` | 729 | 485,512 | WIDE>20k | `gse40279_methylation_age` |
| 71 | `ME1_LIU_RA_GSE42861` | `ME1` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `gse42861_rheumatoid_arthritis_methylation` | `STANDARD_V2` | 689 | 485,577 | WIDE>20k | - |
| 72 | `ME1_VENTHAM_IBD_GSE87648` | `ME1` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `ventham_ibd_methylation_gse87648` | `STANDARD_V2` | 379 | 460,398 | WIDE>20k | - |
| 73 | `ME2_DELFI_LIVER_2023` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `delfi_liver_cancer_cfdna_2023` | `STANDARD_V2` | 433 | 985 | - | - |
| 74 | `ME2_DELFI_LUCAS_2021` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `delfi_lucas_lung_cancer_cfdna_2021` | `STANDARD_V2` | 796 | 985 | - | - |
| 75 | `ME2_DELFI_OVARIAN_2024` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `delfi_ovarian_cancer_cfdna_2024` | `STANDARD_V2` | 589 | 985 | - | - |
| 76 | `ME2_GSE163846` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `aml_cfdna_5hmc_gse163846` | `STANDARD_V2` | 164 | 57,446 | WIDE>20k | - |
| 77 | `ME2_GSE186575` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `gi_cancer_cfdna_medip_gse186575` | `STANDARD_V2` | 98 | 58,288 | WIDE>20k, N<100 | - |
| 78 | `ME2_GSE202988` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `pancancer_cfdna_5hmc_gse202988` | `STANDARD_V2` | 524 | 28,760 | WIDE>20k | - |
| 79 | `ME2_GSE243474` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `gse243474_cfdna_medip_profiles` | `STANDARD_V2` | 301 | 30,970 | WIDE>20k | - |
| 80 | `ME2_GSE246110` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `gastric_cancer_cfdna_5hmc_gse246110` | `STANDARD_V2` | 100 | 19,100 | - | - |
| 81 | `ME2_GSE275598` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfmedip_plasma_cancer_detection` | `STANDARD_V2` | 93 | 756,217 | WIDE>20k, N<100 | - |
| 82 | `ME2_GSE89570` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfdna_5hmc_cancer_detection` | `STANDARD_V2` | 412 | 19,100 | - | - |
| 83 | `ME2_GSE97923` | `ME2` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfdna_targeted_methylation_gse97923` | `STANDARD_V2` | 773 | 888 | - | - |
| 84 | `ME2_GSE97932` | `ME2` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `cfdna_targeted_methylation_gse97923_duplicate` | `STANDARD_V2` | 654 | 888 | - | `cfdna_targeted_methylation_gse97923` |
| 85 | `MICROBIOME_CIRRHOSIS_QINN_2014` | `MICROBIOME` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `gut_microbiome_liver_cirrhosis` | `STANDARD_V2` | 237 | 1,081 | - | `gut_cirrhosis_metaml` |
| 86 | `MICROBIOME_CRC_FENGQ_2015` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_fengq_2015` | `STANDARD_V2` | 107 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 87 | `MICROBIOME_CRC_GUPTAA_2019` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_guptaa_2019` | `STANDARD_V2` | 60 | 1,081 | N<100 | `phlame_colorectal_cancer_metagenome` |
| 88 | `MICROBIOME_CRC_METACYC_PATHWAYS` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_metacyc_pathways` | `STANDARD_V2` | 1,340 | 549 | - | `phlame_colorectal_cancer_metagenome` |
| 89 | `MICROBIOME_CRC_THOMASAM_2018A` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_thomasam_2018a` | `STANDARD_V2` | 53 | 1,081 | N<100 | `phlame_colorectal_cancer_metagenome` |
| 90 | `MICROBIOME_CRC_THOMASAM_2018B` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_thomasam_2018b` | `STANDARD_V2` | 60 | 1,081 | N<100 | `phlame_colorectal_cancer_metagenome` |
| 91 | `MICROBIOME_CRC_THOMASAM_2019C` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_thomasam_2019c` | `STANDARD_V2` | 80 | 1,081 | N<100 | `phlame_colorectal_cancer_metagenome` |
| 92 | `MICROBIOME_CRC_VOGTMANNE_2016` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_vogtmanne_2016` | `STANDARD_V2` | 104 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 93 | `MICROBIOME_CRC_WIRBELJ_2018` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_wirbelj_2018` | `STANDARD_V2` | 125 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 94 | `MICROBIOME_CRC_YACHIDAS_2019` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_yachidas_2019` | `STANDARD_V2` | 509 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 95 | `MICROBIOME_CRC_YUJ_2015` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_yuj_2015` | `STANDARD_V2` | 128 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 96 | `MICROBIOME_CRC_ZELLERG_2014` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_crc_zellerg_2014` | `STANDARD_V2` | 114 | 1,081 | - | `phlame_colorectal_cancer_metagenome` |
| 97 | `MICROBIOME_IBD_HMP2_2019` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_ibd_hmp2_2019` | `STANDARD_V2` | 130 | 1,081 | - | - |
| 98 | `MICROBIOME_IBD_NIELSENHB_2014` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_ibd_nielsenhb_2014` | `STANDARD_V2` | 318 | 1,081 | - | - |
| 99 | `MICROBIOME_T2D_KARLSSONFH_2013` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_t2d_karlssonfh_2013` | `STANDARD_V2` | 96 | 1,081 | N<100 | - |
| 100 | `MICROBIOME_T2D_QINJ_2012` | `MICROBIOME` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `microbiome_t2d_qinj_2012` | `STANDARD_V2` | 344 | 1,081 | - | - |
| 101 | `MO1_BEATAML_OHSU` | `MO1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `beataml_ohsu_survival_multiomics` | `FIXED_HORIZON_BINARY` | 541 | 22,875 | WIDE>20k | `beataml2_ex_vivo_drug_response` |
| 102 | `MO1_CGGA_GLIOMA` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `cgga_glioma_rnaseq` | `FIXED_HORIZON_BINARY` | 1,018 | 23,279 | WIDE>20k | - |
| 103 | `MO1_METABRIC_CBIOPORTAL` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `metabric_breast_cancer_clinical` | `FIXED_HORIZON_BINARY` | 1,980 | 20,407 | WIDE>20k | - |
| 104 | `MO1_SCANB_BREAST_GSE96058` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `scan_b_breast_cancer_gse96058` | `FIXED_HORIZON_BINARY` | 3,273 | 30,877 | WIDE>20k | - |
| 105 | `MO1_TARGET_GDC_PEDIATRIC` | `MO1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `target_gdc_pediatric_survival_multiomics` | `FIXED_HORIZON_BINARY` | 4,502 | 13 | - | `target_pediatric_relapse_transcriptome` |
| 106 | `MO1_TCGA_ATAC_AWG` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `tcga_atac_seq_tumours` | `STANDARD_V2` | 403 | 562,709 | WIDE>20k | - |
| 107 | `MO1_TCGA_GDC_CDR` | `MO1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `tcga_multiomics_pfi_survival` | `FIXED_HORIZON_BINARY` | 11,160 | 27 | - | - |
| 108 | `PARKED_CFCHIP_GSE243474` | `PARKED_CFCHIP` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `gse243474_plasma_cfchip_profiles` | `STANDARD_V2` | 966 | 30,970 | WIDE>20k | `gse243474_cfdna_medip_profiles` |
| 109 | `PARKED_CFCHIP_ZENODO_13766909` | `PARKED_CFCHIP` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `cfchip_sclc_subtyping` | `STANDARD_V2` | 441 | 25,075 | WIDE>20k | - |
| 110 | `PARKED_DRUG_CTRP_V2` | `PARKED_DRUG_RESPONSE` | `curator-genomics-chem` | `NEW_CANDIDATE` | `ctrp_v2_cell_line_drug_response` | `STANDARD_V2` | 144,010 | 483 | - | `cell_model_passports_creammist_ic50` |
| 111 | `PARKED_DRUG_PRISM_PRIMARY_LFC` | `PARKED_DRUG_RESPONSE` | `curator-genomics-chem` | `NEW_CANDIDATE` | `prism_repurposing_primary_screen_lfc` | `STANDARD_V2` | 110,226 | 483 | - | `prism_repurposing_drug_sensitivity` |
| 112 | `PARKED_DRUG_PRISM_SECONDARY_AUC` | `PARKED_DRUG_RESPONSE` | `curator-genomics-chem` | `EXISTS_RECORD_ONLY` | `prism_repurposing_drug_sensitivity` | `STANDARD_V2` | 98,552 | 483 | - | - |
| 113 | `PARKED_SPLICING_AMLCG_GSE146173` | `PARKED_SPLICING_PSI` | `curator-methyl-cfdna` | `NEW_CANDIDATE` | `amlcg_splicing_psi_gse146173` | `NON_STANDARD_PROJECTION` | 240 | 80,984 | WIDE>20k | - |
| 114 | `PARKED_SPLICING_TCGA_PANCAN_2018` | `PARKED_SPLICING_PSI` | `curator-methyl-cfdna` | `EXISTS_RECORD_ONLY` | `tcga_splicing_psi` | `NON_STANDARD_PROJECTION` | 8,616 | 55,000 | WIDE>20k | - |
| 115 | `PR1_DEMICHEV_2022_COVID_ICU_MS` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `demichev_2022_covid_icu_proteomics` | `STANDARD_V2` | 148 | 318 | - | - |
| 116 | `PR1_FILBIN_2021_MGH_OLINK` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `filbin_2021_mgh_covid_olink` | `STANDARD_V2` | 383 | 1,429 | - | - |
| 117 | `PR1_GSE136435_PSORIASIS_OLINK` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `kim_psoriasis_olink_gse136435` | `STANDARD_V2` | 267 | 183 | - | - |
| 118 | `PR1_GSE178399_SINAI_COVID_OLINK` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `sinai_covid_olink_gse178399` | `STANDARD_V2` | 288 | 92 | - | - |
| 119 | `PR1_GSE225349_COVID_AKI_SOMASCAN` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `covid_aki_somascan_gse225349` | `STANDARD_V2` | 571 | 4,694 | - | - |
| 120 | `PR1_GSE308560_GLOMERULAR_OLINK_HT` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `glomerular_kidney_olink_gse308560` | `STANDARD_V2` | 232 | 5,414 | - | - |
| 121 | `PR1_GSE318618_SLE_OLINK` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `sle_plasma_olink_gse318618` | `STANDARD_V2` | 804 | 2,941 | - | - |
| 122 | `PR1_HTP_TRISOME_OLINK_HT` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `htp_trisome_down_syndrome_olink` | `STANDARD_V2` | 935 | 5,401 | - | - |
| 123 | `PR1_ZENODO_20342569_SLE_SOMASCAN` | `PR1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `sle_plasma_somascan_zenodo20342569` | `STANDARD_V2` | 346 | 7,288 | - | - |
| 124 | `PR2_CCLE_DEPMAP_TMT` | `PR2` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `ccle_depmap_tmt_proteogenomics` | `NON_STANDARD_PROJECTION` | 373 | 57,783 | WIDE>20k | - |
| 125 | `PR2_CPTAC_PBTA_PEDIATRIC_BRAIN` | `PR2` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `cptac_pbta_pediatric_brain_proteogenomics` | `NON_STANDARD_PROJECTION` | 196 | 87,542 | WIDE>20k | `cptac_protein_phosphosite_from_rna` |
| 126 | `PR2_CPTAC_PDC_GDC` | `PR2` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `cptac_protein_phosphosite_from_rna` | `NON_STANDARD_PROJECTION` | 1,028 | 121,272 | WIDE>20k | - |
| 127 | `PR2_CPTAC_SKCM_DISCOVERY` | `PR2` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `cptac_skcm_melanoma_proteogenomics` | `NON_STANDARD_PROJECTION` | 163 | 48,297 | WIDE>20k | `cptac_protein_phosphosite_from_rna` |
| 128 | `PR2_PROCAN_DEPMAPSANGER_DIA` | `PR2` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `procan_depmapsanger_dia_proteogenomics` | `NON_STANDARD_PROJECTION` | 940 | 57,783 | WIDE>20k | - |
| 129 | `R1_BRAUN_2020_RCC` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `braun_2020_rcc_nivolumab_response` | `STANDARD_V2` | 172 | 43,790 | WIDE>20k | `cri_iatlas_checkpoint_inhibitor` |
| 130 | `R1_GIDE_2019_PRJEB23709` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gide_melanoma_checkpoint_response` | `STANDARD_V2` | 41 | 23,765 | WIDE>20k, N<100 | - |
| 131 | `R1_GSE126044` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `cho_nsclc_antipd1_gse126044` | `STANDARD_V2` | 16 | 18,667 | N<100 | - |
| 132 | `R1_GSE135222` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `jung_nsclc_icb_gse135222` | `STANDARD_V2` | 27 | 34,041 | WIDE>20k, N<100 | - |
| 133 | `R1_GSE162137` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `phillips_ctcl_pembrolizumab_gse162137` | `STANDARD_V2` | 14 | 56,657 | WIDE>20k, N<100 | - |
| 134 | `R1_GSE165252` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `van_den_ende_eac_atezolizumab_gse165252` | `STANDARD_V2` | 32 | 35,406 | WIDE>20k, N<100 | - |
| 135 | `R1_GSE176307` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `rose_urothelial_icb_gse176307` | `STANDARD_V2` | 87 | 58,259 | WIDE>20k, N<100 | - |
| 136 | `R1_GSE78220` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gse78220_melanoma_antipd1_response` | `STANDARD_V2` | 26 | 25,192 | WIDE>20k, N<100 | - |
| 137 | `R1_GSE91061` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `gse91061_melanoma_nivolumab_response` | `STANDARD_V2` | 49 | 22,065 | WIDE>20k, N<100 | - |
| 138 | `R1_GSE93157` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `prat_pancancer_nanostring_icb_gse93157` | `STANDARD_V2` | 65 | 765 | N<100 | - |
| 139 | `R1_IMMOTION150_RCC` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `immotion150_rcc_atezolizumab_response` | `STANDARD_V2` | 165 | 59,368 | WIDE>20k | - |
| 140 | `R1_IMVIGOR210` | `R1` | `curator-rna-proteomics` | `EXISTS_RECORD_ONLY` | `imvigor210_checkpoint_response` | `STANDARD_V2` | 298 | 31,099 | WIDE>20k | - |
| 141 | `R1_KIM_2018_GASTRIC` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `kim_2018_gastric_pembrolizumab_prjeb25780` | `STANDARD_V2` | 45 | 36,668 | WIDE>20k, N<100 | - |
| 142 | `R1_PRINCE_2022_PAAD` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `prince_2022_paad_icb_response` | `STANDARD_V2` | 40 | 59,368 | WIDE>20k, N<100 | `cri_iatlas_checkpoint_inhibitor` |
| 143 | `R1_SNYDER_2017_BLCA` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `snyder_2017_urothelial_atezolizumab` | `STANDARD_V2` | 21 | 24,659 | WIDE>20k, N<100 | - |
| 144 | `R1_SU2C_MARK_NSCLC_2023` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `su2c_mark_nsclc_icb_2023` | `STANDARD_V2` | 136 | 56,165 | WIDE>20k | - |
| 145 | `R1_VAN_ALLEN_2015_MELANOMA` | `R1` | `curator-rna-proteomics` | `NEW_CANDIDATE` | `van_allen_2015_melanoma_ipilimumab` | `STANDARD_V2` | 41 | 34,041 | WIDE>20k, N<100 | `cri_iatlas_checkpoint_inhibitor` |
| 146 | `SC1_ANDERSON_2023_BRAIN_MULTIOME` | `SC1` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `anderson_2023_brain_multiome_gse214979` | `NON_STANDARD_PROJECTION` | 105,332 | 187,215 | WIDE>20k | - |
| 147 | `SC1_GSE194122_CITE` | `SC1` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `neurips2021_bmmc_modality_prediction` | `NON_STANDARD_PROJECTION` | 90,261 | 14,087 | - | - |
| 148 | `SC1_HAO_2021_PBMC_CITE` | `SC1` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `hao_2021_pbmc_cite_gse164378` | `NON_STANDARD_PROJECTION` | 161,764 | 20,957 | WIDE>20k | - |
| 149 | `SC1_NIAID_FLU_PBMC_CITE` | `SC1` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `niaid_flu_pbmc_cite_zenodo10546916` | `NON_STANDARD_PROJECTION` | 142,243 | 19,820 | - | - |
| 150 | `SC1_OPENPROBLEMS_BMMC_MULTIOME` | `SC1` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `neurips2021_bmmc_multiome_atac_gex` | `NON_STANDARD_PROJECTION` | 69,249 | 129,921 | WIDE>20k | `neurips2021_bmmc_modality_prediction` |
| 151 | `SC2_AML_SCATLAS` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `aml_scatlas_donor_pseudobulk` | `STANDARD_V2` | 207 | 21,602 | WIDE>20k | - |
| 152 | `SC2_COMBAT_COVID19` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `combat_covid_donor_level_scrna` | `STANDARD_V2` | 124 | 37,702 | WIDE>20k | - |
| 153 | `SC2_HCA_KIDNEY_ATLAS` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `hca_kidney_atlas_donor_pseudobulk` | `STANDARD_V2` | 133 | 35,531 | WIDE>20k | - |
| 154 | `SC2_ILD_LUNG_ATLAS` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `natri_2024_ild_lung_donor_pseudobulk` | `STANDARD_V2` | 119 | 31,465 | WIDE>20k | - |
| 155 | `SC2_LBCL_LYMPHOMA_ATLAS` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `lbcl_lymphomap_donor_pseudobulk` | `STANDARD_V2` | 227 | 35,198 | WIDE>20k | - |
| 156 | `SC2_ONEK1K_PBMC` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `onek1k_pbmc_donor_age_pseudobulk` | `STANDARD_V2` | 981 | 35,557 | WIDE>20k | - |
| 157 | `SC2_PEREZ_2022_SLE` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `perez_sle_donor_level_scrna` | `STANDARD_V2` | 261 | 30,183 | WIDE>20k | - |
| 158 | `SC2_PSYCHAD_BRAIN_ATLAS` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `psychad_brain_atlas_donor_pseudobulk` | `STANDARD_V2` | 1,494 | 34,201 | WIDE>20k | - |
| 159 | `SC2_REN_2021_COVID_PBMC` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `ren_covid_pbmc_atlas_gse158055` | `STANDARD_V2` | 151 | 27,953 | WIDE>20k | - |
| 160 | `SC2_STEPHENSON_2021` | `SC2` | `curator-sc-microbiome` | `EXISTS_RECORD_ONLY` | `stephenson_covid_donor_level_scrna` | `STANDARD_V2` | 120 | 24,291 | WIDE>20k | - |
| 161 | `SC2_YOSHIDA_2022_COVID` | `SC2` | `curator-sc-microbiome` | `NEW_CANDIDATE` | `yoshida_2022_covid_donor_pseudobulk` | `STANDARD_V2` | 64 | 32,373 | WIDE>20k, N<100 | - |
| 162 | `SEQ_CLINVAR_MISSENSE_PATHOGENICITY` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `clinvar_missense_variant_pathogenicity` | `STANDARD_V2` | 55,086 | 120 | - | `clinvar_coding_variant_pathogenicity`, `clinvar_variant_reclassification` |
| 163 | `SEQ_CLINVAR_NONCODING_REGULATORY` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `clinvar_noncoding_regulatory_variants` | `STANDARD_V2` | 55,176 | 49 | - | `clinvar_variant_reclassification` |
| 164 | `SEQ_MAVEDB_HUMAN_MULTIASSAY` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `mavedb_human_multiassay_variants` | `STANDARD_V2` | 52,943 | 153 | - | - |
| 165 | `SEQ_PROTEINGYM_CLINICAL_DMS` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `proteingym_v13_clinical_substitutions_dms` | `STANDARD_V2` | 102,057 | 153 | - | - |
| 166 | `SEQ_PROTEINGYM_INDELS_DMS` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `proteingym_v13_indels_dms` | `STANDARD_V2` | 32,447 | 75 | - | - |
| 167 | `SEQ_SPLICE_JUNCTION_BENCHMARK` | `SEQ_VARIANTS` | `curator-genomics-chem` | `NEW_CANDIDATE` | `altssdb_human_splice_junctions` | `STANDARD_V2` | 11,090 | 155 | - | `splice` |
| 168 | `SEQ_SPLICE_UCI_TABARENA` | `SEQ_VARIANTS` | `curator-genomics-chem` | `EXISTS_IN_V0PT2` | `splice` | `STANDARD_V2` | 3,190 | 272 | - | - |
