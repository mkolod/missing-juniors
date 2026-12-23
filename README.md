# Young Workers Lost Relative Ground in AI-Exposed Occupations: Timing, Age Composition and Uncertainty in US Public Data

Data, code and paper sources for Marek Kolodziej, *Young Workers Lost Relative Ground in AI-Exposed Occupations: Timing, Age Composition and Uncertainty in US Public Data* (2026).

**Summary.** Across 475 US occupations, employment shifted toward mid-career workers in jobs whose tasks are more exposed to language models. Comparing 2015–2019 with 2023–2024 in the American Community Survey under an internally frozen analysis plan (git tag `prereg-v1`, 8 November 2026), the ratio of employed 22–25-year-olds to employed 35–54-year-olds fell by about 3.7% per standard deviation of exposure. Part of the gap was visible in 2021–2022, and the earnings and hiring data leave open whether employers offered fewer first jobs or whether AI contributed. Version 9.9; results after the frozen run are labeled exploratory. Version 9.9 adds reporting the plan asks for (sizes in jobs, the plan's reading of the 55–64 placebo, randomization p-values) and clarifies the hypothesis on saved hours; no estimate, table or figure differs from version 9.8.

- Working-paper PDF: [`working-paper/young_workers_ai_exposed_occupations.pdf`](working-paper/young_workers_ai_exposed_occupations.pdf) (version 9.9: the paper followed by its supplement, S1–S19).
- Archive (Zenodo, all versions): <https://doi.org/10.5281/zenodo.25072779>

## How to cite

```bibtex
@unpublished{kolodziej2026juniors,
  author = {Kolodziej, Marek},
  title  = {Young Workers Lost Relative Ground in {AI}-Exposed Occupations: Timing, Age Composition and Uncertainty in {US} Public Data},
  year   = {2026},
  note   = {Working paper. Code and data: https://github.com/mkolod/missing-juniors},
  doi    = {10.5281/zenodo.25072779}
}
```

`CITATION.cff` has the same information for GitHub's "Cite this repository" button.

## Repository map

| Path | Contents |
|--|--|
| `missing_juniors/paper/` | the working paper (`paper_with_supplement.tex`); the main text and the supplement on their own (`paper.tex`, `supplement.tex`) |
| `missing_juniors/popsci/` | a plain-language version |
| `missing_juniors/analysis/` | analysis scripts and stored outputs; `RESULTS.md` reports every preregistered result; `METHODS.md` maps methods to code |
| `missing_juniors/figures/` | figures and the data behind them |
| `preregistration/` | the frozen analysis plan (unchanged since the tag) |
| `src/juniors/` | ingest, sample building, crosswalks, exposure and estimators (Python package) |
| `tests/` | unit, estimator and R cross-check tests |
| `config/` | data sources with URLs and terms (`sources.yaml`), samples, coding, paths |
| `R/, renv/` | HonestDiD helper, figure style and the pinned R environment |
| `data/provenance.jsonl` | every raw pull the results use: URL, date, size, sha256 (the files themselves are not shipped) |
| `docs/decisions.md` | the author's decisions for this paper, each logged before the analysis it governs (the runner checks the freeze entry) |
| `WITHHELD.json` | the inputs not redistributed and how to obtain them |

**About the frozen plan.** `preregistration/missing_juniors.md` is kept byte for byte, because its sha256 is published in the freeze tag. It refers to the author's other studies by internal number ("Paper 7", for example) and to folders of the development repository. The plan can be read without them.

## Requirements and setup

- Python ≥ 3.11 and [uv](https://docs.astral.sh/uv/). `uv sync --locked --extra dev` installs the exact versions in `uv.lock`.
- R 4.6 with `renv` (`Rscript -e 'renv::restore()'`) for the R cross-checks and figures; without it the cross-checks skip with the reason.
- [Tectonic](https://tectonic-typesetting.github.io/) to build the PDFs.
- The plain-language version uses Liberation Serif (SIL Open Font License 1.1); install it before building `popsci/popsci.tex`.

## Reproduce

**Quick check (no raw data needed):** run the tests and build the paper from the committed outputs.

```bash
uv sync --locked --extra dev
uv run pytest tests -q -rs
cd missing_juniors/paper
uv run python make_manifest.py      # writes manifest_v6.json and tables/build_info.tex (the build commit)
tectonic -X compile paper_with_supplement.tex
```

**Full rerun:** `src/juniors/ingest/missing_juniors.py` downloads the public inputs listed in `config/sources.yaml` into `data/raw/`; IPUMS extracts need a free IPUMS account. Each post-results script states its command in its docstring and reads the frozen run's pinned raw view; `data/provenance.jsonl` gives the sha256 to check each file against. The full rerun also needs the derived occupation crosswalks (`data/interim/derived/`), which come from the pipeline of the author's displaced-worker study and are not in this repository; `config/prereg.yaml` pins their sha256.

## Data

Raw data are not redistributed. Sources the stored results use (from `config/sources.yaml`, which also gives URLs):

| Source | Description | Terms (as recorded) |
|--|--|--|
| `acs_pums` | Census ACS 1-year PUMS US person files (csv_pus.zip) 2010-2019, 2021-2024 (2021 and 2022 for robustness 7 only | public domain; cite the Census Bureau |
| `autor_dorn_tasks` | Autor & Dorn (2013, AER) occupation task content (abstract, routine, manual) by occ1990dd, and Census 2010 occ | none stated; cite Autor & Dorn (2013) for B1 and Autor (2015, JEP) for the A8 crosswalk |
| `bmr_sml` | Brynjolfsson, Mitchell & Rock (2018, AEA P&P 108:43-47) Suitability for Machine Learning; crowd ratings (Crowd | data CC BY 4.0 (c) 2018 American Economic Association, code BSD-3 (LICENSE.txt in the package) |
| `census_cps_jan2024_supp` | Census Bureau CPS January 2024 public-use file with the Displaced Worker Supplement (fixed width) and its tech | US government work (public domain) |
| `dingel_neiman` | Dingel and Neiman (2020) teleworkable share by O*NET-SOC occupation | GPL-3.0 (repository) |
| `eloundou_gpts` | Eloundou, Manning, Mishkin & Rock (2024, Science) GPTs are GPTs; occupation and task exposure (alpha, beta, ga | MIT |
| `felten_aioe` | Felten, Raj & Seamans (2021, SMJ) AI Occupational Exposure, 774 SOC 2010 occupations | none stated; README asks to cite SMJ 42(12):2195-2217 |
| `fred` | FRED FEDFUNDS, effective federal funds rate, monthly | Board of Governors H.15, public domain; FRED terms ask to cite the source |
| `fred_cpi` | CPI-U, all items, US city average, not seasonally adjusted (FRED CPIAUCNS), monthly; deflates lost-job and cur | BLS data, public domain; FRED terms ask to cite the source |
| `fred_dgs2` | 2-year Treasury constant-maturity yield, daily (FRED DGS2) | Board of Governors H.15, public domain; FRED terms ask to cite the source |
| `ipums_cps_dws` | IPUMS CPS January basic monthly + Displaced Worker Supplement, 2018-2026 (one API extract) | IPUMS CPS terms of use (https://www.ipums.org/about/terms); cite IPUMS CPS |
| `ipums_cps_monthly` | IPUMS CPS basic monthly 2015-01 to 2026-09 (140 months; October 2025 not collected), one API extract | IPUMS CPS terms of use (https://www.ipums.org/about/terms); cite IPUMS CPS |
| `j2j` | LEHD Job-to-Job Flows R2026Q3, state files j2j_<st>_sa_f_gs_ns_oslp_u (sex x age, all firms, state, NAICS sect | as qwi |
| `lehd_schema` | LEHD public-use schema V4.14.0 label and variable files | US government work |
| `naics` | Census NAICS concordances 2017 to 2022 and 2022 to 2017 (6-digit) | US government work (public domain) |
| `occ_crosswalks` | Census occupation code lists and crosswalks (SOC 2010/2018 <-> Census 2010/2018 codes) and IPUMS OCC2010 cross | Census, US government work; IPUMS documentation (cite IPUMS) |
| `oews_2019_ind` | BLS OEWS May 2019 national industry-specific estimates, NAICS 4-digit (oesm19in4.zip) | US government work (public domain) |
| `oews_2021_national` | BLS OEWS May 2021 national employment by SOC 2018 occupation (pre-ChatGPT employment weights for crosswalk agg | US government work (public domain) |
| `onet_db` | O*NET database text releases 22.0 (Oct 2017, the release whose tasks, DWAs and importance ratings match the BM | CC BY 4.0 (https://www.onetcenter.org/license_db.html) |
| `qwi` | LEHD Quarterly Workforce Indicators, release R2026Q3, state files sa_f_gs_n4_op_u (sex x age, all firms, state | US government work; cite the Census Bureau, the LEHD program and the release ID; do not alter the precision of published values |
| `qwi_firm` | LEHD QWI R2026Q3 state files sa_fa_gs_n4_op_u (firm age) and sa_fs_gs_n4_op_u (firm size), 50 states and DC | as qwi |
| `stlfed_rps_genai` | Real-Time Population Survey (Bick, Blandin, Deming; St. Louis Fed / Harvard Project on Workforce), worker-repo | no licence stated; public tables; cite Bick, Blandin and Deming, "The Rapid Adoption of Generative AI", Management Science (doi 10.1287/mnsc.2025.0252 |
| `webb_patents` | Webb (2019 working paper) AI, software and robot exposure from patent text matched to O*NET task verb-noun pai | none stated; page asks to cite Webb (2019) "The Impact of Artificial Intelligence on the Labor Market", working paper |

**Not redistributed.** No raw source file is in any commit. Webb's (2020) raw occupation scores were used with permission (granted 16 November 2026) and are not redistributed; the IPUMS microdata follow IPUMS terms; the St. Louis Fed Real-Time Population Survey tracker is used with its authors' permission (16 December 2026) and read only for the discussion arithmetic added in v9.7, whose four quoted values are in `analysis/exploratory_v97/absorption.json`. `WITHHELD.json` lists these inputs and how to obtain them.

## Licence

One `LICENSE` file: MIT for the code; CC BY 4.0 for the paper text, figures, tables, stored outputs and
documentation. Third-party data keep their own terms (table above).

## AI assistance

As the paper states, the author used an AI assistant (Claude, Anthropic) for coding and drafting and reviewed all
content; commits written with it carry a `Co-Authored-By: Claude` line.
