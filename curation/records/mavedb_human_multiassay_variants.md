---
unique_name: mavedb_human_multiassay_variants
name: MaveDB Human Clinical Multi-Assay Variant Effect Panel (15 Experimental DMS Score Sets)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Expanding Science Catalogue
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2019'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1186/s13059-019-1845-6
- https://doi.org/10.1186/s13059-025-03476-y
- https://api.mavedb.org/api/v1/score-sets/
- https://www.mavedb.org/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 52,943 experimental deep mutational scanning (DMS) variant scores across 15 human clinical genes from MaveDB, downgraded to 2nd Tier because raw `mave_score` spans arbitrary incompatible assay scales (`MAPK1` mean `+6.32` vs `MSH2` `-2.77`, requiring `MET-18` within-assay ranking), overlaps ProteinGym v1.3, and faces an open `SEL-12` sequence-model check.
- Source: MaveDB REST API v1 (Esposito et al., Genome Biology 20:223, 2019, doi 10.1186/s13059-019-1845-6; Rubin et al., Genome Biology 26:13, 2025, doi 10.1186/s13059-025-03476-y; CC0 / CC BY 4.0); BioGAPs `SEQ_MAVEDB_HUMAN_MULTIASSAY` (`52,943` variants × `153` physicochemical/window/protein-composition features + `9` metadata cols, target `mave_score` in `[-7.305, 15.265]`, **`15` unique human clinical genes/URNs** [ASPA, BRCA1, CALM1, CBS, CYP2C9, GCK, LDLR, MAPK1, MSH2, NUDT15, PRKN, PTEN, TPMT, UBE2I, VKORC1; note BioGAPs title states 16, parquet holds 15], `0%` NaN, `0` zero-var).
- Use case: predict functional effects of unmeasured missense variants in human clinical genes to aid VUS interpretation (matching `atm_missense_function_scores` across 15 genes); fit approximate (heterogeneous experimental assay scales across genes; no MSA/pLM inputs). Collection `Samples: No Time Dimension`, `Entities: Recur` (`3,297` `gene_pos_key` positions across `15` genes); type `Expanding Science Catalogue` (SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (group by `gene_symbol` [`15` gene groups] so protein-constant features cannot fingerprint assay identity; open: whether `15` genes gives noisy fold variance vs within-protein position-blocked `gene_pos_key` [`3,297` groups] for filling unmeasured sites of assayed genes).
- Siblings and duplicates: **partial `PROV-6` overlap** with `proteingym_v13_clinical_substitutions_dms` (shares human DMS assays for BRCA1, CALM1, MSH2, PTEN, TPMT, UBE2I, VKORC1) and `brca1_variant_effect_evo2` (`No`, SEL-12 on Findlay BRCA1 alone); `atm_missense_function_scores` (`TBD -> Yes`) is a single-gene ATM screen with 16 predictor scores. External collections: BioGAPs (`SEQ_MAVEDB_HUMAN_MULTIASSAY`).
- Better data: `proteingym_v13_clinical_substitutions_dms` covers 36 human clinical DMS assays (`102,057` variants) and includes standardized `dms_score_bin`.
- Papers and pages: Esposito et al. 2019 & Rubin et al. 2025 (Genome Biology); Notin et al. 2023 (NeurIPS).
- Metric: **`mean_group_pearsonr` on `gene_symbol` (`MET-18`!, citing `protein_model_quality_rf_pcp` & `huesken_sirna_efficacy`)** — raw `mave_score` units differ drastically across the 15 assays (`MAPK1` mean `+6.32`, SD `2.17` vs `MSH2` mean `-2.77`, SD `2.06` vs `VKORC1` mean `+0.67`, SD `0.35`), so pooled RMSE is dominated by arbitrary between-assay offsets that an actor ranking variants within one gene never decides between! Inputs: `gene_symbol` scoring column (`MET-2`/`MET-18`).
- Risks for /add-dataset: (1) **CRITICAL Cross-Assay Target Scale Chaos (`MET-18`)**: pooled RMSE on raw `mave_score` under gene-grouped CV measures unpredictable assay-unit offsets, while under non-gene splits the 27 protein-constant features (`prot_seq_len`, `prot_aa_frac_*`, `prot_mean_mw`) act as a 15-gene ID lookup memorizing each assay's mean! Must use `Grouping(column='gene_symbol')` + `mean_group_pearsonr` (and audit `prot_*` features in `probe leak`/`probe group`); (2) **Open `SEL-12` sequence-model check** (Findlay BRCA1 retired `brca1_variant_effect_evo2` because zero-shot Evo 2 beat tabular features); (3) BioGAPs metadata typo: title says '16' score sets vs `15` unique URNs in parquet; (4) `PROV-6` overlap with ProteinGym v1.3; CC0 / CC BY 4.0.
- Priority: gap 0, use case + (experimental DMS variant effect ranking), source + (MaveDB CC0/CC BY 4.0), shape + (52,943 variants, 153 features), risk - (incompatible assay scales, overlap with ProteinGym, open SEL-12 pLM check) -> 2nd Tier priority 2.

## Review

**Outcome:** added. Built a 52,943-variant, 111-feature (`9` categorical, `102` numeric) regression benchmark grouped on 15 human clinical DMS genes using within-gene `mean_group_pearsonr` to cancel 78.0% cross-assay scale variance (LightGBM +0.173, RF +0.168, linear +0.162 vs dummy 0.000 on 100% of splits); the AI recommends keeping in `2nd Tier` pending curator decisions on pooled-scale training noise, ProteinGym overlap, and protein-language-model modality.

**Main points:** Confirm keeping raw `mave_score` under `mean_group_pearsonr` despite negative generic pooled R^2 (issue 1), and decide portfolio overlap with `proteingym_v13_clinical_substitutions_dms` plus sequence-modality status (issue 2)?

**Record judgment:** valid `TBD -> 2nd Tier`.

**Issues for the curator:**

1. **Keep raw `mave_score` under `mean_group_pearsonr` despite catastrophic pooled R^2 on unseen genes?**

   * **Problem:**
     - The 15 MaveDB score sets use incompatible experimental scales (`MAPK1` mean +6.32 vs `MSH2` mean -2.77), placing 78.0% of total target variance between genes[^1].
     - Generic pooled R^2 in `probe task` and `probe group` fails catastrophically under gene blocking (LightGBM R^2 -12.27, IID gap +13.15), triggering `no_signal` and `unstable` flags even though `mean_group_pearsonr` beats dummy on 100% of splits[^1][^2].
     - Dropping the 27 protein-constant `prot_*` features actually lowers untuned LightGBM `mean_group_pearsonr` from +0.153 to +0.066 because squared-error trees need `prot_*` to absorb between-gene offsets during training.
   * **Experiments:** Official gene-grouped probes (15 genes, 5 unseen genes/fold, 0.0% cross-fold copies) contrast pooled R^2 against the declared within-gene ranking metric:

     | Family | Pooled R^2 (generic) | Declared `mean_group_pearsonr` | vs Dummy (`mean_group_pearsonr`) | Notes |
     |---|---|---|---|---|
     | Dummy | -0.241 | 0.0000 | +0.000 | Constant prediction scores 0 per gene |
     | Single feature | -10.235 | 0.0000 | +0.000 | Constant within unseen gene |
     | Linear (all 111 features) | -27.264 | +0.1621 +- 0.013 | +0.162 | Positive within-gene ranking |
     | Random forest (all 111 features) | -1.026 | +0.1683 +- 0.030 | +0.168 | Positive within-gene ranking |
     | LightGBM (all 111 features) | -12.271 | +0.1734 +- 0.048 | +0.173 | Best family; beats dummy on 100% of splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Raw `mave_score` + `mean_group_pearsonr` (implemented) | Preserves original assay scales and evaluates mean within-gene Pearson correlation | No cross-row target scaling leak; faithful to source scores; consistent positive within-gene signal (+0.173) | Generic MSE-loss training still struggles with 78% between-assay scale variance unless learners center per training gene |
     | B | Per-assay z-scored target | Standardizes each assay within its own gene (`(y - mean_g) / sd_g`) | Stabilizes pooled training loss across all 15 assays | Applies an assay-level target transform using test-group statistics if computed globally |
     | C | Retire in favor of ProteinGym v1.3 | Retires MaveDB as narrower and unstandardized | Avoids incompatible raw assay scales and 7-gene overlap with ProteinGym | Drops 8 human MaveDB assays not in the 36-gene ProteinGym clinical subset |

   * **Recommendation:** A (in `2nd Tier`, documenting that learners can center training-gene targets honestly inside each training fold) or C if consolidating DMS tasks onto ProteinGym. **Decision:** A, B, or C?

   [^1]: **MET-18** and **BIO-MET** (Should): use `mean_group_pearsonr` when the actor ranks variants within a protein/assay whose native scales are incomparable across groups (precedent: `huesken_sirna_efficacy`).
   [^2]: **SPLIT-28** (Should): generic pooled-R^2 checks report `no_signal` when between-group scale variance dominates raw residuals; verify learnability on the declared within-group metric across multiple model families.

2. **Keep alongside `proteingym_v13_clinical_substitutions_dms` and note protein-language-model modality?**

   * **Problem:**
     - Seven of the 15 MaveDB clinical genes (`BRCA1`, `CALM1`, `MSH2`, `PTEN`, `TPMT`, `UBE2I`, `VKORC1`) overlap `proteingym_v13_clinical_substitutions_dms` (36 human clinical genes)[^1].
     - Tabular substitution/window features reach +0.173 `mean_group_pearsonr`, whereas zero-shot protein language models on full sequences typically exceed 0.40-0.50 per-assay correlation[^2].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` (implemented) | Retains MaveDB as a continuous within-gene DMS regression benchmark alongside binary ProteinGym | Preserves a clean `mean_group_pearsonr` DMS regression task and 8 non-overlapping human genes | Partial 7-gene overlap with ProteinGym; tabular ceiling well below zero-shot pLMs |
     | B | Retire for overlap / modality | Consolidates DMS benchmarking onto ProteinGym or retires tabular DMS | Removes overlap and enforces strict sequence-modality separation | Loses the continuous MaveDB multi-assay benchmark |

   * **Recommendation:** A (keep in `2nd Tier`) unless sequence-modality policy retires all tabular DMS tasks. **Decision:** A or B?

   [^1]: **PROV-6** (Should): document gene/assay overlap across sibling DMS collections (`mavedb_human_multiassay_variants` vs `proteingym_v13_clinical_substitutions_dms`).
   [^2]: **SEL-12** (Must): evaluate whether tabular sequence descriptors remain a valid tabular benchmark relative to sequence-native protein language models (`brca1_variant_effect_evo2` precedent).

## Reference

@article{esposito2019mavedb,
  title={MaveDB: an open-source platform to distribute and interpret data from multiplexed assays of variant effect},
  author={Esposito, Daniel and Weile, Jochen and Shendure, Jay and Starita, Lea M and Papenfuss, Anthony T and Roth, Frederick P and Fowler, Douglas M and Rubin, Alan F},
  journal={Genome Biology},
  volume={20},
  pages={223},
  year={2019},
  doi={10.1186/s13059-019-1845-6}
}
