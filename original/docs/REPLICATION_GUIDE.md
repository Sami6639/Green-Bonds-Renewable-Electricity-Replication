# Replication guide

## 1. Create the environment

```bash
conda env create -f environment.yml
conda activate green-bonds-electricity
```

## 2. Validate the package

```bash
pytest -q
```

## 3. Re-run the complete analysis

```bash
python run_all.py
```

Recomputed files are written to `outputs/recomputed/` so the frozen manuscript outputs are not overwritten.

## 4. Compare to frozen manuscript outputs

The frozen files under `outputs/tables/` and `outputs/results/` contain the rounded values used in the manuscript.

Point estimates and conventional clustered standard errors should reproduce to numerical precision.

Wild-cluster results are generated with fixed Webb-weight bootstrap settings. The exact bootstrap configuration is in `src/config.py`.

## 5. Figures

`src/07_generate_figures.py` regenerates manuscript-style PNG figures and their machine-readable data.

## 6. Raw-data reconstruction

Raw third-party source files are not distributed. See:

- `data/metadata/source_manifest.csv`
- `data/metadata/provenance.md`
- `docs/DATA_PROVENANCE.md`

for acquisition and source identifiers.
