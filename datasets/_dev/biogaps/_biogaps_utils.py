"""Shared infrastructure utilities for BioGAPs x TabArena/data-foundry Stage 2 curation.

Provides:
1. Zero-duplication warehouse linking from immutable ``$BIOGAPS_ROOT/data/tier_a_public/...``
   into ``<repo>/local-data-warehouse/<unique_name>/_biogaps_src`` (NTFS directory junction on
   Windows or symlink on POSIX + lightweight ``biogaps_pointer.json`` fallback), guaranteeing
   ZERO bytes written inside ``$BIOGAPS_ROOT/data/`` and ZERO duplication of the 61 GiB Tier-A
   binaries.
2. Memory-safe PyArrow Parquet loading (single-threaded non-prebuffered reads preserving float32
   for ultra-wide omics matrices up to 918,577 columns).
3. Full-column zero-sampling wide-matrix leakage & integrity scanner (``BIO-WIDE`` Stage A:
   binary/regression Pearson ``|r|``, multiclass ANOVA ``eta^2``, binary & multiclass missingness
   gaps, suspicious metadata names, global scaling signature) plus bounded-RAM two-family
   inside-training-fold top-K variance probe (Linear + LightGBM + shuffled controls) and official
   ``data-foundry probe`` CLI wrapper (``BIO-WIDE`` Stage B).
"""

from __future__ import annotations

# ruff: noqa: INP001
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import warnings
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

if TYPE_CHECKING:
    from collections.abc import Iterator

REPO_ROOT = Path(__file__).resolve().parents[3]
BIOGAPS_DEV_ROOT = Path(__file__).resolve().parent
DEFAULT_BIOGAPS_ROOT = Path(os.environ.get("BIOGAPS_ROOT", r"D:\biogaps"))
DEFAULT_WAREHOUSE_ROOT = Path(os.environ.get("DATA_FOUNDRY_WAREHOUSE", str(REPO_ROOT / "local-data-warehouse")))
DEFAULT_REGISTRY_CSV = DEFAULT_BIOGAPS_ROOT / "manifests" / "biogaps_master_registry.csv"

JUNCTION_SUBDIR = "_biogaps_src"
POINTER_FILE = "biogaps_pointer.json"

SUSPICIOUS_LEAK_NAME_RE = re.compile(
    r"(?:^|_)(?:survival|los|los_days|los_hours|recist|effectsize|pvalue|p_value|"
    r"significant|shortcut|perwt|wtmec|survey_weight|censor|event_time|os_time|pfi_time|"
    r"futime|dtime|death|vital_status|days_to_death|days_to_last|recordid|discharge|"
    r"diagnosis|subtype|who|capper|methylation_class|outcome|mort|pfi|rfs|aki|sepsis|"
    r"readmit|plate|batch|site|center|hospital|cohort|study|barcode|gsm|gse|"
    r"target|label|score)(?:$|_)",
    re.IGNORECASE,
)

_REGISTRY_CACHE: dict[str, dict[str, str]] | None = None


def load_biogaps_registry(registry_csv: Path = DEFAULT_REGISTRY_CSV) -> dict[str, dict[str, str]]:
    """Load ``biogaps_master_registry.csv`` keyed by ``dataset_id`` (cached in memory)."""
    global _REGISTRY_CACHE  # noqa: PLW0603
    if _REGISTRY_CACHE is None or registry_csv != DEFAULT_REGISTRY_CSV:
        with registry_csv.open(encoding="utf-8") as fh:
            data = {row["dataset_id"]: row for row in csv.DictReader(fh)}
        if registry_csv == DEFAULT_REGISTRY_CSV:
            _REGISTRY_CACHE = data
        return data
    return _REGISTRY_CACHE


def get_biogaps_entry(biogaps_id: str) -> dict[str, str]:
    """Return the master registry row for ``biogaps_id``."""
    reg = load_biogaps_registry()
    if biogaps_id not in reg:
        raise KeyError(f"Unknown BioGAPs dataset_id: {biogaps_id!r}")
    return reg[biogaps_id]


def _create_dir_junction(link_path: Path, target_dir: Path) -> bool:
    """Create a read-only directory junction on Windows (or symlink on POSIX) without admin rights.

    Never modifies ``target_dir``. Returns True if the link exists and resolves to ``target_dir``.
    """
    if link_path.exists():
        try:
            if link_path.resolve() == target_dir.resolve():
                return True
        except OSError:
            pass
        return False

    if os.name == "nt":
        proc = subprocess.run(  # noqa: S603
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target_dir)],  # noqa: S607
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode == 0 and link_path.exists()

    link_path.symlink_to(target_dir, target_is_directory=True)
    return link_path.exists()


def ensure_warehouse_link(
    unique_name: str,
    biogaps_id: str,
    *,
    warehouse_root: Path = DEFAULT_WAREHOUSE_ROOT,
    create_junction: bool = True,
) -> Path:
    """Create ``local-data-warehouse/<unique_name>/`` linked zero-copy to BioGAPs Tier A.

    Creates a real local folder under ``warehouse_root`` (so Data Foundry's ``.raw_manifest.json``
    cache is written strictly inside ``local-data-warehouse/``, NEVER inside ``$BIOGAPS_ROOT/data/``),
    links ``_biogaps_src`` via an NTFS directory junction to ``module_dir``, and writes a lightweight
    ``biogaps_pointer.json`` fallback.
    """
    entry = get_biogaps_entry(biogaps_id)
    module_dir = Path(entry["module_dir"])
    if not module_dir.is_dir():
        raise FileNotFoundError(f"BioGAPs module directory not found: {module_dir}")

    raw_dir = warehouse_root / unique_name
    raw_dir.mkdir(parents=True, exist_ok=True)

    junction_ok = False
    if create_junction:
        junction_ok = _create_dir_junction(raw_dir / JUNCTION_SUBDIR, module_dir)

    pointer = {
        "unique_name": unique_name,
        "biogaps_id": biogaps_id,
        "track_id": entry["track_id"],
        "module_dir": str(module_dir),
        "primary_artifact_name": Path(entry["primary_artifact_path"]).name,
        "primary_artifact_path": entry["primary_artifact_path"],
        "primary_artifact_sha256": entry["primary_artifact_sha256"],
        "splits_parquet_path": entry["splits_parquet_path"],
        "junction_active": junction_ok,
    }
    pointer_path = raw_dir / POINTER_FILE
    pointer_text = json.dumps(pointer, indent=2, sort_keys=True) + "\n"
    if not pointer_path.exists() or pointer_path.read_text(encoding="utf-8") != pointer_text:
        pointer_path.write_text(pointer_text, encoding="utf-8")

    return raw_dir


