# BioGAPs × TabArena/data-foundry — Getting Started (`datasets/_dev/biogaps/`)

This tree holds the BioGAPs Tier-A biomedical curation working copy (`feat/biogaps-curation`), built cleanly on top of the Stage-1 screening branch (`feat/biogaps-screening`).

## 1. Key Shared Files

- `BIOMEDICAL_CURATION_POLICY.md` — Active policy (`BIO-TP5`, `BIO-WIDE`, `BIO-CC`, `BIO-CENS`, `BIO-MULTI`, `BIO-DISTILL`, `BIO-MET`, `BIO-MOL`) subordinate to Data Foundry's core principles (`P1`–`P7`).
- `RECONCILIATION_MATRIX.json` / `RECONCILIATION_MATRIX.md` — Exhaustive deterministic mapping of all `168` BioGAPs Tier-A modules (`22` tracks) against upstream `curation/records/` and `datasets/_dev/tabarena-v0pt2/`.
- `_biogaps_utils.py` — Zero-copy warehouse linker, PyArrow float32 wide-table loader, `BIO-WIDE` Stage-A full-column zero-sampling leak scanner, Stage-B two-family inside-fold top-K probe, and bounded-thread CLI probe wrapper.
- `CHANGELOG.md` — Chronological log of Waves 0–3.
- `BIOGAPS_CURATION_SUMMARY.md` — Portfolio-wide Stage 1 + Stage 2 summary (compiled in Wave 3).

## 2. Zero-Copy Raw Data Setup (Never Duplicate the 61 GiB Tier-A Tree)

Set `BIOGAPS_ROOT` if BioGAPs lives outside the default local path (or place raw files directly in `local-data-warehouse/<unique_name>/`). For local curation, link each dataset zero-copy before running `dataset check`:

```python
from pathlib import Path
import sys

sys.path.insert(0, str(Path("datasets/_dev/biogaps").resolve()))
from _biogaps_utils import ensure_warehouse_link, load_biogaps_parquet

ensure_warehouse_link("<unique_name>", "<BIOGAPS_ID>")
```

Inside `datasets/_dev/biogaps/<unique_name>/dataset.py`, load raw artifacts cleanly from `self.raw_dir`:

```python
from pathlib import Path
import sys

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402
```

- `ensure_warehouse_link()` creates a real folder `local-data-warehouse/<unique_name>/` containing an NTFS directory junction `_biogaps_src` pointing to the immutable BioGAPs module folder plus `biogaps_pointer.json`.
- Data Foundry writes `.raw_manifest.json` strictly inside `local-data-warehouse/<unique_name>/`, **never** touching `$BIOGAPS_ROOT/data/`.
- Always use `remove_warehouse_link(raw_dir)` if tearing down a warehouse folder (never `shutil.rmtree` directly over a junction).

## 3. Running `dataset check` and Official Probes (Windows PowerShell 5.1)

Use `D:\data-foundry\.venv\Scripts\python.exe` with thread caps so parallel workers never thrash CPU/RAM:

```powershell
$env:OMP_NUM_THREADS="2"; $env:MKL_NUM_THREADS="2"; $env:OPENBLAS_NUM_THREADS="2"; $env:POLARS_MAX_THREADS="2"; $env:OMP_WAIT_POLICY="PASSIVE"
D:\data-foundry\.venv\Scripts\python.exe -m data_foundry.curation.cli dataset check datasets/_dev/biogaps/<unique_name>
D:\data-foundry\.venv\Scripts\python.exe -m data_foundry.curation.cli probe leak <unique_name> --root datasets/_dev/biogaps --max-features 10000 --n-jobs 2
D:\data-foundry\.venv\Scripts\python.exe -m data_foundry.curation.cli probe task <unique_name> --root datasets/_dev/biogaps --max-features 10000 --n-jobs 2
D:\data-foundry\.venv\Scripts\python.exe -m data_foundry.curation.cli probe group <unique_name> --root datasets/_dev/biogaps --max-features 10000 --n-jobs 2
```

For ultra-wide omics (`p > 20,000`), run **both** Stage A (`wide_matrix_leak_scan()` across 100% of columns) and Stage B (`probe` with `--max-features 10000` plus `wide_fold_honest_probe()` whenever random 10k subsampling under-resolves localized signal).

## 4. Repository Integrity Guardrails (Checked by `pytest`)

1. **Do NOT set `v2_path` for `datasets/_dev/biogaps/` records**: `tests/test_records_integrity.py::test_v2_paths_are_in_sync_with_the_working_copy` enforces that `v2_path` tracks `datasets/_dev/tabarena-v0pt2/` only. Leave `v2_path` unset for new BioGAPs definitions and reference `datasets/_dev/biogaps/<unique_name>/dataset.py` in `## Comments` / `## Review` prose instead.
2. **Never create `REVIEW.md` under `datasets/`**: `test_no_review_file_under_datasets` fails on any `REVIEW.md` inside `datasets/`. All dataset reviews live in `curation/records/<unique_name>.md` under `## Review`.
3. **Strict `## Review` formatting**: Every `## Review` section MUST follow `.claude/skills/review-added-datasets/references/review_file_format.md` and pass `.venv/Scripts/python.exe .claude/skills/review-added-datasets/scripts/review_page.py check`:
   - Start with `**Outcome:** added. ...` (for definitions built in `datasets/_dev/biogaps/<slug>/`) or `**Outcome:** not added; ...` (for records without a folder).
   - Follow with `**Main points:** ...`, optional `**Record judgment:**`, optional `**Horizon:**` (temporal), `**Issues for the curator:**` (with `* **Problem:**` <= 3 one-sentence bullets, `* **Options:**` table with one `(implemented)` row, `* **Recommendation:**`, and rule IDs in `[^1]:` footnotes only—never inline!), and/or `**Review panel:**`.
4. **No internal or local-path references**: `tests/test_internal_references.py` and `tests/test_no_local_paths.py` forbid `PR #N`, `issue #N`, `(#NNN`, `Slurm`, `job 123456`, `review page`, `/tmp/`, `cross-dataset item`, `_runs/YYYY-MM-DD`, `~/...`, `/home/...`, `/Users/...` in `dataset.py` and committed files.
5. **Preserve existing upstream work**: Never duplicate the `8` `EXISTS_IN_V0PT2` datasets (`datasets/_dev/tabarena-v0pt2/`), never overwrite human `checked_by` on reconciled records, and never remove `AI (UNVERIFIED)` on newly curated records.
6. **Domain Roll-ups**: Each domain curator writes:
   - `datasets/_dev/biogaps/_nonstandard_<domain>.md` — Full task specs, capability-gap notes, and projection rationale for non-standard / parked / small-N / distillation modules.
   - `datasets/_dev/biogaps/_wrinkles_<domain>.md` — Actionable BioGAPs data/schema/leakage/split wrinkles for the Wave 3 back-port report (`DATA_FOUNDRY_WRINKLES_AND_REMEDIATION.md`).
