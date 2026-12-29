"""Curated dataset definition for `chembl_8kinase_pic50_multitask` (data-foundry v2). Evidence: README.md."""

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
    drop_columns,
    scaffold_groups,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "COMP_CHEMBL_KINASE_MULTI"
KINASE_TARGETS = [
    "pic50_egfr",
    "pic50_abl1",
    "pic50_braf",
    "pic50_src",
    "pic50_cdk2",
    "pic50_jak2",
    "pic50_kdr",
    "pic50_flt3",
]
CANONICAL_TARGET = "pic50_jak2"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", *KINASE_TARGETS]


class Chembl8kinasePic50Multitask(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a small molecule's biochemical potency (pIC50) against human JAK2 kinase?",
        use_case=(
            "Before synthesis or biochemical profiling, a medicinal chemist predicts JAK2 kinase potency from "
            "structure to prioritize candidate oncology inhibitors from novel chemical series."
        ),
        row=(
            "One unique small molecule with an observed experimental JAK2 pIC50 measurement in ChEMBL "
            "(CHEMBL2971), projected from BioGAPs's 8-kinase panel (4,059 of 23,261 compounds)."
        ),
        predicted=(
            "Experimental negative log10 IC50 potency (pIC50) against human JAK2 kinase, higher meaning more potent."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no assay values are known yet.",
        split=(
            "Whole Bemis-Murcko chemical scaffolds are held out so every test molecule comes from a ring series "
            "not seen during training."
        ),
        changes=(
            "Projects the multi-target 8-kinase BioGAPs matrix onto its most populated single target (JAK2, "
            "n=4,059), drops the 7 sibling kinase columns and rows lacking JAK2 pIC50, ships canonical SMILES, "
            "and omits 1,092 precomputed ECFP4/RDKit descriptors."
        ),
        fit="direct",
        fit_reason=(
            "Chemical structure is the exact pre-synthesis input for kinase SAR prioritization; ChEMBL assays "
            "aggregate heterogeneous laboratories and assay formats, and cross-kinase selectivity is deferred to "
            "the multi-target specification."
        ),
    )

    unique_name = "chembl_8kinase_pic50_multitask"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1093/nar/gkad1004",
            license="CC BY-SA 3.0",
            year="2024",
            bibtex="""
                @article{zdrazil2024chembl,
                  title = {The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods},
                  author = {Zdrazil, Barbara and Felix, Eloy and Hunter, Fiona and Manners, Emma J and Blackshaw, James and Corbett, Sybilla and de Veij, Marleen and Ioannidis, Harris and Lopez, David Mendez and Mosquera, Juan F and Magarinos, Maria Paula and Bosc, Nicolas and Arcila, Ricardo and Kizil{\\"o}ren, Tevfik and Gaulton, Anna and Bento, A Patr{\\'i}cia and Adasme, Melissa F and Monecke, Peter and Landrum, Gregory A and Leach, Andrew R},
                  journal = {Nucleic Acids Research},
                  volume = {52},
                  number = {D1},
                  pages = {D1180--D1192},
                  year = {2024},
                  doi = {10.1093/nar/gkad1004}
                }
            """,
        ),
    )
    data_tags = ()
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "ChEMBL aggregates kinase IC50 measurements over decades, but BioGAPs omits per-document publication "
            "years; holding out Bemis-Murcko scaffolds evaluates unseen chemical-series generalization while "
            "leaving temporal assay-entry drift untested."
        ),
    )
    download_description = """
        Source file originates from EMBL-EBI ChEMBL single-protein kinase IC50 activities (8 oncology kinases)
        standardized in BioGAPs Tier A (`COMP_CHEMBL_KINASE_MULTI`, `comp_chembl_kinase_multi.parquet`, 23,261
        compounds; 4,059 with observed `pic50_jak2`). Link zero-copy into
        `local-data-warehouse/chembl_8kinase_pic50_multitask/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `comp_chembl_kinase_multi.parquet` from BioGAPs Tier A (`COMP_CHEMBL_KINASE_MULTI`, 23,261
        unique compounds across 8 sparse human oncology kinase targets: EGFR, ABL1, BRAF, SRC, CDK2, JAK2, KDR, FLT3).

        - Canonical single-target projection (`BIO-MULTI`, `CLEAN-15`, `CLEAN-18`): Data Foundry v2 expects a single
          target column, so this definition projects onto the most populated kinase (`pic50_jak2`, CHEMBL2971,
          n=4,059 observed compounds, dropping 19,202 rows missing JAK2 pIC50 and dropping the 7 sibling `pic50_*`
          columns, which are post-synthesis assay measurements). The full 8-kinase sparse multi-target specification
          is preserved separately in the BioGAPs non-standard task catalogue.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          1,092 precomputed `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero 2D
          stereoisomer duplicates among the 4,059 JAK2 compounds.
        - Split (`SPLIT-31`, leaf `L-FAMILY.key`): Bemis-Murcko `scaffold_groups(df["SMILES"])` across the 4,059 JAK2
          compounds (no scaffold exceeds 10%).
        - Note (`PROV-6`): overlaps the broader `chembl36_kinase_bioactivity` record (507 kinases); surfaced in review.
        - Dropped: `compound_id`, `inchikey`, precomputed `scaffold_id`, and the 7 sibling `pic50_*` columns.
    """

    target = CANONICAL_TARGET
    problem_type = "regression"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the small molecule (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "ChEMBL is a bioactivity database without a single prescribed ML evaluation metric; regression fallback "
            "`rmse` on pIC50 matches upstream ChEMBL bioactivity definitions (`qsar_tid_11`, `astrazeneca_chembl_logd74`)."
        ),
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups`. Holding "
            "out whole scaffolds tests JAK2 inhibitor potency prediction on unseen chemical series."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits keep all analogs sharing a Bemis-Murcko ring skeleton on one side of every fold, "
        "testing series-level generalization on JAK2 potency."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 23261, f"expected 23,261 compounds, got {len(df)}"
        df = df[df[self.target].notna()].reset_index(drop=True)
        assert len(df) == 4059, f"expected 4,059 observed JAK2 compounds, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES"})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df[self.target] = df[self.target].astype(float)
        df["scaffold"] = scaffold_groups(df["SMILES"])
        sibling_targets = [c for c in KINASE_TARGETS if c != self.target]
        return drop_columns(df, ["compound_id", "inchikey", "scaffold_id", *sibling_targets])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes()

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        counts = pd.DataFrame(
            {
                "observed_compounds": [int(raw[c].notna().sum()) for c in KINASE_TARGETS],
                "missing_pct": [round(100.0 * raw[c].isna().mean(), 1) for c in KINASE_TARGETS],
                "mean_pic50": [round(float(raw[c].mean()), 2) for c in KINASE_TARGETS],
            },
            index=KINASE_TARGETS,
        )
        sizes = df["scaffold"].value_counts()
        sc_summary = pd.DataFrame(
            {"value": [len(df), len(sizes), int(sizes.max()), round(100.0 * sizes.max() / len(df), 2)]},
            index=["JAK2 compounds", "scaffold groups", "largest scaffold size", "largest scaffold share (%)"],
        )
        return [
            Decision(
                "Project 8-kinase multi-target panel onto JAK2 (most populated single kinase)",
                "BioGAPs ships 8 sparse kinase targets (82.6%-91.6% missing each). We ship JAK2 (`n=4,059`) as the "
                "canonical single-target projection while preserving all 8 targets in the multi-target specification.",
                evidence=counts,
            ),
            Decision(
                "Group JAK2 compounds by Bemis-Murcko scaffold",
                "All 4,059 JAK2 compounds are grouped by Bemis-Murcko scaffold (`SPLIT-31`) with canonical SMILES.",
                evidence=sc_summary,
            ),
        ]
