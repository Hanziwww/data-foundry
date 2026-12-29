---
unique_name: prism_repurposing_primary_screen_lfc
name: Broad DepMap PRISM Repurposing 19Q4 Primary 2.5uM Log-Fold-Change Screen + DepMap 24Q4 Multi-Omics
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s43018-019-0018-6
- https://figshare.com/articles/dataset/PRISM_Repurposing_19Q4_Dataset/9393293
- https://figshare.com/articles/dataset/DepMap_24Q4_Public/27993248
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: 110,226 cell-line × drug single-dose (2.5 uM) viability log-fold-change measurements (563 cell lines from 554 patients × 200 drugs from 179 scaffolds) paired with DepMap 24Q4 multi-omics and canonical SMILES under CC BY 4.0.
- Source: Corsello et al., "Discovering the anticancer potential of non-oncology drugs by systematic viability profiling", Nature Cancer 1:235-248 (2020; doi 10.1038/s43018-019-0018-6; Broad DepMap PRISM 19Q4 Primary Screen, Figshare `9393293`, CC BY 4.0) + DepMap 24Q4 Multi-Omics (Figshare `27993248`, CC BY 4.0); BioGAPs `PARKED_DRUG_PRISM_PRIMARY_LFC` (`110,226` pairs × `483` features + `canonical_smiles`, target `log_fold_change` in `[-7.530, 3.658]`, median `-1.882`; `7.08%` NaN, max `50.29%` on proteomics, `2` constant zero-var columns `has_mut_block` & `has_cna_block`).
- Use case: high-throughput drug repurposing triage — predict single-dose tumor killing (`log_fold_change`) of non-oncology and oncology compounds across unseen cancer models (`patient_id`) or chemical scaffolds (`scaffold_id`); fit approximate (cell lines stand in for patient tumors). Collection `Samples: No Time Dimension`, `Entities: Recur`; type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` (group by `patient_id` [`554` groups, eliminating `1,781` same-patient multi-cell-line leaks!], documenting `scaffold_id` [`179` scaffolds] and double-unseen axes as untested in `splits_comment` and `## Review`).
- Siblings and duplicates: `prism_repurposing_drug_sensitivity` (`PARKED_DRUG_PRISM_SECONDARY_AUC`) comes from the same Corsello et al. 2020 study but measures an 8-point multi-dose AUC secondary screen on a different compound subset (`PROV-7` distinct screening assay/target, though curator may choose one PRISM cut under `PROV-6`); `ctrp_v2_cell_line_drug_response` and `cell_model_passports_creammist_ic50` are separate screens. External collections: BioGAPs (`PARKED_DRUG_PRISM_PRIMARY_LFC`).
- Better data: none for open CC BY 4.0 barcoded pooled single-dose viability repurposing.
- Papers and pages: Corsello et al. 2020 (Nature Cancer, PMID 32613204).
- Metric: `rmse` on `log_fold_change` (`MET-5`/`MET-8` regression fallback); inputs none.
- Risks for /add-dataset: (1) **`CLEAN-24`/`BIO-MOL`**: ship `Smiles(column="SMILES")` and drop `178` precomputed `ecfp4_*`/`rdkit_*` columns (0 salt dots, 0 InChIKey-14 duplicates verified); (2) **Drop `2` constant cols (`has_mut_block`, `has_cna_block` = `1.0`) and remaining `has_*_block` missingness flags** (`CLEAN-5`/`CLEAN-22`); (3) **Group by `patient_id`** (`554` groups, `1,781` same-patient multi-line pairs; `LEAK-17`); (4) `50.3%` proteomics missingness stays un-imputed (`CLEAN-2`); (5) note sibling relationship to `prism_repurposing_drug_sensitivity`; open CC BY 4.0.
- Priority: gap 0, use case 0 (approximate cell lines), source + (Nature Cancer 2020 + DepMap CC BY 4.0), shape + (110,226 pairs, 554 patients × 200 drugs, multi-omics + SMILES), risk - (bipartite grouping, sibling overlap with PRISM secondary, 2 constant cols, 50% proteomics NaN).

## Review

