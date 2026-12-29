---
unique_name: procan_depmapsanger_dia_proteogenomics
name: Goncalves 2022 ProCan-DepMapSanger 940-cell-line SWATH/DIA-MS proteome from RNA/CNA
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- Multi-target
- Many features
- 2nd Tier / Scientific Discovery
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1016/j.ccell.2022.06.010
- https://figshare.com/articles/dataset/19345397
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: largest pan-cancer cell-line proteogenomics cohort (N=940 unique cell lines across 28 lineages; RNA 19,193 + CNA 38,590 -> 8,497 DIA-MS proteins with 38.7% natural missingness, zero global z-scoring), matching `cptac_protein_phosphosite_from_rna` (`NON_STANDARD_PROJECTION`, `BIO-MULTI`), with 242 cell lines missing the entire RNA block and 301 cell lines overlapping CCLE TMT.
- Source: Gonçalves et al., "Pan-cancer proteomic map of 949 human cell lines", *Cancer Cell* 40(8):835-849 (2022, DOI 10.1016/j.ccell.2022.06.010); Figshare `19345397` (CC-BY-4.0) paired with DepMap 24Q4 RNA/CNA. BioGAPs `PR2_PROCAN_DEPMAPSANGER_DIA` as audited: 940 unique cell lines / `patient_id`s across 28 tissue lineages × 3 blocks (`pr2_procan_rna.parquet` 19,193 genes [698 non-null, **242 missing entire RNA block** `has_rna=False`], `pr2_procan_cna.parquet` 38,590 genes [939 non-null], `pr2_procan_proteome.parquet` 8,497 DIA-MS proteins [38.72% NaN]). Zero global z-score leak (`frac_z_like=0.0`).
- Use case: cross-modality protein abundance prediction (and actionable drug-target protein imputation such as `EGFR`/`ERBB2`/`VIM`) from RNA/CNA across diverse cancer lineages; fit approximate (immortalized cancer cell lines; `2nd Tier / Scientific Discovery`, `BIO-MULTI`). Collection: closed Sanger/ProCan cell-line panel (`Samples: No Time Dimension`, 1 row/patient); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` (Grouped · `UnseenGroup` by `cohort` 28 tissue lineages) because imputation must generalize across tumor lineages (`[EXP.meets]` a kind/family, `[EXP.kind-key]` yes); open: **301 cell lines overlap `ccle_depmap_tmt_proteogenomics`** (`PROV-4`).
- Siblings and duplicates: `ccle_depmap_tmt_proteogenomics` (301 shared cell lines on TMT10-MS3 vs DIA-MS; distinct assay platform, PROV-4/PROV-7), `cptac_protein_phosphosite_from_rna`, `cell_model_passports_creammist_ic50`. External collections: BioGAPs (`PR2_PROCAN_DEPMAPSANGER_DIA`), Figshare.
- Better data: found as larger cell-line sibling for `ccle_depmap_tmt_proteogenomics` (940 vs 373 lines); `cptac_protein_phosphosite_from_rna` is the clinical primary-tumor counterpart (N=1,028).
- Papers and pages: Gonçalves et al. 2022 *Cancer Cell* (demonstrates proteomic drug-sensitivity biomarkers and protein-mRNA buffering across 949 cell lines).
- Metric: paper evaluates per-protein Pearson correlation (`MET-1`, `MET-5`); for a single-target abundance projection, fallback `rmse` (`MET-8`); inputs none.
- Risks for /add-dataset: (1) **Non-standard 8,497-target cross-modality task (`BIO-MULTI`)** -> document complete spec separately for Stage 2 plus optional clearly labeled single-target projection; (2) **Block missingness**: 242/940 lines have `has_rna=False` (all 19,193 RNA columns NaN) and 1 line lacks CNA -> drop `has_rna`/`has_cna`/`n_*_non_null` flags from `X`, and for RNA-based single-target projection either retain `has_rna=True` (n=698) or keep block-missing NaNs with CNA (`CLEAN-22`); (3) **301-line overlap with CCLE TMT** (`PROV-4`); (4) `BIO-WIDE` memory protocol for 57,783 features. Open CC-BY-4.0 Figshare download.
- Priority: gap 0, use case 0 (scientific discovery / cell-line imputation), source + (*Cancer Cell* + CC-BY-4.0 Figshare), shape + (N=940 cell lines across 28 lineages, zero z-score leak), risk - (non-standard 8,497-target output, 242 missing RNA blocks, 301-line overlap with CCLE).

## Review

**Outcome:** added. Clearly labeled single-target oncology biomarker projection (`VIM`/Vimentin DIA-MS protein abundance from primary RNA-seq, N=696 across 27 cancer lineages); full 8,497-protein task documented separately.

**Main points:** Confirm shipping the single-target `VIM` cross-lineage projection and noting the 301-cell-line overlap with CCLE TMT.

**Record judgment:** valid single-target cross-modality projection. Stage-A scan confirmed zero z-scoring and verified cognate `rna_VIM_7431` biological association (r=0.908); Stage-B probes confirmed massive cross-lineage signal (LightGBM RMSE 1.839 vs 4.001 shuffled; Linear 2.263 vs 4.818).

**Issues for the curator:**

1. **Ship the single-target `VIM` projection alongside sibling `ccle_depmap_tmt_proteogenomics` (301 overlapping cell lines)?**

   * **Problem:**
     - ProCan-DepMapSanger DIA shares 301 cancer cell lines with CCLE TMT (different mass-spectrometry technology: SWATH/DIA vs TMT10-MS3), and 242 of 940 lines lack RNA-seq[^1].
     - Projecting onto EMT biomarker `VIM` (0.3% missing among RNA-profiled lines) provides a distinct biological target from CCLE's `ERBB2` projection while holding out 27 complete cancer lineages.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship `VIM` DIA-MS projection (implemented) | N=696 x 19,184 RNA features grouped by 27 lineages | strong cross-lineage signal (RMSE 1.839 vs 4.001 shuffled); distinct MS platform and target from CCLE | shares 301 cell-line identities with CCLE TMT (documented) |
     | B | Keep only one cell-line proteogenomics dataset | retires either ProCan DIA or CCLE TMT | eliminates cell-line overlap across the collection | loses DIA vs TMT platform comparison |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **PROV-4** (Must): overlapping sample identities across sibling datasets (301 cell lines between ProCan DIA and CCLE TMT) are disclosed explicitly.

## Reference

@article{goncalves2022procan,
  title={Pan-cancer proteomic map of 949 human cell lines},
  author={Gon{\c{c}}alves, Emanuel and Poulos, Rebecca C and Cai, Zhaoxiang and Barthorpe, Syd and Manda, Srikanth S and Lucas, Natasha and Beck, Alexandra and Bucio-Noble, Daniel and Dausmann, Michael and Hall, Caitlin and others},
  journal={Cancer Cell},
  volume={40},
  number={8},
  pages={835--849},
  year={2022},
  doi={10.1016/j.ccell.2022.06.010}
}
