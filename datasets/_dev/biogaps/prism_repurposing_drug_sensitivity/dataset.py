"""Curated dataset definition for `prism_repurposing_drug_sensitivity` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PARKED_DRUG_PRISM_SECONDARY_AUC"
OMICS_PREFIXES = ("expr_", "mut_", "cna_", "prot_", "crispr_")


class PrismRepurposingDrugSensitivity(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a cancer cell line's multi-dose viability sensitivity (AUC) to a secondary-screen repurposing drug?",
        use_case=(
            "A translational oncology team predicts multi-dose drug sensitivity from tumor multi-omics and compound "
            "structure to match cancer subtypes and predictive biomarkers to repurposing candidates for unseen tumors."
        ),
        row=(
            "One cancer cell-line by drug pair from the Broad PRISM 19Q4 secondary 8-point dose-response screen "
            "joined to DepMap 24Q4 multi-omics (98,552 pairs across 480 cell lines from 473 patients and 232 drugs)."
        ),
        predicted=(
            "Measured multi-dose viability area under the curve (viability_auc, range 0.013 to 2.493, median "
            "0.986), where lower values indicate stronger cancer cell killing."
        ),
        known=(
            "Tumor lineage, primary disease, 300 baseline DepMap multi-omics features (expression, mutation, copy "
            "number, proteomics, CRISPR dependency), and the compound's canonical chemical structure (SMILES)."
        ),
        split=(
            "Whole donor patients are held out so all cell lines from the same donor stay on one side of every "
            "fold; unseen-scaffold compound transfer is noted as an untested axis."
        ),
        changes=(
            "We group by donor patient_id (eliminating 1,352 same-patient multi-cell-line leaks), ship canonical "
            "SMILES via Smiles special features, drop 178 precomputed ECFP4/RDKit descriptors and 5 block-missingness "
            "flags (2 constant), and preserve natural proteomics/CRISPR missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Immortalized cancer cell lines stand in for patient tumors, and patient-grouped splits evaluate "
            "unseen patient models across known secondary-screen drugs rather than novel chemical scaffolds."
        ),
    )

    unique_name = "prism_repurposing_drug_sensitivity"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1038/s43018-019-0018-6",
            license="CC BY 4.0",
            year="2020",
            bibtex="""
                @article{corsello2020discovering,
                  title = {Discovering the anticancer potential of non-oncology drugs by systematic viability profiling},
                  author = {Corsello, Steven M and Nagari, Rohith T and Spangler, Ryan D and Rossen, Jordan and Kocak, Mustafa and Bryan, Jordan G and Humeidi, Ranad and Peck, David and Wu, Xiaoyun and Tang, Andrew A and Wang, Vickie M and Bender, Samantha A and Lemire, Evan and Narayan, Rajiv and Montgomery, Philip and Ben-David, Uri and Garvie, Colin W and Chen, Yejia and Rees, Matthew G and Lyons, Nicholas J and McFarland, James M and Wong, Bang T and Wang, Li and Dumont, Nancy and O'Hearn, Patrick J and Stefan, Eric and Doench, John G and Harrington, Caitlin N and Greulich, Heidi and Meyerson, Matthew and Vazquez, Francisca and Subramanian, Aravind and Roth, Jennifer A and Bittker, Joshua A and Boehm, Jesse S and Mader, Christopher C and Tsherniak, Aviad and Golub, Todd R},
                  journal = {Nature Cancer},
                  volume = {1},
                  pages = {235--248},
                  year = {2020},
                  doi = {10.1038/s43018-019-0018-6}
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
            "PRISM 19Q4 secondary screening is a closed 8-point dose-response viability screen with no time "
            "dimension; grouping by donor patient_id tests unseen-patient generalization across the 232 drugs while "
            "leaving unseen-scaffold compound transfer untested."
        ),
    )
    download_description = """
        Source file originates from Broad PRISM Repurposing 19Q4 Secondary Screen (Figshare 9393293, CC BY 4.0;
        Corsello et al., Nat Cancer 2020) joined to Broad DepMap 24Q4 Public multi-omics (Figshare 27993248,
        CC BY 4.0; zero GDSC) in BioGAPs Tier A (`PARKED_DRUG_PRISM_SECONDARY_AUC`,
        `parked_drug_prism_secondary_auc.parquet`, 98,552 pairs). Link zero-copy into
        `local-data-warehouse/prism_repurposing_drug_sensitivity/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `parked_drug_prism_secondary_auc.parquet` from BioGAPs Tier A (`PARKED_DRUG_PRISM_SECONDARY_AUC`,
        98,552 cell-line x drug pairs = 480 cell lines from 473 unique donor patients x 232 drugs across 210 scaffolds).

        - Patient-level grouping (`LEAK-17`, leaf `L-EXP.kind`): 480 cell lines originate from 473 unique `patient_id`
          donors, creating 1,352 same-patient multi-cell-line drug pairs. We group strictly on `patient_id` so
          sibling lines never straddle train and test folds, and surface the bipartite `patient_id` vs `scaffold_id`
          tradeoff plus the PRISM 19Q4 vs 20Q2 release delta in review.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          178 precomputed `ecfp4_*` and `rdkit_*` columns. All 232 drug structures are salt-free and 2D-unique.
        - Multi-omics & cleaning (`CLEAN-2`, `CLEAN-5`, `CLEAN-22`): retains 300 baseline DepMap multi-omics features
          plus categorical `lineage` and `primary_disease`; omits all 5 `has_*_block` indicators (including 2 constant
          columns `has_mut_block` and `has_cna_block` = 1.0 everywhere) and preserves natural proteomics (48.0% NaN)
          missingness un-imputed.
        - Target: `viability_auc` (8-point multi-dose AUC, range [0.013, 2.493], median 0.986, 0 NaN).
    """

    target = "viability_auc"
    problem_type = "regression"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the screened compound (232 unique salt-free drugs).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "PRISM secondary-screen documentation and Corsello et al. 2020 declare no single benchmark loss; "
            "the regression fallback `rmse` on `viability_auc` matches the screening record and sibling drug screens."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one donor patient (`patient_id`, 473 groups across 480 cell lines), keeping all 1,352 "
            "same-patient multi-cell-line drug pairs on one side of every fold."
        ),
    )
    splits_comment = (
        "Patient-grouped splits test multi-dose viability prediction on unseen patient tumor models across the 232 "
        "secondary-screen drugs; unseen chemical scaffolds remain an untested orthogonal axis."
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
        assert len(df) == 98552, f"expected 98,552 PRISM secondary pairs, got {len(df)}"
        df = df.rename(columns={"canonical_smiles": "SMILES"})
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
                "Group on patient_id, ship canonical SMILES, and drop constant block flags",
                "Prevents 1,352 same-patient cell-line leaks, drops 178 precomputed fingerprints (`CLEAN-24`) and "
                "5 `has_*_block` indicators (2 constant in PRISM, `CLEAN-5`/`CLEAN-22`).",
                evidence=table,
            )
        ]
