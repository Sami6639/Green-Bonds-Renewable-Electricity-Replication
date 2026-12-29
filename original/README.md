# Green Bonds and Renewable Electricity Replication

Reproducibility package for the study:

**Green Bonds and Renewable Electricity: Evidence from G7 and E7 Economies**

Repository: https://github.com/Sami6639/Green-Bonds-Renewable-Electricity-Replication

## Overview

This repository contains the processed analytical panel, analysis code, provenance metadata, regression outputs, tables, figures, environment specifications, and reproducibility documentation used for the study.

The paper examines whether national green-bond market intensity is associated with renewable electricity in the G7 and E7 over 2014–2024. The empirical design is explicitly **associational rather than causal** and uses country and year fixed effects, GDP-normalized green-bond issuance, implementation lags, country-clustered inference, and restricted wild-cluster bootstrap sensitivity.

### Country groups

**G7:** Canada, France, Germany, Italy, Japan, United Kingdom, United States.

**E7:** Brazil, China, India, Indonesia, Mexico, Russia, Türkiye.

## Main analytical result

Within the principal 2014–2024 panel:

- **154 country-year observations** enter each of the three primary horizon-specific models over 2014–2024. Pre-sample issuance history from 2012–2013 is used only to construct the lagged exposures for 2014.
- Contemporaneous green-bond intensity: coefficient **1.376**, wild-bootstrap **p = 0.447**.
- One-year lag: coefficient **2.426**, wild-bootstrap **p = 0.282**.
- Two-year lag: coefficient **2.880**, wild-bootstrap **p = 0.083**.
- The conservative Holm family-wise adjusted p-value for the two-year primary coefficient is **0.249**.
- G7–E7 interaction estimates are economically different in sign and magnitude but remain statistically imprecise at the prespecified 5% threshold.
- The point estimates increase with lag length, but none of the three primary horizon-specific coefficients is statistically resolved after family-wise adjustment. The evidence is therefore described as a **suggestive delayed but specification-sensitive pattern**, not as a causal effect or a universal green-finance effect.

The exact manuscript-reported rounded numerical outputs are stored under `outputs/tables/`, `outputs/results/`, and `outputs/figures/`. Fresh outputs from `python run_all.py` are written under `outputs/recomputed/` so that a new software stack or bootstrap random stream cannot silently overwrite the frozen manuscript record.

## Scientific boundary

The country-level green-bond variable is an aggregate measure of national green-bond market intensity. It does **not** identify the amount of financing directed specifically to new renewable generating assets and does not distinguish all new investment from refinancing.

Accordingly, the analysis does not claim that:

- every green bond finances renewable electricity;
- the estimated coefficients identify additional renewable generation;
- issuance is exogenous;
- G7 and E7 economies are statistically homogeneous when an interaction is not significant; or
- the fourteen-country panel represents a global average effect.

## Repository structure

```text
Green-Bonds-Renewable-Electricity-Replication/
├── README.md
├── LICENSE
├── environment.yml
├── requirements-lock.txt
├── run_all.py
├── data/
│   ├── README.md
│   ├── processed/
│   │   └── g7_e7_analysis_panel.csv
│   └── metadata/
│       ├── source_manifest.csv
│       ├── variable_dictionary.csv
│       └── provenance.md
├── src/
│   ├── config.py
│   ├── econometrics.py
│   ├── common.py
│   ├── 01_validate_panel.py
│   ├── 02_descriptive_statistics.py
│   ├── 03_main_twfe_models.py
│   ├── 04_distributed_lag.py
│   ├── 05_g7_e7_heterogeneity.py
│   ├── 06_robustness_checks.py
│   └── 07_generate_figures.py
├── outputs/
│   ├── tables/
│   ├── results/
│   └── figures/
├── docs/
│   ├── REPLICATION_GUIDE.md
│   ├── DATA_PROVENANCE.md
│   ├── MODEL_SPECIFICATIONS.md
│   └── TABLE_FIGURE_MAP.md
└── tests/
    └── test_analysis_contracts.py
```

## Data sources

The analysis combines four source families:

