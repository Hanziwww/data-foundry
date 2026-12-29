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
