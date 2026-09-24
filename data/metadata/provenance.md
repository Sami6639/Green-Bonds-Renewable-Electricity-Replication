# Provenance notes

The processed analytical panel is a country-year integration of sustainable-bond, electricity-generation, and macroeconomic series.

## Green bonds

Primary provider: International Monetary Fund, Sustainable Bonds (`ESG_FINANCE`).

Indicator used: `Green Bond Issuances by Country`.

Unit: billion US dollars.

Official dataset page: https://data.imf.org/Datasets/ESG_FINANCE

For stable analytical reconstruction, the country-year extract used during model development corresponds to the public snapshot identified in `source_manifest.csv`.

## Electricity generation

Primary provider: Ember, Yearly Electricity Data.

Renewable generation is constructed as:

`Bioenergy + Hydro + Other Renewables + Solar + Wind`.

Total generation is the sum of the fuel-level categories in the analytical source snapshot.

Renewable electricity share is:

`100 × renewable generation / total generation`.

A robustness variable excluding bioenergy is also retained.

## Macroeconomic data

World Bank World Development Indicators:

- `NY.GDP.MKTP.CD` — GDP (current US$), used to normalize green-bond issuance.
- `NY.GDP.MKTP.KD.ZG` — GDP growth (annual %), used as a time-varying control.

## Group definitions

G7: CAN, FRA, DEU, ITA, JPN, GBR, USA.

E7: BRA, CHN, IND, IDN, MEX, RUS, TUR.

## Main analytical period

Principal period: 2014–2024.

The contemporaneous and one-year-lag specifications use 154 observations.

All three principal horizon-specific models use the common 2014–2024 estimation sample (154 observations). The 2013 and 2012 green-bond observations are retained only as pre-sample history to construct the one- and two-year lagged exposures for 2014.

## Missing and zero values

The replication panel preserves the analytical zero coding used in the green-bond country-year extract. Missing macroeconomic values, where present, remain missing rather than being converted mechanically to zero.
