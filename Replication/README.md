# Beyond Hydropower: Green Bonds and Renewable Electricity in G7 and E7 Economies

Sami Küçükoğlu · Research archive 1.1 · December 2026

## Reproduce the paper

Extract the entire archive into a writable directory. From the directory containing run.py, use Python 3.12 and the following commands in a fresh environment.

    python -m pip install -r requirements.txt
    python verify.py
    python run.py
    python verify.py --results

The analysis itself does not use a network connection, a vendor terminal or a live API. The initial integrity check covers the distributed files. The last command compares each regenerated numerical table and output against its recorded checksum. To check all distributed files, including the graphics, rerun python verify.py. A change of libraries, platform or BLAS can change trailing decimals. In that case compare numerical values with the untouched distribution and inspect the rounded tables. A new PDF may differ at the byte level across font installations. An optional command, python run.py --analysis-only, omits graphics. Run with Python assertions enabled. Tested with CPython 3.12.16 on Linux using the pinned versions. The code uses a single numerical thread.

## Scope of the archive

The reproducible entry point is the derived country panel and the supplied aggregates. The code reconstructs all analytic memberships, transformations, estimations, interval calculations, tables and figures. It does not download or republish the third-party source archives. Re-extracting the upstream inputs is a distinct source audit. External transaction evidence motivates exclusions only. No issuance has been imputed from an issuer announcement.

The public repository for the initial specification is pinned at
https://github.com/Sami6639/Green-Bonds-Renewable-Electricity-Replication/tree/89bb154560bd66817551ebbbf3c4f2a476565f61

That version predates the non-hydro specification. Use this archive for the revised article. The four snapshot identifiers in data/parent_sources.csv were transcribed from its metadata/source_manifest.csv under data. The repository contains a processed historical panel. The country/year GDP and growth records were reconciled to the corresponding snapshots. The source file checksums refer to those upstream files. SHA256SUMS covers this distribution. Inputs remain subject to their providers’ applicable terms. No right to redistribute vendor records is conveyed.

## Inputs and units

* data/country_panel.csv holds 266 unique country-years from 2006 through 2024. iso3, group and year identify rows. green_bond_usd_b is an annual flow in billions of US dollars. unreported marks a source blank coded as zero. flag marks the four transaction checks in Supporting Table S2. gdp_current_usd is in individual current US dollars and gdp_growth_pct is real annual growth in percent. total_generation_twh and renewable_twh measure electricity produced. hydro_pp, bio_pp and other_pp are the contributions of fuel groups in percentage points of total generation. Other renewables are left missing when absent from the extract and contribute zero in the fuel decomposition. The hydro-inclusive aggregate sums hydro, solar, wind, bioenergy and other renewables.
* data/reference_totals.csv records world GDP in trillions of dollars, world green issuance in billions and the sum of geographic generation records in terawatt-hours. systems counts geographic units, whose coverage changes over time. power, renew, nh and sw denote total, all renewable, non-hydro renewable, and solar plus wind output. World issuance uses the published world series. Coverage ratios are ratios of totals. The regressions give one observation to each country-year.
* data/energy_comparison.csv records the percentage gap between Ember and Energy Institute total generation relative to the Energy Institute series. data/ei_shares.csv gives the 2024 check using the latter source. data/imf_currency_check.csv provides a cumulative world currency check. It cannot settle national coverage in any given year.
* data/overlap.csv is an aggregate presence check for positive country-years, with no vendor identifiers or individual securities. data/bunds.csv measures changes in German federal green nominal amounts in billions of euros by December. previous and first group changes by whether the identifier was outstanding the prior December. The number of lines counts active identifiers.
* documentation/references.csv lists the article references by number with links and record types. documentation/transaction_checks.csv contains the four public records used for flags. documentation/equations.tex contains the eleven numbered equations in the order of the manuscript.

## Estimation and tests

