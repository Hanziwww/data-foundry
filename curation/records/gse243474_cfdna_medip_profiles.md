---
unique_name: gse243474_cfdna_medip_profiles
name: MeDIP / cfChIP profiles (GSE243474)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: Other
year: '2023'
collection_period: Unknown
domain: medical & healthcare
original_data_state: Other
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE243474
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages and papers (and, where the block says so, a preview of the files), NOT from building the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 2: plasma epigenomic profiles (cfChIP of histone marks, cfMeDIP, low-pass WGS) of 433 people with one of 15 cancers or none, labelled by cancer type; a real liquid-biopsy subtyping task, but published as per-sample read BED files, so the feature table would be ours.
- Source: GEO GSE243474 "Clinical subtyping of cancer from plasma based on comprehensive epigenomic profiling" (public 2023-09-21; PubMed 37865722, 40634667, 41509217; Baca et al. 2023 and follow-ups): "we measured 1,268 epigenomic profiles in plasma from 433 individuals with one of 15 cancers"; "966 ChIP-seq Samples, 301 MeDIP-seq Samples, 272 LPWGS Samples". Series matrix (previewed): 1,539 GSM samples, `cell type` (Prostate 354, NSCLC 203, Breast 140, Healthy 135, Colorectal 132, Hepatocellular 78, Merkel cell 76, SCLC 72, NEPC 69, Ovarian 68, Thymic 51, Esophageal 42, Glioma 40, Renal 31, Melanoma 21, post_BMT 19, Small cell bladder 8) and `chip antibody` (H3K4me3 578, H3K27ac 309, MeDIP 301, LPWGS 272, PanH3ac 79). Supplementary: 2,803 BED files (fragments and peaks), 121 GB in total; "missing raw files are due to patient privacy concerns".
- Use case: an oncologist subtypes a cancer from a blood draw where a biopsy is hard (NEPC vs prostate adenocarcinoma, SCLC vs NSCLC), as the GEO summary states the aim ("to inform clinical decisions in cancer care"). Fit direct for the subtyping pairs, approximate for 15-way cancer type; collection: patients and controls sampled over years, no dates; several profiles (marks, replicates) per person; type Clinical Study.
- Split: leaf L-FORCED.groups (Grouped · `ForcedGroupedFromTemporal`, by individual) because later patients are the use case [CLI.meets], no date per row [CLI.dated], no order [ORDER.order]; open: the individual key across the sample titles (e.g. `advPC_18_JS8584_S123` and `advPC_18_JS8585_S96`), and which assay to take (MeDIP alone: 301 profiles).
- Siblings and duplicates: `cfmedip_plasma_cancer_detection` (GSE275598, 93 samples) and `cfchip_sclc_subtyping` (Zenodo 13766909, Friedman lab, 442 samples) are related tasks from other groups (PROV-7); `cfdna_targeted_methylation_gse97923`, `cfdna_5hmc_cancer_detection` are other cfDNA tasks. No duplicate.
- Better data: none found (quick look: the cfChIP Zenodo record has gene counts for 442 samples, a different lab and assay).
- Papers and pages: Baca et al. 2023 (PMID 37865722) and the two follow-ups on the GEO page (not read).
- Metric: not checked (the papers not read); fallback until then.
- Risks for /add-dataset: features to build by binning fragment BEDs (our processing choices: `Needs extensive data wrangling`); controls (Healthy, post_BMT) and cancers may come from different collections (`Selection Bias`, LEAK-13); several profiles per person (LEAK-17); classes of 8 to 21 samples per assay (TP-5).
- Priority: gap + (multiclass is thin), use case 0 (approximate for the type task), source + (GEO, papers), shape 0 (301 to 966 profiles per assay, a table to build), risk - (features to build); a score of 2.

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- MeDIP / cfChIP profiles (GSE243474): ME2 (and parked cfChIP task): cancer type from 301 MeDIP profiles (1,539 profiles in the series overall per the parked list); access: open (GEO); the paper's use: Proposal only, no experiments: candidate set for ME2 and the parked plasma histone task; remarks: Counts per region; check which sub-assays carry labels.

**BioGAPs Audit Note (AI, 2026-12-29):** Reconciled with BioGAPs module `ME2_GSE243474` (`301 x 30,970` pre-binned plasma MeDIP-seq profiles, float32, `0.061 GiB`, `0.00%` NaN, `1,133` zero-variance cols droppable under `CLEAN-5`, SHA-256 `c70e40f49cb6...`). Resolves upstream `Needs extensive data wrangling` barrier by shipping canonical binned genomic profiles from the 301 MeDIP BED files, while the 966 cfChIP-seq profiles from the same `GSE243474` super-series live in separate record `gse243474_plasma_cfchip_profiles` (`PARKED_CFCHIP_GSE243474`, distinct assay under `PROV-7`, with **`82` overlapping donor-roots** across the two assays such as `AMP11`, `BC287` — never mix across train/test!). **Wrinkles confirmed:** (1) **Repeat draws (`Entities: Recur`, `LEAK-17`, `SPLIT-24`)**: `301` rows span `281` unique donors (`248` cancer / `33` non-cancer, `15` repeat-draw donors) -> MUST group by `patient_id`. (2) **Severe `Selection Bias` (`BIO-CC`)**: `88.7%` cancer prevalence (`267` cancer across 15 types vs `34` healthy rows / `33` healthy donors, ~11 controls/fold in 3-fold CV; binary `cancer_status` is strongly preferred over 16-way `tissue_of_origin` due to `TP-5`/`TP-8` small cancer subtypes). (3) Custom BED binning provenance (`Needs extensive data wrangling`) and `BIO-WIDE` (`30,970` cols).

## Review

**Outcome:** added. Built `datasets/_dev/biogaps/gse243474_cfdna_medip_profiles/dataset.py` (301 plasma MeDIP-seq profiles across 281 unique donors x 29,837 non-constant genomic bins, grouped on `patient_id`); the AI recommends keeping at 2nd Tier due to 88.7% prevalence and custom BED binning.

**Main points:** Confirm binary cancer detection and custom genomic-bin provenance?

**Record judgment:** valid 2nd Tier candidate. Donor grouping blocks 15 repeat-draw patients cleanly and achieves strong multi-family signal (Stage B ROC-AUC 0.965 linear, 0.971 LightGBM vs 0.48–0.66 shuffled).

**Issues for the curator:**

1. **Keep binary cancer detection over pre-binned BED profiles at 2nd Tier?**

   * **Problem:**
     - The raw GEO deposit ships per-sample fragment BED files rather than a fixed author matrix, so the 29,837 genomic bins reflect BioGAPs preprocessing choices[^1].
     - Cancer prevalence is 88.7% (248 advanced-cancer donors across 15 types vs 33 healthy donors, ~11 healthy donors per test fold), and 82 donor-roots overlap with `gse243474_plasma_cfchip_profiles`[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep binary MeDIP-seq task grouped by `patient_id` (implemented) | ships 301 profiles / 281 donors with zero-variance bins dropped | resolves raw BED wrangling; ~11 healthy donors per fold; clean repeat-donor blocking | 88.7% case-control enrichment; custom BED binning |
     | B | Target 16-way `tissue_of_origin` | predicts individual cancer type | tests cancer subtyping | several cancer types have <10 donors, failing minimum test-fold counts |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **PROV-12** / `Needs extensive data wrangling`: custom binning from BED files is disclosed as an upstream representation choice.
   [^2]: **BIO-TP5** / **PROV-7**: `N_min = 33 >= 15` donors clears Tier 1; MeDIP-seq and cfChIP-seq are distinct molecular assays over overlapping donors.
