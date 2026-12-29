---
unique_name: cfdna_targeted_methylation_gse97923_duplicate
name: Targeted cfDNA Methylation Serum Cohort, Lung Cancer Only (GSE97932)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- No Good Target / Scientific Discovery
- Class-dependent Recording
- Duplicate
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Unknown'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE97932
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE97923
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, publications, and direct inspection of the local BioGAPs Tier-A Parquet artifact, NOT yet verified by a human curator. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `Class-dependent Recording`, `Duplicate`): BioGAPs module `ME2_GSE97932` holds `654` lung cancer serum ctDNA samples with **`n_classes = 1`** (`positive_rate = 1.0`, zero non-cancer controls, zero clinical outcomes -> unusable standalone under `SEL-3`), and its paired COAD-vs-LUNC combination with `GSE97923` is **already recorded** on `cfdna_targeted_methylation_gse97923` where the label equals the separate GEO deposit (`LEAK-14`, `LEAK-39`, `USE-2`). Do NOT build a Stage 2 standalone definition.
- Source: GEO GSE97932 ("Cell-free DNA methylation markers in diagnosis and prognosis of common cancers (lung cancer)", submitted 2017-04-18, public 2020-01-01; Krawczyk, Wang, Flagg, Kang Zhang, UCSD; **no linked peer-reviewed publication on GEO**, `PROV-8`). BioGAPs `ME2_GSE97932` ships `654` rows (100% `LUNC`, `cancer_status == 1` everywhere) x `888` targeted ~100bp CpG methylation fractions (`0.0017 GiB`, `[0.0, 1.0]`, **`25.19%` NaN**, `12` all-NaN cols, `13` zero-variance cols, Excel-mangled probe names such as `cpg_Oct_65`/`cpg_Jan_24` [`PROV-12`], SHA-256 `e7ee8ee2fbe5...`).
- Use case: fails `SEL-3` standalone (single constant class, no controls, no survival/stage outcome). Even when paired with `GSE97923` (`773` COAD), distinguishing colon vs lung among patients already known to have one of the two is not a realistic standalone clinical decision (`USE-2`), and the class label (`COAD` vs `LUNC`) is 1:1 confounded with the separate GEO deposits (`Class-dependent Recording`, `LEAK-14`/`LEAK-39`).
- Siblings and duplicates: **Duplicate of paired upstream record `cfdna_targeted_methylation_gse97923`** (which explicitly covers both `GSE97923` and `GSE97932`, `PROV-4`). See `cfdna_targeted_methylation_gse97923` for full audit note.
- Better data: `delfi_lucas_lung_cancer_cfdna_2021` (`n=796`, lung cancer with controls) and `pancancer_cfdna_5hmc_gse202988` (`n=524`, 5 cancers + controls).

## Review

**Outcome:** not added; duplicate and single-class release. BioGAPs `ME2_GSE97932` contains 654 lung cancer samples with zero controls, and its paired COAD-vs-LUNC scope is already covered by `cfdna_targeted_methylation_gse97923`.

**Main points:** Confirm leaving out as a single-class duplicate?

**Issues for the curator:**

1. **Leave out as a single-class duplicate of `cfdna_targeted_methylation_gse97923`?**

   * **Problem:**
     - Standalone GSE97932 holds 654 lung cancer serum ctDNA rows with zero non-cancer controls or clinical outcomes, leaving a single constant class[^1].
     - Its paired COAD-vs-LUNC combination with GSE97923 is already tracked under `cfdna_targeted_methylation_gse97923`, where class equals deposit identity and no peer-reviewed paper is linked[^2][^3].
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out (implemented) | keeps `No` with `Duplicate` and no Stage-2 folder | avoids a single-class table and duplicate tracking | none found |
     | B | Add a standalone folder | creates a separate entry for GSE97932 | none found | impossible to evaluate one class; duplicates paired record |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **SEL-3** (Must): a benchmark dataset must have a real supervised prediction target with variation.
   [^2]: **PROV-4** / **PROV-6** (Must): avoid duplicate records covering the same paired release.
   [^3]: **LEAK-14** / **LEAK-39** (Must): separate-deposit case-vs-case targets suffer from class-dependent recording.

## Reference

@misc{krawczyk2020gse97932,
  title={Cell-free DNA methylation markers in diagnosis and prognosis of common cancers (lung cancer), GEO Series GSE97932},
  author={Krawczyk, Michal and Wang, Wenqiu and Flagg, Ken and Zhang, Kang},
  howpublished={NCBI Gene Expression Omnibus, \url{https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE97932}},
  year={2020}
}
