"""Curated single-target projection for `procan_depmapsanger_dia_proteogenomics` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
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
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "PR2_PROCAN_DEPMAPSANGER_DIA"
SAMPLES_FILE = "pr2_procan_samples.parquet"
RNA_FILE = "pr2_procan_rna.parquet"
PROT_FILE = "pr2_procan_proteome.parquet"
TARGET_PROT_COL = "prot_P08670_VIME_HUMAN"
TARGET_NAME = "vim_protein_abundance"
GROUP_COL = "cohort"


class ProcanDepmapsangerDiaProteogenomics(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is the SWATH/DIA-MS abundance of Vimentin (VIM, EMT biomarker) protein predicted from bulk RNA-seq?",
        use_case=(
            "A translational oncology researcher imputes an actionable cancer biomarker protein (Vimentin / VIM) "
            "from cheaper bulk RNA-seq when mass-spectrometry proteomics cannot be run on scarce biopsy tissue. "
            "NOTE: Single-target Data Foundry v2 projection of BioGAPs' full multi-thousand-target cross-modality task."
        ),
        row="One unique ProCan-DepMapSanger cancer cell line with paired RNA-seq and non-missing VIM DIA-MS protein abundance (696 of 940 cell lines; 242 lack RNA block).",
        predicted="Continuous SWATH/DIA-MS log-scale abundance of Vimentin (VIM) protein (`vim_protein_abundance`).",
        known="Paired bulk RNA-seq gene expression across all non-constant measured genes (zero global z-scoring).",
        split="Grouped 3-fold CV holding out whole `cohort` groups (27 cancer tissue lineages (`Lung`, `Lymphoid`, `Esophagus/Stomach`, `CNS/Brain`, `Skin`, etc.)).",
        changes=(
            "Projected BioGAPs' full cross-modality multi-output proteogenomics task (8,497 SWATH/DIA-MS proteins (38.7% NaN) from 19,193 RNA + 38,590 CNA features across 940 cell lines (301 shared with CCLE TMT)) onto a "
            "single clinically meaningful oncology biomarker (`vim_protein_abundance`) from primary RNA-seq; dropped rows "
            "missing the RNA block or target protein and dropped zero-variance RNA genes (`CLEAN-5`)."
        ),
        fit="approximate",
        fit_reason=(
            "Single-target projection (`BIO-MULTI`) representing cross-modality RNA->protein imputation on one "
            "actionable biomarker; the full multi-thousand-target proteome/phosphoproteome specification (plus CNA "
            "inputs) is documented separately as a non-standard cross-modality benchmark."
        ),
    )

    unique_name = "procan_depmapsanger_dia_proteogenomics"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://figshare.com/articles/dataset/19345397",
            license="CC BY 4.0",
            year="2022",
            bibtex=r"""
