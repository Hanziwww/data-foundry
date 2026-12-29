"""Curated single-target cross-modality projection for `neurips2021_bmmc_modality_prediction` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    FeatureTypes,
    Grouping,
    Metric,
    Source,
    TaskSummary,
    TimeBasis,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import resolve_artifact_path  # noqa: E402

BIOGAPS_ID = "SC1_GSE194122_CITE"
TARGET_GENE = "CD74"
DROP_CELL_TYPES = None


def _read_h5_col(grp: h5py.Group, key: str) -> np.ndarray:
    item = grp[key]
    if isinstance(item, h5py.Group) and "categories" in item and "codes" in item:
        cats = [x.decode("utf-8") if isinstance(x, bytes) else str(x) for x in item["categories"][:]]
        codes = item["codes"][:]
        return np.array([cats[c] if c >= 0 else None for c in codes], dtype=object)
    arr = item[:]
    if arr.dtype.kind in ("S", "O"):
        return np.array([x.decode("utf-8") if isinstance(x, bytes) else str(x) for x in arr], dtype=object)
    return arr


def _load_cite_adt_to_gex(h5_path: Path, target_gene: str, drop_cell_types: set[str] | None = None) -> pd.DataFrame:
    """Memory-safe sparse CSR extractor: reads ONLY non-isotype ADT inputs + 1 physically measured GEX target.

    Streams CSR rows in 20,000-cell chunks from `layers/lognorm` (strictly per-modality CP10k + log1p), never
    densifying the full ~14k-21k gene matrix into RAM. Excludes isotype control antibodies (`IgG`/`isotype`) and
    optional QC artifact labels (e.g. `DOUBLET` in NIAID).
    """
    with h5py.File(h5_path, "r") as f:
        var = f["var"]
        obs = f["obs"]
        vkey = var.attrs.get("_index", "_index")
        if isinstance(vkey, bytes):
            vkey = vkey.decode("utf-8")
        var_names = _read_h5_col(var, vkey)
        feat_types = _read_h5_col(var, "feature_types")
        donors = _read_h5_col(obs, "donor_id")
        cell_types = _read_h5_col(obs, "cell_type") if drop_cell_types else None

        n_rows = len(donors)
        n_cols = len(var_names)

        adt_all = np.flatnonzero(feat_types == "ADT")
        adt_keep_idx: list[int] = []
        adt_keep_names: list[str] = []
        for idx in adt_all:
            nm = str(var_names[idx]).strip()
            low = nm.lower()
            if "igg" in low or "isotype" in low:
                continue
            adt_keep_idx.append(int(idx))
            adt_keep_names.append(f"adt_{nm.replace(' ', '_')}")

        gex_matches = [int(i) for i in np.flatnonzero(feat_types == "GEX") if str(var_names[i]) == target_gene]
        if len(gex_matches) != 1:
            raise ValueError(f"Expected unique GEX target {target_gene!r}, found {len(gex_matches)}")
        target_idx = gex_matches[0]

        col_indices = adt_keep_idx + [target_idx]
        lookup = np.full(n_cols, -1, dtype=np.int32)
        for j, c in enumerate(col_indices):
            lookup[c] = j

        out = np.zeros((n_rows, len(col_indices)), dtype=np.float32)
        csr = f["layers"]["lognorm"]
        indptr = csr["indptr"][:]
        indices_ds = csr["indices"]
        data_ds = csr["data"]

        chunk = 20_000
        for r0 in range(0, n_rows, chunk):
            r1 = min(n_rows, r0 + chunk)
            p0, p1 = int(indptr[r0]), int(indptr[r1])
            idx = indices_ds[p0:p1]
            dat = data_ds[p0:p1]
            mapped = lookup[idx]
            keep = mapped >= 0
            if not np.any(keep):
                continue
            row_lens = np.diff(indptr[r0 : r1 + 1])
            rows = np.repeat(np.arange(r0, r1, dtype=np.int32), row_lens)
            out[rows[keep], mapped[keep]] = dat[keep]

    cols = adt_keep_names + [f"gex_{target_gene}"]
    df = pd.DataFrame(out, columns=cols)
    df["donor_id"] = pd.Series(donors, dtype="object").astype(str)
    if drop_cell_types and cell_types is not None:
        keep_mask = ~pd.Series(cell_types, dtype="object").isin(drop_cell_types).to_numpy()
        df = df.loc[keep_mask].reset_index(drop=True)
    return df


class Neurips2021BmmcModalityPrediction(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is a single immune cell's MHC-II invariant chain (`CD74`) transcript level judged solely from its measured surface-protein (ADT) panel on an unseen donor?",
        use_case=(
            "A single-cell immunology researcher benchmarking cross-modality imputation (ADT -> GEX) selects the "
            "tabular model with the lowest held-out RMSE predicting physically measured mRNA expression from an "
            "unseen donor's surface-protein panel (single-target Data Foundry projection of the full multi-output CITE-seq task)."
        ),
        row="One single immune cell from NeurIPS 2021 OpenProblems human bone marrow mononuclear cell (BMMC) CITE-seq atlas (90,261 cells across 9 donors and 4 sequencing sites).",
        predicted="Per-cell CP10k + log1p normalized mRNA expression of canonical MHC-II antigen-presentation gene `CD74` (`gex_CD74`), measured independently by 10x 3' RNA sequencing.",
        known=(
            "All 134 physically measured biological surface-protein antibody-derived tags (`adt_*`, "
            "per-cell CP10k + log1p normalized strictly within the ADT modality; zero global SVD/PCA/UMAP and zero GEX features)."
        ),
        known_at_scoring="",
        split=(
            "Whole human donors (`donor_id`, 9 donors) are held out in 3-fold repeated grouped CV "
            "so no cells from a test donor appear in training."
        ),
        changes=(
            "Single-target cross-modality projection (`ADT -> gex_CD74`) of the full multi-output `.h5ad` CITE-seq "
            "benchmark: we retain 100% of biological ADT proteins without feature dropping (`CLEAN-22`), "
            "strip all GEX/QC/pseudotime/cell-type columns, and group splits strictly by `donor_id`."
        ),
        fit="approximate",
        fit_reason=(
            "Canonical single-target projection (`gex_CD74`, expressed in >60% of immune cells with strong multi-protein "
            "cross-modality signal and zero `SEL-4` clustering circularity) standing in for the full multi-output "
            "GEX <-> ADT cross-modality benchmark documented in the BioGAPs non-standard specification."
        ),
    )

    unique_name = "neurips2021_bmmc_modality_prediction"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122",
            license="CC BY 4.0 (NeurIPS 2021 OpenProblems BMMC CITE-seq)",
            year="2021",
            bibtex="""
                @inproceedings{luecken2021sandbox,
                  title={A sandbox for prediction and integration of DNA, RNA, and proteins in single cells},
                  author={Luecken, Malte D and Burkhardt, Daniel B and Cannoodt, Robrecht and Lance, Christopher and Agrawal, Aditi and Aliee, Hananeh and Chen, Ann T and Deconinck, Louise and Detweiler, Angela M and Granados, Alejandro A and others},
                  booktitle={Thirty-fifth Conference on Neural Information Processing Systems Datasets and Benchmarks Track},
                  year={2021}
                }
            """,
        ),
        Source(
            role="copy",
            platform="Other",
            name="BioGAPs Tier-A CITE-seq module SC1_GSE194122_CITE",
            url="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122",
            license="CC BY 4.0 (NeurIPS 2021 OpenProblems BMMC CITE-seq)",
            year="2021",
        ),
    )
    data_tags = ()
    split_leaf = "L-PLACE.groups"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        cross-modality single-cell imputation generalizes to immune cells from unseen human donors rather than
        across calendar time; biological cells are sampled per donor protocol without calendar forecasting dates.
        """,
    )
    download_description = """
        CITE-seq `.h5ad` sparse single-cell atlas curated as BioGAPs Tier-A module `SC1_GSE194122_CITE` (strictly per-modality
        `layers/lognorm`, empty `.obsm`). Link zero-copy locally via:
        `_biogaps_utils.ensure_warehouse_link("neurips2021_bmmc_modality_prediction", "SC1_GSE194122_CITE")`.
    """
    curation_comments = """
        We start from BioGAPs Tier-A `SC1_GSE194122_CITE` (`.h5ad`, strictly per-modality CP10k+log1p in `layers/lognorm`, empty `.obsm`).

        - Single-target projection (`BIO-MULTI`): Data Foundry v2 natively evaluates single-target tabular tasks,
          whereas full CITE-seq cross-modality prediction is multi-output (`GEX <-> ADT`) and densifying ~14k-21k
          genes across 90k-162k cells exceeds 5-13 GiB RAM. Selecting the official reverse direction (`ADT -> GEX`)
          predicts physically measured `gex_CD74` (MHC-II invariant chain, expressed in >60% of cells across all 3
          CITE-seq cohorts, zero `SEL-4` clustering circularity) from 100% of biological ADT proteins (`134`
          columns, `<150 MB` RAM, zero `CLEAN-22` feature dropping).
        - Quality & leak controls: Full 134-antibody panel (0 isotype controls). Shares 9 of 10 donors with the Multiome sibling `neurips2021_bmmc_multiome_atac_gex` (`PROV-6`/`PROV-7` note in Review). All GEX inputs, `cell_type` labels, `GEX_size_factors`,
          globally fitted `*_pseudotime_order`, `is_train`, and target-modality QC columns are excluded.
        - Grouping: strictly grouped by `donor_id` (9 donors) so cells from the same donor never
          span train and test (`LEAK-17`).
    """

    target = "gex_CD74"
    problem_type = "regression"
    metric = Metric.source(
        "rmse",
        original="RMSE",
        reference="https://openproblems.bio/events/2021-09_neurips",
        definition="Root mean squared error between predicted and observed per-cell log1p-normalized target expression.",
    )
    grouping = Grouping(
        on="donor_id",
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition="""
            One group is a unique human blood/marrow donor (`donor_id`, 9 donors). Because thousands
            of cells come from each donor with shared donor-specific genetics and batch effects, holding out whole
            donors is required to prevent donor memorization (`LEAK-17`).
        """,
    )
    splits_comment = """
        Grouped by human donor (`donor_id`, 9 donors, 3-fold repeated grouped CV), leaf `L-PLACE.groups`.
        Every test fold holds unseen donors (zero donor overlap between train and test).
    """

    accepted_check_warnings = {
        "groups_test_groups_few": (
            "9 healthy human bone marrow donors (3 unseen donors per 3-fold test split) are every donor in the NeurIPS 2021 BMMC CITE-seq atlas. Donor-blocked `probe task` confirms strong multi-protein signal (LightGBM RMSE 0.752 / R^2 0.736 vs dummy 1.480; beats dummy on 100% of splits, flags: none; 0.0% exact copies)."
        ),
        "groups_largest_share_high": (
            "The largest donor (`donor_id`, 30,669/90,261 = 34.0% of cells) is a real human donor sequenced across multiple sites, not a catch-all bucket."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        h5_path = resolve_artifact_path(raw_dir, BIOGAPS_ID)
        return _load_cite_adt_to_gex(h5_path, TARGET_GENE, drop_cell_types=DROP_CELL_TYPES)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        df = raw.copy()
        adt_cols = [c for c in df.columns if c.startswith("adt_")]
        mat = df[adt_cols].to_numpy(dtype=np.float32, copy=False)
        const = [c for c, eq in zip(adt_cols, np.nanmin(mat, axis=0) == np.nanmax(mat, axis=0), strict=True) if eq]
        if const:
            df = df.drop(columns=const)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=["donor_id"])
