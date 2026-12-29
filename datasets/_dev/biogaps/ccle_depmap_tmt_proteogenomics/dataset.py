"""Curated single-target projection for `ccle_depmap_tmt_proteogenomics` (data-foundry v2). Evidence: README.md."""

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

BIOGAPS_ID = "PR2_CCLE_DEPMAP_TMT"
SAMPLES_FILE = "pr2_ccle_samples.parquet"
RNA_FILE = "pr2_ccle_rna.parquet"
PROT_FILE = "pr2_ccle_proteome.parquet"
TARGET_PROT_COL = "prot_sp_P04626_ERBB2_HUMAN"
TARGET_NAME = "erbb2_protein_abundance"
GROUP_COL = "cohort"


class CcleDepmapTmtProteogenomics(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question="What is the TMT10-MS3 abundance of ERBB2 (HER2) protein predicted from bulk RNA-seq?",
        use_case=(
            "A translational oncology researcher imputes an actionable cancer biomarker protein (ERBB2 / HER2) "
            "from cheaper bulk RNA-seq when mass-spectrometry proteomics cannot be run on scarce biopsy tissue. "
            "NOTE: Single-target Data Foundry v2 projection of BioGAPs' full multi-thousand-target cross-modality task."
        ),
        row="One unique CCLE cancer cell line with paired DepMap 24Q4 RNA-seq and TMT10-MS3 proteomics (370 of 373 cell lines; 3 lack RNA).",
        predicted="Continuous TMT10-MS3 log-scale abundance of ERBB2 (HER2) protein (`erbb2_protein_abundance`).",
        known="Paired bulk RNA-seq gene expression across all non-constant measured genes (zero global z-scoring).",
        split="Grouped 3-fold CV holding out whole `cohort` groups (22 cancer tissue lineages (`Lung`, `Skin`, `Breast`, `Bowel`, etc.; also keeps all 7 same-patient cell-line pairs together)).",
        changes=(
            "Projected BioGAPs' full cross-modality multi-output proteogenomics task (12,755 TMT10-MS3 proteins (28.0% NaN) from 19,193 RNA + 38,590 CNA features across 373 cell lines (301 shared with ProCan DIA)) onto a "
            "single clinically meaningful oncology biomarker (`erbb2_protein_abundance`) from primary RNA-seq; dropped rows "
            "missing the RNA block or target protein and dropped zero-variance RNA genes (`CLEAN-5`)."
        ),
        fit="approximate",
        fit_reason=(
            "Single-target projection (`BIO-MULTI`) representing cross-modality RNA->protein imputation on one "
            "actionable biomarker; the full multi-thousand-target proteome/phosphoproteome specification (plus CNA "
            "inputs) is documented separately as a non-standard cross-modality benchmark."
        ),
    )

    unique_name = "ccle_depmap_tmt_proteogenomics"
    domain = "biology & life sciences"
    sources = (
        Source(
            role="publication",
            platform="Other",
            url="https://doi.org/10.1016/j.cell.2019.12.023",
            license="CC BY 4.0 (DepMap 24Q4 / Gygi Lab CCLE)",
            year="2020",
            bibtex="""
@article{nusinow2020quantitative,
  title={Quantitative proteomics of the Cancer Cell Line Encyclopedia},
  author={Nusinow, David P and Szpyt, John and Ghandi, Mahmoud and Rose, Christopher M and McDonald, E Robert and Kalocsay, Marian and Jan{\'e}-Valbuena, Judit and Gelfand, Ellen and Schweppe, Devin K and Jedrychowski, Mark and others},
  journal={Cell},
  volume={180},
  number={2},
  pages={387--402},
  year={2020},
  doi={10.1016/j.cell.2019.12.023}
}
            """,
        ),
    )
    download_description = """
        Harmonized paired RNA-seq + mass-spectrometry proteomics blocks from BioGAPs Tier A (`PR2_CCLE_DEPMAP_TMT`), linked
        zero-copy via `_biogaps_utils.ensure_warehouse_link()`. This definition builds a clearly labeled single-target
        biomarker projection (`erbb2_protein_abundance`); the full multi-output proteogenomics specification is documented
        separately as a non-standard cross-modality benchmark.
    """
    curation_comments = """
        **Projection notice (`BIO-MULTI`):** BioGAPs `PR2_CCLE_DEPMAP_TMT` is natively a cross-modality multi-thousand-target regression benchmark (12,755 TMT10-MS3 proteins (28.0% NaN) from 19,193 RNA + 38,590 CNA features across 373 cell lines (301 shared with ProCan DIA)). Because Data Foundry v2 requires a single scalar target, this definition provides a clean, clearly labeled representative single-target projection predicting `ERBB2 (HER2) TMT10-MS3 protein abundance` (`prot_sp_P04626_ERBB2_HUMAN` -> `erbb2_protein_abundance`) from paired bulk RNA-seq (`pr2_ccle_rna.parquet`).

        - Zero global z-scoring verified across all blocks (`frac_z_like=0.0`).
        - Rows missing the RNA block (`has_rna == False`) or missing `prot_sp_P04626_ERBB2_HUMAN` are dropped cleanly (`CLEAN-15`), and constant/all-NaN RNA genes are dropped (`CLEAN-5`).
        - All TMT channel/aliquot/missingness metadata flags (`has_*`, `n_*_non_null`) are omitted from `X` (`LEAK-33`).
        - Grouping on `cohort` (22 cancer tissue lineages (`Lung`, `Skin`, `Breast`, `Bowel`, etc.; also keeps all 7 same-patient cell-line pairs together)) prevents lineage/plex shortcuts (`L-EXP.kind`).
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
            "One group is one `cohort` (22 cancer tissue lineages (`Lung`, `Skin`, `Breast`, `Bowel`, etc.; also keeps all 7 same-patient cell-line pairs together)). Holding out complete groups evaluates "
            "cross-lineage / cross-plex generalization without MS batch or donor-lineage leakage."
        ),
    )
    splits_comment = """
        Grouped 3-fold CV holding out complete `cohort` groups (22 cancer tissue lineages (`Lung`, `Skin`, `Breast`, `Bowel`, etc.; also keeps all 7 same-patient cell-line pairs together); leaf `L-EXP.kind`).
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
            "Grouping holds out complete `cohort` units (22 cancer tissue lineages (`Lung`, `Skin`, `Breast`, `Bowel`, etc.; also keeps all 7 same-patient cell-line pairs together)); each 3-fold test split holds multiple complete unseen cohorts/plexes, matching `gse40279_methylation_age`'s assay/cohort grouping precedent."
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
                title="Single-target biomarker projection (`erbb2_protein_abundance`) from primary RNA-seq (`BIO-MULTI`)",
                why=(
                    "Projects the multi-thousand-target cross-modality proteogenomics atlas onto one clinically "
                    "meaningful biomarker target while holding out whole `cohort` groups."
                ),
                evidence=tbl,
            ),
        ]
