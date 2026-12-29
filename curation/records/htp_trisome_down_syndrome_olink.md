---
unique_name: htp_trisome_down_syndrome_olink
name: Crnic Institute Human Trisome Project (HTP) Down syndrome vs euploid Olink Explore HT plasma proteomics
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- No Good Target / Scientific Discovery
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: One Moment'
- 'Time: Lost'
- Many features
- 2nd Tier / Scientific Discovery
collections:
- BioGAPs
original_source: Other
year: '2026'
collection_period: 2016-2025
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.5281/zenodo.20046326
- https://zenodo.org/records/20046326
- https://zenodo.org/records/19962380
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `SEL-7`, `USE-2`): predicting congenital trisomy 21 karyotype (`trisomy21_karyotype`, 638 Down syndrome vs 297 euploid controls, ages 0.6–68.9 yr) from 5,401-protein adult/pediatric Olink Explore HT plasma proteomics fails the zero-compromise `SEL-7` / `USE-2` red line (directly matching retired precedent `mice_protein_trisomy_discriminant`), compounded by 13-site confounding (`chi2_p=5.91e-26`), a strong height shortcut (`r=-0.488`), and a direct leak column (`meta_ds_subtype`).
- Source: Galbraith, Rachubinski, and Espinosa (Linda Crnic Institute for Down Syndrome, University of Colorado Anschutz), "Crnic Institute Human Trisome Project (HTP): Olink plasma proteomics", Zenodo `10.5281/zenodo.20046326` & `19962380` (2026, CC-BY-4.0; observational natural history study). BioGAPs `PR1_HTP_TRISOME_OLINK_HT` as audited: 935 unique baseline participants × 5,420 cols (5,401 Olink Explore HT NPX proteins + clinical demographics/anthropometrics + 13 collection sites + `meta_ds_subtype`). Target `trisomy21_karyotype`: 638 T21 (`1`, 68.2%), 297 Control (`0`, 31.8%), 0% missing.
- Use case: none — trisomy 21 is a congenital chromosomal karyotype diagnosed prenatally or at birth by clinical genetics/karyotyping; no clinician ever orders a 5,401-protein plasma Olink Explore HT panel in children or adults (ages 0.6–68.9 yr) to diagnose Down syndrome (`SEL-7` zero-compromise red line, `USE-1`, `USE-2`). The underlying HTP study is a scientific discovery natural-history resource for studying biological pathways altered by chromosome 21 dosage (`No Good Target / Scientific Discovery`). Collection: cross-sectional baseline draw across 13 sites (`Samples: One Moment`, `Time: Lost`, 1 row/participant); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup` on 13 sites `batch_id`, noted for completeness despite `No` verdict; severe site-by-class confounding `chi2_p=5.91e-26`, e.g., Site_A 46.9% T21 vs Site_I 90.7% T21).
- Siblings and duplicates: `mice_protein_trisomy_discriminant` (`No (Retired)`, `No Good Target / Scientific Discovery` — exact precedent retiring trisomy-vs-control proteomics discrimination as a scientific-discovery/already-known-genotype target). External collections: BioGAPs (`PR1_HTP_TRISOME_OLINK_HT`), Zenodo.
- Better data: not applicable for `trisomy21_karyotype` (`No` target); if HTP releases linked longitudinal clinical comorbidity/prognosis endpoints within T21 (e.g., incident autoimmune disease, sleep apnea, or Alzheimer's progression), that prospective clinical endpoint would merit a new candidate record (`PROV-7`).
- Papers and pages: Crnic Institute Human Trisome Project Zenodo deposit `10.5281/zenodo.20046326`; Espinosa Lab HTP multi-omics portal (`trisome.org`).
- Metric: none found (descriptive natural-history proteomic atlas), fallback `roc_auc` (MET-1, MET-8).
- Risks documented for BioGAPs back-port: (1) fails `SEL-7`/`USE-2` red line (congenital known karyotype); (2) direct target leak column `meta_ds_subtype` is `NA` for 296/297 Controls and populated for 638/638 T21 + 1 Control (`Unsure`, `LEAK-10`); (3) severe 13-site confounding (`batch_id` `chi2_p=5.91e-26`, `Class-dependent Recording`, `LEAK-14`); (4) massive anthropometric shortcut `clin_height_cm` Spearman `r=-0.488` (`p=2.55e-41`); (5) Olink Explore HT NPX centered around 0 (`median mean=0.018`, `LEAK-30`). Excluded from Stage 2 curation.

## Reference

@misc{galbraith2026htpolink,
  title={Crnic Institute Human Trisome Project (HTP): Olink plasma proteomics},
  author={Galbraith, Matthew and Rachubinski, Angela and Espinosa, Joaquin},
  howpublished={Zenodo},
  year={2026},
  doi={10.5281/zenodo.20046326}
}
