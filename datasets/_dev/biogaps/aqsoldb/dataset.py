"""Curated dataset definition for `aqsoldb` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "COMP_TDC_SOLUBILITY_AQSOLDB"
RAW_COLS = ["compound_id", "canonical_smiles", "inchikey", "scaffold_id", "log_solubility"]


class Aqsoldb(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a small molecule's experimental aqueous solubility (LogS, mol/L)?",
        use_case=(
            "Before synthesis or formulation testing, a medicinal chemist or materials scientist estimates a "
            "compound's aqueous solubility from its structure to prioritize bioavailable candidates and avoid "
            "insoluble series."
        ),
        row=(
            "One unique small molecule from the AqSolDB curated aqueous solubility database (Sorkun et al. 2019) "
            "via TDC Solubility_AqSolDB and BioGAPs (9,081 compounds)."
        ),
        predicted=(
            "Experimental aqueous solubility as log10(molar solubility in mol/L), spanning -13.17 to +2.14 "
            "(median -2.64, SD 2.33)."
        ),
        known="Only the compound's canonical chemical structure as a SMILES string; no experimental properties are known.",
        split=(
            "Whole Bemis-Murcko scaffolds are held out, with bare benzene (>10% of rows) split into singletons "
            "so no fold is dominated by simple monocyclic aromatics."
        ),
        changes=(
            "We ship RDKit canonical SMILES via Smiles special features, drop 1,092 precomputed ECFP4/RDKit "
            "columns, and split via scaffold_groups (breaking bare benzene into singletons)."
        ),
        fit="direct",
        fit_reason=(
            "Structure is the exact pre-synthesis input and LogS is the standard quantitative screening endpoint; "
            "merging nine literature compilations introduces cross-protocol temperature and pH noise."
        ),
    )

    unique_name = "aqsoldb"
    domain = "chemistry & material science"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s41597-019-0151-1",
            license="CC0 1.0 (Harvard Dataverse)",
            year="2019",
            bibtex="""
                @article{sorkun2019aqsoldb,
                  title = {AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds},
                  author = {Sorkun, Murat Cihan and Khetan, Abhishek and Er, S{\\"u}leyman},
                  journal = {Scientific Data},
                  volume = {6},
                  pages = {143},
                  year = {2019},
                  doi = {10.1038/s41597-019-0151-1}
                }
            """,
        ),
        Source(
            role="copy",
            name="TDC Solubility_AqSolDB (Harvard Dataverse 4259610) / BioGAPs COMP_TDC_SOLUBILITY_AQSOLDB",
            platform="Other",
            url="https://doi.org/10.7910/DVN/OVHAW8",
            license="CC BY 4.0 (TDC)",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-FAMILY.key"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "Aqueous solubility is an intrinsic physical property compiled from nine historical solubility "
            "sources without per-compound measurement dates; holding out Bemis-Murcko scaffolds evaluates "
            "generalization to unseen chemical series, leaving temporal portfolio drift untested."
        ),
    )
    download_description = """
        Source file originates from AqSolDB (Sorkun et al., Sci Data 2019, Harvard Dataverse 10.7910/DVN/OVHAW8)
        via TDC Solubility_AqSolDB standardized in BioGAPs Tier A (`COMP_TDC_SOLUBILITY_AQSOLDB`,
        `comp_tdc_solubility_aqsoldb.parquet`, 9,081 deduplicated compounds). Link zero-copy into
        `local-data-warehouse/aqsoldb/` via `_biogaps_utils.ensure_warehouse_link` or place the parquet directly there.
    """
    curation_comments = """
        We start with `comp_tdc_solubility_aqsoldb.parquet` from BioGAPs Tier A (`COMP_TDC_SOLUBILITY_AQSOLDB`, 9,081
        unique salt-free compounds from TDC Solubility_AqSolDB / Sorkun et al. 2019).

        - Prediction point: pre-synthesis solubility estimation; only `SMILES` is known.
        - Structure representation (`CLEAN-24`): we ship RDKit canonical `SMILES` via `special_features` and omit all
          1,092 precomputed BioGAPs `ecfp4_*` and `rdkit_*` columns. Zero salt dots, zero invalid SMILES, and zero
          2D stereoisomer duplicates across all 9,081 compounds.
        - Target: `log_solubility` (LogS in mol/L, already log10-transformed by source; range [-13.172, 2.138],
          median -2.642, SD 2.333, 0 NaN; kept on published scale per `CLEAN-16`).
        - Split (`SPLIT-31`, leaf `L-FAMILY.key`): grouped by `scaffold_groups(df["SMILES"])` (5,995 groups; 2,410
          acyclic molecules as singletons). Important wrinkle: bare benzene `c1ccccc1` holds 1,706 compounds (18.79%,
          exceeding the 10% threshold), so `scaffold_groups` breaks bare benzene into singletons, capping the largest
          shipped scaffold group at 219 compounds (2.41%).
        - Metric: regression fallback `rmse` in LogS units (aligned with `astrazeneca_chembl_logd74`: Sorkun et al.
          2019 is a database release without a single ML metric, and TDC states MAE is used merely as a benchmark-wide
          default rather than a task-specific loss; `mae` is noted as an alternative in review).
        - Note: the TDC/BioGAPs cut removes ~901 invalid/duplicate rows relative to raw AqSolDB (9,982) and omits
          AqSolDB's reliability-group metadata (`G1`–`G5`, which describe the label and would not be model features).
        - Dropped: `compound_id`, `inchikey`, and precomputed `scaffold_id`.
    """

    target = "log_solubility"
    problem_type = "regression"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the small molecule (salt-free, stereochemistry preserved).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "Sorkun et al. 2019 (Sci Data 6:143) publishes the reference database without declaring one ML "
            "evaluation metric, and TDC's ADMET benchmark notes that MAE is chosen as a general default across "
            "regression tasks rather than a solubility-specific cost function (matching `astrazeneca_chembl_logd74`). "
            "The regression fallback `rmse` in LogS units is declared, with TDC's `mae` surfaced for curator review."
        ),
    )
    grouping = Grouping(
        on="scaffold",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is a Bemis-Murcko chemical scaffold computed from `SMILES` via `scaffold_groups` (5,995 "
            "groups). Acyclic molecules (2,410) and bare benzene (1,706 compounds = 18.79%, above the 10% cap) are "
            "broken into singletons per SPLIT-31."
        ),
    )
    splits_comment = (
        "Scaffold-grouped splits hold out unseen Bemis-Murcko ring skeletons while splitting the oversized >10% "
        "bare benzene scaffold into singletons."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=RAW_COLS)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 9081, f"expected 9,081 compounds, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES"})
        df["SMILES"] = canonical_smiles(df["SMILES"])
        assert df["SMILES"].nunique() == len(df), "expected unique canonical SMILES"
        df[self.target] = df[self.target].astype(float)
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
                    round(float(df[self.target].median()), 3),
                    round(float(df[self.target].std()), 3),
                ]
            },
            index=[
                "shipped compounds",
                "raw bare-benzene (`c1ccccc1`) compounds",
                "raw bare-benzene share (%)",
                "final scaffold_groups count",
                "largest shipped group size",
                "largest shipped group share (%)",
                "target median LogS",
                "target SD LogS",
            ],
        )
        return [
            Decision(
                "Break bare benzene (>10%) into singletons via scaffold_groups",
                "Bare benzene represents 18.79% of compounds in AqSolDB; `scaffold_groups` breaks scaffolds above "
                "10% into singletons (`SPLIT-31`), capping the largest group at 2.41%.",
                evidence=table,
            )
        ]