@article{goncalves2022procan,
  title={Pan-cancer proteomic map of 949 human cell lines},
  author={Gon{\c{c}}alves, Emanuel and Poulos, Rebecca C and Cai, Zhaoxiang and Barthorpe, Syd and Manda, Srikanth S and Lucas, Natasha and Beck, Alexandra and Bucio-Noble, Daniel and Dausmann, Michael and Hall, Caitlin and others},
  journal={Cancer Cell},
  volume={40},
  number={8},
  pages={835--849},
  year={2022},
  doi={10.1016/j.ccell.2022.06.010}
}
            """,
        ),
    )
    download_description = """
        Harmonized paired RNA-seq + mass-spectrometry proteomics blocks from BioGAPs Tier A (`PR2_PROCAN_DEPMAPSANGER_DIA`), linked
        zero-copy via `_biogaps_utils.ensure_warehouse_link()`. This definition builds a clearly labeled single-target
        biomarker projection (`vim_protein_abundance`); the full multi-output proteogenomics specification is documented
        separately as a non-standard cross-modality benchmark.
    """
    curation_comments = """
        **Projection notice (`BIO-MULTI`):** BioGAPs `PR2_PROCAN_DEPMAPSANGER_DIA` is natively a cross-modality multi-thousand-target regression benchmark (8,497 SWATH/DIA-MS proteins (38.7% NaN) from 19,193 RNA + 38,590 CNA features across 940 cell lines (301 shared with CCLE TMT)). Because Data Foundry v2 requires a single scalar target, this definition provides a clean, clearly labeled representative single-target projection predicting `Vimentin (VIM, EMT biomarker) SWATH/DIA-MS protein abundance` (`prot_P08670_VIME_HUMAN` -> `vim_protein_abundance`) from paired bulk RNA-seq (`pr2_procan_rna.parquet`).

        - Zero global z-scoring verified across all blocks (`frac_z_like=0.0`).
        - Rows missing the RNA block (`has_rna == False`) or missing `prot_P08670_VIME_HUMAN` are dropped cleanly (`CLEAN-15`), and constant/all-NaN RNA genes are dropped (`CLEAN-5`).
        - All TMT channel/aliquot/missingness metadata flags (`has_*`, `n_*_non_null`) are omitted from `X` (`LEAK-33`).
        - Grouping on `cohort` (27 cancer tissue lineages (`Lung`, `Lymphoid`, `Esophagus/Stomach`, `CNS/Brain`, `Skin`, etc.)) prevents lineage/plex shortcuts (`L-EXP.kind`).
    """
    split_leaf = "L-EXP.kind"
    time_basis = TimeBasis(
        "UnseenGroup",
        """
        closed multi-omic profiling atlas (`Experimental Results`, `Samples: No Time Dimension`); deployment imputes
        protein abundance in unseen cancer lineages or mass-spectrometry plexes (`L-EXP.kind`).
        """,
    )
    grouping = Grouping(
        on=GROUP_COL,
        labels="per_sample",
        prediction_unit="row",
        context="none",
        definition=(
            "One group is one `cohort` (27 cancer tissue lineages (`Lung`, `Lymphoid`, `Esophagus/Stomach`, `CNS/Brain`, `Skin`, etc.)). Holding out complete groups evaluates "
            "cross-lineage / cross-plex generalization without MS batch or donor-lineage leakage."
        ),
    )
    splits_comment = """
        Grouped 3-fold CV holding out complete `cohort` groups (27 cancer tissue lineages (`Lung`, `Lymphoid`, `Esophagus/Stomach`, `CNS/Brain`, `Skin`, etc.); leaf `L-EXP.kind`).
    """

    target = TARGET_NAME
    problem_type = "regression"
    metric = Metric.fallback(
        reason=(
            "Multi-output proteogenomics papers report per-protein Pearson correlation across thousands of targets; "
            "for this single-target continuous abundance projection, standard regression fallback `rmse` applies (MET-1, MET-8)."
        ),
    )

    accepted_check_warnings = {
        "groups_test_groups_few": (
            "Grouping holds out complete `cohort` units (27 cancer tissue lineages (`Lung`, `Lymphoid`, `Esophagus/Stomach`, `CNS/Brain`, `Skin`, etc.)); each 3-fold test split holds multiple complete unseen cohorts/plexes, matching `gse40279_methylation_age`'s assay/cohort grouping precedent."
        ),
        "dataset_duplicate_columns": (
            "Five pairs of identical multi-copy Y-chromosome/PRR20 paralogs (`rna_BPY2/B/C`, `rna_PRR20A/B/D/E`) arise from upstream DepMap RSEM multimapping across distinct HGNC loci; preserved without silent biological feature removal (`CLEAN-22`)."
        ),
    }

    def _load_raw(self, raw_dir: Path) -> dict[str, pd.DataFrame]:
        samples = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename=SAMPLES_FILE, preserve_float32=True)
        rna = load_biogaps_parquet(raw_dir, BIOGAPS_ID, filename=RNA_FILE, preserve_float32=True)
        prot = load_biogaps_parquet(
            raw_dir, BIOGAPS_ID, filename=PROT_FILE, columns=["sample_id", TARGET_PROT_COL], preserve_float32=True
        )
        return {"samples": samples, "rna": rna, "prot": prot}

    def _clean(self, raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
        samples = raw["samples"].copy()
        rna = raw["rna"].copy()
        prot = raw["prot"].copy()
        assert samples["sample_id"].is_unique
        assert rna["sample_id"].is_unique
        assert prot["sample_id"].is_unique
        if "patient_id" in samples.columns and GROUP_COL == "cohort":
            # Verify no patient spans multiple cohort groups (guards same-patient cell-line pairs in CCLE)
            assert samples.groupby("patient_id")[GROUP_COL].nunique().max() == 1, "Patient spans multiple cohorts!"
        keep_samples = samples[samples["has_rna"].astype(bool)][["sample_id", GROUP_COL]].copy()
        df = keep_samples.merge(prot, on="sample_id", how="inner")
        df = df[df[TARGET_PROT_COL].notna()].copy()
        rna_feat_cols = [
            "sample_id",
            *[c for c in rna.columns if c.startswith("rna_") and pd.api.types.is_numeric_dtype(rna[c])],
        ]
        df = df.merge(rna[rna_feat_cols], on="sample_id", how="inner")
        df = df.drop(columns=["sample_id"]).rename(columns={TARGET_PROT_COL: TARGET_NAME})
        # Drop any zero-variance / all-NaN RNA genes in chunks (CLEAN-5)
        rna_cols = [c for c in df.columns if c.startswith("rna_")]
        drop_rna: list[str] = []
        for start in range(0, len(rna_cols), 15_000):
            chunk = rna_cols[start : start + 15_000]
            arr = df[chunk].to_numpy(dtype=np.float32, copy=False)
            an = np.isnan(arr).all(axis=0)
            drop_rna.extend(c for c, is_an in zip(chunk, an, strict=False) if is_an)
            valid = np.flatnonzero(~an)
            if len(valid):
                sub = arr[:, valid]
                mn = np.nanmin(sub, axis=0)
                mx = np.nanmax(sub, axis=0)
                drop_rna.extend(chunk[i] for i, lo, hi in zip(valid, mn, mx, strict=False) if lo == hi)
        if drop_rna:
            df = df.drop(columns=drop_rna)
        df[TARGET_NAME] = df[TARGET_NAME].astype("float64")
        return df.reset_index(drop=True)

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=[GROUP_COL])

    def _decisions(self, raw: dict[str, pd.DataFrame], df: pd.DataFrame) -> list[Decision]:
        tbl = pd.DataFrame(
            {
                "count": [
                    len(raw["samples"]),
                    int(raw["samples"]["has_rna"].sum()),
                    len(df),
                    int(df[GROUP_COL].nunique()),
                    len(df.columns) - 2,
                ]
            },
            index=pd.Index(
                ["raw_samples", "samples_with_rna", "curated_rows", "n_groups", "kept_rna_genes"], name="metric"
            ),
        )
        return [
            Decision(
                title="Single-target biomarker projection (`vim_protein_abundance`) from primary RNA-seq (`BIO-MULTI`)",
                why=(
                    "Projects the multi-thousand-target cross-modality proteogenomics atlas onto one clinically "
                    "meaningful biomarker target while holding out whole `cohort` groups."
                ),
                evidence=tbl,
            ),
        ]
