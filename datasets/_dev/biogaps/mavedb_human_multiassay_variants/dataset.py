"""Curated dataset definition for `mavedb_human_multiassay_variants` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "SEQ_MAVEDB_HUMAN_MULTIASSAY"
BINARY_MAP = {0: "No", 1: "Yes"}
METADATA_DROP = (
    "variant_id",
    "urn",
    "assay_name",
    "chrom",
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


class MavedbHumanMultiassayVariants(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "How strongly does a missense substitution alter protein function relative to other variants "
            "within the same unmeasured human clinical gene in MaveDB?"
        ),
        use_case=(
            "A clinical-genetics or functional-genomics researcher ranks candidate missense variants within an "
            "unassayed human disease gene from sequence-derived substitution and local-window descriptors "
            "prior to multiplexed functional testing or VUS curation."
        ),
        row=(
            "One experimentally assayed human missense variant across 15 clinical MaveDB deep mutational "
            "scanning (DMS) score sets (52,943 variants across 15 human genes and 3,297 protein positions)."
        ),
        predicted=(
            "The continuous experimental MaveDB functional score (`mave_score`) on each assay's native scale, "
            "evaluated by mean within-gene Pearson correlation (`mean_group_pearsonr`)."
        ),
        known=(
            "111 tabular biophysical substitution descriptors (categorical `wt_aa` and `mut_aa`, BLOSUM62, "
            "Grantham, physicochemical deltas and binary flags), relative position, 5- and 15-residue sequence "
            "windows, and whole-protein composition summaries."
        ),
        split=(
            "Grouped by human gene (`gene_symbol`, 15 genes across 1 repeat of 3 folds, 5 unseen genes per "
            "test fold), with all variants of a test gene visible together (`context='all_rows'`)."
        ),
        changes=(
            "Kept source `wt_aa` and `mut_aa` as categoricals and dropped 40 one-hot AA columns plus 5 exact "
            "duplicates (`aa_pos`, `is_proline_*`, `is_glycine_*`); decoded 7 binary substitution flags to "
            "`No`/`Yes` categoricals, dropped identifiers/coordinates, and declared within-gene "
            "`mean_group_pearsonr` to cancel incompatible assay scales."
        ),
        fit="approximate",
        fit_reason=(
            "Raw MaveDB scores span incompatible experimental assay scales (78.0% between-gene variance), "
            "only 15 human genes are present (5 per test fold), and tabular descriptors omit evolutionary MSA "
            "features used by protein language models."
        ),
    )

    unique_name = "mavedb_human_multiassay_variants"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1186/s13059-019-1845-6",
            license="CC0 / CC BY 4.0 (MaveDB open score sets)",
            year="2019",
            bibtex="""
                @article{esposito2019mavedb,
                  title={MaveDB: an open-source platform to distribute and interpret data from multiplexed assays of variant effect},
                  author={Esposito, Daniel and Weile, Jochen and Shendure, Jay and Starita, Lea M and Papenfuss, Anthony T
                          and Roth, Frederick P and Fowler, Douglas M and Rubin, Alan F},
                  journal={Genome Biology},
                  volume={20},
                  pages={223},
                  year={2019},
                  doi={10.1186/s13059-019-1845-6}
                }
            """,
        ),
    )
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        MaveDB is an expanding experimental DMS catalogue with no temporal release split in this extract; holding out
        whole human genes (`gene_symbol`, 15 clinical genes) evaluates variant ranking inside unseen proteins.
        Cross-assay scale calibration and unseen experimental modalities remain untested.
        """,
    )
    download_description = """
        Harmonized BioGAPs Tier-A Parquet (`seq_mavedb_human_multiassay.parquet`, 1.87 MB, SHA-256
        `25491e0e63f2...`), compiled from 15 human clinical MaveDB REST API v1 score sets (CC0 / CC BY 4.0).
        Link zero-copy into `local-data-warehouse/mavedb_human_multiassay_variants/` via
        `_biogaps_utils.ensure_warehouse_link()`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SEQ_MAVEDB_HUMAN_MULTIASSAY` (52,943 human missense variants across 15 unique
        clinical genes/URNs x 153 raw numeric features + 9 metadata columns + continuous `mave_score`, 0% missing;
        note BioGAPs prose mentions 16 score sets while the Parquet holds 15 unique URNs/genes).

        - Target & metric (`MET-18`): `mave_score` is retained on each assay's native experimental scale (`MAPK1`
          mean +6.32 vs `MSH2` mean -2.77; 77.98% of pooled target variance lies between genes!). Pooled RMSE
          primarily measures arbitrary unpredictable between-assay scale offsets; `mean_group_pearsonr` on
          `gene_symbol` evaluates within-gene variant ranking directly and is invariant to per-assay mean and
          positive scale shifts (matching `huesken_sirna_efficacy` and `protein_model_quality_rf_pcp`).
        - Dropped identifiers and coordinates: `variant_id`, `urn`, `assay_name`, `chrom`, `gene_pos_key`.
        - Reversed one-hot blocks (`CLEAN-12`, `CLEAN-13`), dropped duplicates (`CLEAN-5`), and typed binary flags
          (`CLEAN-14`): kept source `wt_aa` and `mut_aa` as categoricals and dropped all 40 one-hot `wt_aa_*`/
          `mut_aa_*` columns plus 5 redundant/duplicate columns (`aa_pos` = `aa_pos_num`, `is_proline_gain/loss`,
          `is_glycine_gain/loss`); decoded 7 binary substitution flags to `No`/`Yes` categoricals, leaving 111
          clean features (9 categorical, 102 numeric; 0 NaNs, 0 duplicate rows).
        - Protein-constant features (`prot_*`): 27 whole-protein composition features (`prot_seq_len`,
          `prot_aa_frac_*`, `prot_mean_mw`, etc.) are constant within each gene. Under gene-grouped CV they cannot
          identify held-out test genes, and `mean_group_pearsonr` cancels any constant per-gene shift; audited in
          `probe leak` and `probe group`.
        - Note: partial `PROV-6` gene overlap exists with `proteingym_v13_clinical_substitutions_dms` (7 genes:
          BRCA1, CALM1, MSH2, PTEN, TPMT, UBE2I, VKORC1), and zero-shot protein language model comparison (`SEL-12`)
          is surfaced explicitly in the curation record review.
    """
    splits_comment = """
        Whole human clinical genes (`gene_symbol`, 15 genes, 2,150-4,017 variants per gene, max share 7.59% on
        `PRKN`) are held out across 3-fold CV (5 unseen genes per test fold, leaf `L-FAMILY.key`). All variants of
        a held-out gene are ranked together (`context='all_rows'`). With 5 test genes per fold, fold spread is
        descriptive across these 15 clinical DMS panels.
    """

    target = "mave_score"
    problem_type = "regression"
    metric = Metric.from_context(
        "mean_group_pearsonr",
        reason=(
            "Each of the 15 MaveDB score sets reports functional fitness on its own assay-specific numeric scale "
            "(means span -2.77 on MSH2 to +6.32 on MAPK1; 77.98% of pooled variance is between-gene assay offset), "
            "while the clinical use case ranks variants within one gene (MET-18, BIO-MET). `mean_group_pearsonr` "
            "on `gene_symbol` scores within-gene ranking and cancels arbitrary assay shifts and positive scales."
        ),
        inputs={"group": "gene_symbol"},
    )
    grouping = Grouping(
        on="gene_symbol",
        labels="per_sample",
        prediction_unit="row",
        context="all_rows",
        definition=(
            "One group is one human clinical gene / MaveDB DMS score set (`gene_symbol`, 15 unique genes 1-to-1 "
            "with `urn`). Holding out whole genes prevents protein-level features from memorizing assay-specific "
            "score offsets; all candidate variants of a gene are scored together (`all_rows`)."
        ),
    )
    accepted_check_warnings = {
        "groups_test_groups_few": (
            "15 human clinical DMS genes (2,150-4,017 variants each) yield 5 unseen genes per fold. Generic pooled "
            "R^2 fails due to 78.0% cross-assay scale variance (`probe group` split gap +13.15), confirming gene "
            "blocking and `MET-18`; on the declared `mean_group_pearsonr`, LightGBM (+0.173), RF (+0.168), and "
            "linear (+0.162) all beat dummy (0.000) on 100% of splits."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        return {"main": load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=True)}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        df = raw["main"].copy()
        oh_cols = [c for c in df.columns if c.startswith(ONE_HOT_PREFIXES)]
        to_drop = list(METADATA_DROP) + list(DUPLICATE_FEATURE_DROP) + oh_cols
        df = df.drop(columns=[c for c in to_drop if c in df.columns])
        df = decode(df, dict.fromkeys(BINARY_FLAG_FEATURES, BINARY_MAP))
        df["gene_symbol"] = df["gene_symbol"].astype("string")
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[c for c in CATEGORICAL_FEATURES if c in df.columns])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        raw_df = raw["main"]
        gene_tbl = raw_df.groupby("gene_symbol")["mave_score"].agg(
            rows="count", mean="mean", std="std", min="min", max="max"
        )
        return [
            Decision(
                title="Used within-gene mean_group_pearsonr to cancel 78.0% between-assay scale variance",
                why=(
                    "Assay means range from -2.77 (MSH2) to +6.32 (MAPK1), accounting for 77.98% of pooled target "
                    "variance (MET-18); per-gene correlation scores within-gene ranking cleanly."
                ),
                evidence=gene_tbl,
            ),
        ]
