"""Curated dataset definition for `cyp450_inhibition_aid1851` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "COMP_TDC_CYP3A4_INHIBITION"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", "cyp3a4_inhibitor"]


class Cyp450InhibitionAid1851(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Does a candidate small molecule inhibit human cytochrome P450 3A4 (CYP3A4) in vitro?",
        use_case=(
            "A medicinal chemist or DMPK scientist screens candidate structures before synthesis or in vitro "
            "profiling to flag CYP3A4 inhibition and potential clinical drug-drug interaction liabilities."
        ),
        row=(
            "One unique small molecule screened in the NIH NCGC PubChem AID 1851 qHTS CYP3A4 bioluminescent "
            "inhibition assay (Veith et al. 2009) via TDC and BioGAPs (12,087 compounds)."
        ),
        predicted=(
            "Whether the compound inhibits CYP3A4 ('Yes', 41.7%, AC50 <= 10 uM active call) or is inactive "
            "('No', 58.3%) in the recombinant enzyme screen."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no experimental assays exist yet.",
        split=(
            "Whole Bemis-Murcko chemical scaffolds are held out so every test molecule belongs to an unseen "
            "ring skeleton."
        ),
        changes=(
            "We ship RDKit canonical SMILES via Smiles special features, drop 1,092 precomputed ECFP4/RDKit "
            "columns, decode the binary label to No/Yes, and split by Bemis-Murcko scaffold."
        ),
        fit="direct",
        fit_reason=(
            "Chemical structure is the exact pre-assay input and one uniform single-laboratory qHTS protocol "
            "measures the target; clinical translation remains approximate for time-dependent inhibition."
        ),
    )

    unique_name = "cyp450_inhibition_aid1851"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/nbt.1581",
            license="Public Domain (NIH NCGC / PubChem AID 1851)",
            year="2009",
            bibtex="""
                @article{veith2009comprehensive,
                  title = {Comprehensive characterization of cytochrome P450 isozyme selectivity across chemical libraries},
                  author = {Veith, Henrike and Southall, Noel and Huang, Ruili and James, Tim and Fayne, Darren and Artemenko, Natalia and Shen, Min and Inglese, James and Austin, Christopher P and Lloyd, David G and Auld, Douglas S},
                  journal = {Nature Biotechnology},
                  volume = {27},
                  number = {11},
                  pages = {1050--1055},
                  year = {2009},
                  doi = {10.1038/nbt.1581}
                }
            """,
        ),
        Source(
            role="copy",
            name="TDC CYP3A4_Veith (Harvard Dataverse 4259582) / BioGAPs COMP_TDC_CYP3A4_INHIBITION",
            platform="Other",
            url="https://pubchem.ncbi.nlm.nih.gov/bioassay/1851",
            license="CC BY 4.0 (TDC)",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "CYP3A4 inhibition was measured in one uniform NIH NCGC quantitative high-throughput screening campaign "
            "(PubChem AID 1851, no time dimension); holding out Bemis-Murcko scaffolds evaluates generalization to "
            "novel chemical series rather than temporal drift."
        ),
    )
    download_description = """
        Source file originates from PubChem AID 1851 (Veith et al., Nat Biotechnol 2009) via TDC CYP3A4_Veith
        standardized in BioGAPs Tier A (`COMP_TDC_CYP3A4_INHIBITION`, `comp_tdc_cyp3a4_inhibition.parquet`, 12,087
        unique compounds). Link zero-copy into `local-data-warehouse/cyp450_inhibition_aid1851/` via
        `_biogaps_utils.ensure_warehouse_link` or place the parquet directly in that folder.
    """
    curation_comments = """
        We start with `comp_tdc_cyp3a4_inhibition.parquet` from BioGAPs Tier A (`COMP_TDC_CYP3A4_INHIBITION`, 12,087
        unique salt-free compounds from the CYP3A4 cut of PubChem AID 1851 / Veith et al. 2009).

        - Prediction point: pre-synthesis / pre-screen DMPK liability triage; only `SMILES` is known.
        - Structure representation (`CLEAN-24`): we ship RDKit canonical `SMILES` via `special_features` and omit all
          1,092 precomputed BioGAPs `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero
          2D stereoisomer duplicates across all 12,087 compounds.
        - Target (`CLEAN-25`): binary `cyp3a4_inhibitor` decoded to `"No"` / `"Yes"` (5,037 positives = 41.67%, 0 NaN).
        - Metric (`MET-8`/`MET-9`): `roc_auc` fallback; Veith et al. 2009 builds no ML benchmark, and TDC's PR-AUC
          convention is justified solely by class-imbalance convention rather than top-k actionability (and CYP3A4 is
          nearly balanced at 41.7% positive).
        - Split (`SPLIT-31`, leaf `L-EXP.kind`): grouped by `scaffold_groups(df["SMILES"])` (7,643 groups; largest
          scaffold bare benzene `c1ccccc1` holds 511 compounds = 4.23%, well below 10%).
        - Dropped: `compound_id`, `inchikey`, and precomputed `scaffold_id`.
    """

    target = "cyp3a4_inhibitor"
    problem_type = "binary_classification"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the small molecule (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "The primary publication (Veith et al. 2009, Nat Biotechnol 27:1050) and PubChem AID 1851 deposit "
            "define no ML evaluation metric. TDC's ADMET group reports PR-AUC by a generic imbalance rule rather "
            "than a task-specific top-k cutoff, and CYP3A4 is nearly balanced (41.7% positive); therefore the "
            "binary classification fallback `roc_auc` is used."
        ),
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups` (7,643 "
            "groups; largest scaffold 4.23%). Holding out whole scaffolds tests drug-drug interaction screening "
            "on unseen chemical series."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits hold out entire Bemis-Murcko chemical series so models cannot memorize close "
        "analogs across train and test folds."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 12087, f"expected 12,087 compounds, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES"})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df = decode(df, {self.target: {0: "No", 1: "Yes"}})
        df["scaffold"] = scaffold_groups(df["SMILES"])
        return drop_columns(df, ["compound_id", "inchikey", "scaffold_id"])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        del raw
        sizes = df["scaffold"].value_counts()
        table = pd.DataFrame(
            {
                "value": [
                    len(df),
                    int((df[self.target] == "Yes").sum()),
                    round(100.0 * (df[self.target] == "Yes").mean(), 2),
                    len(sizes),
                    int(sizes.max()),
                    round(100.0 * sizes.max() / len(df), 2),
                ]
            },
            index=[
                "shipped compounds",
                "CYP3A4 inhibitors (Yes)",
                "positive rate (%)",
                "Bemis-Murcko scaffold groups",
                "largest scaffold size",
                "largest scaffold share (%)",
            ],
        )
        return [
            Decision(
                "Ship canonical SMILES and scaffold-grouped CYP3A4 cut",
                "Omit 1,092 precomputed descriptors (`CLEAN-24`), ship canonical `SMILES` with `roc_auc` fallback, "
                "and hold out Bemis-Murcko scaffolds (`SPLIT-31`).",
                evidence=table,
            )
        ]
