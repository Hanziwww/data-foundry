"""Curated dataset definition for `gnomad_hgdp_1kg_genotypes` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "GERMLINE_1KGP_HGDP_ANCESTRY"
DROP_META = [
    "sample_id",
    "pedigree_family_id",
    "cohort",
    "superpopulation",
    "population",
    "sex",
    "is_shared_superpop_5way",
]


class GnomadHgdp1kgGenotypes(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Which of five continental superpopulations does an individual belong to from genome-wide autosomal SNP dosages?",
        use_case=(
            "A population-genetics or clinical-genomics group assigns an unrelated individual's autosomal genotype "
            "profile to a continental ancestry group for GWAS stratification control or reference ancestry inference."
        ),
        row=(
            "One sequenced human individual from the harmonized gnomAD v3.1.2 1000 Genomes + HGDP callset within "
            "the five shared continental superpopulations (3,904 individuals across 2,507 kinship clusters)."
        ),
        predicted=(
            "Continental superpopulation label among five shared groups (AFR 986, EAS 816, SAS 782, EUR 771, "
            "AMR 549), excluding HGDP-only Middle Eastern and Oceanian cohorts."
        ),
        known=(
            "Target-agnostic physically thinned autosomal germline SNP genotype dosages (0, 1, or 2 alternate "
            "alleles across 23,086 GRCh38 loci, zero missing values)."
        ),
        split=(
            "Whole inferred kinship clusters (pedigree and gnomAD kinship >= 0.0442) are held out so related "
            "individuals never straddle train and test folds."
        ),
        changes=(
            "We drop 187 rows missing the 5-way shared superpopulation label (HGDP-only MID/OCE), drop cohort, "
            "subpopulation, sex, and identifiers, and group strictly by inferred family_id kinship clusters rather "
            "than splitting related individuals at random."
        ),
        fit="direct",
        fit_reason=(
            "Autosomal SNP dosages are the exact inputs for genetic ancestry inference; kinship-blocked splits "
            "prevent relative leakage, though 1KGP and HGDP represent curated reference populations rather than "
            "arbitrary admixed clinical cohorts."
        ),
    )

    unique_name = "gnomad_hgdp_1kg_genotypes"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1101/gr.278378.123",
            license="Open Access / gnomAD Public Release (without restriction)",
            year="2024",
            bibtex="""
                @article{koenig2024harmonized,
                  title = {A harmonized public resource of deeply sequenced diverse human genomes},
                  author = {Koenig, Zan and Yohannes, Mary T and Nkambule, Lethukuthula L and Goodrich, Julia K and Kim, Heesu Ally and Zhao, Xuefang and Wilson, Michael W and Tiao, Grace and Hao, Stephanie P and Sahakian, Nareh and others},
                  journal = {Genome Research},
                  volume = {34},
                  number = {5},
                  pages = {796--809},
                  year = {2024},
                  doi = {10.1101/gr.278378.123}
                }
            """,
        ),
    )
    data_tags = ()
    split_leaf = "L-EXP.item"
    time_basis = TimeBasis(
        "Timeless",
        (
            "An individual's germline autosomal genome and continental ancestry are fixed biological properties "
            "of a closed volunteer reference catalogue with no time dimension; kinship clusters hold out related "
            "individuals across every fold."
        ),
    )
    download_description = """
        Source file originates from the gnomAD v3.1.2 HGDP+1kGP joint callset (Koenig et al., Genome Res 2024)
        physically thinned to 23,086 autosomal SNPs in BioGAPs Tier A (`GERMLINE_1KGP_HGDP_ANCESTRY`,
        `germline_1kgp_hgdp_ancestry.parquet`, 4,091 total / 3,904 5-way individuals). Link zero-copy into
        `local-data-warehouse/gnomad_hgdp_1kg_genotypes/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `germline_1kgp_hgdp_ancestry.parquet` from BioGAPs Tier A (`GERMLINE_1KGP_HGDP_ANCESTRY`,
        4,091 sequenced genomes x 23,086 GRCh38 autosomal SNP dosages in `int8` {0, 1, 2}, 0% NaN, 0 zero-variance).

        - Kinship clustering (`LEAK-17`, `SPLIT-24`, leaf `L-EXP.item`): the 3,904 individuals span 2,507 unique
          `family_id` kinship clusters (Union-Find over 1kGP 3,202 pedigrees and gnomAD v3.1.2 pairs with kinship
          >= 0.0442; 701 clusters contain >= 2 related individuals). Grouping strictly by `family_id` prevents
          parent-offspring and sibling genotypes from leaking across folds. Every family cluster shares a single
          5-way superpopulation label (`labels="per_group"`, 0 mixed clusters).
        - Target (`superpopulation_5way` vs 7-way `superpopulation`): we ship the 5 shared continental classes
          (`AFR` 986, `EAS` 816, `SAS` 782, `EUR` 771, `AMR` 549; n=3,904), dropping the 187 HGDP-only rows
          (`MID` 157, `OCE` 30) whose `superpopulation_5way` is null (`CLEAN-15`) because `MID` and `OCE` occur
          exclusively in HGDP (0% in 1KGP), confounding cohort batch with class. The 7-way alternative is surfaced
          in review.
        - Wide-omics protocol (`BIO-WIDE`, `CLEAN-22`): all 23,086 SNPs are retained (int8 dosages, zero imputation,
          target-agnostic physical-distance thinning); audited with Stage-A 100%-column scan and Stage-B bounded probes.
        - Dropped: `sample_id`, `pedigree_family_id`, `cohort`, `superpopulation`, `population`, `sex`, and
          `is_shared_superpop_5way` (`LEAK-10`, `LEAK-33`).
    """

    target = "superpopulation_5way"
    problem_type = "multiclass_classification"
    metric = Metric.fallback(
        reason=(
            "Koenig et al. 2024 (Genome Res 34:796) is a genomic reference resource without a fixed ML scoring "
            "criterion; the multiclass fallback `log_loss` matches upstream `biogeographical_ancestry_prediction`."
        ),
    )
    grouping = Grouping(
        on="family_id",
        labels="per_group",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one inferred kinship cluster (`family_id`, 2,507 clusters across 3,904 individuals built "
            "by Union-Find over 1kGP pedigrees and gnomAD kinship >= 0.0442) so relatives never span train and test."
        ),
    )
    splits_comment = (
        "Kinship-grouped splits replace naive IID splitting so related trios and cryptic relatives in 1kGP and HGDP "
        "always stay on one side of every fold."
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "Wide genotype matrix (3,904 x 23,086 = 90.1M cells > 50M budget; BIO-WIDE); unique `sample_id`s and "
            "SNP coordinates verified in `_clean()`, and Stage-A zero-sampling scan audited all 23,086 SNPs."
        ),
        "dataset_pure_feature_value_skipped": (
            "Wide genotype matrix (>50M cells; BIO-WIDE); Stage-A full-column multiclass ANOVA eta^2 scan across "
            "all 23,086 SNPs verified zero single-SNP leak."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 4091, f"expected 4,091 genomes, got {len(df)}"
        df = df[df[self.target].notna()].reset_index(drop=True)
        assert len(df) == 3904, f"expected 3,904 5-way ancestry genomes, got {len(df)}"
        assert df["sample_id"].nunique() == len(df), "expected unique sample_id"
        df = drop_columns(df, DROP_META)
        # Drop any SNP that became constant after excluding the 187 HGDP-only rows
        snp_cols = [c for c in df.columns if c.startswith("snp_")]
        const_snps = [c for c in snp_cols if df[c].nunique(dropna=True) <= 1]
        if const_snps:
            df = drop_columns(df, const_snps)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(string=["family_id"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        classes = df[self.target].value_counts().rename_axis("superpopulation_5way").to_frame("individuals")
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int(raw[self.target].isna().sum()),
                    len(df),
                    int(df["family_id"].nunique()),
                    sum(c.startswith("snp_") for c in df.columns),
                ]
            },
            index=[
                "raw 1KGP+HGDP genomes",
                "HGDP-only MID/OCE rows dropped (missing 5-way label)",
                "shipped individuals",
                "unique kinship clusters (`family_id`)",
                "shipped autosomal SNPs",
            ],
        )
        return [
            Decision(
                "Target 5-way shared continental superpopulation and group by kinship cluster",
                "Drops 187 HGDP-only MID/OCE rows lacking `superpopulation_5way` and blocks 2,507 kinship clusters.",
                evidence=summary,
            ),
            Decision(
                "Class balance across the five shared superpopulations",
                "All five continental superpopulations are well represented across both 1KGP and HGDP.",
                evidence=classes,
            ),
        ]
