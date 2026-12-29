# Replication status

The package contains the processed 14-country panel used for the manuscript, provenance metadata, fixed software specifications, executable analysis scripts, scientific-contract tests, frozen manuscript outputs, and separately generated recomputed outputs.

## Verified contracts

The bundled tests verify:

- 14 countries and 266 country-years over 2006–2024;
- 154 observations in the 2014–2024 principal contemporaneous/one-year-lag sample;
- 154 observations in each 2014–2024 primary horizon-specific sample, with pre-sample 2012–2013 issuance used to construct lags;
- the renewable-share construction identity;
- the three primary TWFE point estimates;
- the three primary small-sample-corrected country-clustered standard errors; and
- the frozen rounded Table 2 manuscript values.

The restricted wild-cluster bootstrap is deterministic under the seeds stored in `src/config.py`. The exact manuscript-rounded values are retained as the publication record, while fresh reruns are stored separately under `outputs/recomputed/`.

## Scope

The public package does not redistribute third-party raw datasets. The processed analytical panel and source lineage are supplied for replication of the reported analysis. Users wishing to reconstruct the panel from raw sources should independently acquire the underlying source data and follow the identifiers in `data/metadata/source_manifest.csv` and `docs/DATA_PROVENANCE.md`.
