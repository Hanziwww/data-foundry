"""Curated dataset definition for `ctrp_v2_cell_line_drug_response` (data-foundry v2). Evidence: README.md."""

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
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import inspect_parquet_schema, load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "PARKED_DRUG_CTRP_V2"
OMICS_PREFIXES = ("expr_", "mut_", "cna_", "prot_", "crispr_")


class CtrpV2CellLineDrugResponse(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="How strongly does a small-molecule drug reduce cancer cell-line viability (area under the dose-response curve)?",
        use_case=(
            "A translational oncology team predicts cancer tumor-model sensitivity to therapeutic compounds from "
            "tumor multi-omics and drug structure to nominate candidate drugs and biomarkers for an unseen patient tumor."
        ),
        row=(
            "One cancer cell-line by drug pair from the Broad CTRPv2 multi-dose screen joined to DepMap 24Q4 "
            "multi-omics (144,010 pairs across 836 cell lines from 821 patients and 200 drugs)."
        ),
        predicted=(
            "Measured dose-response viability area under the curve (viability_auc, range 0.005 to 2.422, median "
            "0.832), where lower values indicate greater drug sensitivity."
        ),
        known=(
            "Tumor lineage, primary disease, 300 baseline DepMap multi-omics features (expression, mutation, copy "
            "number, proteomics, CRISPR dependency), and the compound's canonical chemical structure (SMILES)."
        ),
        split=(
            "Whole donor patients are held out so all cell lines derived from the same patient remain on one side "
            "of every fold; unseen-drug chemical scaffold cold start is noted as an untested axis."
        ),
        changes=(
            "We group by donor patient_id (eliminating 2,341 same-patient multi-cell-line leaks), ship canonical "
            "SMILES via Smiles special features, drop 178 precomputed ECFP4/RDKit descriptors and 5 block-missingness "
            "indicator columns, and preserve natural proteomics/CRISPR missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Immortalized cancer cell lines stand in for primary patient tumors, and patient-grouped splits evaluate "
            "unseen-patient response across known compounds rather than double-unseen novel chemical scaffolds."
        ),
    )

    unique_name = "ctrp_v2_cell_line_drug_response"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1158/2159-8290.CD-15-0235",
            license="CC BY 4.0 (via DrEvalPy / Broad DepMap)",
            year="2015",
            bibtex="""
                @article{seashore2015harnessing,
                  title = {Harnessing Connectivity in a Large-Scale Small-Molecule Sensitivity Dataset},
                  author = {Seashore-Ludlow, Brinton and Rees, Matthew G and Cheah, Jaime H and Cokol, Murat and Price, Edmund V and Coletti, Matthew E and Jones, Victor and Bodycombe, Nicole E and Soule, Christian K and Gould, Joshua and Alexander, Benjamin and Li, Ava and Montgomery, Philip and Wawer, Mathias J and Kuru, Nurdan and Kotz, Joanne D and Hon, C Suk-Yee and Munoz, Benito and Liefeld, Ted and Dan{\\v{c}}{\\'i}k, Vlado and Bittker, Joshua A and Palmer, Michelle and Bradner, James E and Shamji, Alykhan F and Clemons, Paul A and Schreiber, Stuart L},
                  journal = {Cancer Discovery},
                  volume = {5},
                  number = {11},
                  pages = {1210--1223},
                  year = {2015},
                  doi = {10.1158/2159-8290.CD-15-0235}
                }
            """,
        ),
        Source(
            role="part",
            name="Broad DepMap 24Q4 Public Multi-Omics",
            platform="Other",
            url="https://figshare.com/articles/dataset/DepMap_24Q4_Public/27993248",
            license="CC BY 4.0",
            year="2024",
        ),
    )
    data_tags = ()
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        (
            "Broad CTRPv2 is a closed in vitro dose-response viability screen with no time dimension; grouping by "
            "donor patient_id evaluates precision-oncology generalization to unseen patients' tumors across the 200 "
            "screened drugs, leaving unseen chemical scaffold transfer untested."
        ),
    )
    download_description = """
        Source file originates from Broad CTRPv2 (Seashore-Ludlow et al. 2015, CC BY 4.0 via DrEvalPy Zenodo
        24558031) joined to Broad DepMap 24Q4 Public multi-omics (Figshare 27993248, CC BY 4.0; zero GDSC) in
        BioGAPs Tier A (`PARKED_DRUG_CTRP_V2`, `parked_drug_ctrp_v2.parquet`, 144,010 pairs). Link zero-copy into
        `local-data-warehouse/ctrp_v2_cell_line_drug_response/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `parked_drug_ctrp_v2.parquet` from BioGAPs Tier A (`PARKED_DRUG_CTRP_V2`, 144,010 cell-line x
        drug pairs = 836 cell lines from 821 unique donor patients x 200 drugs across 190 Murcko scaffolds).

        - Patient-level grouping (`LEAK-17`, leaf `L-EXP.kind`): 836 cell lines derive from 821 unique `patient_id`
          donors, producing 2,341 same-patient multi-cell-line drug pairs. We group strictly on `patient_id` (not
          `depmap_id`) so sibling cell lines from the same donor never straddle train and test folds. Because the
          table is bipartite (patients x drugs), unseen-drug (`scaffold_id`) and double-unseen splits remain
          untested axes and are surfaced for curator review.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          178 precomputed `ecfp4_*` (128) and `rdkit_*` (50) columns. All 200 drug structures are salt-free and
          distinct even after stripping stereochemistry.
        - Multi-omics & natural missingness (`CLEAN-2`, `CLEAN-22`): retains all 300 baseline DepMap multi-omics
          features (100 `expr_*`, 50 `mut_*`, 50 `cna_*`, 50 `prot_*`, 50 `crispr_*`; zero constant or all-NaN
          columns) plus clinically known `lineage` and `primary_disease` (both categorical). Drops the 5
          `has_*_block` missingness indicator flags (`CLEAN-22`), keeping natural proteomics (57.1% NaN) and CRISPR
          (25.6% NaN) block missingness un-imputed.
        - Target: `viability_auc` (range [0.005, 2.422], median 0.832, 0 NaN); values > 1.0 reflect real cell
          proliferation/assay noise and are kept unclipped.
        - Dropped: `pair_id`, `screen_source`, `depmap_id`, `cell_line_name`, `drug_id`, `drug_name`, `inchikey`,
          `scaffold_id`, 5 `has_*_block` flags, and 178 precomputed `ecfp4_*`/`rdkit_*` columns.
    """

    target = "viability_auc"
    problem_type = "regression"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the screened compound (200 unique salt-free drugs).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "CTRPv2 (Seashore-Ludlow et al. 2015) and downstream drug-response benchmarks (DrEvalPy / IMPROVE) "
            "report RMSE, Pearson, and Spearman side by side with no single mandated scoring rule; the regression "
            "fallback `rmse` on `viability_auc` is declared."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one donor patient (`patient_id`, 821 groups across 836 cell lines), preventing 2,341 "
            "same-patient multi-cell-line drug pairs from leaking across train and test folds."
        ),
    )
    splits_comment = (
        "Patient-grouped splits evaluate precision-oncology drug-sensitivity prediction for unseen cancer patients "
        "across the 200 screened compounds; unseen-scaffold drug generalization is an untested orthogonal axis."
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        schema = inspect_parquet_schema(raw_dir, BIOGAPS_ID)
        omics = [c for c in schema["columns"] if c.startswith(OMICS_PREFIXES)]
        keep = [
            "patient_id",
            "depmap_id",
            "drug_id",
            "lineage",
            "primary_disease",
            "canonical_smiles",
            self.target,
            *omics,
        ]
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, columns=keep)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        assert len(df) == 144010, f"expected 144,010 CTRPv2 pairs, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES"})
        # Canonicalize unique SMILES once and map back (200 unique drugs vs 144k rows)
        uniq = df["SMILES"].drop_duplicates()
        smiles_map = dict(zip(uniq, canonical_smiles(uniq), strict=True))
        df["SMILES"] = df["SMILES"].map(smiles_map).astype("string")
        df[self.target] = df[self.target].astype(float)
        return drop_columns(df, ["depmap_id", "drug_id"])

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        del df
        return FeatureTypes(categorical=["lineage", "primary_disease"], string=["patient_id"])

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        same_patient_pairs = int(len(raw) - raw.groupby(["patient_id", "drug_id"]).ngroups)
        table = pd.DataFrame(
            {
                "value": [
                    len(df),
                    int(raw["depmap_id"].nunique()),
                    int(df["patient_id"].nunique()),
                    same_patient_pairs,
                    int(df["SMILES"].nunique()),
                    sum(c.startswith(OMICS_PREFIXES) for c in df.columns),
                ]
            },
            index=[
                "cell-line x drug pairs",
                "unique cell lines (depmap_id)",
                "unique donor patients (patient_id groups)",
                "same-patient multi-cell-line drug pairs kept together",
                "unique canonical SMILES",
                "DepMap multi-omics features",
            ],
        )
        return [
            Decision(
                "Group on patient_id rather than depmap_id and ship canonical SMILES",
                "Grouping on `patient_id` keeps all 2,341 same-patient multi-cell-line pairs on one side of every "
                "fold; omitting 178 precomputed fingerprints and 5 block-missingness flags enforces `CLEAN-24`/`CLEAN-22`.",
                evidence=table,
            )
        ]
