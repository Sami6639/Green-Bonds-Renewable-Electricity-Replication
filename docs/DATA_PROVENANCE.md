# Data provenance

This document records the lineage of the variables used in the manuscript.

The authoritative provider pages are the appropriate sources for independent retrieval. Stable public snapshots are recorded only to make the computational lineage auditable.

| Analytical component | Provider | Identifier | Use |
|---|---|---|---|
| Green-bond issuance | IMF | ESG_FINANCE / Green Bond Issuances by Country | Main financing exposure |
| Electricity generation | Ember | Yearly Electricity Data | Renewable and total generation |
| GDP current US$ | World Bank WDI | NY.GDP.MKTP.CD | GDP normalization |
| Real GDP growth | World Bank WDI | NY.GDP.MKTP.KD.ZG | Control |

See `data/metadata/source_manifest.csv` for exact snapshot identifiers.

## Redistribution boundary

Raw third-party source files are not included. The repository contains a processed analytical panel and machine-readable outputs. Independent users should obtain the source data from the original providers when reconstructing the panel from raw inputs.

## Construct boundary

Country-level green-bond issuance is interpreted as **national green-bond market intensity**, not as a direct measure of renewable-project financing. The source aggregate contains multiple eligible uses of proceeds and does not establish project-level additionality.
