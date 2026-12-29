"""Curated dataset definition for `proteingym_v13_indels_dms` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SEQ_PROTEINGYM_INDELS_DMS"
BINARY_MAP = {0: "No", 1: "Yes"}
LEAK_AND_METADATA_DROP = (
    "dms_score",
    "variant_id",
    "dms_id",
    "gene_symbol",
    "taxon",
    "selection_type",
    "gene_pos_key",
)
BINARY_FLAG_FEATURES = ("is_pure_insertion", "is_pure_deletion")


class ProteingymV13IndelsDms(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Does an in-frame insertion or deletion in an unseen protein preserve versus disrupt experimental "
            "protein fitness in ProteinGym v1.3?"
        ),
        use_case=(
            "A protein-engineering or variant-interpretation team predicts whether a candidate insertion or "
            "deletion in an unassayed protein preserves functional fitness from indel-segment, flanking-window, "
            "and global-composition descriptors."
        ),
        row=(
            "One experimentally assayed in-frame protein insertion or deletion from ProteinGym v1.3 Indels "
            "(32,447 variants across 66 assays, 64 unique proteins, and 4 taxonomic domains)."
        ),
        predicted=(
            "ProteinGym's assay-binarized fitness preservation label (`dms_score_bin`: `Yes` fit = 38.29%, "
            "`No` impaired = 61.71%)."
        ),
        known=(
            "75 sequence-derived indel descriptors: indel coordinates and length changes, inserted/deleted "
            "segment biophysical summaries, global amino-acid composition deltas, and 8-residue flanking-window "
            "profiles."
        ),
        split=(
            "Grouped by unique protein (`uniprot_id`, 64 proteins across 1 repeat of 3 folds, 21-22 unseen "
            "proteins per fold), keeping dual assays of the same protein strictly on one side."
        ),
        changes=(
            "Shipped `dms_score_bin` as binary classification, strictly dropped continuous `dms_score` (target "
            "leak) plus assay, taxonomy, selection-protocol, and redundant identifier columns; decoded "
            "`is_pure_insertion`/`is_pure_deletion` to `No`/`Yes` categoricals and grouped on `uniprot_id` "
            "rather than `dms_id`."
        ),
        fit="approximate",
        fit_reason=(
            "Tabular segment and flank descriptors omit 3D structure and evolutionary MSA signals exploited by "
            "protein language models, and two proteins (`S22A1_HUMAN`, `CAPSD_AAV2S`) contribute two distinct "
            "assays with differing fitness criteria."
        ),
    )

    unique_name = "proteingym_v13_indels_dms"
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
                  author={Notin, Pascal and Kollasch, Aaron W and Ritter, Daniel and others},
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
        ProteinGym v1.3 Indels is a curated experimental DMS catalogue with no temporal release split here; holding
        out whole proteins (`uniprot_id`, 64 unique proteins across 66 assays) tests generalization to unmeasured
        proteins while keeping multi-assay proteins on one side of every fold.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_proteingym_indels_dms.parquet`, 1.93 MB, SHA-256
        `d7720b29712d...`), built from ProteinGym v1.3 Indels (`DMS_ProteinGym_indels.zip`, CC BY 4.0). Link
        zero-copy into `local-data-warehouse/proteingym_v13_indels_dms/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_PROTEINGYM_INDELS_DMS` (32,447 protein insertion/deletion variants across
        66 DMS assays and 64 unique `uniprot_id` proteins spanning Human, Eukaryote, Prokaryote, and Virus x 75
        raw numeric features + 7 metadata columns + 2 targets: `dms_score` and `dms_score_bin`, 12,423 positives =
        38.29%, 0% missing values).

        - Task type & target leak fix: ships `dms_score_bin` decoded to `No`/`Yes` as `binary_classification`
          (fixing a BioGAPs registry bug that labeled binary `dms_score_bin` as `continuous_regression`).
          Continuous `dms_score` is STRICTLY DROPPED (`LEAK-10`) because `dms_score_bin` is derived from it.
        - Dropped identifiers and assay metadata: `variant_id`, `dms_id`, `gene_symbol` (1-to-1 with `uniprot_id`),
          `selection_type` (4 assay protocols), `gene_pos_key`, and `taxon` (4 broad taxonomic buckets whose
          positive rates vary from 31.6% in Virus to 47.2% in Eukaryote across these 64 assayed proteins; kept
          strictly sequence/biophysical features only).
        - Grouping on `uniprot_id` (64 proteins), NOT `dms_id` (66 assays): two proteins have two assays each
          (`CAPSD_AAV2S`: designed + library indels, 7,000 rows = 21.57%; `S22A1_HUMAN`: abundance + activity
          indels, 920 rows). Grouping by `uniprot_id` guarantees zero cross-fold variant leakage (`LEAK-17`).
        - Duplicate feature rows (Anomaly): 726 duplicate feature rows (2.24%, with 143 conflicting binary labels =
          0.44%) occur strictly within the same protein group (0 cross-fold copies!), driven primarily by 427
          identical `S22A1_HUMAN` indels assayed for both abundance and transport activity plus multi-residue
          indels sharing identical segment summary statistics. All experimental assay rows are retained.
        - Open review topics: binary `dms_score_bin` (`roc_auc`) vs continuous `dms_score` (`mean_group_pearsonr`,
          `MET-18`), keeping/dropping `taxon`, and zero-shot pLM comparison (`SEL-12`) are surfaced in review.
    """
    splits_comment = """
        Whole proteins (`uniprot_id`, 64 unique proteins across 66 assays, 21-22 unseen proteins per test fold,
        leaf `L-FAMILY.key`) are held out so both dual-assay proteins (`CAPSD_AAV2S` at 21.57% of rows and
        `S22A1_HUMAN`) stay strictly on one side of every split.
    """

    target = "dms_score_bin"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "Notin et al. (2023, ProteinGym v1.3) report multiple criteria (Spearman on continuous scores; AUROC "
            "and MCC on binarized fitness labels) without fixing one binary metric (MET-5, MET-8); the binary "
            "fallback `roc_auc` is declared."
        ),
    )
    grouping = Grouping(
        on="uniprot_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one unique protein (`uniprot_id`, 64 proteins across 66 assays). Grouping on protein "
            "rather than assay keeps dual-assay proteins (`CAPSD_AAV2S` and `S22A1_HUMAN`) strictly together."
        ),
    )
    accepted_check_warnings = {
        "dataset_duplicate_rows": (
            "All 583 exact duplicate rows (1.8%) occur strictly within the same `uniprot_id` group (0.0% cross-"
            "fold exact copies verified across 97,341 test rows in `probe leak`), driven chiefly by 427 identical "
            "`S22A1_HUMAN` indels assayed separately for abundance and activity."
        ),
        "groups_test_groups_few": (
            "64 unique proteins across 66 assays yield 11-27 unseen proteins per fold; `probe group` confirms a "
            "+0.358 IID-vs-grouped gap (0.930 IID vs 0.572 grouped) and genuine cross-protein learnability "
            "(LightGBM 0.576 pooled ROC AUC on 100% of splits; 0.711 mean per-protein AUROC)."
        ),
        "groups_largest_share_high": (
            "`CAPSD_AAV2S` holds 21.6% of rows (7,000/32,447) across two Sinai 2021 AAV2 capsid indel libraries; "
            "keeping both assays inside one protein group prevents cross-assay protein leakage."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        df = df.drop(columns=[c for c in LEAK_AND_METADATA_DROP if c in df.columns])
        decode_map = {self.target: BINARY_MAP, **dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP)}
        df = decode(df, decode_map)
        df["uniprot_id"] = df["uniprot_id"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in BINARY_FLAG_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        dual_assays = raw_df[raw_df["uniprot_id"].isin(["CAPSD_AAV2S", "S22A1_HUMAN"])]
        dual_tbl = dual_assays.groupby(["uniprot_id", "dms_id", "selection_type"])["dms_score_bin"].agg(
            rows="count", pos_rate="mean"
        )
        taxon_tbl = raw_df.groupby("taxon")["dms_score_bin"].agg(rows="count", positives="sum", pos_rate="mean")
        return [
            Decision(
                title="Grouped by uniprot_id (64 proteins) rather than dms_id (66 assays)",
                why=(
                    "`CAPSD_AAV2S` and `S22A1_HUMAN` each appear in two assays (427 exact shared indels across "
                    "S22A1 abundance and activity); grouping by `uniprot_id` yields zero cross-fold copies."
                ),
                evidence=dual_tbl,
            ),
            Decision(
                title="Dropped continuous dms_score and broad taxon metadata",
                why=(
                    "Continuous `dms_score` directly determines `dms_score_bin` (LEAK-10), while `taxon` carries "
                    "assay-composition differences across the 4 taxonomic domains."
                ),
                evidence=taxon_tbl,
            ),
        ]
