# From the calculations to the article

The five main tables and twelve supporting tables occupy 19 CSV files. Tables S6 and S11 each have two panels. The links open the values at publication precision. The source columns identify the underlying numerical files or, for Table S1, the descriptive metadata. The [table builder](../Replication/src/exhibits.py) sets labels and rounding. The [table manifest](../Replication/tables/tabulations.json) includes the notes.

## Main and supporting tables

| Table | Subject | Source |
| --- | --- | --- |
| [1](../Replication/tables/Table_1.csv) | Country-year coverage and average exposure, 2014–2024 | [description](../Replication/outputs/description.csv), [coverage](../Replication/outputs/coverage.csv) |
| [2](../Replication/tables/Table_2.csv) | Separate horizon estimates with and without hydroelectricity | [models](../Replication/outputs/models.csv) |
| [3](../Replication/tables/Table_3.csv) | Lagged minus contemporaneous slopes in the joint model | [models](../Replication/outputs/models.csv) |
| [4](../Replication/tables/Table_4.csv) | Group-specific slopes and direct tests of heterogeneity | [models](../Replication/outputs/models.csv) |
| [5](../Replication/tables/Table_5.csv) | Sensitivity of slopes and timing contrasts to specification | [models](../Replication/outputs/models.csv), [trends](../Replication/outputs/trends.csv), [additional](../Replication/outputs/additional.csv) |
| [S1](../Replication/tables/Table_S1.csv) | Source series, transformations, and observation units | [exhibits.py](../Replication/src/exhibits.py), [parent_sources](../Replication/data/parent_sources.csv) |
| [S2](../Replication/tables/Table_S2.csv) | Country-level audit of issuance blanks and retained outcome years | [country_panel](../Replication/data/country_panel.csv), [membership](../Replication/outputs/membership.csv) |
| [S3](../Replication/tables/Table_S3.csv) | Coverage of reference totals in 2024 | [coverage](../Replication/outputs/coverage.csv), [reference_totals](../Replication/data/reference_totals.csv) |
| [S4](../Replication/tables/Table_S4.csv) | Country-year overlap of IMF issuance and LSEG securities | [match_rates](../Replication/outputs/match_rates.csv), [overlap](../Replication/data/overlap.csv) |
| [S5](../Replication/tables/Table_S5.csv) | German green federal securities at year-end | [bunds](../Replication/outputs/bunds.csv) |
| [S6A](../Replication/tables/Table_S6a.csv) | Horizon slopes and timing contrasts by outcome | [models](../Replication/outputs/models.csv) |
| [S6B](../Replication/tables/Table_S6b.csv) | Direct comparisons of non-hydro and hydro-inclusive estimates | [models](../Replication/outputs/models.csv) |
| [S7](../Replication/tables/Table_S7.csv) | Separate within-group models | [group_subsets](../Replication/outputs/group_subsets.csv) |
| [S8](../Replication/tables/Table_S8.csv) | Fuel aggregation and scaling of issuance | [models](../Replication/outputs/models.csv), [additional](../Replication/outputs/additional.csv) |
| [S9](../Replication/tables/Table_S9.csv) | Alternative measures of renewable output | [models](../Replication/outputs/models.csv), [trends](../Replication/outputs/trends.csv) |
| [S10](../Replication/tables/Table_S10.csv) | Annual changes and extended estimation windows | [models](../Replication/outputs/models.csv) |
| [S11A](../Replication/tables/Table_S11a.csv) | Influence on the two timing contrasts | [deletion_ranges](../Replication/outputs/deletion_ranges.csv), [influence](../Replication/outputs/influence.csv) |
| [S11B](../Replication/tables/Table_S11b.csv) | Sensitivity of timing contrasts to controls and fuel coverage | [trends](../Replication/outputs/trends.csv), [additional](../Replication/outputs/additional.csv) |
| [S12](../Replication/tables/Table_S12.csv) | Bootstrap weights and alternative multiplicity families | [models](../Replication/outputs/models.csv), [long_run](../Replication/outputs/long_run.csv), [additional](../Replication/outputs/additional.csv) |

## Figures

The [graphics script](../Replication/src/graphics.py) produces each figure as a vector PDF and a 600 dpi PNG. Figures 2 and 3 use different quantities. Figure 2 shows individual slopes in the joint model. Figure 3 shows differences between slopes.

| Figure | Subject | Source | Files |
| --- | --- | --- | --- |
| 1 | Non-hydro share, median and range by year and group | [trajectory_excl](../Replication/outputs/trajectory_excl.csv) | [PDF](../Replication/figures/Figure_1.pdf) · [PNG](../Replication/figures/Figure_1.png) |
| 2 | Joint-model slopes and pointwise intervals, samples A–C | [models](../Replication/outputs/models.csv) | [PDF](../Replication/figures/Figure_2.pdf) · [PNG](../Replication/figures/Figure_2.png) |
| 3 | Timing contrasts after country deletions, sample A | [deletions](../Replication/outputs/deletions.csv), [models](../Replication/outputs/models.csv) | [PDF](../Replication/figures/Figure_3.pdf) · [PNG](../Replication/figures/Figure_3.png) |
| S1 | Hydro-inclusive share, median and range by year and group | [trajectory_incl](../Replication/outputs/trajectory_incl.csv) | [PDF](../Replication/figures/Figure_S1.pdf) · [PNG](../Replication/figures/Figure_S1.png) |
| S2 | Recorded issuance, source blanks and flagged blanks in 2012–2024 | [country_panel](../Replication/data/country_panel.csv) | [PDF](../Replication/figures/Figure_S2.pdf) · [PNG](../Replication/figures/Figure_S2.png) |
| S3 | Timing contrasts after country deletions, samples B and C | [deletions](../Replication/outputs/deletions.csv), [models](../Replication/outputs/models.csv) | [PDF](../Replication/figures/Figure_S3.pdf) · [PNG](../Replication/figures/Figure_S3.png) |
| ToC | Two lagged minus contemporaneous slopes in each sample | [models](../Replication/outputs/models.csv) | [PDF](../Replication/figures/ToC.pdf) · [PNG](../Replication/figures/ToC.png) |

## Further checks used in the text

- The [annual changes](../Replication/outputs/annual_changes.csv) compare generation and share directions in 140 adjacent country-year pairs.
- The [generation comparison](../Replication/outputs/energy_diagnostic.csv) summarizes absolute gaps between Ember and the Energy Institute. The [2024 ratios](../Replication/data/ei_shares.csv) give two additional coverage checks.
- The [currency series](../Replication/data/imf_currency_check.csv) concerns cumulative world issuance. The [four transaction checks](../Replication/documentation/transaction_checks.csv) identify specific blanks.
- The [equations](../Replication/documentation/equations.tex) and [model descriptions](MODEL_SPECIFICATIONS.md) define the estimands and their units.
