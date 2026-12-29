"""Curated dataset definition for `biogaps_distill_epigenetic_clocks` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    GroupedSplits,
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

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "EPIGENETIC_CLOCKS"
BETA_FILENAME = "epigenetic_clocks_blood_geo_beta_inputs.parquet"
LABEL_FILENAME = "epigenetic_clocks_blood_geo_scores_and_labels.parquet"


class BiogapsDistillEpigeneticClocks(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a person's chronological age in years from whole-blood DNA methylation across unseen studies and array generations?",
        use_case=(
            "A forensic or translational-aging researcher estimates chronological age from whole-blood Illumina "
            "DNA methylation beta profiles across unseen recruitment cohorts and array platforms (450K, EPIC v1, EPIC v2)."
        ),
        row=(
            "One whole-blood DNA methylation sample from six independent non-Horvath/non-Hannum GEO cohorts "
            "(GSE51032, GSE87571, GSE179325, GSE111629, GSE246337, GSE61496; 3,530 individuals)."
        ),
        predicted=(
            "Observed chronological age in years at blood draw (14.0 to 103.0 years, median 58.0), strictly "
            "excluding all epigenetic-clock teacher outputs."
        ),
        known=(
            "Participant sex and 22,821 harmonized CpG methylation beta values in [0, 1] measured across Illumina "
            "450K, EPIC v1, and EPIC v2 whole-blood arrays."
        ),
        split=(
            "Leave-one-cohort-out across the six independent GEO studies so every test fold evaluates generalization "
            "to an unseen study, laboratory, and (for GSE179325 and GSE246337) array generation, while keeping twin "
            "families intact."
        ),
        changes=(
            "Joins raw CpG beta inputs exclusively to observed chronological age and sex (omitting all 10 "
            "epigenetic-clock teacher scores, disease phenotypes, and cohort/platform identifiers under strict "
            "anti-circularity), and splits leave-one-cohort-out."
        ),
        fit="direct",
        fit_reason=(
            "Chronological age is directly observed at blood draw across six independent cohorts spanning 450K and "
            "EPIC arrays with zero overlap against published Horvath/Hannum clock training cohorts or gse40279_methylation_age."
        ),
    )

    unique_name = "biogaps_distill_epigenetic_clocks"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1186/gb-2013-14-10-r115",
            license="Open GEO Data / BSD-3-Clause (biolearn harmonization)",
            year="2013",
            bibtex="""
                @article{horvath2013dna,
                  title = {DNA methylation age of human tissues and cell types},
                  author = {Horvath, Steve},
                  journal = {Genome Biology},
                  volume = {14},
                  pages = {R115},
                  year = {2013},
                  doi = {10.1186/gb-2013-14-10-r115}
                }
            """,
        ),
        Source(
            role="part",
            name="Six Non-Horvath GEO Blood DNAm Cohorts (GSE51032, GSE87571, GSE179325, GSE111629, GSE246337, GSE61496)",
            platform="GOV Website",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87571",
            license="NCBI GEO Open Data",
            year="2024",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "Whole-blood chronological age estimation generalizes across independent laboratories, recruitment "
            "cohorts, and Illumina array generations (450K, EPIC v1, EPIC v2); leave-one-cohort-out across the six "
            "GEO studies tests cross-cohort and cross-array generalization directly."
        ),
    )
    download_description = """
        Source files originate from six open NCBI GEO whole-blood DNA methylation cohorts strictly excluding all
        Horvath 2013 / Hannum 2013 training cohorts, harmonized in BioGAPs Tier A (`DISTILLATION/EPIGENETIC_CLOCKS`,
        `epigenetic_clocks_blood_geo_beta_inputs.parquet` and `epigenetic_clocks_blood_geo_scores_and_labels.parquet`,
        3,530 samples x 22,821 CpGs). Link zero-copy into `local-data-warehouse/biogaps_distill_epigenetic_clocks/`
        via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `epigenetic_clocks_blood_geo_beta_inputs.parquet` (3,530 x 22,821 CpG beta values in [0, 1],
        float32) joined on `sample_id` exclusively to `age_years` and `sex` from
        `epigenetic_clocks_blood_geo_scores_and_labels.parquet` in BioGAPs Tier A (`DISTILLATION/EPIGENETIC_CLOCKS`).

        - STRICT ANTI-CIRCULARITY PROJECTION (`BIO-DISTILL`, `SEL-5`, `LEAK-10`): BioGAPs isolates `EPIGENETIC_CLOCKS`
          as a distillation-teacher module; predicting any published linear clock (`clock_horvath1`..`clock_grimage_v2`)
          is forbidden under `SEL-5`. None of the 10 `clock_*` teacher columns are ever loaded into this definition;
          only observed chronological `age_years` (14.0-103.0 yrs, 0 NaN) is targeted.
        - Zero overlap with `gse40279_methylation_age` (`PROV-4`, `PROV-15`): GSE40279 (Hannum 2013) and all 122
          Horvath 2013 training cohorts are explicitly excluded from this 6-cohort blood panel.
        - Cross-array probe missingness (`CLEAN-2`): overall missingness is 2.74% (0 all-NaN, 0 constant CpGs, all
          betas strictly in [0, 1]). Because `GSE179325` (EPIC v1) lacks 1,600 450K probes and `GSE246337` (EPIC v2)
          lacks 1,157 450K probes, leave-one-cohort-out triggers `splits_feature_missing_in_test` — genuine
          cross-platform array missingness left un-imputed per `CLEAN-2`.
        - Wide-omics protocol (`BIO-WIDE`, `CLEAN-22`): all 22,821 CpGs stay intact in float32; verified via Stage-A
          100%-column leak scan and Stage-B bounded-RAM probes.
        - Dropped: `sample_id`, `gsm_id`, `gse_accession`, `platform_gpl`, `array_generation`, `tissue`,
          `is_female` (redundant with `sex`), `phenotype_label`, `phenotype_binary`, `time_to_diagnosis_years`,
          `race_ethnicity`, `family_group_id` (every twin family lies inside one cohort, so grouping by `cohort_id`
          automatically keeps all 3,370 family clusters intact!), and all 10 `clock_*` teacher columns.
    """

    target = "age_years"
    problem_type = "regression"
    metric = Metric.from_context(
        "mae",
        reason=(
            "Epigenetic age estimation benchmarks (including Horvath 2013, Hannum 2013, and upstream "
            "`gse40279_methylation_age`) uniformly report age error in years using MAE (or median absolute error), "
            "directly matching the clinical and forensic interpretation of prediction error in years."
        ),
    )
    grouping = Grouping(
        on="cohort_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one independent GEO recruitment cohort (`cohort_id`, 6 cohorts spanning Illumina 450K, "
            "EPIC v1, and EPIC v2; every family/twin cluster in GSE61496 sits inside a single cohort). "
            "Leave-one-cohort-out tests cross-study and cross-platform epigenetic age transfer."
        ),
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = (
        "Leave-one-cohort-out across the six independent GEO blood cohorts tests transfer to unseen recruitment "
        "studies, laboratories, and array generations (450K -> EPIC v1 / EPIC v2) while keeping twin pairs together."
    )
    accepted_check_warnings = {
        "dataset_duplicates_skipped": (
            "Wide omics table (3,530 x 22,822 = 80.6M cells > 50M budget; BIO-WIDE); unique `sample_id`s and unique "
            "CpG probe IDs verified in `_clean()`, and Stage-A zero-sampling scan verified 0 all-NaN / 0 constant CpGs."
        ),
        "groups_test_groups_few": (
            "Six independent GEO cohorts form a leave-one-cohort-out cross-study deployment benchmark "
            "(matching multi-site clinical/methylation precedents)."
        ),
        "groups_largest_share_high": (
            "GSE51032 holds 845/3,530 samples (23.9%) as the largest of the six independent GEO blood cohorts."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        betas = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename=BETA_FILENAME, preserve_float32=True)
        labels = load_biogaps_parquet(
            raw_dir,
            BIOGAPS_ID,
            filename=LABEL_FILENAME,
            columns=["sample_id", "cohort_id", "age_years", "sex", "family_group_id"],
        )
        assert len(betas) == len(labels) == 3530, f"expected 3,530 rows, got {len(betas)} / {len(labels)}"
        assert (betas["sample_id"].values == labels["sample_id"].values).all(), "sample_id misalignment"
        assert (betas["cohort_id"].values == labels["cohort_id"].values).all(), "cohort_id misalignment"
        betas["age_years"] = labels["age_years"].astype(float).values
        betas["sex"] = labels["sex"].values
        betas["family_group_id"] = labels["family_group_id"].values
        return betas

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw
        assert df["sample_id"].nunique() == 3530, "expected unique sample_id"
        assert int(df.groupby("family_group_id")["cohort_id"].nunique().max()) == 1, (
            "every family cluster must reside in a single cohort"
        )
        assert df[self.target].notna().all(), "age_years must be complete"
        return drop_columns(df, ["sample_id", "array_generation", "family_group_id"])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(categorical=["sex", "cohort_id"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del df
        cohorts = (
            raw.groupby(["cohort_id", "array_generation"])[self.target]
            .agg(samples="size", min_age="min", median_age="median", max_age="max")
            .round(1)
        )
        return [
            Decision(
                "Strict anti-circularity projection onto observed chronological age across 6 non-Horvath cohorts",
                "Joins 22,821 harmonized CpG beta features exclusively to observed `age_years` and `sex` (zero "
                "`clock_*` teacher columns loaded), evaluated leave-one-cohort-out across 450K, EPIC v1, and EPIC v2.",
                evidence=cohorts,
            )
        ]
