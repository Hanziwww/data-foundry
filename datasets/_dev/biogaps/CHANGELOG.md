# BioGAPs × TabArena/data-foundry Curation Changelog

## Wave 0 — Infrastructure, Reconciliation & Policy (2026-12-29)
- Cloned `TabArena/data-foundry` (base `2d031c0b`) and provisioned isolated Python 3.12.13 `.venv` with `data-foundry[build,probes,curation,tests]` + `h5py`.
- Added `- BioGAPs` collection tag to `curation/vocabularies.yaml`.
- Reconciled all **168/168** BioGAPs Tier-A modules (`22` tracks) against `2,736` upstream `curation/records/*.md` files and `193` `datasets/_dev/tabarena-v0pt2/` definitions (`RECONCILIATION_MATRIX.json`, `RECONCILIATION_MATRIX.md`):
  - `8` `EXISTS_IN_V0PT2` (reconciled without duplication)
  - `46` `EXISTS_RECORD_ONLY` (reconciled, preserving existing human `checked_by` and verdicts)
  - `114` `NEW_CANDIDATE` (including `3` explicit `PROV-6` duplicate records)
  - Compatibility breakdown: `127` `STANDARD_V2`, `10` `FIXED_HORIZON_BINARY`, `31` `NON_STANDARD_PROJECTION`
- Authored and panel-verified `BIOMEDICAL_CURATION_POLICY.md` (`BIO-TP5`, `BIO-WIDE`, `BIO-CC`, `BIO-CENS` with mandatory Step-0 administrative cutoff, `BIO-MULTI`, `BIO-DISTILL`, `BIO-MET` incl. `MET-18`, `BIO-MOL`, `EV-4`).
- Authored and smoke-tested `_biogaps_utils.py` (zero-copy NTFS junction warehouse linker, single-threaded non-prebuffered PyArrow float32 wide Parquet loader, 100%-column `BIO-WIDE` Stage-A scan supporting binary/multiclass/regression, and two-family inside-fold Stage-B probe).

## Wave 1 — Stage-1 Screening Across All 168 Tier-A Modules (2026-12-29)
- Completed forensic screening and curation record updates/creations for **168/168** BioGAPs modules across 5 domain tracks (`curator-clinical`: 24, `curator-methyl-cfdna`: 30, `curator-rna-proteomics`: 38, `curator-sc-microbiome`: 32, `curator-genomics-chem`: 44).
- Adversarial scientific review panel (`verifier-panel`) approved 5/5 domains (`[panel-wave1-all-approved]`); technical verification (`verifier-checks`) passed `data-foundry-curation validate` (2,850 records), `review_page.py check`, and 129/129 pytest integrity checks (`[verified-wave1-go]`).
- Committed pure Stage-1 branch `feat/biogaps-screening` (`c6e192d8`: 169 files — `curation/vocabularies.yaml` + 168 `curation/records/*.md`, zero non-curation files) and pushed to `Hanziwww/data-foundry`.

## Wave 2 — Stage-2 Curation Definitions, Probes & Reviews (`feat/biogaps-curation`, 2026-12-29)
- Branched `feat/biogaps-curation` from `feat/biogaps-screening` and promoted `BIOMEDICAL_CURATION_POLICY.md`, `RECONCILIATION_MATRIX.json`/`.md`, `_biogaps_utils.py`, `GETTING_STARTED.md`, and `CHANGELOG.md` into `datasets/_dev/biogaps/`.
- Added parity-verified `fast_wide_dataset_check()` to `_biogaps_utils.py` (vectorizing O(p) float-column loops in `bundle.py` / `tables.py` without editing `src/data_foundry/`; `13.6x` speedup on `ventham_ibd_methylation_gse87648` `379 x 460,401` with 100% identical v2 checksum and bundle findings).
- Completed and independently double-verified all **168/168** modules across all 5 domains:
  - **135** built & verified definitions (`datasets/_dev/biogaps/<slug>/dataset.py` + `README.md`, `0` check errors, `0` unaccepted warnings, `1,920,969` total curated rows, up to `918,544` features): `curator-clinical` (`18`), `curator-methyl-cfdna` (`24`), `curator-rna-proteomics` (`28`), `curator-sc-microbiome` (`29`), `curator-genomics-chem` (`36`).
  - **8** reused upstream `datasets/_dev/tabarena-v0pt2/` definitions (reconciled without duplication).
  - **12** parked modules (`not added;` with formal `## Review` and full capability-gap/projection specs in `_nonstandard_<domain>.md`).
  - **13** rejected modules (`No` in Stage 1: duplicates, `SEL-4`/`SEL-5`/`SEL-7` violations, and `BIO-TP5` Tier-3 underpowered cohorts).
  - **5** domain wrinkle ledgers (`_wrinkles_<domain>.md`) and **5** non-standard specification ledgers (`_nonstandard_<domain>.md`).
- Passed adversarial panel sign-off (`[panel-wave2-all-approved]`, 5/5 domains) and technical verification (`[verified-wave2]`, 135/135 `dataset check` checksum parity + representative end-to-end container build round-trips across all 5 biomedical families + `129/129` pytest + `0` `review_page.py check` warnings across `166` BioGAPs `## Review` sections).

## Wave 3 — Final Synthesis, Static Dashboard, Minimalist Figures, Review Portal & Domain PRs (2026-12-29)
- Built static read-only curation dashboard (`data-foundry-curation build-site site/`, `2,850` records, `34` guideline docs, exit `0`).
- Authored `datasets/_dev/biogaps/BIOGAPS_CURATION_SUMMARY.md`, `BIOGAPS_CATALOG.csv` (`168` modules), and BioGAPs upstream back-port engineering report (`DATA_FOUNDRY_WRINKLES_AND_REMEDIATION.md`).
- Generated 3 minimalist *Nature Methods*-style reference figures (`_generate_figures.py` -> `fig1_n_vs_p_landscape`, `fig2_portfolio_disposition`, `fig3_sanitization_deltas` in 300 DPI `.png` + editable `.svg`) plus the pure measured-width editorial 5-family × 19-subfamily inclusion survey figure (`_generate_inclusion_survey.py` -> `fig0_task_family_inclusion_survey.{svg,png}`, 600 PPI).
- Deployed static interactive GitHub Pages Review Portal (`gh-pages` branch -> `https://hanziwww.github.io/data-foundry/`) with 5 domain-scoped review pages, full 166-record review page, curation dashboard, and downloadable `.csv`/`.xlsx` catalog.
- Committed `feat/biogaps-curation`, pushed to fork `Hanziwww/data-foundry` (`upstream` untouched), created 5 focused domain review PRs (`#3` Clinical Ready for Review; `#4`–`#7` Draft), converted PR `#2` into a clean Master Index PR (zero inline figure clutter), and assigned `elihei-prior` as PR reviewer (`LennartPurucker` collaborator invitation pending).
