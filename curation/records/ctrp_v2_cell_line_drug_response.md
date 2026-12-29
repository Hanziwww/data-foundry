---
unique_name: ctrp_v2_cell_line_drug_response
name: Broad CTRPv2 Multi-Dose AUC Cell-Line Drug Screen + DepMap 24Q4 Multi-Omics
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
year: '2015'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1158/2159-8290.CD-15-0235
- https://doi.org/10.1038/nchembio.1986
- https://zenodo.org/records/24558031
- https://figshare.com/articles/dataset/DepMap_24Q4_Public/27993248
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: 144,010 cell-line × drug viability-AUC measurements (836 cancer cell lines from 821 patients × 200 drugs from 190 Murcko scaffolds) paired with DepMap 24Q4 multi-omics and canonical SMILES under CC BY 4.0 (strictly zero GDSC), the largest open multi-omics drug-response table.
- Source: Seashore-Ludlow et al., "Harnessing Connectivity in a Large-Scale Small-Molecule Sensitivity Dataset", Cancer Discovery 5(11):1210-1223 (2015; doi 10.1158/2159-8290.CD-15-0235) and Rees et al., Nat Chem Biol 12:109-116 (2016; Broad CTRPv2, CC BY 4.0 via DrEvalPy Zenodo `24558031`), joined to Broad DepMap 24Q4 multi-omics (Figshare `27993248`, CC BY 4.0); BioGAPs `PARKED_DRUG_CTRP_V2` (`144,010` pairs × `483` features [100 `expr_*`, 50 `mut_*`, 50 `cna_*`, 50 `prot_*`, 50 `crispr_*`, 5 `has_*_block`, 128 `ecfp4_*`, 50 `rdkit_*`] + `canonical_smiles` + 11 metadata cols; target `viability_auc` in `[0.005, 2.422]`, median `0.832`, p99 `1.175`; `9.08%` overall NaN, max `57.09%` on proteomics block, `0` zero-var).
- Use case: a translational oncology team predicts cancer tumor-model drug sensitivity (`viability_auc`) from multi-omics profiles and compound structure to nominate drugs and biomarkers for an unseen patient tumor (`patient_id` cold start) or novel chemical series (`scaffold_id` cold start); fit approximate (immortalized cell lines stand in for clinical patient tumors, as in `cell_model_passports_creammist_ic50`). Collection `Samples: No Time Dimension`, `Entities: Recur` (bipartite: 821 patients and 200 drugs recur); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-EXP.kind]` Grouped · `UnseenGroup` — **bipartite cold-start choice (`SPLIT-3`/`BIO-MOL`)**: group by `patient_id` (`821` groups, preventing `2,341` same-patient multi-cell-line leaks!) for unseen-patient precision oncology, noting unseen-drug `scaffold_id` (`190` scaffolds) and double-unseen as untested axes in `splits_comment` and `## Review`.
- Siblings and duplicates: `cell_model_passports_creammist_ic50` (`TBD -> Yes`, priority 2: CREAMMIST Bayesian-integrated IC50 over 10 drugs, includes GDSC); `prism_repurposing_drug_sensitivity` (`TBD -> Yes`, PRISM secondary AUC) and `prism_repurposing_primary_screen_lfc` (PRISM primary LFC) are distinct Broad screens with different compound libraries and assay formats (`PROV-7`). External collections: BioGAPs (`PARKED_DRUG_CTRP_V2`), DrEvalPy.
- Better data: none found under clean CC BY 4.0 multi-omics + SMILES terms (GDSC is Sanger non-transferable).
- Papers and pages: Seashore-Ludlow et al. 2015 (Cancer Discov, PMID 26482930); Rees et al. 2016 (Nat Chem Biol).
- Metric: `rmse` on `viability_auc` (`MET-5`/`MET-8` regression fallback; DrEval/IMPROVE report RMSE, Pearson, and Spearman side by side); inputs none.
- Risks for /add-dataset: (1) **`CLEAN-24`/`BIO-MOL`**: MUST ship `canonical_smiles` via `Smiles(column="SMILES")` and drop the `178` precomputed `ecfp4_*`/`rdkit_*` columns (0 salt dots, 0 InChIKey-14 duplicates verified!); (2) **Same-patient multi-cell-line duplicates (`2,341` `(patient_id, drug_id)` pairs across `836` cell lines from `821` patients)** -> MUST group by `patient_id`, never `depmap_id` (`LEAK-17`); (3) Drop `has_*_block` missingness indicators (`CLEAN-22`), `pair_id`, `screen_source`, `depmap_id`, `cell_line_name`, `drug_id`, `drug_name`, `inchikey`, `scaffold_id` (keep `lineage`/`primary_disease` clinically known or audit tissue-only baseline per `cell_model_passports_creammist_ic50`); (4) natural block missingness (`57.1%` proteomics, `25.6%` CRISPR) stays un-imputed (`CLEAN-2`); (5) `viability_auc > 1.0` (up to `2.42`, real proliferation/assay noise) documented; open CC BY 4.0.
- Priority: gap 0, use case 0 (approximate: cell lines for patient tumors), source + (Broad CTRPv2 + DepMap 24Q4 CC BY 4.0), shape + (144,010 pairs, 821 patients × 200 drugs, multi-omics + SMILES), risk - (bipartite 2-axis grouping tradeoff, 57% proteomics missingness).

## Reference

@article{seashore2015harnessing,
  title={Harnessing Connectivity in a Large-Scale Small-Molecule Sensitivity Dataset},
  author={Seashore-Ludlow, Brinton and Rees, Matthew G and Cheah, Jaime H and Cokol, Murat and Price, Edmund V and Coletti, Matthew E and Jones, Victor and Bodycombe, Nicole E and Soule, Christian K and Gould, Joshua and Alexander, Benjamin and Li, Ava and Montgomery, Philip and Wawer, Mathias J and Kuru, Nurdan and Kotz, Joanne D and Hon, C Suk-Yee and Munoz, Benito and Liefeld, Ted and Dan{\v{c}}{\'i}k, Vlado and Bittker, Joshua A and Palmer, Michelle and Bradner, James E and Shamji, Alykhan F and Clemons, Paul A and Schreiber, Stuart L},
  journal={Cancer Discovery},
  volume={5},
  number={11},
  pages={1210--1223},
  year={2015},
  doi={10.1158/2159-8290.CD-15-0235}
}
