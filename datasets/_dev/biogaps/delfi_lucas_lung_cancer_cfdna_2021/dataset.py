"""Curated dataset definition for `delfi_lucas_lung_cancer_cfdna_2021` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)

from _biogaps_utils import load_biogaps_parquet  # noqa: E402

from data_foundry.definition import (  # noqa: E402
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
    decode,
)

BIOGAPS_ID = "ME2_DELFI_LUCAS_2021"
BINARY_MAP = {0: "No", 1: "Yes"}
NON_FEATURE_DROP = (
    "sample_id",
    "collection_site",
    "tissue_of_origin",
    "disease_state",
    "dataset_id",
    "assay",
)


class DelfiLucasLungCancerCfdna2021(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a patient's plasma cell-free DNA fragmentome indicate lung cancer?",
        use_case=(
            "A thoracic oncology or pulmonary clinic uses a blood-based cell-free DNA (cfDNA) fragmentomics test "
            "(DELFI) to triage patients at risk for lung cancer or presenting with indeterminate pulmonary findings "
            "toward low-dose CT imaging and diagnostic biopsy."
        ),
        row=(
            "One plasma cfDNA draw profiled by low-coverage whole-genome fragmentomics (796 draws from 792 unique "
            "patients across the prospective LUCAS Denmark discovery cohort and an external validation cohort)."
        ),
        predicted="Whether the patient has histologically confirmed lung or thoracic cancer (`Yes`) versus non-cancer (`No`).",
        known=(
            "985 GC-corrected plasma cfDNA fragmentomic features measuring regional short-to-long fragment ratios, "
            "fragment-length summaries, and chromosomal-arm z-scores."
        ),
        split=(
            "Grouped by `patient_id` (792 unique donors across 20 repeats of 3 folds), preventing the 4 repeat-draw "
            "patients from appearing in both train and test."
        ),
        changes=(
            "Grouped by `patient_id` to block repeat draws, dropped `collection_site`, `tissue_of_origin`, "
            "`disease_state`, and sample identifiers, and recoded `cancer_status` to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "The prospective LUCAS Denmark discovery cohort (35.3% cancer, including 87 benign pulmonary controls) "
            "is pooled with a separate validation cohort (10.7% cancer, healthy controls only), enriching prevalence "
            "and mixing control designs relative to a single clinical screening population; clinical covariates "
            "(smoking, age, CEA, CT nodule status) are absent from this fragmentomics-only matrix."
        ),
    )

    unique_name = "delfi_lucas_lung_cancer_cfdna_2021"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GitHub",
            url="https://github.com/cancer-genomics/reproduce_lucas_wflow",
            license="Open Academic (cancer-genomics DELFI reproducibility repository, Mathios et al. 2021)",
            year="2021",
            bibtex="""
                @article{mathios2021detection,
                  title={Detection and characterization of lung cancer using cell-free DNA fragmentomes},
                  author={Mathios, Dimitrios and Johansen, Julia S and Cristiano, Stephen and Medina, Jamie E and
                          Phallen, Jillian and Larsen, Kristin R and Bruhm, Daniel C and Niknafs, Noushin and
                          Ferreira, Leonardo and Adleff, Vilmos and others},
                  journal={Nature Communications},
                  volume={12},
                  number={1},
                  pages={5060},
                  year={2021},
                  doi={10.1038/s41467-021-24994-w}
                }
            """,
        ),
    )
    time_basis = TimeBasis(
        "ForcedGroupedFromTemporal",
        """
        clinical cohorts were recruited over time, but the harmonized fragmentomics release carries no blood-draw
        calendar date per sample, so evaluation groups by patient (`patient_id`) to block repeat draws rather than
        splitting on time.
        """,
    )
    split_leaf = "L-FORCED.groups"
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`me2_delfi_lucas_2021.parquet`, 4.1 MB, SHA-256 `5b14d0d76fe8...`),
        assembled from the open Mathios et al. (2021) DELFI LUCAS GitHub workflow
        (`https://github.com/cancer-genomics/reproduce_lucas_wflow`). Link zero-copy into
        `local-data-warehouse/delfi_lucas_lung_cancer_cfdna_2021/` via `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `ME2_DELFI_LUCAS_2021` (796 plasma samples from 792 unique donors x 985 harmonized
        GC-corrected DELFI fragmentomic features, 0% missing values).

        - Prediction point: blood is drawn for cfDNA fragmentomic sequencing prior to or during diagnostic lung-cancer
          workup; the model estimates cancer presence (`cancer_status`) strictly from the 985 fragmentomic features.
        - Target: `cancer_status` decoded from `{0, 1}` to `No` (621 non-cancer: 534 healthy + 87 benign pulmonary
          nodules) and `Yes` (175 cancers: 86 adenocarcinoma, 29 squamous, 15 lung metastases, 11 SCLC, 9 large-cell,
          and rarer thoracic malignancies; 22.0% positive).
        - Features: all 985 numeric GC-corrected fragmentation-ratio and chromosomal-arm features (0 constant, 0 all-NaN,
          0 non-finite values; univariate `row_sum` AUROC = 0.517, ruling out trivial library-depth leakage).
        - Dropped: `sample_id` (identifier), `tissue_of_origin` and `disease_state` (direct target-revealing diagnosis
          labels, LEAK-10), `collection_site` (study/cohort label with a 3.3x cancer prevalence shift between
          `LUCAS_Denmark_Discovery` at 35.3% and `Validation_Cohort` at 10.7%, LEAK-33), `dataset_id`, and `assay`
          (constants).
        - Grouping: 4 donors contribute 2 plasma draws each (796 rows across 792 `patient_id` values), so `patient_id`
          is retained exclusively as the group key and withheld from `X` (LEAK-17, SPLIT-24).
        - Limitations: clinical covariates from the original paper (age, smoking pack-years, CEA, CT nodule status) are
          not present in the harmonized fragmentomic Parquet (USE-4, USE-6); site-level prevalence and control-mix shift
          (`LUCAS_Denmark_Discovery` includes 87 benign nodules vs 0 in `Validation_Cohort`) represents selection bias
          (BIO-CC).
    """
    splits_comment = """
        Grouped by `patient_id` (792 unique donors across 20 repeats x 3 folds, leaf `L-FORCED.groups`) so the 4
        repeat-draw patients never cross train/test boundaries (LEAK-17, SPLIT-24). Only two study sites exist
        (`LUCAS_Denmark_Discovery` n=365 vs `Validation_Cohort` n=431), which is too few groups for leave-one-site-out
        CV (SPLIT-33); site transfer remains an auxiliary external-validation check in BioGAPs.
    """

    target = "cancer_status"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Mathios et al. (2021) evaluate DELFI across ROC-AUC and stage-stratified sensitivities at fixed "
            "specificity cutoffs (e.g. 80% specificity) without fixing one threshold-free primary ranking criterion "
            "(MET-5, MET-8, BIO-MET); the binary classification fallback `roc_auc` aligns directly with the paper's "
            "headline ROC-AUC reporting."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_group",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one unique patient (`patient_id`, 792 donors across 796 plasma draws, including 4 repeat-draw "
            "donors). Holding out whole patients ensures repeat blood draws from the same individual never leak across "
            "train and test folds."
        ),
    )
    accepted_check_warnings = {
        "groups_not_clustered": (
            "788 of 792 donors contribute a single draw while 4 donors contribute 2 repeat draws (796 rows total), so "
            "nearest-neighbour within-group clustering is near zero by construction; grouping on `patient_id` remains "
            "strictly mandatory under LEAK-17 and SPLIT-24 so the 4 repeat-draw patients never span train and test."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        df = df.drop(columns=[c for c in NON_FEATURE_DROP if c in df.columns])
        df = decode(df, {"cancer_status": BINARY_MAP})
        df["patient_id"] = df["patient_id"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes()

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        site_tbl = pd.crosstab(raw_df["collection_site"], raw_df["disease_state"], margins=True)
        dup_donors = int((raw_df["patient_id"].value_counts() > 1).sum())
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw_df),
                    int(raw_df["patient_id"].nunique()),
                    dup_donors,
                    len(df.columns) - 2,
                    int((df["cancer_status"] == "Yes").sum()),
                    int((df["cancer_status"] == "No").sum()),
                ]
            },
            index=pd.Index(
                [
                    "plasma draws (rows)",
                    "unique patients (`patient_id`)",
                    "repeat-draw patients (>1 row)",
                    "fragmentomic features",
                    "cancer_status == Yes",
                    "cancer_status == No",
                ],
                name="metric",
            ),
        )
        return [
            Decision(
                title="Grouped by patient to block repeat plasma draws",
                why=(
                    "Four donors appear twice across the 796 draws; grouping on `patient_id` guarantees disjoint "
                    "donors across train and test folds (LEAK-17, SPLIT-24)."
                ),
                evidence=summary,
            ),
            Decision(
                title="Dropped collection_site and disease_state metadata",
                why=(
                    "`disease_state` and `tissue_of_origin` encode the diagnosis directly (LEAK-10), while "
                    "`collection_site` exhibits a 3.3x cancer-prevalence shift and different control mixes (LEAK-33)."
                ),
                evidence=site_tbl,
            ),
        ]
