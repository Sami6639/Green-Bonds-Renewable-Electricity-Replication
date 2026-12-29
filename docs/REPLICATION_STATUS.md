# Reproducibility record

**29 December 2026 · Research archive 1.1 · Beyond Hydropower**

The reference calculation started with the processed inputs and analysis scripts. The working directory contained no precomputed results, tables or figures. The test environment used CPython 3.12.16 on Linux x86-64 with the [recorded package versions](../requirements-lock.txt) and one numerical thread. The isolated environment used locally installed distributions. No external API or repository credentials are required to recompute the paper.

## Results from the reference run

| Check | Observed result |
| --- | --- |
| Archive integrity | All 79 entries in the archive manifest passed SHA-256 verification. The archive has 80 files including the manifest. |
| Country and year keys | 266 unique country-years, 14 economies, 2006–2024. All three principal samples use 2014–2024. |
| Sample construction | A has 154 observations, B has 144 and C has 110. The observations, histories, blank indicators, groups and fuel measures agree. |
| Fresh calculation | All 51 files matched byte for byte. These include 17 analysis CSVs, 19 table CSVs, one JSON manifest and seven pairs of PDF and PNG files. |
| Independent estimation | 1,554 estimate and test rows passed. The audit checked estimates, clustered standard errors, test statistics, bootstrap probabilities, interval endpoints and Holm adjustments. |
| Influence | 10,576 single-observation refits checked the extrema of 78 influence records. The audit also checked leverage, Cook’s distance, weights, affected observations and the 75 sets of country-deletion summaries. |
| Descriptive checks | Annual trajectories, 140 adjacent-year changes, group summaries, coverage ratios, match rates and changes in German nominal amounts agreed. |
| Local manuscript check | The five main and 14 supporting table panels and seven embedded images agreed. The clean and marked manuscripts had the same current text and equation tokens. The clean manuscript contained 11 native equations. |
| Local archive check | All 14 figure files and all 80 replication files agreed with the corresponding local ZIP entries. |

The SHA-256 digest of the accompanying research ZIP is `6b879bc4ed343960b829f4d0071b8b168cabcf939dff9a70a8b38bc49a34e3ef`. The GitHub source download also includes the independent tests and the original version. Compare its unpacked `Replication/` directory to the research ZIP by file.

The [independent test](../tests/test_analysis_contracts.py) reads the country panel directly. It uses a different fixed-effect coding and a singular value decomposition to cross-check the production QR calculation. It reimposes each null using a restricted design and reconstructs the bootstrap with the recorded seeds and draw counts. Absolute and relative comparison tolerances are 1e−8. The separate strict file comparison uses no rounding tolerance.

The 1,554 rows comprise 324 main and alternative results, 36 group-specific results, 57 trend estimates, 39 additional checks, 48 long simulations and 1,050 country omissions. Several rows test contrasts from the same fitted model. They share observations.

## Numerical checks against the article

| Sample | One-year contrast | Holm p | Two-year contrast | Holm p |
| --- | ---: | ---: | ---: | ---: |
| A | 0.727 | 0.0360 | 1.235 | 0.0419 |
| B | 0.789 | 0.0294 | 1.204 | 0.0869 |
| C | 0.507 | 0.2958 | 0.716 | 0.3668 |

The contrasts subtract the contemporaneous issuance slope from the corresponding lagged slope. The two Holm probabilities per row use a separate family for each sample. Pooling the six non-hydro contrasts gives a minimum adjusted p value of 0.0882. Including both definitions raises the minimum to 0.1764. The evidence depends on the comparison family and influential observations. Reproducing these estimates does not establish a causal effect.

## Comparison with the initial submission

The [historical comparison](../tests/audit_original.py) checks the corresponding hydro-inclusive estimates in sample A against the [original outputs](../original/outputs/). It uses the revised calculation and reads the earlier files at their reported precision. It does not execute the earlier dependency stack. The numerical entries in the first three tables, both sets of figure data, the joint slopes and both planned contrasts agree. All seven coefficients in the original Table 4 agree. Two of its raw bootstrap probabilities differ.

| Initial Table 4 specification | Original coefficient | Archived raw p | Recomputed raw p, 9,999 draws | Recomputed raw p, 99,999 draws |
| --- | ---: | ---: | ---: | ---: |
| Extended period, two-year lag | 5.343 | 0.053 | 0.0506 | 0.0521 |
| Renewable-generation growth, same year | −4.296 | 0.027 | 0.0255 | 0.0265 |

Both checks use the same original outcome definition and a seed of 42. Neither comparison changes the unadjusted decision at 5%. The archived numbers alone cannot explain the discrepancy. The original file remains unchanged. The revised estimates are in [models.csv](../Replication/outputs/models.csv) and [long_run.csv](../Replication/outputs/long_run.csv). The growth estimate in revised Table S9 uses the within-sample Holm probability of 0.077. These historical differences do not affect the exact match to the revised archive.

## Checks requiring local source files

The [input audit](../tests/audit_sources.py) verified five file digests, all 266 panel rows and 11 annual sets of reference totals against the historical IMF, Ember, World Bank and original panel files. A separate Energy Institute transcription reproduced 154 generation gaps and two 2024 coverage shares.

The Bundesbank check covered 60 monthly workbooks, 262 security-month records and eight identifiers. The licensed check read 8,775 LSEG securities in 2014–2024 and assigned 1,384 records from 489 issuers to the study economies. The positive country-year matches were 102 of 134 for A, 99 of 129 for B and 92 of 110 for C. These comparisons measure country-year presence only. They cannot verify national issuance amounts or individual project outcomes.

The public workflow uses the processed panel and aggregate checks. Historical input files, security-level data and submission documents are outside the public workflow. Repeating those separate checks requires the corresponding files and any applicable access rights. Library versions, fonts and numerical backends can affect byte-level equality on other systems.

[Run the checks](REPLICATION_GUIDE.md) · [Review source requirements](DATA_PROVENANCE.md) · [Locate an exhibit](TABLE_FIGURE_MAP.md)