1. **International Monetary Fund — Sustainable Bonds (ESG_FINANCE)**  
   Green Bond Issuances by Country, billion US dollars.  
   Official dataset page: https://data.imf.org/Datasets/ESG_FINANCE

2. **Ember — Yearly Electricity Data**  
   Fuel-level annual electricity generation. Renewable generation is defined as bioenergy + hydro + other renewables + solar + wind.

3. **World Bank — World Development Indicators**  
   GDP (current US$), indicator `NY.GDP.MKTP.CD`.

4. **World Bank — World Development Indicators**  
   GDP growth (annual %), indicator `NY.GDP.MKTP.KD.ZG`.

Exact source identifiers and stable analytical snapshots are documented in `data/metadata/source_manifest.csv` and `docs/DATA_PROVENANCE.md`.

## Third-party raw data

Third-party raw source files are **not redistributed** in this repository. This repository includes the processed country-year analytical panel used to reproduce the reported analysis, together with source identifiers, acquisition information, and stable snapshot references.

Users who wish to reconstruct the panel from source files should obtain the relevant datasets directly from the original providers and comply with their current licences and terms of use.

## Software environment

The replication environment targets:

- Python 3.11
- NumPy
- pandas
- SciPy
- statsmodels
- patsy
- Matplotlib
- pytest

Exact pinned versions are listed in `environment.yml` and `requirements-lock.txt`.

### Create the environment

```bash
conda env create -f environment.yml
conda activate green-bonds-electricity
```

or, with pip:

```bash
python -m venv .venv
# activate the environment, then:
pip install -r requirements-lock.txt
```

## Reproduction workflow

Run the validation tests first:

```bash
pytest -q
```

Then run the complete analysis workflow:

```bash
python run_all.py
```

The workflow:

1. validates the analytical panel and records its SHA-256 checksum;
2. reproduces descriptive statistics;
3. estimates the main two-way fixed-effects models;
4. evaluates the distributed-lag structure and planned contrasts;
5. evaluates G7–E7 interactions;
6. runs the selected robustness checks and influence diagnostics; and
7. regenerates the two manuscript figures.

The repository deliberately separates **frozen manuscript outputs** from **fresh recomputed outputs**. Regression tests verify the panel contract, sample sizes, primary point estimates, clustered standard errors, and frozen manuscript table values.

## Wild-cluster inference

The inference helper in `src/econometrics.py` implements a restricted wild-cluster bootstrap-t procedure with Webb six-point weights for the fourteen country clusters. Bootstrap seeds and replication counts are fixed in `src/config.py`.

The repository also contains the exact rounded manuscript values under `outputs/tables/`. Small numerical differences at higher decimal precision can occur if the bootstrap random stream or software stack is changed.

## Tables and figures

The manuscript outputs are mapped to source files in `docs/TABLE_FIGURE_MAP.md`.

- `Table 1` → `outputs/tables/table_1_descriptive.csv`
- `Table 2` → `outputs/tables/table_2_main_results.csv`
- `Table 3` → `outputs/tables/table_3_heterogeneity.csv`
- `Table 4` → `outputs/tables/table_4_robustness.csv`
- `Figure 1` → `outputs/figures/figure_1_renewable_share.png`
- `Figure 2` → `outputs/figures/figure_2_temporal_coefficients.png`

Machine-readable figure data are stored beside the image files.

## Associated manuscript

**Green Bonds and Renewable Electricity: Evidence from G7 and E7 Economies**

Journal citation and DOI will be added after publication.

## Citation

Until an archived software DOI is available, please cite the associated manuscript and this repository:

> Sami Küçükoğlu. *Green Bonds and Renewable Electricity Replication*.  
> https://github.com/Sami6639/Green-Bonds-Renewable-Electricity-Replication

For reproducible reporting, record the exact Git commit hash used.

## Funding

Funding information should follow the associated manuscript and journal submission record.

## Conflict of interest

Conflict-of-interest information should follow the associated manuscript and journal submission record.

## Licence and reuse

Code in this repository is released under the MIT License.

Third-party datasets remain subject to their original licences and terms of use. No rights to third-party raw source data are granted by this repository. See `data/README.md`.

## Contact

Questions concerning the replication workflow may be submitted through the repository's GitHub Issues page.