def remove_warehouse_link(raw_dir: Path) -> None:
    """Safely remove a linked warehouse folder by unlinking the NTFS junction before deleting."""
    junction = raw_dir / JUNCTION_SUBDIR
    if junction.exists():
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "rmdir", str(junction)], check=True)  # noqa: S603, S607
        else:
            junction.unlink()
    if raw_dir.exists():
        shutil.rmtree(raw_dir)


def resolve_artifact_path(
    raw_dir: Path,
    biogaps_id: str,
    filename: str | None = None,
) -> Path:
    """Resolve a BioGAPs raw file with portable fallback order (zero duplication locally).

    Search order:
    1. ``raw_dir / filename`` (external/portable download directly into ``local-data-warehouse/<slug>/``)
    2. ``raw_dir / "_biogaps_src" / filename`` (NTFS directory junction to immutable BioGAPs module dir)
    3. ``biogaps_pointer.json`` inside ``raw_dir``
    4. Master registry lookup under ``BIOGAPS_ROOT``
    """
    entry: dict[str, str] | None = None
    target_name = filename
    if target_name is None:
        entry = get_biogaps_entry(biogaps_id)
        target_name = Path(entry["primary_artifact_path"]).name

    direct = raw_dir / target_name
    if direct.is_file():
        return direct

    via_junction = raw_dir / JUNCTION_SUBDIR / target_name
    if via_junction.is_file():
        return via_junction

    pointer_path = raw_dir / POINTER_FILE
    if pointer_path.is_file():
        ptr = json.loads(pointer_path.read_text(encoding="utf-8"))
        cand = Path(ptr["module_dir"]) / target_name
        if cand.is_file():
            return cand

    if entry is None:
        entry = get_biogaps_entry(biogaps_id)
    reg_cand = Path(entry["module_dir"]) / target_name
    if reg_cand.is_file():
        return reg_cand

    raise FileNotFoundError(
        f"Could not resolve BioGAPs artifact {target_name!r} for {biogaps_id!r} in {raw_dir} or {entry['module_dir']}."
    )


def inspect_parquet_schema(raw_dir: Path, biogaps_id: str, filename: str | None = None) -> dict[str, Any]:
    """Read Parquet schema and row/column counts via PyArrow metadata without loading data into RAM."""
    path = resolve_artifact_path(raw_dir, biogaps_id, filename=filename)
    pf = pq.ParquetFile(path)
    schema = pf.schema_arrow
    return {
        "path": str(path),
        "n_rows": int(pf.metadata.num_rows),
        "n_cols": int(pf.metadata.num_columns),
        "n_row_groups": int(pf.metadata.num_row_groups),
        "columns": list(schema.names),
        "dtypes": {field.name: str(field.type) for field in schema},
    }


def load_biogaps_parquet(
    raw_dir: Path,
    biogaps_id: str,
    *,
    filename: str | None = None,
    columns: list[str] | None = None,
    preserve_float32: bool = True,
    use_threads: bool = False,
    pre_buffer: bool = False,
) -> pd.DataFrame:
    """Load a BioGAPs Parquet artifact cleanly and memory-safely for ``AbstractCuratedDataset._load_raw``.

    Defaults ``use_threads=False, pre_buffer=False`` because PyArrow's multithreaded pre-buffering
    stalls on ultra-wide omics Parquets (e.g. 918k-column EPIC v2 methylation matrices), whereas
    single-threaded streaming reads 780 MB / 918k columns in ~39s without hanging.
    For wide tables (>20,000 columns), ``preserve_float32=True`` keeps PyArrow ``float32`` arrays
    as ``float32`` in pandas (avoiding 2x RAM blowup on 450K/EPIC v2 methylation arrays).
    """
    path = resolve_artifact_path(raw_dir, biogaps_id, filename=filename)
    table = pq.read_table(path, columns=columns, use_threads=use_threads, pre_buffer=pre_buffer)
    df = table.to_pandas(self_destruct=True)
    if not preserve_float32:
        f32_cols = [c for c in df.columns if df[c].dtype == np.float32]
        if f32_cols:
            df[f32_cols] = df[f32_cols].astype(np.float64)
    return df


def load_biogaps_splits(biogaps_id: str) -> pd.DataFrame:
    """Read the BioGAPs task-level ``splits.parquet`` filtered to ``biogaps_id`` (read-only)."""
    entry = get_biogaps_entry(biogaps_id)
    splits_path = Path(entry["splits_parquet_path"])
    if not splits_path.is_file():
        raise FileNotFoundError(f"Splits parquet not found: {splits_path}")
    table = pq.read_table(splits_path, filters=[("dataset_id", "=", biogaps_id)])
    return table.to_pandas(self_destruct=True)


