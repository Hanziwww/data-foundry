---
unique_name: johansson_methylation_age_gse87571
name: Johansson 2013 NSPHS Whole-Blood 450K DNA Methylation Chronological Age Cohort (GSE87571)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2013'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Random (IID)
problem_type: Regression
original_data_state: One Table
source_links:
- https://doi.org/10.1371/journal.pone.0067378
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87571
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 2: whole-blood Illumina 450K DNA methylation chronological age regression across nearly the full human lifespan (`14-94` years, `n = 729` x `485,512` probes, Johansson et al. 2013 *PLoS One*, NSPHS Sweden); preserves natural `0.17%` missingness without KNN imputation, with key review caveats on hidden family kinship in NSPHS and published-clock contamination (`LEAK-9`, `PROV-15`).
- Source: Johansson, Enroth, Gyllensten, "Continuous Aging of the Human DNA Methylome Throughout the Human Lifespan", *PLoS One* 8(6):e67378 (2013), https://doi.org/10.1371/journal.pone.0067378 (PMID 23826282); GEO GSE87571 (submitted 2016-10-03, Uppsala University; expanded NSPHS cohort of 732 arrays, 729 with recorded age). BioGAPs `ME1_JOHANSSON_GSE87571` ships `729` white-blood-cell 450K profiles (`388` F mean age `46.8 ± 20.9`, `341` M mean age `48.0 ± 21.0`, range `14-94` yr) x `485,512` float32 beta probes (`1.204 GiB`, `0.17%` natural NaN, `[0.0, 0.9975]`, `0` all-NaN, `0` zero-variance, SHA-256 `c8e64beda4df...`).
- Use case: building or benchmarking an epigenetic clock to estimate donor chronological age or biological aging residual from peripheral blood (`USE-1` direct fit, identical to TabArena's accepted `gse40279_methylation_age`). Collection: population study blood drawn once per participant with age fixed at blood draw and no per-sample date in GEO (`Samples: No Time Dimension`, no target tag); type `Experimental Results` (`SPLIT-34` rule 5, mirroring `gse40279_methylation_age`).
- Split: leaf `L-PLACE.random` (`Random (IID)` · `ForcedIIDFromGrouped`): a clock generalizes to external laboratories/cohorts `[EXP.meets]`, but GEO GSE87571 releases neither assay `plate`/BeadChip batch nor NSPHS family/pedigree IDs (`cohort_shift_group` in BioGAPs is only `sex`, never a split key!).
- Siblings and duplicates: `gse40279_methylation_age` (`Yes`, Hannum 2012, US `n=656`, ages 19-101, 9 plates) is the same task on an independent US cohort (`PROV-4`, not duplicate); `gse55763_methylation_age` (Lehne 2015, `n=2,664`, ages 23.7-75.0) is larger with narrower age span.
- Better data: `GSE55763` (`n=2,664`) is larger for adults 24-75, whereas `GSE87571` spans adolescence to old age (`14-94` yr) in a Nordic cohort.
- Papers and pages: Johansson et al. 2013 (above); GEO GSE87571.
- Metric: mirrors `gse40279_methylation_age` (Andrej sign-off 2026-11-26): epigenetic clock field convention is `mae` in years (`Metric.from_context`, `MET-11`, `BIO-MET`; paper itself ran linear age-association regressions without a single ranked predictive loss, fallback `rmse` if human reviewer prefers `MET-8`).
- Risks for /add-dataset: (1) **Hidden pedigree relatedness (`LEAK-17`, `SPLIT-24`)**: the Northern Sweden Population Health Study (NSPHS) is a **family-based pedigree cohort** of isolated northern Swedish villages (~150-200 extended families), and family IDs are NOT included in GEO GSE87571 — related family members split across train/test could inflate random-CV accuracy via shared mQTL genetics (flag prominently in `## Review`!); (2) **Published-clock contamination (`LEAK-9`, `PROV-15`)**: GSE87571 is widely included in multi-cohort epigenetic clock training sets (e.g., Zhang 2019, AltumAge, cAge) -> apply the exact same outside-model protocol clause as `gse40279_methylation_age`; (3) No assay plate/batch key in Parquet (`LEAK-15`) and all-sample processed normalization (`LEAK-30`); (4) Ultra-wide `485,512` cols -> `BIO-WIDE` float32 protocol (`CLEAN-22`).
- Priority: gap 0, use case + (epigenetic age clock, matches accepted `gse40279_methylation_age`), source + (*PLoS One*, GEO), shape 0 (`729` rows, 486k cols), risk - (hidden NSPHS family kinship, published-clock contamination, larger `GSE55763`).

## Reference

@article{johansson2013continuous,
  title={Continuous aging of the human DNA methylome throughout the human lifespan},
  author={Johansson, {\AA}sa and Enroth, Stefan and Gyllensten, Ulf},
  journal={PLoS One},
  volume={8},
  number={6},
  pages={e67378},
  year={2013},
  doi={10.1371/journal.pone.0067378}
}