**Outcome:** added. Built at `datasets/_dev/biogaps/prism_repurposing_primary_screen_lfc/dataset.py` (110,226 pairs, 303 features including canonical SMILES and 300 DepMap multi-omics covariates, grouped by donor `patient_id`); task probe reveals a `one_feature` drug-potency main effect under patient-only grouping that warrants curator review alongside its PRISM secondary sibling.

**Main points:** Confirm `patient_id` grouping despite the dominant single-drug potency main effect (`one_feature` flag), and decide whether to ship both PRISM primary and PRISM secondary or consolidate into one PRISM benchmark.

**Issues for the curator:**

1. **Keep `patient_id`-grouped PRISM primary (`one_feature` flag) or switch to `scaffold_id` grouping / within-drug correlation?**

   * **Problem:**
     - Under `patient_id` grouping across 200 shared drugs (554 patients, 563 cell lines, 1,781 same-patient pairs), any continuous drug descriptor identifying the 200 drugs achieves RMSE 1.214 on its own by predicting each drug's mean killing potency[^1].
     - Adding 300 tumor multi-omics features reduces pooled RMSE only from 1.214 to 1.194 (`one_feature` flag), while group probe confirms a huge +0.193 IID-vs-patient R^2 gap[^2].
   * **Experiments:**

     | Model | Patient-Grouped RMSE (log_fold_change) |
     |---|---|
     | Dummy | 1.733 |
     | Linear | 2.199 |
     | Selected linear | 1.215 |
     | Single feature (SMILES MolLogP / MaxAbsEStateIndex) | 1.214 |
     | LightGBM | 1.200 |
     | Random Forest | 1.194 |

     Probed with `--max-rows 25000` (leak `--max-rows 15000`) on 1,709 encoded features (302 tabular + 1,407 SMILES): group probe split gap is +0.193 (best across patients Random Forest R^2 0.504).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `patient_id`-grouped RMSE (implemented) | Holds out 554 donor patients across 200 primary-screen drugs | Closes all 1,781 same-patient leaks and matches CTRPv2 and PRISM secondary | Pooled RMSE is dominated by drug-mean potency (`one_feature` flag); overlaps `prism_repurposing_drug_sensitivity` (same study) |
     | B | Score within-drug ranking (`mean_group_pearsonr` on drug) or group by `scaffold_id` | Evaluates tumor-biomarker ranking within each drug or holds out 179 scaffolds | Cancels the drug-mean main effect directly | Changes the target evaluation axis relative to CTRPv2 |

   * **Recommendation:** A for BioGAPs parity across the three drug screens, or B (within-drug ranking / consolidating with PRISM secondary) when prioritizing tumor-biomarker sensitivity over drug-mean potency. **Decision:** A or B?

   [^1]: **TP-4**: on bipartite patient-by-drug tables under patient grouping, pooled RMSE rewards predicting each drug's baseline toxicity, so a single drug-identifying descriptor can approach full-model pooled RMSE.
   [^2]: **LEAK-17** and **PROV-7**: grouping on `patient_id` closes 1,781 same-patient cell-line duplicates; PRISM primary (single-dose LFC) and PRISM secondary (8-point AUC) derive from the same Corsello 2020 study.

## Reference

@article{corsello2020discovering,
  title={Discovering the anticancer potential of non-oncology drugs by systematic viability profiling},
  author={Corsello, Steven M and Nagari, Rohith T and Spangler, Ryan D and Rossen, Jordan and Kocak, Mustafa and Bryan, Jordan G and Humeidi, Ranad and Peck, David and Wu, Xiaoyun and Tang, Andrew A and Wang, Vickie M and Bender, Samantha A and Lemire, Evan and Narayan, Rajiv and Montgomery, Philip and Ben-David, Uri and Garvie, Colin W and Chen, Yejia and Rees, Matthew G and Lyons, Nicholas J and McFarland, James M and Wong, Bang T and Wang, Li and Dumont, Nancy and O'Hearn, Patrick J and Stefan, Eric and Doench, John G and Harrington, Caitlin N and Greulich, Heidi and Meyerson, Matthew and Vazquez, Francisca and Subramanian, Aravind and Roth, Jennifer A and Bittker, Joshua A and Boehm, Jesse S and Mader, Christopher C and Tsherniak, Aviad and Golub, Todd R},
  journal={Nature Cancer},
  volume={1},
  pages={235--248},
  year={2020},
  doi={10.1038/s43018-019-0018-6}
}
