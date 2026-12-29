"""Curated dataset definition for `bbbp_martins` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "COMP_BBBP_CLINICAL"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", "p_np"]


class BbppMartins(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a candidate small molecule penetrate the human blood-brain barrier?",
        use_case=(
            "Before synthesis or in vivo profiling, a medicinal chemist developing a CNS therapeutic or avoiding "
            "CNS off-target exposure screens candidate structures for blood-brain barrier permeability."
        ),
        row=(
            "One unique small molecule from the Martins et al. (2012) curated blood-brain barrier literature "
            "compilation via MoleculeNet and BioGAPs (1,923 compounds)."
        ),
        predicted=(
            "Whether the compound is classified as blood-brain barrier permeable ('Yes', 76.5%) or non-permeable "
            "('No', 23.5%) based on experimental logBB thresholds."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no experimental measurements exist yet.",
        split=(
            "Whole Bemis-Murcko chemical scaffolds are held out so every test compound comes from a ring system "
            "unseen in training."
        ),
        changes=(
            "We ship RDKit canonical SMILES via Smiles special features, drop all 1,092 precomputed BioGAPs ECFP4 "
            "and RDKit descriptor columns, decode the binary label to No/Yes, and split by Bemis-Murcko scaffold."
        ),
        fit="approximate",
        fit_reason=(
            "Chemical structure is the exact pre-synthesis input, but the compiled literature cohort over-represents "
            "BBB-permeable drugs (76.5%) and pools heterogeneous experimental logBB cutoffs across source studies."
        ),
    )

    unique_name = "bbbp_martins"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1021/ci300124c",
            license="Academic / Open Access via MoleculeNet",
            year="2012",
            bibtex="""
                @article{martins2012bayesian,
                  title = {A Bayesian Approach to in Silico Blood-Brain Barrier Penetration Modeling},
                  author = {Martins, Ines Filipa and Teixeira, Ana L and Pinheiro, Luis and Falcao, Andre O},
                  journal = {Journal of Chemical Information and Modeling},
                  volume = {52},
                  number = {6},
                  pages = {1686--1697},
                  year = {2012},
                  doi = {10.1021/ci300124c}
                }
            """,
        ),
        Source(
            role="copy",
            name="MoleculeNet BBBP / BioGAPs COMP_BBBP_CLINICAL",
            platform="Other",
            url="https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/BBBP.csv",
            license="MIT (MoleculeNet / DeepChem)",
            year="2018",
        ),
    )
    data_tags = ()
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "Blood-brain barrier permeability is a physicochemical property of the compound structure compiled from "
            "historical literature without per-compound assay timestamps; holding out Bemis-Murcko scaffolds tests "
            "generalization to unseen chemical series, leaving temporal chemical-space drift untested."
        ),
    )
    download_description = """
        Source file originates from MoleculeNet BBBP.csv (Martins et al. 2012) standardized in BioGAPs Tier A
        (`COMP_BBBP_CLINICAL`, `comp_bbbp_clinical.parquet`, 1,923 deduplicated salt-stripped compounds).
        Link zero-copy into `local-data-warehouse/bbbp_martins/` via `_biogaps_utils.ensure_warehouse_link`
        or place `comp_bbbp_clinical.parquet` directly in `local-data-warehouse/bbbp_martins/`.
    """
    curation_comments = """
        We start with `comp_bbbp_clinical.parquet` from BioGAPs Tier A (`COMP_BBBP_CLINICAL`), a deduplicated
        RDKit-standardized build of MoleculeNet `BBBP.csv` (Martins et al., JCIM 2012, 1,923 unique compounds).

        - Prediction point: pre-synthesis medicinal chemistry triage; only the chemical structure (`SMILES`) is known.
        - Structure representation (`CLEAN-24`): we ship RDKit canonical SMILES via `special_features = (Smiles(column="SMILES"),)`
          and omit all 1,092 precomputed BioGAPs `ecfp4_*` (1,024) and `rdkit_*` (68) columns so downstream models encode
          molecular structures consistently. Zero salt/solvent dots, zero invalid SMILES, and zero 2D stereoisomer
          duplicates (all 1,923 stereochemistry-stripped canonical SMILES are distinct).
        - Target (`CLEAN-25`): binary `bbb_permeable` decoded from `p_np` (`0 -> "No"`, `1 -> "Yes"`; 1,471 positives,
          76.50%, 0 missing).
        - Dropped: `compound_id`, `inchikey`, and precomputed `scaffold_id` (identifiers/redundant keys; scaffolds are
          recomputed directly from shipped `SMILES` via `scaffold_groups`).
        - Split (`SPLIT-31`, leaf `L-FAMILY.key`): grouped by Bemis-Murcko scaffold (`scaffold_groups`, 1,103 groups;
          95 acyclic molecules as singletons; largest ring scaffold is bare benzene `c1ccccc1` with 126 compounds =
          6.55%, below the 10% singleton-split threshold).
        - Note (`PROV-6`): `b3db_blood_brain_barrier` (Meng et al. 2021, ~7,807 compounds) is a larger newer BBB
          compilation recorded separately in Data Foundry.
    """

    target = "bbb_permeable"
    problem_type = "binary_classification"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the small molecule (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.source(
        "roc_auc",
        original="ROC-AUC",
        reference="https://doi.org/10.1039/C7SC02664A",
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups` (1,103 "
            "groups; 95 acyclic molecules form singletons). Both MoleculeNet (Wu et al. 2018) and TDC specify "
            "scaffold splitting so chemists evaluate generalization to unseen chemical series."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits keep all analogs sharing a Bemis-Murcko ring skeleton on one side of every fold, "
        "testing whether models generalize to unseen chemical series rather than memorizing close analogs."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 1923, f"expected 1,923 compounds, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES", "p_np": self.target})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        df["scaffold"] = scaffold_groups(df["SMILES"])
        return drop_columns(df, ["compound_id", "inchikey", "scaffold_id"])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        flat = canonical_smiles(df["SMILES"], stereo=False)
        sizes = df["scaffold"].value_counts()
        summary = pd.DataFrame(
            {
                "value": [
                    len(raw),
                    len(df),
                    int(flat.nunique()),
                    len(sizes),
                    int((sizes == 1).sum()),
                    int(sizes.max()),
                    round(100.0 * sizes.max() / len(df), 2),
                ]
            },
            index=[
                "raw compounds",
                "shipped compounds",
                "unique 2D structures (stereo stripped)",
                "Bemis-Murcko scaffold groups",
                "singleton scaffold groups",
                "largest scaffold group size",
                "largest scaffold share (%)",
            ],
        )
        return [
            Decision(
                "Ship canonical SMILES and group by Bemis-Murcko scaffold",
                "Precomputed ECFP4/RDKit descriptors are omitted in favor of canonical SMILES (`CLEAN-24`); "
                "all 1,923 structures are unique even after stripping stereochemistry, and no scaffold exceeds 10%.",
                evidence=summary,
            )
        ]
