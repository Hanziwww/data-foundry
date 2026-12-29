"""Curated dataset definition for `biogaps_distill_hrdetect_brca` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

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
    decode,
    drop_columns,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "HRDETECT_PILOT"
EVAL_FILENAME = "hrdetect_pilot_independent_eval.parquet"

HARMONIZED_MUT_FEATURES = [
    "wes_e_1",
    "wes_e_2",
    "wes_e_3",
    "wes_e_5",
    "wes_e_6",
    "wes_e_8",
    "wes_e_13",
    "wes_e_17",
    "wes_e_18",
    "wes_e_20",
    "wes_e_26",
    "wes_hrd_loh",
    "wes_ins",
    "wes_del_mh_prop",
    "wes_del_rep_prop",
    "wes_del_none_prop",
    "wes_del_mh_count",
    "wes_del_rep_count",
    "wes_del_none_count",
    "wgs_sv_1",
    "wgs_sv_2",
    "wgs_sv_3",
    "wgs_sv_4",
    "wgs_sv_5",
    "wgs_sv_6",
]

TEACHER_AND_LEAK_COLS = [
    "sample_id",
    "patient_id",
    "cancer_type",
    "is_teacher_training_sample",
    "hrdetect_training_sample",
    "hrdetect_teacher_score",
    "hrdetect_teacher_binary_0_7",
    "hrdetect_group",
    "hr_gene_biallelic_or_meth_status",
    "brca_gene",
    "brca_monoallelic",
    "treatment_response",
    "treatment_endpoint_type",
    "treatment_time_years",
    "treatment_event_indicator",
    "include_act_analysis",
    "scanb_os_years",
    "scanb_os_event",
    "scanb_idfs_years",
    "scanb_idfs_event",
]

SCANB_ONLY_COLS = [
    "panel_tp53_mut",
    "panel_pik3ca_mut",
    "panel_pten_mut",
    "panel_rb1_mut",
    "panel_cdkn2a_mut",
    "panel_myc_amp",
    "panel_mcl1_amp",
    "panel_egfr_amp",
    "panel_ccne1_amp",
    "panel_terc_amp",
    "panel_ploidy",
    "panel_tumor_fraction",
    "wes_ai",
    "wes_lst",
    "wes_hrd_scar",
    "wes_n_subs",
    "wes_n_indels",
    "wgs_n_rearrangements",
]


class BiogapsDistillHrdetectBrca(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a solid tumor carry biallelic BRCA1/2 deficiency based on somatic mutational signatures?",
        use_case=(
            "A molecular tumor board predicts biallelic BRCA1/2 homologous recombination deficiency from somatic "
            "mutational signatures and rearrangement patterns to prioritize patients for PARP-inhibitor or platinum "
            "therapy across unseen clinical cohorts."
        ),
        row=(
            "One independent solid-tumor patient across five non-training validation cohorts (SCAN-B TNBC and "
            "four Davies 2017 breast/ovarian/pancreatic cohorts; 495 patients, zero HRDetect training overlap)."
        ),
        predicted=(
            "Whether the tumor has independent genetic biallelic BRCA1 or BRCA2 inactivation ('Yes', 76 patients = "
            "15.4%) versus BRCA-proficient ('No', 419 patients = 84.6%)."
        ),
        known=(
            "Twenty-five harmonized somatic mutational-signature exposures, HRD-LOH, indel microhomology/repeat "
            "counts and proportions, and structural-variant signature counts."
        ),
        split=(
            "Leave-one-cohort-out across the five independent validation studies so every test fold evaluates "
            "cross-cohort generalization to a clinical cohort unseen in training."
        ),
        changes=(
            "Strictly excludes all HRDetect teacher scores and post-baseline survival/treatment outcomes (anti-"
            "circularity projection targeting observed biallelic BRCA1/2 status only), drops 18 SCAN-B-only "
            "columns that are 100% missing in the four Davies cohorts, and uses leave-one-cohort-out splits."
        ),
        fit="approximate",
        fit_reason=(
            "Predicting independent biallelic BRCA1/2 status from somatic mutational signatures matches precision-"
            "oncology HRD triage, but the 495-patient cohort spans five heterogeneous retrospective studies including "
            "one small 9-patient neoadjuvant cohort."
        ),
    )

    unique_name = "biogaps_distill_hrdetect_brca"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nm.4292",
            license="Open Academic / Supplementary Data (Davies 2017; Staaf 2019; BioGAPs Tier A)",
            year="2017",
            bibtex="""
                @article{davies2017hrdetect,
                  title = {HRDetect is a predictor of BRCA1 and BRCA2 deficiency based on mutational signatures},
                  author = {Davies, Helen and Glodzik, Dominik and Morganella, Sandro and Yates, Lucy R and Staaf, Johan and Zou, Xueqing and Ramakrishna, Manasa and Martin, Sancha and Boyault, Sandrine and Sieuwerts, Anieta M and Simpson, Peter T and King, Tari A and Raine, Keiran and Eyfjord, Jorunn Erla and Kong, Gu and Borg, {\\AA}ke and Birney, Ewan and Stunnenberg, Hendrik G and van de Vijver, Marc and B{\\o}rresen-Dale, Anne-Lise and Martens, John W M and Span, Paul N and Lakhani, Sunil R and Vincent-Salomon, Anne and Sotiriou, Christos and Tutt, Andrew and Thompson, Alastair M and Van Laere, Steven and Richardson, Andrea L and Viari, Alain and Campbell, Peter J and Stratton, Michael R and Nik-Zainal, Serena},
                  journal = {Nature Medicine},
                  volume = {23},
                  pages = {517--525},
                  year = {2017},
                  doi = {10.1038/nm.4292}
                }
            """,
        ),
        Source(
            role="part",
            name="SCAN-B Triple-Negative Breast Cancer WGS Cohort (Staaf et al. 2019)",
            platform="Other",
            url="https://doi.org/10.1038/s41591-019-0582-4",
            license="Open Academic / Supplementary Data",
            year="2019",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "The five clinical validation cohorts were profiled retrospectively without patient enrollment dates; "
            "leave-one-cohort-out grouping evaluates generalization to unseen clinical studies and cancer sites, "
            "leaving temporal sequencing-era drift untested."
        ),
    )
    download_description = """
        Source file originates from Davies et al. (Nat Med 2017) and Staaf et al. (SCAN-B, Nat Med 2019)
        non-training validation cohorts compiled in BioGAPs Tier A (`DISTILLATION/HRDETECT_PILOT`,
        `hrdetect_pilot_independent_eval.parquet`, 495 patients strictly excluding the 560 HRDetect training
        tumors). Link zero-copy into `local-data-warehouse/biogaps_distill_hrdetect_brca/` via
        `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `hrdetect_pilot_independent_eval.parquet` from BioGAPs Tier A (`DISTILLATION/HRDETECT_PILOT`,
        495 independent tumor patients across 5 cohorts, verified `is_teacher_training_sample == False` on 100% of rows).

        - STRICT ANTI-CIRCULARITY PROJECTION (`BIO-DISTILL`, `SEL-5`, `LEAK-10`): BioGAPs isolates `HRDETECT_PILOT`
          as a distillation-teacher module; predicting `hrdetect_teacher_score` is excluded under `SEL-5`. This
          projection strictly targets the independent observed genetic ground truth `brca_biallelic_status` (76
          positives = 15.35%, decoded to `"No"`/`"Yes"` per `CLEAN-25`) and strips EVERY teacher column
          (`hrdetect_teacher_score`, `hrdetect_teacher_binary_0_7`, `hrdetect_group`), related label leak
          (`hr_gene_biallelic_or_meth_status`, `brca_gene`, `brca_monoallelic`), and post-baseline survival/treatment
          outcome (`treatment_*`, `include_act_analysis`, `scanb_*`).
        - Cohort-only block removal (`LEAK-13`, `CLEAN-5`): 18 raw columns (`panel_*`, `wes_ai`, `wes_lst`,
          `wes_hrd_scar`, `wes_n_subs`, `wes_n_indels`, `wgs_n_rearrangements`) are 100% present in `SCAN_B_TNBC`
          (n=237) and 100% NaN across all 4 Davies 2017 cohorts (n=258). Dropping them prevents cohort-identity
          leakage via missingness and leaves 25 harmonized somatic mutational-signature and SV features present
          across the cohorts (except `wes_e_1` which is unrecorded in the 9-patient `DAVIES2017_NEOADJUVANT_PRE`
          cohort, accepted cleanly under `splits_feature_missing_in_test`).
        - Dropped: `sample_id`, `patient_id`, `cancer_type` (1:1 confounded with cohort), 20 teacher/outcome/leak
          columns, and 18 SCAN-B-only columns.
        - Split (`L-PLACE.groups`): `GroupedSplits(kind="leave_one_group_out")` on `cohort` (5 independent clinical
          studies; all 5 cohorts contain both classes: SCAN_B_TNBC 32/237, Ovarian 30/73, Breast 7/80, Pancreatic
          5/96, Neoadjuvant 2/9).
    """

    target = "brca_biallelic_status"
    problem_type = "binary_classification"
    metric = Metric.source(
        "roc_auc",
        original="ROC-AUC",
        reference="https://doi.org/10.1038/nm.4292",
    )
    grouping = Grouping(
        on="cohort",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one independent clinical validation study (`cohort`, 5 cohorts: SCAN-B TNBC and four "
            "Davies 2017 breast, ovarian, pancreatic, and neoadjuvant cohorts). Leave-one-cohort-out tests "
            "cross-cohort HRD generalization."
        ),
    )
    grouped_splits = GroupedSplits(kind="leave_one_group_out")
    splits_comment = (
        "Leave-one-cohort-out across the five independent validation studies evaluates clinical transfer to an "
        "unseen hospital cohort and tumor type without any HRDetect training-set overlap."
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Five independent clinical validation studies form a leave-one-cohort-out deployment split "
            "(matching multi-hospital clinical transfer precedents); every cohort holds both classes."
        ),
        "groups_largest_share_high": (
            "SCAN_B_TNBC holds 237/495 patients (47.9%) as the largest of the five independent WGS/WES HRD "
            "cohorts in the published validation panel."
        ),
        "splits_test_minority_few": (
            "Three of the five external validation cohorts hold 2, 5, and 7 biallelic BRCA1/2 positives "
            "(76 positives total across 495 patients, BIO-TP5 Tier 1 total N_min >= 15); surfaced in review "
            "for curator sign-off on retaining the 9-patient neoadjuvant cohort."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename=EVAL_FILENAME)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 495, f"expected 495 independent HRD patients, got {len(df)}"
        assert not bool(df["is_teacher_training_sample"].any()), "teacher training samples must be excluded"
        assert df["patient_id"].nunique() == len(df), "expected 1 tumor per patient"
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        df = drop_columns(df, [*TEACHER_AND_LEAK_COLS, *SCANB_ONLY_COLS])
        expected_cols = {"cohort", self.target, *HARMONIZED_MUT_FEATURES}
        assert set(df.columns) == expected_cols, f"unexpected columns: {set(df.columns) ^ expected_cols}"
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(categorical=["cohort"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        cohorts = (
            raw.groupby("cohort")[self.target]
            .agg(patients="size", brca_biallelic="sum", rate="mean")
            .assign(rate=lambda x: (100.0 * x["rate"]).round(1))
        )
        summary = pd.DataFrame(
            {
                "count": [
                    len(raw),
                    int(raw["is_teacher_training_sample"].sum()),
                    len(TEACHER_AND_LEAK_COLS),
                    len(SCANB_ONLY_COLS),
                    len(HARMONIZED_MUT_FEATURES),
                    int((df[self.target] == "Yes").sum()),
                ]
            },
            index=[
                "independent non-training patients",
                "teacher training patients present (must be 0)",
                "teacher/outcome/leak columns dropped",
                "SCAN-B-only columns dropped (100% NaN in Davies cohorts)",
                "harmonized mutational-signature features kept",
                "observed biallelic BRCA1/2 positives",
            ],
        )
        return [
            Decision(
                "Strict anti-circularity projection onto independent biallelic BRCA1/2 status",
                "Drops all HRDetect teacher scores, survival/treatment outcomes, and 18 SCAN-B-only columns to "
                "yield 25 harmonized somatic mutational features.",
                evidence=summary,
            ),
            Decision(
                "Leave-one-cohort-out across five independent non-training cohorts",
                "Every independent cohort holds both classes; zero HRDetect training samples enter the split.",
                evidence=cohorts,
            ),
        ]
