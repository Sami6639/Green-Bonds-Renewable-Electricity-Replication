"""Rebuild the revised analysis in isolation and cross-check the result."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "Replication"
GENERATED = ("outputs", "tables", "figures")


def products(path):
    return {f.relative_to(path) for name in GENERATED
            for f in (path / name).rglob("*") if f.is_file()}


def compare(new, strict):
    import pandas as pd

    paths = products(ARCHIVE)
    actual = products(new)
    if paths != actual or len(paths) != 51:
        raise ValueError(f"Generated file set differs: {paths ^ actual}")
    changed = []
    for rel in sorted(paths):
        ref = ARCHIVE / rel
        dst = new / rel
        if dst.read_bytes() == ref.read_bytes():
            continue
        changed.append(str(rel))
        if rel.parts[0] == "outputs":
            pd.testing.assert_frame_equal(
                pd.read_csv(dst), pd.read_csv(ref), check_exact=False,
                rtol=1e-8, atol=1e-8, obj=str(rel))
        elif rel.parts[0] == "tables":
            if ref.read_text(encoding="utf-8-sig") != dst.read_text(encoding="utf-8-sig"):
                raise ValueError(f"Publication table differs: {rel}")
        elif rel.suffix == ".png":
            from PIL import Image
            with Image.open(dst) as fresh, Image.open(ref) as saved:
                fresh.load()
                if fresh.size != saved.size:
                    raise ValueError(f"Image dimensions differ: {rel}")
        elif not dst.read_bytes().startswith(b"%PDF-"):
            raise ValueError(f"Invalid PDF: {rel}")
    if changed:
        print("Byte differences (inspect any listed artwork):", *changed, sep="\n  ")
        if strict:
            raise ValueError("Strict comparison failed. Check the recorded environment.")
        print("Numeric tolerances and publication table checks passed.")
    else:
        print("Byte-for-byte match: 17 output CSVs, 19 table CSVs, one table manifest and 14 graphics.")
    return not changed


def run(work, strict):
    # No output, table or illustration is copied into the clean calculation.
    for name in ("data", "src"):
        shutil.copytree(ARCHIVE / name, work / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copyfile(ARCHIVE / "run.py", work / "run.py")
    with tempfile.TemporaryDirectory() as cache:
        environment = dict(os.environ, MPLCONFIGDIR=cache, MPLBACKEND="Agg", PYTHONHASHSEED="0")
        subprocess.run([sys.executable, "-B", "run.py"], cwd=work,
                       env=environment, check=True)
    match = compare(work, strict)
    sys.stdout.flush()
    subprocess.run([sys.executable, "-B", str(ROOT/"tests/test_analysis_contracts.py"), str(work)],
                   cwd=work, check=True)
    print("Independent checks passed.", "Strict match." if match else "See byte differences above.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path,
                    help="Keep the run in a new directory. The default uses temporary storage.")
    ap.add_argument("--strict", action="store_true", help="Require identical bytes for all 51 products.")
    args = ap.parse_args()
    if not __debug__:
        ap.error("Run with Python assertions enabled.")
    if args.output:
        work = args.output.resolve()
        if work.exists() or work.is_relative_to(ARCHIVE) or work.is_relative_to(ROOT/"original"):
            ap.error("Choose a new directory outside both archived trees.")
    subprocess.run([sys.executable, "-B", "verify.py"], cwd=ARCHIVE, check=True)
    if args.output:
        work.mkdir(parents=True)
        run(work, args.strict)
        print("Saved run:", work)
    else:
        with tempfile.TemporaryDirectory(prefix="electricity-") as temp:
            run(Path(temp), args.strict)


if __name__ == "__main__":
    main()
