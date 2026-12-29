"""Curated dataset definition for `nhanes_1999_2018_mortality_lmf` (data-foundry v2). Evidence: README.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from data_foundry.definition import (
    AbstractCuratedDataset,
    Decision,
    FeatureTypes,
    Metric,
    Source,
    TaskSummary,
    Temporal,
    TemporalSplits,
    decode,
    set_missing,
)

_BIOGAPS_DIR = str(Path(__file__).resolve().parents[1])
if _BIOGAPS_DIR not in sys.path:
    sys.path.insert(0, _BIOGAPS_DIR)
from _biogaps_utils import load_biogaps_parquet  # noqa: E402

BIOGAPS_ID = "CL3_NHANES_1999_2018_LMF"

# Harmonized all-8-cycle feature set (1999-2014): eliminates 70+ cycle-disjoint NHANES variable renames,
# all 19+ conventional/SI lab unit duplicates, 10 all-NaN columns, 18 constant columns, survey weights,
# NCHS perturbation flags, and survival/secondary-horizon outcome columns.
KEEP_COLS = [
    # Temporal axis
    "sddsrvyr",
    # Demographics (consistent across all 8 cycles 1999-2014)
    "ridexmon",
    "riagendr",
    "age_years",
    "ridreth1",
    "dmdcitzn",
    "dmdyrsus",
    "dmdeduc2",
    "dmdmartl",
    "dmdhhsiz",
    "indfmpir",
    "ridexprg",
    "dmdhrgnd",
    "dmdhrage",
    "dmdhredu",
    "dmdhrmar",
    "dmdhsedu",
    # Anthropometrics (consistent across all 8 cycles)
    "bmxwt",
    "bmxht",
    "bmxbmi",
    "bmxleg",
    "bmxarml",
    "bmxarmc",
    "bmxwaist",
    # Glycemic & lipids (SI units; HDL coalesced across 1999-2002 lbdhdlsi and 2003-2014 lbdhddsi)
    "lbxgh",
    "lbdtcsi",
    "hdl_cholesterol_mmol_l",
    # Standard biochemistry (SI units; ALP and LDH coalesced across 2001-2002 renames)
    "lbdsalsi",
    "lbxsatsi",
    "lbxsassi",
    "alp_u_l",
    "lbdsbusi",
    "lbdscasi",
    "lbdschsi",
    "lbxsc3si",
    "lbxsgtsi",
    "lbdsglsi",
    "lbdsirsi",
    "ldh_u_l",
    "lbdsphsi",
    "lbdstbsi",
    "lbdstpsi",
    "lbdstrsi",
    "lbdsuasi",
    "lbdscrsi",
    "lbxsnasi",
    "lbxsksi",
    "lbxsclsi",
    "lbxsossi",
    "lbdsgbsi",
    # Complete blood count (consistent across all 8 cycles)
    "lbxwbcsi",
    "lbxlypct",
    "lbxmopct",
    "lbxnepct",
    "lbxeopct",
    "lbxbapct",
    "lbdlymno",
    "lbdmono",
    "lbdneno",
    "lbdeono",
    "lbdbano",
    "lbxrbcsi",
    "lbxhgb",
    "lbxhct",
    "lbxmcvsi",
    "lbxmchsi",
    "lbxmc",
    "lbxrdw",
    "lbxpltsi",
    "lbxmpsi",
    # Target
    "mort_5yr",
]

SENTINELS = {
    "dmdcitzn": [7.0, 9.0],
    "dmdeduc2": [7.0, 9.0],
    "dmdhredu": [7.0, 9.0],
    "dmdhsedu": [7.0, 9.0],
    "dmdyrsus": [77.0, 88.0, 99.0],
    "dmdmartl": [77.0, 99.0],
    "dmdhrmar": [77.0, 99.0],
}

EDUC_MAP = {
    1.0: "Less than 9th grade",
    2.0: "9-11th grade",
    3.0: "High school grad/GED",
    4.0: "Some college or AA",
    5.0: "College graduate or above",
}

MARITAL_MAP = {
    1.0: "Married",
    2.0: "Widowed",
    3.0: "Divorced",
    4.0: "Separated",
    5.0: "Never married",
    6.0: "Living with partner",
}

DECODE_MAP = {
    "ridexmon": {1.0: "Nov-Apr", 2.0: "May-Oct"},
    "riagendr": {1.0: "Male", 2.0: "Female"},
    "ridreth1": {
        1.0: "Mexican American",
        2.0: "Other Hispanic",
        3.0: "Non-Hispanic White",
        4.0: "Non-Hispanic Black",
        5.0: "Other/Multi-Racial",
    },
    "dmdcitzn": {1.0: "US citizen", 2.0: "Not a US citizen"},
    "dmdeduc2": EDUC_MAP,
    "dmdmartl": MARITAL_MAP,
    "ridexprg": {1.0: "Pregnant", 2.0: "Not pregnant", 3.0: "Cannot ascertain"},
    "dmdhrgnd": {1.0: "Male", 2.0: "Female"},
    "dmdhredu": EDUC_MAP,
    "dmdhrmar": MARITAL_MAP,
    "dmdhsedu": EDUC_MAP,
    "mort_5yr": {0: "No", 1: "Yes"},
}

CATEGORICAL_COLS = [
    "ridexmon",
    "riagendr",
    "ridreth1",
    "dmdcitzn",
    "dmdeduc2",
    "dmdmartl",
    "ridexprg",
    "dmdhrgnd",
    "dmdhredu",
    "dmdhrmar",
    "dmdhsedu",
]


class Nhanes19992018MortalityLmf(AbstractCuratedDataset):
    task_summary = TaskSummary(
        question=(
            "Will an examined US adult die within 5 years, judged from routine demographics, anthropometrics, "
            "biochemistry, lipids, HbA1c, and complete blood count?"
        ),
        use_case=(
            "During a preventive primary-care examination with routine blood panels, a clinician estimates a "
            "patient's 5-year all-cause mortality risk from objective laboratory and anthropometric measurements "
            "to prioritize preventive interventions."
        ),
        row=(
            "One adult aged >=20 examined in Continuous NHANES cycles 1999-2014 with known 5-year National Death "
            "Index vital status (41,456 of 52,287 raw rows; 2015-2018 right-censored cycles excluded)."
        ),
        predicted="All-cause mortality within 5 years of the NHANES mobile examination (2,850 of 41,456 adults, 6.9%).",
        known=(
            "Demographics, socioeconomic indicators, seven anthropometric measurements, HbA1c, lipids, 23 standard "
            "biochemistry analytes in SI units, and 20 complete blood count analytes (zero retrospective diagnoses)."
        ),
        split=(
            "Three biennial forward temporal windows (2009-2010, 2011-2012, 2013-2014), each trained on every "
            "earlier two-year survey cycle."
        ),
        changes=(
            "We restrict to 1999-2014 before dropping 141 early-censored rows, coalesce three cycle-renamed labs "
            "(HDL, ALP, LDH), drop cycle-disjoint/duplicate/weight/perturbation columns, and mask CDC refusal codes."
        ),
        fit="approximate",
        fit_reason=(
            "Features are objective clinical exam and laboratory measurements with zero retrospective self-reported "
            "diagnoses. Fit is approximate because NHANES is a national surveillance survey and the NCHS public-use "
            "mortality linkage applies synthetic follow-up perturbation to a subset of decedents."
        ),
    )

    unique_name = "nhanes_1999_2018_mortality_lmf"
    domain = "medical & healthcare"
    sources = (
        Source(
            role="publication",
            platform="GOV Website",
            url="https://www.cdc.gov/nchs/data-linkage/mortality-public.htm",
            license=(
                "US federal government public-use data (public domain) subject to NCHS Data Use Agreement: "
                "statistical reporting and analysis only, no re-identification or linkage to identifiable data"
            ),
            year="2022",
            bibtex=r"""
                @misc{nchs2022nhaneslmf,
                  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
                  title={{Public-Use Linked Mortality Files (1999--2018 NHANES linked to National Death Index through December 31, 2019)}},
                  year={2022},
                  howpublished={\url{https://www.cdc.gov/nchs/data-linkage/mortality-public.htm}}
                }
            """,
        ),
    )
    split_leaf = "L-ORDER.windows"
    temporal = Temporal(
        on="sddsrvyr",
        splits=TemporalSplits(window=1, unit="unique", n_windows=3),
        horizon=2,
        horizon_unit="years",
        time_unit="years",
    )
    splits_comment = """
        Three biennial forward windows on NHANES cycle index `sddsrvyr` (cycles 6, 7, 8 = 2009-2010, 2011-2012,
        2013-2014), training on 59.5%, 74.1%, and 86.9% of the 41,456 adults with 329 to 362 deaths per test cycle.
        A fourth window (cycle 5, 2007-2008) would train on 45.7%, below the 50% floor. No 5-year outcome-delay gap
        is inserted because a 2-cycle (4-year) gap drops cycle 7 below 50% training size (45.7%) and reduces the
        split count to one window; all 1999-2014 outcomes were linked through December 31, 2019.
    """
    accepted_check_warnings = {
        "splits_dimensions_off_protocol": (
            "Three biennial test windows (2009-2010, 2011-2012, 2013-2014) against nine splits for an IID table of "
            "41,456 rows (SPLIT-33): Continuous NHANES releases data in two-year waves, so only three complete "
            "post-halfway cycles exist within the uncensored 1999-2014 window."
        ),
        "task_time_on_few_unique": (
            "Continuous NHANES releases only two-year survey cycle indices (`sddsrvyr` 1..8 covering 1999-2014) to "
            "protect participant confidentiality."
        ),
    }
    download_description = """
        Original CDC/NCHS Continuous NHANES 1999-2018 examination/laboratory files and 2019 Public-Use Linked
        Mortality Files: https://wwwn.cdc.gov/nchs/nhanes/ and
        https://www.cdc.gov/nchs/data-linkage/mortality-public.htm
        For this BioGAPs curation, `cl3_nhanes_mortality.parquet`
        (SHA-256 53092ede71f73119b80edb15281f7f6573787bf013a0360b814cc8aa8ffe471b) is linked zero-copy into
        local-data-warehouse/nhanes_1999_2018_mortality_lmf/ via `_biogaps_utils.ensure_warehouse_link`.
    """
    curation_comments = """
        We start with `cl3_nhanes_mortality.parquet` (52,287 adults x 210 columns), joining Continuous NHANES
        1999-2018 exam/lab panels to the NCHS 2019 Public-Use Linked Mortality Files (follow-up through Dec 31, 2019).

        - Administrative censoring cutoff (Step 0): under the Dec 31, 2019 NDI cutoff, cycles 1-7 (1999-2012, 36,019
          adults) have 0.00% censoring, cycle 8 (2013-2014, 5,578 adults) has 2.53% censoring (141 rows), while
          cycles 9-10 (2015-2018, 10,690 adults) have <5 years follow-up so only early deaths are non-null (91.6%
          and 100.0% positive!). We strictly filter `sddsrvyr <= 8` FIRST, then drop the 141 `<NA>` rows, leaving
          41,456 uncensored adults (2,850 deaths = 6.87%).
        - Cross-cycle variable harmonization: three labs renamed by CDC between 1999-2002 and 2003-2014 are
          coalesced into continuous all-8-cycle SI columns: `hdl_cholesterol_mmol_l` (`lbdhddsi` + `lbdhdlsi`),
          `alp_u_l` (`lbxsapsi` + `lbdsapsi`), and `ldh_u_l` (`lbxsldsi` + `lbdsldsi`).
        - Dropped: (a) 19+ exact conventional/SI unit-duplicate lab pairs and duplicate age columns (keeping single
          SI units and `age_years`); (b) 10 columns 100% NaN in 1999-2014, 18 constant/comment-flag columns, and
          cycle-disjoint sub-period variables (e.g., 2011-2014-only `bmxsad*`/`lbxsck`/`ridreth3`, 1999-2006-only
          `bmxcalf`/`bmxthicr`, interview language admin flags) to prevent cycle-rename missingness shift (`LEAK-13`);
          (c) all survey weights/design variables (`wtint*`, `wtmec*`, `wtsaf2yr`, `survey_weight_adjusted`,
          `sdmvpsu`, `sdmvstra`, `sdj1repn`); (d) survival/secondary outcomes (`mortstat`, `permth_*`, `event_*`,
          `mort_10yr`, `censoring_status_*`) and NCHS perturbation flags (`synthetic_followup_flag`,
          `lmf_perturbation_disclosure`, which deterministically proxy `mortstat`).
        - Owner perturbation disclosure: NCHS applies synthetic follow-up perturbation to a subset of decedents in
          the public-use LMF (preserving aggregate mortality rates while preventing re-identification).
        - CDC refusal/don't-know sentinel codes (`7`/`9` on citizenship/education; `77`/`88`/`99` on `dmdyrsus`;
          `77`/`99` on marital status) are converted to missing via `set_missing`. Zero retrospective self-reported
          diagnosis columns (`MCQ`/`DIQ`/`BPQ`) are present.
        - Low-cardinality categoricals and target `mort_5yr` are decoded to codebook labels; `dmdyrsus` (1..9
          length-of-stay bands) and `dmdhhsiz` (1..7 household size) stay numeric.
    """

    target = "mort_5yr"
    problem_type = "binary_classification"
    metric = Metric.fallback(
        reason=(
            "NCHS publishes Continuous NHANES and the Public-Use Linked Mortality Files as surveillance resources "
            "without a fixed prediction task or metric; we use the binary fallback roc_auc, unweighted for "
            "individual risk stratification."
        )
    )

    def _load_raw(self, raw_dir: Path) -> pd.DataFrame:
        return load_biogaps_parquet(raw_dir, BIOGAPS_ID, preserve_float32=False)

    def _clean(self, raw: pd.DataFrame) -> pd.DataFrame:
        # Step 0: exclude right-censored 2015-2018 cycles BEFORE dropping <NA> targets.
        df = raw.loc[raw["sddsrvyr"] <= 8].copy()
        df = df.loc[df[self.target].notna()].copy()

        # Coalesce three CDC-renamed SI lab analytes across all 8 cycles (1999-2014).
        df["hdl_cholesterol_mmol_l"] = df["lbdhddsi"].combine_first(df["lbdhdlsi"])
        df["alp_u_l"] = df["lbxsapsi"].combine_first(df["lbdsapsi"])
        df["ldh_u_l"] = df["lbxsldsi"].combine_first(df["lbdsldsi"])

        df = df[KEEP_COLS].copy()
        df["sddsrvyr"] = df["sddsrvyr"].astype(int)
        df[self.target] = df[self.target].astype(int)
        df = set_missing(df, SENTINELS)
        df = decode(df, DECODE_MAP)
        return df

    def _feature_types(self, df: pd.DataFrame) -> FeatureTypes:
        return FeatureTypes(categorical=CATEGORICAL_COLS)

    def _decisions(self, raw: pd.DataFrame, df: pd.DataFrame) -> list[Decision]:
        by_cycle = pd.crosstab(raw["cycle"], raw["censoring_status_5yr"], margins=True)
        return [
            Decision(
                title="Administrative censoring by NHANES cycle (2015-2018 excluded before target filtering)",
                why=(
                    "Under the Dec 2019 NDI cutoff, 2015-2016 and 2017-2018 have 91.6% and 100.0% death rates among "
                    "non-null rows; filtering sddsrvyr <= 8 first retains 41,456 uncensored adults (6.87% mortality)."
                ),
                evidence=by_cycle,
            )
        ]
