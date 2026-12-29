# Running the analysis

Start in the repository root. Use a Python 3.12 virtual environment. The reference run used CPython 3.12.16 on Linux x86-64. The [lock file](../requirements-lock.txt) lists the direct and transitive package versions used in that run.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python run_all.py --strict --output recomputed
```

On Windows activate the virtual environment with `.venv\Scripts\activate` in Command Prompt. The Conda specification is [environment.yml](../environment.yml). The four main dependencies are also listed in [Replication/requirements.txt](../Replication/requirements.txt). If the exact transitive versions are unavailable for your platform, install that file in a fresh environment instead and record the resolved versions. Check any byte differences as described below.

The root [checksum list](../CHECKSUMS.sha256) covers the current scripts, configuration, documentation and the archive manifest. On Linux, verify it with `sha256sum -c CHECKSUMS.sha256`. The manifest in turn covers the 79 other files in the research archive. The [original version](../original/) has its own environment and checksums.

The runner uses a new directory for each calculation. Reuse the command with a different destination or omit the output option for a temporary check. Python assertions must be enabled. No API access is needed after installation.

1. Verify the 79 files listed in [SHA256SUMS](../Replication/SHA256SUMS).
2. Copy the inputs and scripts to an empty working directory. The reference results stay in place.
3. Generate 17 result CSVs, 19 publication CSVs, the table metadata file and seven PDF/PNG pairs.
4. Compare the generated files with their reference versions. Strict mode requires identical bytes.
5. Run independent regression, inference and influence checks on the fresh results.

If a different numerical library or font changes the bytes, repeat without `--strict`. This mode compares result CSVs at relative and absolute tolerances of 1e-8. It requires identical publication table text after decoding and newline normalization. It reports changed graphics and checks file readability or structure. Inspect those images separately. Passing that mode does not establish visual or byte identity. No saved results are replaced.

## Individual checks

```bash
python Replication/verify.py
python Replication/verify.py --results
python tests/test_analysis_contracts.py
```

The first two commands check stored files. The third carries out independent estimates and tests on the saved results. To check a fresh run, append the path to its directory to the third command.

## Comparison to the earlier paper

Run `python tests/audit_original.py --results recomputed` to compare common estimates to the original files in this repository. Omit `--results recomputed` to compare the two archived versions. The script reports the two raw bootstrap probabilities that differ in the original Table 4 and fails if another numerical discrepancy appears in the checked cells. See the [comparison record](REPLICATION_STATUS.md#comparison-with-the-initial-submission) for details.

## Matching the article files

The manuscript and submission material remain outside this repository. With local copies, the following command checks the article title, 11 native equations, all editable table panels, embedded images, current text and equation tokens in the marked copy, and the two ZIP archives. Supply paths to your own files. The last three file options are optional.

```bash
python tests/audit_paper.py --results recomputed --main /path/to/article.docx --supplement /path/to/supplement.docx --marked /path/to/marked.docx --figures /path/to/figures.zip --archive /path/to/replication.zip
```

The two DOCX files are required for this optional comparison. Omit `--results recomputed` to compare them to the frozen record. All reads are local. For additional checks with original data files, see [Data provenance](DATA_PROVENANCE.md).
