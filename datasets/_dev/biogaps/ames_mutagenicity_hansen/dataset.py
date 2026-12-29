"""Curated dataset definition for `ames_mutagenicity_hansen` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "COMP_TDC_AMES_MUTAGENICITY"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", "ames_mutagenic"]


class AmesMutagenicityHansen(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="Will a candidate small molecule test positive for bacterial mutagenicity in the Ames assay?",
        use_case=(
            "A medicinal chemist or regulatory toxicologist screens candidate molecules from structure before "
            "synthesizing or running the Salmonella reverse-mutation Ames assay to flag genotoxicity early."
        ),
        row=(
            "One unique small molecule with an experimental Ames mutagenicity call from the Hansen et al. (2009) "
            "and TDC benchmark compilation via BioGAPs (6,715 compounds)."
        ),
        predicted=(
            "Whether the compound is mutagenic ('Yes', 54.0%) or non-mutagenic ('No', 46.0%) in the Ames "
            "bacterial reverse-mutation test."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no experimental measurements exist yet.",
        split=(
            "Whole Bemis-Murcko chemical scaffolds are held out, with the bare benzene scaffold (>10% of rows) "
            "broken into singletons so no single fold is dominated by simple monocyclic aromatics."
        ),
        changes=(
            "We ship RDKit canonical SMILES via Smiles special features, drop 1,092 precomputed ECFP4/RDKit "
            "columns, decode the binary label to No/Yes, and split via scaffold_groups (breaking bare benzene)."
        ),
        fit="direct",
        fit_reason=(
            "Structure is the exact pre-assay input and Ames mutagenicity is a standardized regulatory endpoint "
            "that directly informs early-stage drug-safety triage."
        ),
    )

    unique_name = "ames_mutagenicity_hansen"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1021/ci900161g",
            license="Open Academic / Public Benchmark",
            year="2009",
            bibtex="""
                @article{hansen2009benchmark,
                  title = {Benchmark Data Set for in Silico Prediction of Ames Mutagenicity},
                  author = {Hansen, Katja and Mika, Sebastian and Schroeter, Timon and Sutter, Andreas and ter Laak, Antonius and Steger-Hartmann, Thomas and Heinrich, Nikolaus and M{\\"u}ller, Klaus-Robert},
                  journal = {Journal of Chemical Information and Modeling},
                  volume = {49},
                  number = {9},
                  pages = {2077--2081},
                  year = {2009},
                  doi = {10.1021/ci900161g}
                }
            """,
        ),
        Source(
            role="copy",
            name="TDC AMES (Harvard Dataverse 4259564) / BioGAPs COMP_TDC_AMES_MUTAGENICITY",
            platform="Other",
            url="https://tdcommons.ai/single_pred_tasks/tox/#ames-mutagenicity",
            license="CC BY 4.0 (TDC)",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "Ames mutagenicity is an intrinsic chemical-hazard property compiled from historical public toxicity "
            "databases without assay dates; holding out Bemis-Murcko scaffolds tests generalization to novel "
            "chemical series, while temporal drift across newer chemical modalities remains untested."
        ),
    )
    download_description = """
        Source file originates from TDC AMES (Harvard Dataverse 4259564; Hansen et al. 2009 / Xu et al. 2012)
        standardized in BioGAPs Tier A (`COMP_TDC_AMES_MUTAGENICITY`, `comp_tdc_ames_mutagenicity.parquet`, 6,715
        deduplicated compounds). Link zero-copy into `local-data-warehouse/ames_mutagenicity_hansen/` via
        `_biogaps_utils.ensure_warehouse_link` or place the parquet directly in that folder.
    """
    curation_comments = """
        We start with `comp_tdc_ames_mutagenicity.parquet` from BioGAPs Tier A (`COMP_TDC_AMES_MUTAGENICITY`, 6,715
        unique salt-free compounds from TDC AMES / Hansen et al. 2009).

        - Prediction point: pre-synthesis / pre-assay genotoxicity screening; only `SMILES` is known.
        - Structure representation (`CLEAN-24`): we ship RDKit canonical `SMILES` via `special_features` and omit all
          1,092 precomputed BioGAPs `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero
          2D stereoisomer duplicates across all 6,715 compounds.
        - Target (`CLEAN-25`): binary `ames_mutagenic` decoded to `"No"` / `"Yes"` (3,629 positives = 54.04%, 0 NaN).
        - Split (`SPLIT-31`, leaf `L-FAMILY.key`): grouped by `scaffold_groups(df["SMILES"])` (3,835 groups; 1,164
          acyclic compounds as singletons). Important wrinkle: the bare benzene scaffold `c1ccccc1` holds 1,098
          compounds (16.35%, exceeding the 10% cap), so `scaffold_groups` breaks bare benzene into singletons
          (reducing the largest remaining scaffold group to 98 compounds = 1.46%) rather than creating an oversized fold.
        - Dropped: `compound_id`, `inchikey`, and precomputed `scaffold_id` (recomputed from `SMILES` via `scaffold_groups`).
        - Note (`PROV-6`): overlaps the broader `ames_mutagenicity` (Xu et al. 2012) record; curators choose one.
    """

    target = "ames_mutagenic"
    problem_type = "binary_classification"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the small molecule (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.source(
        "roc_auc",
        original="AUC",
        reference="https://doc.ml.tu-berlin.de/toxbenchmark/",
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko scaffold computed from `SMILES` via `scaffold_groups` (3,835 groups). "
            "Acyclic molecules (1,164) and bare benzene (1,098 compounds = 16.35%, above the 10% threshold) are "
            "split into singletons per SPLIT-31 so test folds evaluate unseen ring skeletons cleanly."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits keep chemical series intact across folds while breaking the >10% bare benzene "
        "scaffold into singletons so no fold is disproportionately skewed by simple benzene derivatives."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 6715, f"expected 6,715 compounds, got {len(df)}"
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
        raw_benzene = int((raw["scaffold_id"] == "c1ccccc1").sum())
        sizes = df["scaffold"].value_counts()
        table = pd.DataFrame(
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
                "shipped compounds",
                "raw bare-benzene (`c1ccccc1`) compounds",
                "raw bare-benzene share (%)",
                "final scaffold_groups count (benzene broken to singletons)",
                "largest shipped group size",
                "largest shipped group share (%)",
            ],
        )
        return [
            Decision(
                "Break bare benzene (>10%) into singletons via scaffold_groups",
                "Bare benzene accounts for 16.35% of compounds; `scaffold_groups` splits scaffolds above 10% into "
                "singletons (`SPLIT-31`), capping the largest group at 1.46% while keeping all other ring series intact.",
                evidence=table,
            )
        ]
