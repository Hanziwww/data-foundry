"""Curated dataset definition for `prism_repurposing_primary_screen_lfc` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PARKED_DRUG_PRISM_PRIMARY_LFC"
OMICS_PREFIXES = ("expr_", "mut_", "cna_", "prot_", "crispr_")


class PrismRepurposingPrimaryScreenLfc(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="How strongly does a single-dose (2.5 uM) repurposing compound reduce cancer cell-line viability (log fold change)?",
        use_case=(
            "A translational oncology team screens non-oncology and oncology compounds across tumor multi-omics "
            "profiles to prioritize drug-repurposing candidates and predictive biomarkers for unseen patient tumors."
        ),
        row=(
            "One cancer cell-line by drug pair from the Broad PRISM 19Q4 primary 2.5 uM screen joined to DepMap "
            "24Q4 multi-omics (110,226 pairs across 563 cell lines from 554 patients and 200 drugs)."
        ),
        predicted=(
            "Measured viability log2 fold change relative to DMSO control (log_fold_change, range -7.53 to +3.66, "
            "median -1.88), where more negative values mean stronger tumor killing."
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
            "We group by donor patient_id (eliminating 1,781 same-patient multi-cell-line leaks), ship canonical "
            "SMILES via Smiles special features, drop 178 precomputed ECFP4/RDKit descriptors and 5 block-missingness "
            "flags (2 constant), and preserve natural proteomics/CRISPR missingness."
        ),
        fit="approximate",
        fit_reason=(
            "Immortalized cancer cell lines stand in for patient tumors, single-dose viability is a coarse triage "
            "readout, and patient-grouped splits evaluate unseen tumors across known compounds."
        ),
    )

    unique_name = "prism_repurposing_primary_screen_lfc"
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
            "PRISM 19Q4 primary screening is a closed barcoded cell-line viability screen with no time dimension; "
            "grouping by donor patient_id tests generalization to unseen patient tumor models while leaving "
            "unseen-scaffold drug generalization untested."
        ),
    )
    download_description = """
        Source file originates from Broad PRISM Repurposing 19Q4 Primary Screen (Figshare 9393293, CC BY 4.0;
        Corsello et al., Nat Cancer 2020) joined to Broad DepMap 24Q4 Public multi-omics (Figshare 27993248,
        CC BY 4.0; zero GDSC) in BioGAPs Tier A (`PARKED_DRUG_PRISM_PRIMARY_LFC`,
        `parked_drug_prism_primary_lfc.parquet`, 110,226 pairs). Link zero-copy into
        `local-data-warehouse/prism_repurposing_primary_screen_lfc/` via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `parked_drug_prism_primary_lfc.parquet` from BioGAPs Tier A (`PARKED_DRUG_PRISM_PRIMARY_LFC`,
        110,226 cell-line x drug pairs = 563 cell lines from 554 unique donor patients x 200 drugs across 179 scaffolds).

        - Patient-level grouping (`LEAK-17`, leaf `L-EXP.kind`): 563 cell lines originate from 554 unique `patient_id`
          donors, creating 1,781 same-patient multi-cell-line drug pairs. We group strictly on `patient_id` so
          sibling lines never straddle train and test folds, and surface the bipartite `patient_id` vs `scaffold_id`
          tradeoff in review.
        - Structure representation (`CLEAN-24`): ships RDKit canonical `SMILES` via `special_features` and omits all
          178 precomputed `ecfp4_*` and `rdkit_*` columns. All 200 drug structures are salt-free and 2D-unique.
        - Multi-omics & cleaning (`CLEAN-2`, `CLEAN-5`, `CLEAN-22`): retains 300 baseline DepMap multi-omics features
          plus categorical `lineage` and `primary_disease`; omits all 5 `has_*_block` indicators (including 2 constant
          columns `has_mut_block` and `has_cna_block` = 1.0 everywhere) and keeps natural proteomics (50.3% NaN)
          missingness un-imputed.
        - Target: `log_fold_change` (single-dose 2.5 uM viability LFC, range [-7.530, 3.658], median -1.882, 0 NaN).
        - Note (`PROV-7`): sibling to `prism_repurposing_drug_sensitivity` (multi-dose secondary AUC screen from the
          same Corsello et al. 2020 study).
    """

    target = "log_fold_change"
    problem_type = "regression"
    special_features = (
        Smiles(
            column="SMILES",
            description="Canonical RDKit SMILES of the screened compound (200 unique salt-free drugs).",
        ),
    )
    metric = Metric.fallback(
        reason=(
            "Corsello et al. 2020 (Nature Cancer) and PRISM Figshare releases report Pearson correlations and RMSE "
            "without mandating one benchmark loss; the regression fallback `rmse` on `log_fold_change` is declared."
        ),
    )
    grouping = Grouping(
        on="patient_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one donor patient (`patient_id`, 554 groups across 563 cell lines), keeping all 1,781 "
            "same-patient multi-cell-line drug pairs on one side of every fold."
        ),
    )
    splits_comment = (
        "Patient-grouped splits test viability prediction on unseen patient tumor models across the 200 primary-screen "
        "drugs; unseen chemical scaffolds remain an untested orthogonal axis."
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
        assert len(df) == 110226, f"expected 110,226 PRISM primary pairs, got {len(df)}"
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
                "Prevents 1,781 same-patient cell-line leaks, drops 178 precomputed fingerprints (`CLEAN-24`) and "
                "5 `has_*_block` indicators (2 constant in PRISM, `CLEAN-5`/`CLEAN-22`).",
                evidence=table,
            )
        ]
