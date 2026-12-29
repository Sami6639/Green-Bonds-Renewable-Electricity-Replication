# Model specifications

The [eleven LaTeX equations](../Replication/documentation/equations.tex) follow the manuscript numbering.

## Measures and samples

Equations (1)–(5) define the share, physical output, growth and issuance measures. The main share is 100 times renewable generation excluding hydro divided by all domestic electricity generation. The comparison uses all renewable generation. The paired difference is the negative of hydro's domestic generation share. Slope units refer to percentage points of the electricity share per percentage point of issuance relative to GDP.

The G7 comprises Canada, France, Germany, Italy, Japan, the United Kingdom and the United States. The E7 comprises Brazil, China, India, Indonesia, Mexico, Russia and Türkiye. Each retained country-year has equal weight. Construct the lagged series on the unfiltered panel, then form the samples.

| Sample | Inclusion rule for years t, t−1 and t−2 | G7 | E7 | Total |
| --- | --- | ---: | ---: | ---: |
| A | All observations. A source blank is coded as zero and flagged as unreported. | 77 | 77 | 154 |
| B | Remove histories containing any of four specifically flagged blanks. | 77 | 67 | 144 |
| C | Require a positive recorded amount in each of the three years. | 68 | 42 | 110 |

## Hypotheses and estimation

- **H1.** Equation (6) estimates each horizon separately. The contemporaneous non-hydro slope is positive in all samples. Its interval includes zero in each case.
- **H2.** Equation (7) includes contemporaneous issuance and both lags jointly. Each contrast subtracts the current slope from one lagged slope. Support for a positive lagged association also requires evidence about its level. Significant contrasts within a sample therefore give limited support for timing.
- **H3.** Equations (8) and (9) compare E7 and G7 slopes directly. Every estimated non-hydro interaction is negative. None is statistically significant at 5%. Separate group regressions permit different year effects and control slopes.

Level models include country and year fixed effects, real GDP growth and 100 times the log change in total generation. Equation (10) uses first differences with year effects. Differencing the second lag uses a fourth issuance year. The common restricted samples then have 154, 141 and 97 rows. See [Table S10](../Replication/tables/Table_S10.csv) for alternative windows.

## Inference and diagnostic checks

The primary two-sided tests use the null-imposed wild cluster bootstrap with 9,999 draws from the six-point Webb distribution, clustered by country. The pointwise 95% intervals use bootstrap-t quantiles. The main analysis has 14 clusters. Each country deletion has 13. Group-specific regressions have seven.

Equation (11) applies the Holm correction. Within a sample and outcome, the relevant families contain three horizon slopes, two timing contrasts or three group interactions. For the six timing contrasts across samples, the smallest adjusted p value is 0.0882. Including both definitions raises it to 0.1764. A 99,999-draw check and a complete enumeration of 16,384 sign patterns assess sensitivity to resampling.

All 84 non-hydro timing contrasts from deleting one country at a time remain positive. Deleting the United Kingdom's 2022 observation alone reverses the one-year contrasts to −0.381, −0.460 and −0.880 in A, B and C. These exercises change different parts of the panel. Country-specific trends also weaken the timing evidence. Neither test identifies a causal effect.