The main panel uses 2014–2024 with lag histories starting in 2012. A includes 154 rows. B discards any three-year history containing a flag, leaving 144. C requires three positive source observations, leaving 110. All use 14 countries. A first difference of a second lag reaches one year further back. Extended and common-window versions appear in Table S10.

src/panel.py reconstructs inputs. src/core.py implements fixed effects, QR estimation, clustered uncertainty and the null-imposed wild cluster bootstrap. The code verifies the hydro-inclusive baseline in the initial submission against an independently residualized calculation. The comparison values serve as tests only. Probability calculations use two tails, an absolute statistic, country weights and a tie tolerance for finite enumeration. Pointwise intervals use the 2.5th and 97.5th percentiles of the studentized draws. Default uncertainty calculations use 9,999 Webb draws. Separate baseline seeds are 42, 2026 and 2025. Model rows record seeds and draw counts. Long simulations use 99,999 draws. The sign check covers all 16,384 assignments to 14 countries.

The probability columns p, holm, across and both in outputs/models.csv correspond to unadjusted, within-sample, across-sample and combined-definition tests. Read the last two for the relevant family. In the lag_diff rows, h identifies the lagged slope compared with the contemporaneous slope (lag zero). b, se, t, lo and hi denote slope or contrast, standard error, observed statistic and interval limits. excl omits hydro, incl restores it and delta compares excl minus incl. The three nested samples share data and do not constitute three independent replications.

## Map from computations to the paper

* Tables 1 and S1–S5 use membership, description, coverage, match_rates, energy_diagnostic, bunds and the source definitions. Figures 1 and S1 use annual minima, medians and maxima. Figure S2 plots the original exposure history.
* Tables 2–4, S6 and S7 use models and group_subsets. Panels A and B of Tables S6 and S11 are stored as separate CSV files. Figure 2 displays the joint slopes. The contents graphic shows the differences from the same-year slope.
* Tables 5 and S8–S10 use models, trends and additional. annual_changes.csv records the 140 adjacent-year comparisons. Tables S11–S12 and Figures 3 and S3 use influence, deletions, deletion_ranges, long_run, additional and models. All analytic outputs are CSV files with up to 12 significant digits. Use the tables directory for publication rounding and tabulations.json for notes.
* src/lag.py, measures.py, windows.py and mult.py organize the main specifications and multiplicity checks. src/loo.py and influence.py compute deletion, weight, leverage and trend diagnostics. src/exhibits.py and graphics.py create display files from the outputs. Textual source descriptions in the tables are supplied as metadata.
* The main numerical check is the pair of Sample A joint differences, 0.727 and 1.235, with two-comparison Holm probabilities of 0.036 and 0.042. No individual joint slope meets the 5% cutoff. The smallest probability across all six non-hydro comparisons after adjustment is 0.088.

## Optional checks against original sources

These checks require separately obtained material and are independent of the default run. Each prints a CSV to standard output. Compare with the corresponding aggregate in data.

    python src/bund_check.py /path/to/extracted/monthly/workbooks
    python src/licensed_check.py /path/to/extracted/LSEG /path/to/extracted/update

The first requires openpyxl 3.1.5 and the Bundesbank year folders with files YYYY/YYYY-MM-excel-data.xlsx, 2020–2024. The last trading sheet in each workbook is used. The assertions check 262 line-months and eight identifiers. The second requires pyarrow 25.0.1 and authorized access to the same extracts. Its first directory contains the placement and daily security parquet files and the Climate_Energy_Expansion_Parquet and Global_Banking_Final_Parquet folders. The second holds the supplemental organization mapping. Filter the green indicator, deduplicate on EJVAssetID and retain consistent country mappings by issuer. The 2012–2024 candidate set is restricted to 2014–2024 before checking the 8,775 securities, 1,384 assigned records and 489 issuers. Matching uses country-year presence only. Substitution of a later vendor vintage can change these counts.

