"""Curated dataset definition for `onsides_adverse_drug_events` (data-foundry v2). Evidence: README.md."""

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
    Smiles,
    Source,
    TaskSummary,
    TimeBasis,
    canonical_smiles,
    decode,
    drop_columns,
    scaffold_groups,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "COMP_SIDER_MULTITASK"
CANONICAL_TARGET = "target_hepatobiliary_disorders"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", CANONICAL_TARGET]


class OnsidesAdverseDrugEvents(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a marketed small-molecule drug carry hepatobiliary adverse drug reactions on its regulatory label?",
        use_case=(
            "Before clinical trials, a drug-safety scientist screens candidate molecular structures for drug-induced "
            "hepatobiliary toxicity risk to prioritize safer chemical series."
        ),
        row=(
            "One unique marketed small-molecule drug from SIDER 4 (Kuhn et al. 2016) via MoleculeNet and BioGAPs "
            "with an observed hepatobiliary SOC label (1,328 of 1,337 drugs)."
        ),
        predicted=(
            "Whether hepatobiliary disorders appear in the drug's post-marketing adverse reaction label ('Yes', "
            "53.7%) or not ('No', 46.3%)."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no clinical or dosing data are known.",
        split=(
            "Whole Bemis-Murcko chemical scaffolds are held out so every test drug belongs to an unseen chemical "
            "ring skeleton."
        ),
        changes=(
            "Projects the 27-organ-class binary multi-label SIDER table onto a single balanced clinical safety "
            "target (hepatobiliary disorders, dropping 9 NaN rows and 26 sibling SOC columns), ships canonical "
            "SMILES, and omits 1,092 precomputed ECFP4/RDKit descriptors."
        ),
        fit="approximate",
        fit_reason=(
            "Regulatory label mentions reflect text-mined post-marketing reports for approved drugs without dosing "
            "or incidence rates, making them a noisy proxy for pre-clinical hepatotoxicity risk."
        ),
    )

    unique_name = "onsides_adverse_drug_events"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1093/nar/gkv1075",
            license="CC BY-NC-SA 4.0 (SIDER 4)",
            year="2016",
            bibtex="""
                @article{kuhn2016sider,
                  title = {The SIDER database of drugs and side effects},
                  author = {Kuhn, Michael and Letunic, Ivica and Jensen, Lars Juhl and Bork, Peer},
                  journal = {Nucleic Acids Research},
                  volume = {44},
                  number = {D1},
                  pages = {D1075--D1079},
                  year = {2016},
                  doi = {10.1093/nar/gkv1075}
                }
            """,
        ),
        Source(
            role="copy",
            name="MoleculeNet SIDER / BioGAPs COMP_SIDER_MULTITASK",
            platform="Other",
            url="https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz",
            license="MIT (MoleculeNet / DeepChem)",
            year="2018",
        ),
    )
    data_tags = ()
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "SIDER 4 compiles approved drugs without per-drug approval timestamps in the MoleculeNet/BioGAPs release; "
            "holding out Bemis-Murcko scaffolds evaluates generalization to unseen drug scaffolds, leaving temporal "
            "approval-era shift untested."
        ),
    )
    download_description = """
        Source file originates from SIDER 4 (Kuhn et al., NAR 2016) via MoleculeNet `sider.csv.gz` standardized in
        BioGAPs Tier A (`COMP_SIDER_MULTITASK`, `comp_sider_multitask.parquet`, 1,337 marketed drugs across 27 binary
        MedDRA SOC targets). Link zero-copy into `local-data-warehouse/onsides_adverse_drug_events/` via
        `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `comp_sider_multitask.parquet` from BioGAPs Tier A (`COMP_SIDER_MULTITASK`, 1,337 unique
        marketed drugs across 27 binary MedDRA system organ class adverse-reaction targets from SIDER 4).

        - BioGAPs registry correction: BioGAPs's master registry mislabels `COMP_SIDER_MULTITASK` as
          `multi_target_regression`, whereas all 27 `target_*` columns take strictly binary values `{0.0, 1.0}`
          with 2-17 NaNs per column.
        - Canonical single-target projection (`BIO-MULTI`, `CLEAN-15`, `CLEAN-18`): Data Foundry v2 expects one target
          column, so this projection ships `hepatobiliary_disorders` (from `target_hepatobiliary_disorders`, a
          balanced high-impact clinical safety endpoint: n=1,328 observed, 713 positives = 53.69%, dropping 9 rows
          with missing label and omitting the 26 sibling SOC labels). The full 27-label specification is preserved
          separately in the BioGAPs non-standard catalogue.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          1,092 precomputed `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero 2D
          stereoisomer duplicates.
        - Split (`SPLIT-31`, leaf `L-FAMILY.key`): grouped by `scaffold_groups(df["SMILES"])` (largest scaffold
          below 10%).
        - Note (`PROV-4`): the reconciled upstream record also cites OnSIDES (2025, 4,097 ingredients across 51,460
          labels); curators may replace SIDER 4 with OnSIDES in future work.
    """

    target = "hepatobiliary_disorders"
    problem_type = "binary_classification"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the marketed drug (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "SIDER 4 is an adverse-reaction database with no ML metric, and MoleculeNet selects ROC-AUC by a "
            "benchmark-wide rule on positive rate rather than a specific safety cost matrix; the binary "
            "classification fallback `roc_auc` applies."
        ),
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups`. Holding "
            "out whole scaffolds tests hepatotoxicity screening on novel chemical series rather than drug analogs."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits replace MoleculeNet's random split so drug analogs with identical ring skeletons "
        "cannot leak across train and test folds."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 1337, f"expected 1,337 SIDER compounds, got {len(df)}"
        df = df[df[CANONICAL_TARGET].notna()].reset_index(drop=True)
        assert len(df) == 1328, f"expected 1,328 compounds with observed hepatobiliary label, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES", CANONICAL_TARGET: self.target})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df[self.target] = df[self.target].astype(int)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        df["scaffold"] = scaffold_groups(df["SMILES"])
        return drop_columns(df, ["compound_id", "inchikey", "scaffold_id"])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        sizes = df["scaffold"].value_counts()
        table = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    int(raw[CANONICAL_TARGET].isna().sum()),
                    len(df),
                    int((df[self.target] == "Yes").sum()),
                    round(100.0 * (df[self.target] == "Yes").mean(), 2),
                    len(sizes),
                    int(sizes.max()),
                    round(100.0 * sizes.max() / len(df), 2),
                ]
            },
            index=[
                "total SIDER compounds",
                "missing hepatobiliary label dropped",
                "shipped compounds",
                "hepatobiliary positives (Yes)",
                "positive rate (%)",
                "Bemis-Murcko scaffold groups",
                "largest scaffold size",
                "largest scaffold share (%)",
            ],
        )
        return [
            Decision(
                "Project 27-SOC binary multi-label SIDER onto hepatobiliary disorders",
                "Fixes BioGAPs's `multi_target_regression` registry mislabel to binary classification and projects "
                "onto `hepatobiliary_disorders` (53.7% positive, n=1,328) with canonical SMILES and scaffold grouping.",
                evidence=table,
            )
        ]
