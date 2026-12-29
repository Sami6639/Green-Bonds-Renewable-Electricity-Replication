# Data provenance and access

The public calculation starts with a processed [country-year panel](../Replication/data/country_panel.csv) and aggregate checks. It contains 266 country-years covering 2006–2024. Before 2014, observations supply lag history and the extended-period analysis. The [archive notes](../Replication/README.md) document the units, transformations and flags.

## Sources and their roles

| Source | Measure and audit |
| --- | --- |
| International Monetary Fund | Annual green issuance in billions of current US dollars. The separate world series provides the denominator. Currency totals provide a partial check on coverage. |
| Ember | Electricity by fuel in TWh. Restoring hydro in the numerator gives the comparison outcome. World shares use the reporting units in the extract, 197 in 2024. |
| World Bank | Current GDP in US dollars scales issuance. Real GDP growth enters the regressions. Both WDI snapshots are identified in the source manifest. |
| Energy Institute | The 2025 Statistical Review of World Energy provides a comparison for 154 total generation observations and for two coverage shares in 2024. |
| LSEG | Presence of a mapped security in country-years with positive IMF amounts. Only aggregates and matching code are distributed. Shared source records and incomplete country mappings limit independence. |
| Deutsche Bundesbank | December nominal amounts of German green federal securities, from 60 monthly workbooks. Reopenings and new securities are separated. Allocation reports identify the years of eligible expenditure. |

[Source identifiers](../Replication/data/parent_sources.csv) · [Source checksums](../Replication/data/source_checksums.csv) · [Transaction records](../Replication/documentation/transaction_checks.csv) · [References and provider links](../Replication/documentation/references.csv)

Four flagged blanks concern Türkiye in 2017, India in 2018 and Russia in 2018 and 2024. Public announcements identify observations for a sensitivity check. No transaction value is substituted for a missing national total. Of 182 annual records in the issuance window, 41 are blank. Twenty blanks are contemporaneous with generation during 2014–2024, including 19 in the E7.

## Optional reconstruction checks

Use the exact historical extracts for the commands below. They operate locally and do not download or export underlying records. Store restricted inputs outside the repository. Each option runs independently and may be combined with the others.

**Country panel and world totals.** The four arguments are the IMF CSV, the long-format Ember fuel snapshot, and the GDP and real growth WDI CSVs, in that order. The fifth checksum covers the original country panel, read from the historical directory by default. This comparison verifies keys, missing records, flags, monetary and generation values, annual reference totals and the global currency series.

```bash
python tests/audit_sources.py --snapshots /path/imf.csv /path/ember.csv /path/gdp.csv /path/growth.csv
```

**Energy Institute.** Supply a CSV transcribed from the review with columns `iso3,year,total_twh,renewable_twh,hydro_twh`. Include the 14 countries in 2014–2024 and WLD in 2024. Renewable and hydro fields are only needed for 2024. The comparison uses the published totals. A transcription alone cannot establish that every entry in the original publication is correct.

```bash
python tests/audit_sources.py --energy /path/energy.csv
```

**Federal securities and licensed records.** The optional readers were tested with openpyxl 3.1.5 and pyarrow 25.0.1 respectively. Use the year directories of monthly Bundesbank workbooks and the licensed LSEG directories described in the [archive guide](../Replication/README.md). Security identifiers and issuer-level inputs must stay outside the repository.

```bash
python tests/audit_sources.py --bundesbank /path/to/XLSX
python tests/audit_sources.py --lseg /path/to/extracts /path/to/mappings
```

A later vintage can revise historical data. Keep the checksums and record any differences before interpreting an update. These optional source checks are separate from the offline reproduction of the statistical results.