def wide_matrix_leak_scan(  # noqa: C901, PLR0912
    df: pd.DataFrame,
    target_col: str,
    *,
    non_feature_cols: set[str] | None = None,
    chunk_size: int = 5000,
    corr_threshold: float = 0.85,
    eta2_threshold: float = 0.70,
    missing_gap_threshold: float = 0.15,
    check_beta_bounds: bool = False,
) -> dict[str, Any]:
    """Stage A of ``BIO-WIDE``: zero-sampling full-column leakage & integrity scan in bounded RAM.

    Scans 100% of feature columns (binary, multiclass, and regression targets) in vectorized NumPy
    chunks of ``chunk_size`` columns for: suspicious column names, all-NaN columns, constant/zero-variance
    columns, ``+-inf`` cells, global z-score / [0,1] scaling signature (LEAK-30 probe 16), strong
    univariate target association (``|r|`` for binary/regression; ANOVA ``eta^2`` for multiclass),
    and class-conditional missingness gaps (``max_c P(NaN|y=c) - min_c P(NaN|y=c)`` across all
    classes with >= 5 samples, ``LEAK-10``/``LEAK-13``).
    """
    exclude = {target_col} | set(non_feature_cols or ())
    feat_cols = [c for c in df.columns if c not in exclude]
    n_rows = len(df)

    # Encode target for vectorized binary/regression correlation AND multiclass ANOVA eta^2 / missingness
    y_raw = df[target_col]
    y_valid_mask = y_raw.notna().to_numpy()
    is_binary = False
    is_multiclass = False
    y_num: np.ndarray | None = None
    class_masks: list[np.ndarray] = []

    if pd.api.types.is_numeric_dtype(y_raw) and not pd.api.types.is_bool_dtype(y_raw):
        y_num = y_raw.to_numpy(dtype=np.float64)
        uniq = np.unique(y_num[y_valid_mask])
        if len(uniq) == 2:
            is_binary = True
            class_masks = [(y_num == u) for u in uniq]
        elif 2 < len(uniq) <= 200 and np.all(np.floor(uniq) == uniq):
            is_multiclass = True
            class_masks = [(y_num == u) for u in uniq if int((y_num == u).sum()) >= 5]
            y_num = None
    else:
        codes, uniques = pd.factorize(y_raw, sort=True)
        if len(uniques) == 2:
            is_binary = True
            y_num = np.where(codes >= 0, codes.astype(np.float64), np.nan)
            class_masks = [(codes == 0), (codes == 1)]
        elif len(uniques) > 2:
            is_multiclass = True
            class_masks = [(codes == k) for k in range(len(uniques)) if int((codes == k).sum()) >= 5]

    suspicious_names = [c for c in feat_cols if SUSPICIOUS_LEAK_NAME_RE.search(str(c))]
    numeric_feats = [
        c for c in feat_cols if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])
    ]

    all_nan_cols: list[str] = []
    constant_cols: list[str] = []
    inf_cols: list[str] = []
    out_of_beta_cols: list[str] = []
    high_corr_cols: list[tuple[str, float]] = []
    high_eta2_cols: list[tuple[str, float]] = []
    missing_gap_cols: list[tuple[str, float]] = []
    zscore_like_count = 0
    minmax01_like_count = 0

    if y_num is not None:
        y_centered = y_num - np.nanmean(y_num)
        y_std = float(np.nanstd(y_num))
    else:
        y_centered = None
        y_std = 0.0

    for start in range(0, len(numeric_feats), chunk_size):
        chunk_cols = numeric_feats[start : start + chunk_size]
        arr = df[chunk_cols].to_numpy(dtype=np.float32, copy=False)
        nan_mask = np.isnan(arr)
        inf_mask = np.isinf(arr)

        nan_counts = nan_mask.sum(axis=0)
        inf_counts = inf_mask.sum(axis=0)

        for j, col in enumerate(chunk_cols):
            if nan_counts[j] == n_rows:
                all_nan_cols.append(col)
            if inf_counts[j] > 0:
                inf_cols.append(col)

        valid_counts = n_rows - nan_counts
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore", RuntimeWarning)
            col_min = np.nanmin(arr, axis=0)
            col_max = np.nanmax(arr, axis=0)
            col_mean = np.nanmean(arr, axis=0, dtype=np.float64)
            col_std = np.nanstd(arr, axis=0, dtype=np.float64)

        for j, col in enumerate(chunk_cols):
            if valid_counts[j] == 0:
                continue
            if col_min[j] == col_max[j]:
                constant_cols.append(col)
                continue
            if check_beta_bounds and (col_min[j] < -1e-5 or col_max[j] > 1.0 + 1e-5):
                out_of_beta_cols.append(col)
            if abs(col_mean[j]) < 1e-3 and abs(col_std[j] - 1.0) < 1e-2:
                zscore_like_count += 1
            if abs(col_min[j]) < 1e-6 and abs(col_max[j] - 1.0) < 1e-6:
                minmax01_like_count += 1

        # Vectorized Pearson correlation against numeric/binary target
        if y_centered is not None and y_std > 0:
            arr64 = np.where(nan_mask, np.nan, arr.astype(np.float64))
            x_c = arr64 - col_mean[None, :]
            valid_xy = (~nan_mask) & y_valid_mask[:, None]
            num = np.nansum(x_c * y_centered[:, None], axis=0)
            denom = np.sqrt(np.nansum(np.where(valid_xy, x_c * x_c, 0.0), axis=0)) * np.sqrt(
                np.sum(np.where(valid_xy, (y_centered[:, None]) ** 2, 0.0), axis=0)
            )
            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore", RuntimeWarning)
                r = np.where(denom > 0, num / denom, 0.0)
            for j in np.flatnonzero(np.abs(r) >= corr_threshold):
                high_corr_cols.append((chunk_cols[int(j)], round(float(r[int(j)]), 5)))

        # Vectorized multiclass ANOVA eta^2 (between-class SS / total SS)
        if is_multiclass and len(class_masks) >= 2:
            arr64 = np.where(nan_mask, np.nan, arr.astype(np.float64))
            ss_between = np.zeros(len(chunk_cols), dtype=np.float64)
            n_tot = np.zeros(len(chunk_cols), dtype=np.float64)
            sum_tot = np.zeros(len(chunk_cols), dtype=np.float64)
            sum_sq_tot = np.zeros(len(chunk_cols), dtype=np.float64)
            c_stats: list[tuple[np.ndarray, np.ndarray]] = []
            for cm in class_masks:
                sub = arr64[cm]
                valid_c = ~np.isnan(sub)
                nc = valid_c.sum(axis=0).astype(np.float64)
                sc = np.where(valid_c, sub, 0.0).sum(axis=0)
                ssqc = np.where(valid_c, sub * sub, 0.0).sum(axis=0)
                c_stats.append((nc, sc))
                n_tot += nc
                sum_tot += sc
                sum_sq_tot += ssqc
            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore", RuntimeWarning)
                grand_mean = np.where(n_tot > 0, sum_tot / n_tot, 0.0)
                ss_total = sum_sq_tot - n_tot * (grand_mean**2)
                for nc, sc in c_stats:
                    mc = np.where(nc > 0, sc / nc, grand_mean)
                    ss_between += nc * ((mc - grand_mean) ** 2)
                eta2 = np.where(ss_total > 1e-12, ss_between / ss_total, 0.0)
            for j in np.flatnonzero(eta2 >= eta2_threshold):
                high_eta2_cols.append((chunk_cols[int(j)], round(float(eta2[int(j)]), 5)))

        # Class-conditional missingness gap across binary OR multiclass labels
        if (is_binary or is_multiclass) and len(class_masks) >= 2:
            p_by_class = np.vstack([nan_mask[cm].mean(axis=0) for cm in class_masks])
            gaps = p_by_class.max(axis=0) - p_by_class.min(axis=0)
            for j in np.flatnonzero(gaps >= missing_gap_threshold):
                missing_gap_cols.append((chunk_cols[int(j)], round(float(gaps[int(j)]), 4)))

    high_corr_cols.sort(key=lambda kv: abs(kv[1]), reverse=True)
    high_eta2_cols.sort(key=lambda kv: kv[1], reverse=True)
    missing_gap_cols.sort(key=lambda kv: kv[1], reverse=True)
    n_num = max(len(numeric_feats), 1)
    return {
        "n_rows": n_rows,
        "n_feature_cols": len(feat_cols),
        "n_numeric_features": len(numeric_feats),
        "target_kind": "binary" if is_binary else ("multiclass" if is_multiclass else "regression"),
        "n_classes_evaluated": len(class_masks),
        "suspicious_name_cols": suspicious_names[:50],
        "n_suspicious_name_cols": len(suspicious_names),
        "n_all_nan_cols": len(all_nan_cols),
        "all_nan_sample": all_nan_cols[:20],
        "n_constant_cols": len(constant_cols),
        "constant_sample": constant_cols[:20],
        "n_inf_cols": len(inf_cols),
        "inf_sample": inf_cols[:20],
        "n_out_of_beta_cols": len(out_of_beta_cols),
        "out_of_beta_sample": out_of_beta_cols[:20],
        "high_target_corr_cols": high_corr_cols[:30],
        "n_high_target_corr_cols": len(high_corr_cols),
        "high_multiclass_eta2_cols": high_eta2_cols[:30],
        "n_high_multiclass_eta2_cols": len(high_eta2_cols),
        "missingness_gap_cols": missing_gap_cols[:30],
        "n_missingness_gap_cols": len(missing_gap_cols),
        "zscore_like_share": round(zscore_like_count / n_num, 4),
        "minmax01_like_share": round(minmax01_like_count / n_num, 4),
        "global_scaling_suspected": (zscore_like_count / n_num) > 0.5 or (minmax01_like_count / n_num) > 0.5,
    }


