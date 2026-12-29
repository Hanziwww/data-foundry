"""Curated dataset definition for `proteingym_v13_clinical_substitutions_dms` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    import pandas as pd

BIOGAPS_ID = "SEQ_PROTEINGYM_CLINICAL_DMS"
BINARY_MAP = {0: "No", 1: "Yes"}
LEAK_AND_METADATA_DROP = (
    "dms_score",
    "variant_id",
    "dms_id",
    "uniprot_id",
    "selection_type",
    "gene_pos_key",
)
DUPLICATE_FEATURE_DROP = (
    "aa_pos",
    "is_proline_gain",
    "is_proline_loss",
    "is_glycine_gain",
    "is_glycine_loss",
)
ONE_HOT_PREFIXES = ("wt_aa_", "mut_aa_")
BINARY_FLAG_FEATURES = (
    "charge_sign_flip",
    "is_cysteine_change",
    "is_aromatic_change",
    "wt_aromatic",
    "mut_aromatic",
    "wt_aliphatic",
    "mut_aliphatic",
)
CATEGORICAL_FEATURES = ("wt_aa", "mut_aa", *BINARY_FLAG_FEATURES)


class ProteingymV13ClinicalSubstitutionsDms(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does a single amino-acid substitution in an unseen human clinical protein preserve versus disrupt "
            "experimental protein fitness in ProteinGym v1.3?"
        ),
        use_case=(
            "A clinical-genetics or protein-engineering team screens missense variants in unassayed human "
            "disease proteins for functional fitness preservation versus loss using sequence-derived "
            "physicochemical and local-window descriptors."
        ),
        row=(
            "One experimentally assayed human clinical missense substitution from ProteinGym v1.3 (102,057 "
            "variants across 36 human disease proteins and 6,831 protein sites)."
        ),
        predicted=(
            "ProteinGym's assay-binarized fitness preservation label (`dms_score_bin`: `Yes` fit = 57.38%, "
            "`No` impaired = 42.62%)."
        ),
        known=(
            "111 tabular substitution descriptors (categorical `wt_aa` and `mut_aa`, BLOSUM62, Grantham, "
            "physicochemical deltas and binary flags), relative sequence position, 5- and 15-residue window "
            "profiles, and protein composition summaries."
        ),
        split=(
            "Grouped by human protein (`gene_symbol`, 36 proteins across 1 repeat of 3 folds, 12 unseen "
            "proteins per test fold), preventing protein-constant features from fingerprinting assays."
        ),
        changes=(
            "Shipped `dms_score_bin` as binary classification, strictly dropped continuous `dms_score` (target "
            "leak), kept source `wt_aa` and `mut_aa` as categoricals and dropped 40 one-hot AA columns plus 5 "
            "exact duplicates (`aa_pos`, `is_proline_*`, `is_glycine_*`), and decoded 7 binary flags to `No`/`Yes`."
        ),
        fit="approximate",
        fit_reason=(
            "Tabular sequence-window descriptors omit evolutionary MSA alignments and 3D structure exploited "
            "by zero-shot protein language models, and per-assay binarization thresholds vary across the 36 "
            "assays (20.5%-85.0% positive)."
        ),
    )

    unique_name = "proteingym_v13_clinical_substitutions_dms"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.48550/arXiv.2312.01241",
            license="CC BY 4.0",
            year="2023",
            bibtex="""
                @inproceedings{notin2023proteingym,
                  title={ProteinGym: Large-Scale Benchmarks for Protein Fitness Prediction and Design},
                  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and van Niekerk, Lood and Paul, Steffanie
                          and Spinner, Han and Rollins, Nathan J and Shaw, Ada and Orenbuch, Rose and Weitzman, Ruben
                          and Frazer, Jonathan and Dias, Mafalda and Franceschi, Dinko and Gal, Yarin and Marks, Debora S},
                  booktitle={Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks},
                  year={2023},
                  doi={10.48550/arXiv.2312.01241}
                }
            """,
        ),
    )
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        ProteinGym v1.3 is a curated DMS catalogue with no temporal release split here; holding out whole human
        clinical proteins (`gene_symbol`, 36 unique proteins) evaluates generalization to unmeasured disease genes.
        Alternative continuous ranking on `dms_score` and zero-shot pLM comparisons are documented in review.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_proteingym_clinical_dms.parquet`, 3.97 MB, SHA-256
        `e693489ea141...`), built from the 36 human clinical DMS assays in ProteinGym v1.3
        (`DMS_ProteinGym_substitutions.zip`, CC BY 4.0). Link zero-copy into
        `local-data-warehouse/proteingym_v13_clinical_substitutions_dms/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_PROTEINGYM_CLINICAL_DMS` (102,057 human clinical missense variants across
        36 unique proteins/assays x 153 raw numeric features + 9 metadata columns + 2 targets: continuous
        `dms_score` and binary `dms_score_bin`, 58,560 positives = 57.38%, 0% missing values).

        - Task type & target leak fix: ships `dms_score_bin` decoded to `No`/`Yes` as `binary_classification`
          (correcting a BioGAPs registry bug that labeled binary `dms_score_bin` as `continuous_regression`).
          Continuous `dms_score` is STRICTLY DROPPED (`LEAK-10`) because `dms_score_bin` is thresholded directly
          from `dms_score` per assay.
        - Dropped identifiers and assay metadata: `variant_id`, `dms_id`, `uniprot_id` (1-to-1 with `gene_symbol`),
          `selection_type` (5 experimental assay selection protocols), `gene_pos_key`.
        - Reversed one-hot blocks (`CLEAN-12`, `CLEAN-13`), dropped duplicates (`CLEAN-5`), and typed binary flags
          (`CLEAN-14`): kept source `wt_aa` and `mut_aa` as categoricals and dropped all 40 one-hot `wt_aa_*`/
          `mut_aa_*` columns plus 5 redundant/duplicate columns (`aa_pos` = `aa_pos_num`, `is_proline_gain/loss`,
          `is_glycine_gain/loss`); decoded 7 binary substitution flags to `No`/`Yes` categoricals, leaving 111
          clean features (9 categorical, 102 numeric; 0 NaNs, 0 duplicate rows).
        - Grouping: `gene_symbol` (36 human proteins, 1-to-1 with `uniprot_id` and `dms_id`, max share 3.45% on
          `S22A1`/`PPM1D`) is held out whole (`L-FAMILY.key`) so the 27 protein-constant `prot_*` features cannot
          memorize assay-specific positive rates (`0.205-0.850`).
        - Open review topics: binary `dms_score_bin` (`roc_auc`) vs continuous `dms_score` (`mean_group_pearsonr`,
          `MET-18`), partial overlap with `mavedb_human_multiassay_variants` (`PROV-6`), and comparison against
          zero-shot protein language models (`SEL-12`) are surfaced in the curation record review.
    """
    splits_comment = """
        Whole human clinical proteins (`gene_symbol`, 36 unique proteins, 796-3,517 variants each, max share 3.45%)
        are held out across 3-fold CV (12 unseen proteins per test fold, leaf `L-FAMILY.key`), preventing
        protein-constant features from leaking per-assay positive rates across folds.
    """

    target = "dms_score_bin"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Notin et al. (2023, ProteinGym v1.3) report multiple evaluation criteria across DMS tasks (per-assay "
            "Spearman on continuous scores; AUROC and MCC on binarized clinical labels) without fixing a single "
            "binary criterion (MET-5, MET-8); the binary fallback `roc_auc` aligns with ProteinGym's headline AUROC."
        ),
    )
    grouping = Grouping(
        on="gene_symbol",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one human clinical protein (`gene_symbol`, 36 unique proteins 1-to-1 with `uniprot_id` "
            "and `dms_id`). Holding out whole proteins prevents protein-level features from fingerprinting "
            "assay-specific fitness cutoffs across train and test."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "36 human clinical DMS proteins (796-3,517 variants each) yield 11-13 unseen proteins per test fold; "
            "`probe group` confirms a large +0.227 IID-vs-grouped gap and real cross-protein signal (RF 0.633, "
            "LightGBM 0.624, linear 0.577 ROC AUC, beating dummy on 100% of splits)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        oh_cols = [c for c in df.columns if c.startswith(ONE_HOT_PREFIXES)]
        to_drop = list(LEAK_AND_METADATA_DROP) + list(DUPLICATE_FEATURE_DROP) + oh_cols
        df = df.drop(columns=[c for c in to_drop if c in df.columns])
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["gene_symbol"] = df["gene_symbol"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        assay_tbl = (
            raw_df.groupby("gene_symbol")
            .agg(
                rows=("dms_score_bin", "count"),
                pos_rate=("dms_score_bin", "mean"),
                score_mean=("dms_score", "mean"),
                score_std=("dms_score", "std"),
            )
            .sort_values("rows", ascending=False, kind="stable")
        )
        return [
            Decision(
                title="Shipped binary dms_score_bin, dropped dms_score + 5 duplicates, and reversed 40 AA one-hot cols",
                why=(
                    "Continuous `dms_score` spans incompatible assay scales (means -8.21 to +2.78) and directly "
                    "determines `dms_score_bin` (LEAK-10); 5 exact duplicates and 40 one-hot AA columns are "
                    "dropped in favor of source `wt_aa`/`mut_aa` categoricals (CLEAN-5, CLEAN-12, CLEAN-13)."
                ),
                evidence=assay_tbl.head(12),
            ),
        ]
