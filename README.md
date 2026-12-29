# Beyond Hydropower: Green Bonds and Renewable Electricity in G7 and E7 Economies

**Sami Küçükoğlu · Replication package 1.1 · December 2026**

Does counting hydropower change the estimated association between green bond issuance and the renewable share of electricity generation? The revised study compares two definitions on the same country-years. The main measure excludes hydropower from renewable generation. Both definitions retain all domestic generation in the denominator.

[Reproduce the analysis](docs/REPLICATION_GUIDE.md) · [Find a table or figure](docs/TABLE_FIGURE_MAP.md) · [Inspect the inputs](docs/DATA_PROVENANCE.md) · [Review the tests](docs/REPLICATION_STATUS.md)

## Run the revised analysis

Use Python 3.12 in a fresh environment. From the repository root, run these commands after activating it.

```bash
python -m pip install -r requirements-lock.txt
python run_all.py --strict --output recomputed
```

The command verifies the archive, starts with empty output directories, regenerates all 51 result files, and independently refits the estimates. It refuses to overwrite an existing directory. Omit `--output recomputed` for a temporary run. The analysis works offline once the dependencies are installed.

The [Replication directory](Replication/) contains the 80 files from the revised research archive, including its checksum manifest. The [original directory](original/) preserves the [initial analysis at 89bb154](https://github.com/Sami6639/Green-Bonds-Renewable-Electricity-Replication/tree/89bb154560bd66817551ebbbf3c4f2a476565f61). The root command runs the revised analysis only. A [separate comparison](docs/REPLICATION_STATUS.md#comparison-with-the-initial-submission) documents two differences in raw bootstrap probabilities in the initial Table 4. All seven coefficients in that table agree.

## What changes when hydropower is excluded?

In 154 country-years from 2014 through 2024, the mean renewable share falls from **32.45% to 14.82%**. Direct tests of the differences in issuance slopes provide insufficient evidence that the slopes change after adjustment for multiple comparisons. Individual slopes and differences between G7 and E7 slopes remain imprecisely estimated.

![Median and full range of non-hydro renewable generation shares for seven G7 and seven E7 economies, 2014–2024](Replication/figures/Figure_1.png)

The joint model compares annual issuance one and two years earlier with issuance in the generation year. Each contrast gives the difference in slopes, measured in share percentage points per percentage point of issuance relative to GDP. Parentheses contain two-sided bootstrap p values adjusted by Holm for the two contrasts **within each sample**.

| Issuance history | Country-years | G7 / E7 | One year minus current | Two years minus current |
| --- | ---: | ---: | ---: | ---: |
| A · All histories | 154 | 77 / 77 | 0.727 (0.0360) | 1.235 (0.0419) |
| B · Exclude flagged histories | 144 | 77 / 67 | 0.789 (0.0294) | 1.204 (0.0869) |
| C · Three positive records | 110 | 68 / 42 | 0.507 (0.2958) | 0.716 (0.3668) |

When all six non-hydro contrasts are considered together, the smallest adjusted p value is **0.0882**. It is **0.1764** across both definitions. These nested samples share observations. The results offer limited evidence on relative timing. They cannot establish that borrowing caused additional output, identify project completion dates, or measure avoided emissions.

See [Table 2](Replication/tables/Table_2.csv), [Table 3](Replication/tables/Table_3.csv), [Table S6B](Replication/tables/Table_S6b.csv), [Table S12](Replication/tables/Table_S12.csv) and the [model definitions](docs/MODEL_SPECIFICATIONS.md).

## Data access and citation

The reproducible starting point is the [processed country panel](Replication/data/country_panel.csv) and the accompanying aggregates. These cover issuance, macroeconomic conditions, electricity generation and source comparisons. Recovering upstream records requires the original snapshots. Security-level LSEG files require licensed access and are excluded. The code works from aggregate match counts without a vendor connection.

Please cite Sami Küçükoğlu, *Beyond Hydropower: Green Bonds and Renewable Electricity in G7 and E7 Economies*, replication package 1.1, with the exact commit used. See [CITATION.cff](CITATION.cff). The [MIT license](LICENSE) applies to the author's code and documentation. Data remain subject to their providers' terms.