def wide_fold_honest_probe(  # noqa: C901
    df: pd.DataFrame,
    target_col: str,
    splits: dict[int, dict[int, tuple[list[int], list[int]]]],
    *,
    problem_type: str,
    non_feature_cols: set[str] | None = None,
    top_k: int = 2000,
    max_splits: int = 6,
    n_jobs: int = 2,
    seed: int = 42,
) -> dict[str, Any]:
    """Stage B companion probe for ``p > 20,000``: strictly inside-training-fold top-K selection + Linear & LightGBM.

    Evaluates TWO distinct model families (regularized Ridge/LogisticRegression AND regularized LightGBM,
    per ``TP-2``) on the exact same inside-training-fold top-``K`` variance features without peeking at
    test folds, alongside identical shuffled-label controls for both families.
    """
    import lightgbm as lgb  # noqa: PLC0415
    from sklearn.impute import SimpleImputer  # noqa: PLC0415
    from sklearn.linear_model import LogisticRegression, Ridge  # noqa: PLC0415
    from sklearn.metrics import log_loss, mean_squared_error, roc_auc_score  # noqa: PLC0415
    from sklearn.preprocessing import StandardScaler  # noqa: PLC0415

    exclude = {target_col} | set(non_feature_cols or ())
    num_cols = [
        c
        for c in df.columns
        if c not in exclude and pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])
    ]
    X_all = df[num_cols].to_numpy(dtype=np.float32, copy=False)
    y_series = df[target_col]
    if problem_type == "regression":
        y_all = y_series.to_numpy(dtype=np.float64)
        classes = None
    else:
        codes, classes = pd.factorize(y_series, sort=True)
        y_all = codes

    flat = [(r, f, tr, te) for r, folds in splits.items() for f, (tr, te) in folds.items()][:max_splits]
    rng = np.random.default_rng(seed)
    scores: dict[str, dict[str, list[float]]] = {
        "linear": {"real": [], "shuffled": []},
        "lightgbm": {"real": [], "shuffled": []},
    }

    def _score_pair(tr_idx: list[int], te_idx: list[int], y_vec: np.ndarray) -> tuple[float | None, float | None]:
        X_tr_full = X_all[tr_idx]
        y_tr = y_vec[tr_idx]
        y_te = y_vec[te_idx]
        if problem_type == "binary_classification" and (len(np.unique(y_tr)) < 2 or len(np.unique(y_te)) < 2):
            return None, None
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore", RuntimeWarning)
            var = np.nanvar(X_tr_full, axis=0)
        var = np.where(np.isfinite(var), var, -1.0)
        k = min(top_k, X_tr_full.shape[1])
        keep = np.argpartition(var, -k)[-k:]
        X_tr_raw = X_tr_full[:, keep].astype(np.float64, copy=False)
        X_te_raw = X_all[te_idx][:, keep].astype(np.float64, copy=False)

        imp = SimpleImputer(strategy="median")
        scaler = StandardScaler()
        X_tr_lin = scaler.fit_transform(imp.fit_transform(X_tr_raw))
        X_te_lin = scaler.transform(imp.transform(X_te_raw))

        min_child = max(5, min(20, len(tr_idx) // 10))
        if problem_type == "regression":
            m_lin = Ridge(alpha=100.0).fit(X_tr_lin, y_tr)
            s_lin = float(np.sqrt(mean_squared_error(y_te, m_lin.predict(X_te_lin))))
            m_lgb = lgb.LGBMRegressor(
                n_estimators=100,
                learning_rate=0.05,
                num_leaves=15,
                min_child_samples=min_child,
                subsample=0.8,
                colsample_bytree=0.2,
                reg_lambda=5.0,
                n_jobs=n_jobs,
                random_state=seed,
                verbose=-1,
            ).fit(X_tr_raw, y_tr)
            s_lgb = float(np.sqrt(mean_squared_error(y_te, m_lgb.predict(X_te_raw))))
            return s_lin, s_lgb

        if problem_type == "binary_classification":
            m_lin = LogisticRegression(C=0.1, max_iter=500, random_state=seed).fit(X_tr_lin, y_tr)
            s_lin = float(roc_auc_score(y_te, m_lin.predict_proba(X_te_lin)[:, 1]))
            m_lgb = lgb.LGBMClassifier(
                n_estimators=100,
                learning_rate=0.05,
                num_leaves=15,
                min_child_samples=min_child,
                subsample=0.8,
                colsample_bytree=0.2,
                reg_lambda=5.0,
                n_jobs=n_jobs,
                random_state=seed,
                verbose=-1,
            ).fit(X_tr_raw, y_tr)
            s_lgb = float(roc_auc_score(y_te, m_lgb.predict_proba(X_te_raw)[:, 1]))
            return s_lin, s_lgb

        # multiclass
        all_labels = list(range(len(classes))) if classes is not None else sorted(set(y_tr) | set(y_te))

        def _align_proba(model_classes: np.ndarray, prob: np.ndarray) -> np.ndarray:
            full_prob = np.full((len(y_te), len(all_labels)), 1e-6, dtype=np.float64)
            for j, cls in enumerate(model_classes):
                full_prob[:, int(cls)] = prob[:, j]
            full_prob /= full_prob.sum(axis=1, keepdims=True)
            return full_prob

        m_lin = LogisticRegression(C=0.1, max_iter=500, random_state=seed).fit(X_tr_lin, y_tr)
        s_lin = float(log_loss(y_te, _align_proba(m_lin.classes_, m_lin.predict_proba(X_te_lin)), labels=all_labels))
        m_lgb = lgb.LGBMClassifier(
            n_estimators=100,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=min_child,
            subsample=0.8,
            colsample_bytree=0.2,
            reg_lambda=5.0,
            n_jobs=n_jobs,
            random_state=seed,
            verbose=-1,
        ).fit(X_tr_raw, y_tr)
        s_lgb = float(log_loss(y_te, _align_proba(m_lgb.classes_, m_lgb.predict_proba(X_te_raw)), labels=all_labels))
        return s_lin, s_lgb

    for _, _, tr_idx, te_idx in flat:
        s_lin, s_lgb = _score_pair(tr_idx, te_idx, y_all)
        if s_lin is not None and s_lgb is not None:
            scores["linear"]["real"].append(s_lin)
            scores["lightgbm"]["real"].append(s_lgb)
        y_perm = y_all.copy()
        y_perm[tr_idx] = rng.permutation(y_perm[tr_idx])
        s_lin_p, s_lgb_p = _score_pair(tr_idx, te_idx, y_perm)
        if s_lin_p is not None and s_lgb_p is not None:
            scores["linear"]["shuffled"].append(s_lin_p)
            scores["lightgbm"]["shuffled"].append(s_lgb_p)

    metric_name = {"binary_classification": "roc_auc", "multiclass_classification": "log_loss", "regression": "rmse"}[
        problem_type
    ]

    def _agg(vals: list[float]) -> dict[str, float | None]:
        return {
            "mean": round(float(np.mean(vals)), 4) if vals else None,
            "std": round(float(np.std(vals)), 4) if vals else None,
        }

    return {
        "metric": metric_name,
        "top_k_train_variance": min(top_k, X_all.shape[1]),
        "n_splits_evaluated": len(scores["linear"]["real"]),
        "linear": {"real": _agg(scores["linear"]["real"]), "shuffled": _agg(scores["linear"]["shuffled"])},
        "lightgbm": {"real": _agg(scores["lightgbm"]["real"]), "shuffled": _agg(scores["lightgbm"]["shuffled"])},
    }


def run_data_foundry_probes(
    unique_name: str,
    *,
    root_dir: Path = BIOGAPS_DEV_ROOT,
    probes: tuple[str, ...] = ("leak", "task", "group"),
    max_features: int = 10_000,
    n_jobs: int = 2,
    out_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Run Data Foundry's official CLI probes with safe thread caps and ``--max-features``."""
    env = os.environ.copy()
    for var in ("OMP_NUM_THREADS", "OMP_THREAD_LIMIT", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "POLARS_MAX_THREADS"):
        env[var] = str(n_jobs)
    env["OMP_WAIT_POLICY"] = "PASSIVE"

    results: dict[str, dict[str, Any]] = {}
    for probe in probes:
        cmd = [
            sys.executable,
            "-m",
            "data_foundry.curation.cli",
            "probe",
            probe,
            unique_name,
            "--root",
            str(root_dir),
            "--max-features",
            str(max_features),
            "--n-jobs",
            str(n_jobs),
        ]
        if out_dir is not None:
            probe_out = out_dir / probe
            probe_out.mkdir(parents=True, exist_ok=True)
            cmd.extend(["--out", str(probe_out)])
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)  # noqa: S603
        results[probe] = {
            "returncode": proc.returncode,
            "stdout_tail": proc.stdout[-2500:],
            "stderr_tail": proc.stderr[-1500:],
        }
    return results


@contextmanager
def _accelerated_wide_check_hooks(*, chunk_size: int = 5000, exact_top_n: int = 200) -> Iterator[None]:  # noqa: C901
    """Temporarily vectorize O(p) per-column Python loops in bundle/table checks without editing ``src/data_foundry/``.

    Leaves ``to_container()``, v2 checksum hashing, split generation, protocol checks, and report rendering 100%
    untouched. Replaces only:
    1. ``bundle._check_dataset_columns_quality`` (chunked NumPy exact checks for float32/float64 columns; exact
       original loop for all non-float/target/special columns and any sentinel candidates).
    2. ``tables._summary`` (chunked NumPy exact missing counts/percentages across 100% of columns; exact ``n_unique``
       and ``examples`` for all non-numeric columns and the top ``exact_top_n`` sorted rows covering 100% of
       ``MAX_TABLE_ROWS=60`` rendered in ``README.md``).
    3. ``tables._numeric_stats`` (chunked NumPy exact ``count``, ``mean``, ``std(ddof=1)``, ``min``, ``max`` across
       100% of numeric columns).
    """
    from pandas.api import types as pdtypes  # noqa: PLC0415

    from data_foundry.checks import bundle, tables  # noqa: PLC0415
    from data_foundry.checks.results import CheckResult  # noqa: PLC0415
    from data_foundry.definition import dataset as def_dataset  # noqa: PLC0415

    orig_col_quality = bundle._check_dataset_columns_quality
    orig_summary = tables._summary
    orig_numeric_stats = tables._numeric_stats
    orig_run_all_checks = tables.run_all_checks
    orig_ds_run_all_checks = def_dataset.run_all_checks
    checks_idx = bundle._CHECKS.index(orig_col_quality)

    def _fast_check_dataset_columns_quality(ctx: Any) -> Iterator[CheckResult]:  # noqa: C901, PLR0912
        df = ctx.df
        if df is None or ctx.n_rows == 0:
            return

        constant: list[str] = []
        all_missing: list[str] = []
        id_like: list[str] = []
        unused_categories: list[tuple[str, int]] = []
        sentinel_hits: list[tuple[str, float, float]] = []
        string_missing: list[tuple[str, list[str]]] = []
        sequential: list[str] = []

        special = {c for f in getattr(ctx.task, "special_features", None) or () for c in f.columns}
        order_column = ctx.task.time_on if getattr(ctx.task, "time_of", None) == "label" else None
        n_rows = ctx.n_rows

        fast_float_idx: list[int] = []
        fast_float_cols: list[str] = []
        other_cols: list[str] = []
        for i, (col, dtype) in enumerate(zip(df.columns, df.dtypes, strict=True)):
            if col != ctx.target and col not in special and pdtypes.is_float_dtype(dtype):
                fast_float_idx.append(i)
                fast_float_cols.append(col)
            else:
                other_cols.append(col)

        # Exact original logic for non-float / target / special columns
        for column in other_cols:
            series = df[column]
            n_unique = series.nunique(dropna=True)
            if series.isna().all():
                all_missing.append(column)
            elif n_unique <= 1:
                constant.append(column)

            is_labelish = isinstance(series.dtype, pd.CategoricalDtype) or series.dtype == "string"
            unique_per_row = n_unique == n_rows and n_rows > 1
            if column != ctx.target and column not in special and is_labelish and unique_per_row:
                id_like.append(column)
            is_integer = pdtypes.is_integer_dtype(series.dtype) and not pdtypes.is_bool_dtype(series.dtype)
            if (
                column not in (ctx.target, order_column)
                and is_integer
                and unique_per_row
                and int(series.max()) - int(series.min()) < 2 * n_rows
            ):
                sequential.append(column)

            if isinstance(series.dtype, pd.CategoricalDtype):
                unused = set(series.dtype.categories) - set(series.dropna().unique())
                if unused:
                    unused_categories.append((column, len(unused)))
            if is_labelish:
                hits = {
                    str(v)
                    for v in series.dropna().unique()[:1000]
                    if str(v).strip().lower() in bundle.MISSING_VALUE_STRINGS
                }
                if hits:
                    string_missing.append((column, sorted(hits)))

            numeric = pdtypes.is_numeric_dtype(series) and not pdtypes.is_bool_dtype(series)
            if numeric and n_unique > 2 and column not in special:
                value_counts = series.value_counts(dropna=True)
                if len(value_counts):
                    most_common = float(value_counts.index[0])
                    share = value_counts.iloc[0] / n_rows
                    if most_common in bundle.MISSING_VALUE_SENTINELS and share >= 0.01:
                        sentinel_hits.append((column, most_common, share))

        # Vectorized chunked exact logic for float32/float64 feature columns (iloc avoids O(p) col-name hashing)
        sentinels = bundle.MISSING_VALUE_SENTINELS
        for start in range(0, len(fast_float_cols), chunk_size):
            sub_idx = fast_float_idx[start : start + chunk_size]
            chunk = fast_float_cols[start : start + chunk_size]
            arr = df.iloc[:, sub_idx].to_numpy(copy=False)
            nan_counts = np.isnan(arr).sum(axis=0)
            valid_counts = n_rows - nan_counts

            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore", RuntimeWarning)
                col_min = np.nanmin(arr, axis=0)
                col_max = np.nanmax(arr, axis=0)

            for j in np.flatnonzero(nan_counts == n_rows):
                all_missing.append(chunk[int(j)])

            const_mask = (valid_counts > 0) & (col_min == col_max)
            for j in np.flatnonzero(const_mask):
                constant.append(chunk[int(j)])

            sent_cand = np.zeros(len(chunk), dtype=bool)
            for s in sentinels:
                sent_cand |= (arr == s).sum(axis=0) >= (0.01 * n_rows)
            sent_cand &= (valid_counts > 0) & (~const_mask)
            for j in np.flatnonzero(sent_cand):
                col = chunk[int(j)]
                series = df[col]
                if series.nunique(dropna=True) > 2:
                    vc = series.value_counts(dropna=True)
                    if len(vc):
                        most_common = float(vc.index[0])
                        share = vc.iloc[0] / n_rows
                        if most_common in sentinels and share >= 0.01:
                            sentinel_hits.append((col, most_common, share))

        if all_missing:
            yield CheckResult(
                "dataset_all_missing_column",
                "warning",
                f"{len(all_missing)} column(s) are entirely missing: {all_missing[:5]}.",
                hint="Drop them — they carry no signal.",
            )
        if constant:
            yield CheckResult(
                "dataset_constant_column",
                "warning",
                f"{len(constant)} constant column(s) (1 distinct non-null value): {constant[:5]}.",
                hint="Drop them unless the constant is meaningful for the task.",
            )
        yield from bundle._identifier_findings(ctx, id_like, sequential)
        if unused_categories:
            formatted = ", ".join(f"{c} (+{n})" for c, n in unused_categories[:5])
            yield CheckResult(
                "dataset_unused_categories",
                "warning",
                f"{len(unused_categories)} category column(s) declare categories that never occur: {formatted}.",
                hint="Call `df[col] = df[col].cat.remove_unused_categories()`; unused levels distort class counts and "
                "one-hot widths downstream.",
            )
        if string_missing:
            formatted = ", ".join(f"{c}={vals}" for c, vals in string_missing[:5])
            yield CheckResult(
                "dataset_missing_value_label",
                "warning",
                f"{len(string_missing)} label column(s) contain missing-value-looking levels: {formatted}.",
                hint="Convert proxy missing values to explicit `pd.NA` (curation guidelines).",
            )
        if sentinel_hits:
            formatted = ", ".join(f"{c}={value:g} ({share:.1%})" for c, value, share in sentinel_hits[:5])
            yield CheckResult(
                "dataset_missing_value_sentinel",
                "warning",
                f"{len(sentinel_hits)} numeric column(s) are dominated by a sentinel-looking value: {formatted}.",
                hint="If it encodes 'missing', replace it with `np.nan` (curation guidelines); if it is a real value, "
                "ignore this finding.",
            )

    def _fast_summary(data: pd.DataFrame, cols: list[str], sample_idx: pd.Index | None) -> pd.DataFrame:
        n_rows = len(data)
        dtypes = data.dtypes
        n_missing_arr = np.zeros(len(cols), dtype=np.int64)
        float_pos: list[int] = []
        non_numeric_cols: set[str] = set()

        for i, (col, dtype) in enumerate(zip(cols, dtypes, strict=True)):
            if pdtypes.is_float_dtype(dtype):
                float_pos.append(i)
            else:
                n_missing_arr[i] = int(data[col].isna().sum())
                if not pdtypes.is_numeric_dtype(dtype):
                    non_numeric_cols.add(col)

        for start in range(0, len(float_pos), chunk_size):
            sub_pos = float_pos[start : start + chunk_size]
            arr = data.iloc[:, sub_pos].to_numpy(copy=False)
            n_missing_arr[sub_pos] = np.isnan(arr).sum(axis=0)

        n_missing = pd.Series(n_missing_arr, index=cols, dtype=int)
        summary = pd.DataFrame(
            {
                "dtype": dtypes.astype("string"),
                "n_missing": n_missing,
                "pct_missing": (n_missing / n_rows * 100).round(2),
                "n_unique": pd.Series(-1, index=cols, dtype=int),
                "examples": pd.Series("", index=cols, dtype="object"),
            }
        )
        summary = summary.sort_values(["dtype", "pct_missing"], ascending=[True, False]).reset_index()

        # Exact n_unique and examples for all non-numeric columns + top `exact_top_n` sorted rows
        # (covers 100% of MAX_TABLE_ROWS=60 rendered in README.md with exact byte-for-byte parity)
        col_name_key = summary.columns[0]
        top_mask = (summary.index < exact_top_n) | summary[col_name_key].isin(non_numeric_cols)
        for row_idx in summary.index[top_mask]:
            c = summary.loc[row_idx, col_name_key]
            s = data[c]
            summary.loc[row_idx, "n_unique"] = int(s.nunique())
            summary.loc[row_idx, "examples"] = tables._examples(s if sample_idx is None else s.loc[sample_idx])
        return summary

    def _fast_numeric_stats(
        data: pd.DataFrame, numeric_cols: list[str], sample_idx: pd.Index | None
    ) -> pd.DataFrame | str:
        if not numeric_cols:
            return "No numeric features to summarize."
        src = data if sample_idx is None else data.loc[sample_idx]
        col_pos = [src.columns.get_loc(c) for c in numeric_cols] if len(numeric_cols) < len(src.columns) else None
        n_cols = len(numeric_cols)
        counts = np.empty(n_cols, dtype=np.float64)
        means = np.full(n_cols, np.nan, dtype=np.float64)
        stds = np.full(n_cols, np.nan, dtype=np.float64)
        mins = np.full(n_cols, np.nan, dtype=np.float64)
        maxs = np.full(n_cols, np.nan, dtype=np.float64)

        for start in range(0, n_cols, chunk_size):
            end = min(start + chunk_size, n_cols)
            sub_df = src.iloc[:, start:end] if col_pos is None else src.iloc[:, col_pos[start:end]]
            arr = sub_df.to_numpy(dtype=np.float64, na_value=np.nan, copy=False)
            cnt = np.sum(~np.isnan(arr), axis=0).astype(np.float64)
            counts[start:end] = cnt
            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore", RuntimeWarning)
                m = np.nanmean(arr, axis=0)
                sd = np.nanstd(arr, axis=0, ddof=1)
                mn = np.nanmin(arr, axis=0)
                mx = np.nanmax(arr, axis=0)
            valid = cnt > 0
            means[start:end] = np.where(valid, m, np.nan)
            stds[start:end] = np.where(cnt > 1, sd, np.nan)
            mins[start:end] = np.where(valid, mn, np.nan)
            maxs[start:end] = np.where(valid, mx, np.nan)

        return pd.DataFrame(
            {"count": counts, "mean": means, "std": stds, "min": mins, "max": maxs},
            index=numeric_cols,
        )

    def _fast_run_all_checks(
        *,
        data: pd.DataFrame,
        target_feature: str,
        problem_type: str,
        sample_threshold: int = 1_000_000,
        sample_frac: float = 0.1,
        sample_random_state: int = 0,
    ) -> dict[str, pd.DataFrame | str]:
        object_cols = tables.object_columns(data)
        if object_cols:
            raise TypeError(f"DataFrame contains object dtype columns: {object_cols}")
        if target_feature not in data.columns:
            raise ValueError(f"target_feature '{target_feature}' is not in the DataFrame.")
        classification = problem_type in tables.CLASSIFICATION
        if classification:
            tables._check_classification_target(data[target_feature], target_feature, problem_type)

        n_rows = len(data)
        use_sampling = sample_frac is not None and n_rows > sample_threshold and 0.0 < sample_frac < 1.0
        sample_df = data.sample(frac=sample_frac, random_state=sample_random_state) if use_sampling else data
        sample_idx = sample_df.index if use_sampling else None
        cols = list(data.columns)
        # Single O(p) pass over data.dtypes instead of 450k+ data[c] Series lookups
        numeric_cols = [c for c, dt in zip(cols, data.dtypes, strict=True) if pdtypes.is_numeric_dtype(dt)]
        cat_cols = [c for c, dt in zip(cols, data.dtypes, strict=True) if not pdtypes.is_numeric_dtype(dt)]
        return {
            "summary": _fast_summary(data, cols, sample_idx),
            "numeric_stats": _fast_numeric_stats(data, numeric_cols, sample_idx),
            "cat_stats": tables._cat_stats(data, cat_cols, sample_idx),
            "target": tables._target_table(data, target_feature, sample_df, classification=classification),
        }

    bundle._CHECKS[checks_idx] = _fast_check_dataset_columns_quality
    bundle._check_dataset_columns_quality = _fast_check_dataset_columns_quality
    tables._summary = _fast_summary
    tables._numeric_stats = _fast_numeric_stats
    tables.run_all_checks = _fast_run_all_checks
    def_dataset.run_all_checks = _fast_run_all_checks
    try:
        yield
    finally:
        bundle._CHECKS[checks_idx] = orig_col_quality
        bundle._check_dataset_columns_quality = orig_col_quality
        tables._summary = orig_summary
        tables._numeric_stats = orig_numeric_stats
        tables.run_all_checks = orig_run_all_checks
        def_dataset.run_all_checks = orig_ds_run_all_checks


def fast_wide_dataset_check(
    target: Path | str | type[Any] | Any,
    *,
    write_report: bool = True,
    verbose: bool = True,
    chunk_size: int = 5000,
    exact_top_n: int = 200,
) -> Any:
    """Run ``AbstractCuratedDataset.check()`` on ultra-wide tables (``p > 100,000``) ~15-30x faster with exact parity.

    Executes the exact untouched ``ds.to_container()`` pipeline, exact v2 checksum, exact splits, exact bundle &
    protocol checks, exact 100%-column vectorized numeric summary & quality checks, and official ``README.md``
    (``data-foundry-report-v2``) rendering without modifying any file under ``src/data_foundry/``.

    Args:
        target: Dataset folder path, ``dataset.py`` path, ``AbstractCuratedDataset`` subclass, or instance.
        write_report: Passed straight to ``ds.check(write_report=...)``.
        verbose: Passed straight to ``ds.check(verbose=...)``.
        chunk_size: Columns per NumPy chunk (default ``5000`` keeps transient RAM < 80 MB).
        exact_top_n: Number of top sorted summary rows receiving exact ``n_unique`` & ``examples``
            (default ``200``, covering 100% of ``report.MAX_TABLE_ROWS = 60``).
    """
    from data_foundry.definition import load_definition  # noqa: PLC0415

    if isinstance(target, (str, Path)):
        path = Path(target)
        ds_file = path / "dataset.py" if path.is_dir() else path
        ds = load_definition(ds_file)()
    elif isinstance(target, type):
        ds = target()
    else:
        ds = target

    with _accelerated_wide_check_hooks(chunk_size=chunk_size, exact_top_n=exact_top_n):
        return ds.check(write_report=write_report, verbose=verbose)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "fast-check":
        t0 = time.perf_counter()
        no_report = "--no-report" in sys.argv[3:]
        res = fast_wide_dataset_check(sys.argv[2], write_report=not no_report, verbose=True)
        elapsed = time.perf_counter() - t0
        rep = res.bundle_report
        print(
            f"[fast-check] {res.dataset.unique_name}: checksum={res.container.checksum} "
            f"ok={rep.ok} errors={len(rep.errors)} warnings={len(rep.warnings)} infos={len(rep.infos)} "
            f"elapsed={elapsed:.1f}s"
        )
        sys.exit(0 if rep.ok else 1)
    print("Usage: python _biogaps_utils.py fast-check <dataset_folder> [--no-report]")
    sys.exit(2)
