---
unique_name: clinvar_missense_variant_pathogenicity
name: NCBI ClinVar >=2-Star Human Missense Variant Pathogenicity Benchmark (GRCh38)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Expanding Science Catalogue
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Revised Later'
- 'Entities: Recur'
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: GOV Website
year: '2018'
collection_period: 2013-2026
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1093/nar/gkx1153
- https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/variant_summary.txt.gz
- https://www.ncbi.nlm.nih.gov/clinvar/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 55,086 >=2-star ClinVar curated human missense variants (37.21% pathogenic vs benign, strictly within ClinVar — ZERO gnomAD cross-database contrast) across 6,086 genes with 120 tabular biophysical/substitution/codon features; placed in `2nd Tier` pending gene-blocked tabular vs zero-shot protein language model evaluation (`SEL-12`, aligned with `brca1_variant_effect_evo2`).
- Source: NCBI ClinVar (`variant_summary.txt.gz`, Landrum et al., Nucleic Acids Res 46:D1062, 2018, doi 10.1093/nar/gkx1153, Public Domain); BioGAPs `SEQ_CLINVAR_MISSENSE_PATHOGENICITY` (`55,086` GRCh38 >=2-star missense SNVs × `120` tabular features [BLOSUM62, Grantham distance, charge/hydrophobicity/volume/polarity/pI deltas, codon position, transition/transversion, CpG proxy, nucleotide & amino-acid indicators] + `10` metadata cols, binary `is_pathogenic` [`20,499` pos = `37.21%` / `34,587` neg], `6,086` genes, `49,943` unique `gene_pos_key`, `0%` NaN, `0` zero-var).
- Use case: a clinical genetics variant-interpretation team screens novel missense variants in uncharacterized genes for likely pathogenicity using physicochemical substitution properties prior to ACMG review; fit approximate (physicochemical substitution features alone omit evolutionary conservation and population AF used clinically). Collection `Samples: Over Time`, `Time: Dated` (parent ClinVar dates each submission), `Target: Revised Later` (ClinVar assertions update over time), `Entities: Recur` (variants recur per gene); type `Expanding Science Catalogue` (SPLIT-34).
- Split: leaf `[L-FAMILY.key]` Grouped · `UnseenGroup` (group by `gene_symbol`, `6,086` gene groups — CRITICAL because `30.9%` of genes with `>=10` variants are 100% pure-pathogenic or 100% pure-benign, so random splits massively leak gene-level prior!).
- Siblings and duplicates: **distinct from `clinvar_coding_variant_pathogenicity` (`No`, SEL-12)**, which used raw 64-bp DNA windows on an ascertainment-biased ClinVar-pathogenic vs common-gnomAD contrast — here BOTH classes are >=2-star ClinVar curated variants with 120 tabular physicochemical/substitution features; also distinct from `clinvar_variant_reclassification` (predicting future VUS resolution over time, `PROV-7`) and `clinvar_noncoding_regulatory_variants` (noncoding/splice/UTR variants, `PROV-7`). External collections: BioGAPs.
- Better data: none for open public-domain >=2-star ClinVar missense pathogenicity (dbNSFP meta-scores include commercial/academic-only predictors and circular ClinVar training leakage).
- Papers and pages: Landrum et al. 2018 (NAR, PMID 29165669); Richards et al. 2015 (ACMG guidelines).
- Metric: `roc_auc` (`MET-5`/`MET-8` binary fallback; clinical VEP benchmarks report ROC-AUC alongside PR-AUC); inputs none.
- Risks for /add-dataset: (1) **Open `SEL-12` / `PROV-15` sequence-model check (per `brca1_variant_effect_evo2` precedent)**: zero-shot pLMs (AlphaMissense, ESM1b) achieve >0.90 AUROC on ClinVar missense without tabular training — Stage 2 must report honest gene-blocked tabular AUROC and surface the `SEL-12` pLM comparison transparently in `## Review` for human curators! (2) **Gene-prior leak check (`LEAK-17`/`LEAK-33`)**: MUST group by `gene_symbol`, drop `variant_id`, `chrom`, `pos_grch38`, `gene_pos_key`, `wt_aa`, `mut_aa`, `ref_nt`, `alt_nt` (redundant with one-hots), and audit `rel_chrom_pos` + `c_pos_num`/`aa_pos_num` for genomic-locus gene-prior leakage in `probe leak`; (3) NCBI Public Domain.
- Priority: gap 0, use case 0 (approximate without MSA/AF), source + (NCBI ClinVar >=2-star Public Domain), shape + (55,086 variants, 6,086 genes, 120 tabular features, 0% NaN), risk - (open SEL-12 comparison vs zero-shot pLMs, 30.9% pure genes requiring strict gene grouping).

## Reference

@article{landrum2018clinvar,
  title={ClinVar: improving access to variant interpretations and supporting evidence},
  author={Landrum, Melissa J and Lee, Jennifer M and Benson, Mark and Brown, Garth R and Chao, Chen and Chitipiralla, Shanmuga and Gu, Baoshan and Hart, Jennifer and Hoffman, Douglas and Jang, Wonhee and Karapetyan, Karen and Katz, Kenneth and Liu, Chunlei and Maddipatla, Zenith and Malheiro, Adriana and McDaniel, Kurt and Ovetsky, Michael and Riley, George and Zhou, George and Holmes, J Bradley and Kattman, Brandi L and Maglott, Donna R},
  journal={Nucleic Acids Research},
  volume={46},
  number={D1},
  pages={D1062--D1067},
  year={2018},
  doi={10.1093/nar/gkx1153}
}
