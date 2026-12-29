"""Curated dataset definition for `tox21` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "COMP_TOX21_MULTITASK"
TOX21_TARGETS = [
    "target_nr_ar",
    "target_nr_ar_lbd",
    "target_nr_ahr",
    "target_nr_aromatase",
    "target_nr_er",
    "target_nr_er_lbd",
    "target_nr_ppar_gamma",
    "target_sr_are",
    "target_sr_atad5",
    "target_sr_hse",
    "target_sr_mmp",
    "target_sr_p53",
]
CANONICAL_TARGET = "target_nr_ahr"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", *TOX21_TARGETS]


class Tox21(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a chemical activate the aryl hydrocarbon receptor (NR-AhR) toxicity pathway in vitro?",
        use_case=(
            "A regulatory toxicologist or screening chemist prioritizes environmental chemicals and drug candidates "
            "from structure for confirmatory toxicity testing under the federal Tox21 screening programme."
        ),
        row=(
            "One unique small molecule screened in the NIH NCATS Tox21 10K NR-AhR qHTS assay via MoleculeNet "
            "and BioGAPs (6,225 of 7,459 compounds with an observed NR-AhR call)."
        ),
        predicted=(
            "Whether the compound is active ('Yes', 11.9%) or inactive ('No', 88.1%) in the Tox21 NR-AhR "
            "nuclear-receptor activation assay."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no assay measurements exist yet.",
        split=(
            "Whole Bemis-Murcko scaffolds are held out, with the bare benzene scaffold (>10% of rows) split "
            "into singletons so no fold is dominated by simple monocyclic aromatics."
        ),
        changes=(
            "Projects the 12-assay binary multi-label Tox21 table onto the canonical NR-AhR pathway (dropping "
            "1,234 rows missing NR-AhR and 11 sibling assay labels), ships canonical SMILES, drops 1,092 "
            "precomputed ECFP4/RDKit columns, and groups via scaffold_groups."
        ),
        fit="approximate",
        fit_reason=(
            "Chemical structure is the exact triage input, while in vitro NR-AhR receptor activation is a "
            "mechanistic screening proxy for in vivo chemical toxicity."
        ),
    )

    unique_name = "tox21"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://tripod.nih.gov/tox21/challenge/data.jsp",
            license="Public Domain (NIH NCATS / EPA / FDA / NIEHS Tox21)",
            year="2014",
            bibtex="""
                @misc{ncats2014tox21,
                  title = {Tox21 Data Challenge 2014},
                  author = {{NIH NCATS, NIEHS/NTP, EPA, and FDA}},
                  year = {2014},
                  howpublished = {\\url{https://tripod.nih.gov/tox21/challenge/data.jsp}},
                  note = {NIH NCATS Tox21 10K qHTS library challenge release; overview in Huang et al., Front. Environ. Sci. 3:85 (2016), doi:10.3389/fenvs.2015.00085}
                }
            """,
        ),
        Source(
            role="copy",
            name="MoleculeNet Tox21 / BioGAPs COMP_TOX21_MULTITASK",
            platform="Other",
            url="https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz",
            license="MIT (MoleculeNet / DeepChem)",
            year="2018",
        ),
    )
    data_tags = ()
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "The Tox21 10K qHTS library was screened as a closed chemical collection for the 2014 Data Challenge "
            "with an independent chemical collection held out for evaluation; Bemis-Murcko scaffold grouping "
            "evaluates generalization to unseen chemical series."
        ),
    )
    download_description = """
        Source file originates from the NIH NCATS Tox21 2014 Data Challenge via MoleculeNet `tox21.csv.gz`
        standardized in BioGAPs Tier A (`COMP_TOX21_MULTITASK`, `comp_tox21_multitask.parquet`, 7,459 compounds across
        12 sparse binary toxicity assays; 6,225 with observed `target_nr_ahr`). Link zero-copy into
        `local-data-warehouse/tox21/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `comp_tox21_multitask.parquet` from BioGAPs Tier A (`COMP_TOX21_MULTITASK`, 7,459 unique
        salt-free compounds across 12 binary toxicity pathway assays from the Tox21 2014 Data Challenge).

        - BioGAPs registry correction: BioGAPs's master registry mislabels `COMP_TOX21_MULTITASK` as
          `multi_target_regression`, whereas all 12 `target_*` columns are strictly binary `{0.0, 1.0}` with
          7.5%-26.0% sparse missingness per assay.
        - Canonical single-assay projection (`BIO-MULTI`, `CLEAN-15`, `CLEAN-18`): Data Foundry v2 expects one target
          column, so this definition projects onto `nr_ahr_active` (`target_nr_ahr`, n=6,225 observed compounds, 742
          positives = 11.92%, dropping 1,234 rows missing NR-AhR and omitting the 11 sibling assay labels). The full
          12-assay multi-label specification is preserved separately in the BioGAPs non-standard catalogue.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          1,092 precomputed `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero 2D
          stereoisomer duplicates.
        - Split (`SPLIT-31`, leaf `L-EXP.kind`): grouped by `scaffold_groups(df["SMILES"])`. Important wrinkle: bare
          benzene `c1ccccc1` exceeds 10% of compounds (19.27% in full Tox21, 18.8% in NR-AhR), so `scaffold_groups`
          breaks bare benzene into singletons rather than creating one oversized fold.
        - Metric (`MET-4`): `roc_auc`, the official Tox21 2014 Data Challenge leaderboard ranking metric across all
          12 subchallenges.
    """

    target = "nr_ahr_active"
    problem_type = "binary_classification"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the chemical compound (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.source(
        "roc_auc",
        original="ROC-AUC",
        reference="https://doi.org/10.3389/fenvs.2015.00080",
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups`, breaking "
            "the >10% bare benzene scaffold into singletons per SPLIT-31 so test folds evaluate unseen chemical series."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits mirror the Tox21 Challenge's held-out chemical collection while breaking the >10% "
        "bare benzene scaffold into singletons."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 7459, f"expected 7,459 Tox21 compounds, got {len(df)}"
        df = df[df[CANONICAL_TARGET].notna()].reset_index(drop=True)
        assert len(df) == 6225, f"expected 6,225 NR-AhR observed compounds, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES", CANONICAL_TARGET: self.target})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df[self.target] = df[self.target].astype(int)
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        df["scaffold"] = scaffold_groups(df["SMILES"])
        sibling_targets = [c for c in TOX21_TARGETS if c != CANONICAL_TARGET]
        return drop_columns(df, ["compound_id", "inchikey", "scaffold_id", *sibling_targets])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        assays = pd.DataFrame(
            {
                "observed": [int(raw[c].notna().sum()) for c in TOX21_TARGETS],
                "positives": [int((raw[c] == 1.0).sum()) for c in TOX21_TARGETS],
                "pos_pct": [round(100.0 * float(raw[c].mean()), 2) for c in TOX21_TARGETS],
            },
            index=TOX21_TARGETS,
        )
        raw_benzene = int((raw.loc[raw[CANONICAL_TARGET].notna(), "scaffold_id"] == "c1ccccc1").sum())
        sizes = df["scaffold"].value_counts()
        sc_table = pd.DataFrame(
            {
                "value": [
                    len(df),
                    raw_benzene,
                    round(100.0 * raw_benzene / len(df), 2),
                    len(sizes),
                    int(sizes.max()),
                    round(100.0 * sizes.max() / len(df), 2),
                ]
            },
            index=[
                "NR-AhR compounds",
                "raw bare-benzene (`c1ccccc1`) compounds",
                "raw bare-benzene share (%)",
                "final scaffold_groups count",
                "largest shipped group size",
                "largest shipped group share (%)",
            ],
        )
        return [
            Decision(
                "Project 12-assay binary multi-label Tox21 onto NR-AhR",
                "Fixes BioGAPs's `multi_target_regression` registry mislabel to binary classification and projects "
                "onto canonical `nr_ahr_active` (n=6,225, 11.92% positive).",
                evidence=assays,
            ),
            Decision(
                "Break >10% bare benzene scaffold into singletons",
                "Bare benzene exceeds 10% of NR-AhR compounds, so `scaffold_groups` splits it into singletons (`SPLIT-31`).",
                evidence=sc_table,
            ),
        ]
