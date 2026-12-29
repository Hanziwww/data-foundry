---
unique_name: chembl_8kinase_pic50_multitask
name: ChEMBL 8-Kinase Multi-Target Sparse pIC50 Bioactivity Benchmark (EGFR/ABL1/BRAF/SRC/CDK2/JAK2/KDR/FLT3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Expanding Science Catalogue
- 'Samples: Over Time'
- 'Time: Dated'
- Non-IID (Grouped)
- Multi-target
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: Unknown
domain: chemistry & material science
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: One Table
source_links:
- https://www.ebi.ac.uk/chembl/
- https://www.ebi.ac.uk/chembl/api/data/activity.json
- https://doi.org/10.1093/nar/gkad1004
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 23,261 unique small molecules with sparse experimental pIC50 measurements across 8 canonical oncology kinases (EGFR, ABL1, BRAF, SRC, CDK2, JAK2, KDR, FLT3; 1,953–4,059 observed per target), a clean ChEMBL multi-target panel that overlaps the broader `chembl36_kinase_bioactivity` (507 kinases) record.
- Source: EMBL-EBI ChEMBL Open Bioactivity Database (Zdrazil et al., Nucleic Acids Res 52:D1180, 2024, doi 10.1093/nar/gkad1004, CC BY-SA 3.0; 8 human single-protein kinase targets: CHEMBL203, CHEMBL1862, CHEMBL5145, CHEMBL267, CHEMBL301, CHEMBL2971, CHEMBL279, CHEMBL1974); BioGAPs `COMP_CHEMBL_KINASE_MULTI` (`23,261` unique compounds × `8` sparse `pic50_*` regression targets [`82.6%–91.6%` missing per target: JAK2 4,059, KDR 3,739, BRAF 3,636, FLT3 3,497, EGFR 3,434, SRC 3,372, ABL1 2,028, CDK2 1,953; pIC50 range 2.30–11.00], `canonical_smiles`, `inchikey`, `scaffold_id`, and `1,092` precomputed ECFP4/RDKit cols; `0` salt dots, `0` InChIKey-14 stereoisomer duplicates, `9,143` Murcko scaffolds, largest scaffold `371` [`1.6%`]).
- Use case: a medicinal chemist predicts potency (`pIC50`) and selectivity of candidate kinase inhibitors across key oncology kinases before synthesis/profiling; fit direct for chemical-series prioritization. Collection `Samples: Over Time`, `Time: Dated` (parent ChEMBL records assay publication years, though not shipped in the BioGAPs parquet); type `Expanding Science Catalogue` (ChEMBL bioactivity database, SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (Bemis-Murcko `scaffold_groups()`, `SPLIT-31`/`SPLIT-37`); open: whether recovering ChEMBL document years yields a forward entry-date split `[L-CAT.entry-date]` as in `qsar_tid_11`.
- Siblings and duplicates: `chembl36_kinase_bioactivity` (`TBD -> Yes`, priority 3: 353k compound-kinase pairs across 507 kinases in long format) is a much broader ChEMBL kinase superset (`PROV-6` overlap — curator decides which ChEMBL kinase cut(s) enter); `qsar_tid_11` (`Yes`, single-target ChEMBL), `polaris_pkis2_kinase_inhibition`. External collections: BioGAPs (`COMP_CHEMBL_KINASE_MULTI`).
- Better data: `chembl36_kinase_bioactivity` (206k compounds × 507 human kinases from ChEMBL 36).
- Papers and pages: Zdrazil et al. 2024 (NAR, ChEMBL 34); Mendez et al. 2019 (NAR, ChEMBL).
- Metric: `rmse` on `pIC50` (`MET-5`/`MET-8` regression fallback, matching `chembl36_kinase_bioactivity` and `qsar_tid_11`); inputs none.
- Risks for /add-dataset: (1) **Multi-target sparse wide matrix (`BIO-MULTI`)**: Data Foundry v2 expects a single target column — the full 8-kinase multi-target specification is preserved separately, while a single-target projection can target a canonical kinase (e.g., `pic50_jak2` [`n=4,059`] or `pic50_egfr` [`n=3,434`], dropping the other 7 targets and missing rows per `CLEAN-15`/`CLEAN-18`) OR a long-format `(SMILES, kinase_id)` table; (2) **`CLEAN-24`/`BIO-MOL`**: MUST ship `Smiles(column="SMILES")` and drop all `1,092` precomputed ECFP4/RDKit descriptors; (3) `PROV-6` overlap with `chembl36_kinase_bioactivity`; open CC BY-SA 3.0.
- Priority: gap 0, use case + (kinase potency prediction), source + (EMBL-EBI ChEMBL), shape + (23,261 compounds, 9,143 scaffolds), risk - (multi-target wide sparsity, overlap with `chembl36_kinase_bioactivity`) -> 2nd Tier priority 2.

## Review

**Outcome:** added. Built as a canonical single-kinase projection (`pic50_jak2`, n=4,059) at `datasets/_dev/biogaps/chembl_8kinase_pic50_multitask/dataset.py` with canonical SMILES and scaffold splits; the AI recommends keeping it in 2nd Tier pending reconciliation with `chembl36_kinase_bioactivity`.

**Main points:** Keep the single-kinase JAK2 projection or consolidate into the broader 507-kinase ChEMBL 36 record?

**Issues for the curator:**

1. **Keep the JAK2 single-target projection or defer to `chembl36_kinase_bioactivity`?**

   * **Problem:**
     - The raw BioGAPs table is an 8-kinase sparse multi-target regression matrix (82.6%-91.6% missing per kinase), so Data Foundry v2 ships its most populated single kinase (`pic50_jak2`, n=4,059)[^1].
     - Upstream `chembl36_kinase_bioactivity` covers 507 human kinases from ChEMBL 36 in long format, overlapping these eight targets[^2].
   * **Experiments:**

     | Model | Scaffold RMSE (pIC50) |
     |---|---|
     | Dummy | 1.150 |
     | Linear | 1.117 |
     | Single feature | 1.097 |
     | Selected linear | 0.858 |
     | Random Forest | 0.773 |
     | LightGBM | 0.725 |

     Group probe shows a large +0.095 IID-vs-scaffold R^2 gap (best across groups LightGBM R^2 0.602), confirming scaffold grouping is load-bearing; task probe reports zero flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep JAK2 canonical projection (implemented) | Ships 4,059 canonical SMILES predicting JAK2 pIC50 with scaffold splits | Clean single-target benchmark with strong signal (+0.60 skill) and 0.095 scaffold-split gap; full 8-kinase spec preserved separately | Drops 7 sibling kinases and overlaps `chembl36_kinase_bioactivity` |
     | B | Consolidate into `chembl36_kinase_bioactivity` | Leaves out this 8-kinase cut in favor of the 507-kinase ChEMBL 36 release | Broader pan-kinome coverage without duplicating ChEMBL kinase records | Requires building the full ChEMBL 36 long-format table |

   * **Recommendation:** A for BioGAPs parity in 2nd Tier, or B when deduplicating ChEMBL kinase cuts in TabArena. **Decision:** A or B?

   [^1]: **CLEAN-15** and **CLEAN-18**: projecting a sparse multi-target table to one target drops rows missing that target and drops sibling targets.
   [^2]: **PROV-6**: overlapping ChEMBL bioactivity extracts are deduplicated at curator review.

## Reference

@article{zdrazil2024chembl,
  title={The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods},
  author={Zdrazil, Barbara and Felix, Eloy and Hunter, Fiona and Manners, Emma J and Blackshaw, James and Corbett, Sybilla and de Veij, Marleen and Ioannidis, Harris and Lopez, David Mendez and Mosquera, Juan F and Magarinos, Maria Paula and Bosc, Nicolas and Arcila, Ricardo and Kizil{\"o}ren, Tevfik and Gaulton, Anna and Bento, A Patr{\'i}cia and Adasme, Melissa F and Monecke, Peter and Landrum, Gregory A and Leach, Andrew R},
  journal={Nucleic Acids Research},
  volume={52},
  number={D1},
  pages={D1180--D1192},
  year={2024},
  doi={10.1093/nar/gkad1004}
}
