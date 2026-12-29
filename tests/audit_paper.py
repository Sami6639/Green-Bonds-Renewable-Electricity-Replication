"""Compare local manuscript files with the public record without uploading them."""
import argparse
import csv
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Replication"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


def same(a, b, label):
    if a != b:
        raise ValueError(f"Difference at {label}")


def xml(z):
    return ET.fromstring(z.read("word/document.xml"))


def texts(element, tag=W+"t"):
    return [t.text or "" for t in element.iter(tag)]


def audit_word(file, labels, figures, outputs):
    with ZipFile(file) as z:
        doc = xml(z)
        tables = list(doc.iter(W+"tbl"))
        same(len(tables), len(labels), "table count")
        for table, label in zip(tables, labels):
            expected = outputs / "tables" / f"Table_{label}.csv"
            with expected.open(newline="", encoding="utf-8-sig") as f:
                records = [[v.replace("pₕ", "pH") for v in row] for row in csv.reader(f)]
            values = [["".join(texts(cell)) for cell in row.findall(W+"tc")]
                      for row in table.findall(W+"tr")]
            same(values, records, f"Table {label}")
        for j, name in enumerate(figures, 1):
            image = z.read(f"word/media/image{j}.png")
            same(image, (outputs/"figures"/(name+".png")).read_bytes(), name)
        print(f"{len(labels)} table panels and {len(figures)} embedded images agree.")
    return doc


def audit_zip(path, parent, root, expected):
    with ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        same(sorted(names), sorted(parent + "/" + f for f in expected), "archive entries")
        for f in expected:
            same(z.read(parent + "/" + f), (root/f).read_bytes(), f)
    print(f"{len(names)} members of {parent} agree.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--main", type=Path, required=True, help="Clean article, DOCX")
    ap.add_argument("--supplement", type=Path, required=True, help="Supporting Information, DOCX")
    ap.add_argument("--marked", type=Path, help="Tracked manuscript, DOCX")
    ap.add_argument("--figures", type=Path, help="Journal figure ZIP")
    ap.add_argument("--archive", type=Path, help="Distributed replication ZIP")
    ap.add_argument("--results", type=Path, default=BASE, help="Directory produced by run_all.py")
    args = ap.parse_args()
    names = ["Figure_1", "Figure_2", "Figure_3", "ToC"]
    extra = ["Figure_S1", "Figure_S2", "Figure_S3"]
    main = audit_word(args.main, list("12345"), names, args.results)
    title = (BASE/"README.md").read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    same("".join(texts(main.find(W+"body").find(W+"p"))), title, "paper title")
    same(len(list(main.iter(M+"oMath"))), 11, "native equations")
    same(len(list(main.iter(W+"del"))) + len(list(main.iter(W+"ins"))), 0, "clean copy")
    panels = "S1 S2 S3 S4 S5 S6a S6b S7 S8 S9 S10 S11a S11b S12".split()
    audit_word(args.supplement, panels, extra, args.results)
    if args.marked:
        marked = audit_word(args.marked, list("12345"), names, args.results)
        for token in (W+"t", M+"t"):
            same(texts(main, token), texts(marked, token), "current manuscript text")
        print("The marked copy has identical current text and equation tokens.")
    if args.figures:
        audit_zip(args.figures, "Figures", args.results/"figures",
                  [n+ext for n in names+extra for ext in (".png", ".pdf")])
    if args.archive:
        listed = (BASE/"SHA256SUMS").read_text(encoding="utf-8").splitlines()
        audit_zip(args.archive, "Replication", BASE,
                  ["SHA256SUMS"] + [s.split("  ", 1)[1] for s in listed])


if __name__ == "__main__":
    main()
