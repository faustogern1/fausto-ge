"""
Write the downloadable CSV files of the EU regions explorer (https://fausto.ge/eu-regions/)
from the Excel export of the final indicators.

Input   the Excel export of the analysis, e.g.
        "G:/My Drive/phd works/eurostack regions/analysis/out/260712 digital capabilities data.xlsx"
        (9 July 2026 vintage; same values as
        "automated versions/260507 analysis/out/region_typology.rds" and the other .rds files
        in data/, which the explorer page is built from).

Output  ../eu-regions/data/ :
          eu-regions_region-averages.csv        one row per region (244)
          eu-regions_by-layer.csv               one row per region and layer (976)
          eu-regions_current-components.csv     components of current capability (976)
          eu-regions_potential-components.csv   components of potential capability (976)
          eu-regions_codebook.csv               column descriptions and notes
          eu-regions_indicators_csv.zip         the five files above in one archive
          eu-regions_indicators.xlsx            the workbook itself, unchanged, for Excel users

Values are copied exactly as stored in the workbook (no rounding). Empty cells stay empty.
CSV files are plain UTF-8 (no byte-order mark) with LF line endings, so that R's read.csv,
pandas and Stata read them without options. Excel can mis-read accented region names in a
plain UTF-8 CSV opened by double-click, which is why the workbook is offered as well.

Usage   python3 export_csv.py "<path to the xlsx export>"
Standard library only.
"""

import csv
import html
import io
import re
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "eu-regions" / "data"

# sheet name in the workbook -> (output file, expected number of data rows or None)
SHEETS = {
    "Region averages": ("eu-regions_region-averages.csv", 244),
    "By layer": ("eu-regions_by-layer.csv", 976),
    "Current components": ("eu-regions_current-components.csv", 976),
    "Potential components": ("eu-regions_potential-components.csv", 976),
    "README": ("eu-regions_codebook.csv", None),
}
ZIP_NAME = "eu-regions_indicators_csv.zip"
XLSX_NAME = "eu-regions_indicators.xlsx"


def col_index(ref):
    """'C12' -> 2 (zero-based column number)."""
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_workbook(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    shared = []
    if "xl/sharedStrings.xml" in names:
        s = z.read("xl/sharedStrings.xml").decode("utf-8")
        for si in re.findall(r"<si>(.*?)</si>", s, re.S):
            shared.append(html.unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", si, re.S))))

    wb = z.read("xl/workbook.xml").decode("utf-8")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
    targets = {}
    for rel in re.findall(r"<Relationship [^>]*/>", rels):
        rid = re.search(r'Id="([^"]+)"', rel).group(1)
        tgt = re.search(r'Target="([^"]+)"', rel).group(1)
        targets[rid] = tgt.lstrip("/") if tgt.startswith("/xl/") else "xl/" + tgt

    sheets = {}
    for tag in re.findall(r"<sheet [^>]*/>", wb):
        name = html.unescape(re.search(r'name="([^"]+)"', tag).group(1))
        rid = re.search(r'r:id="([^"]+)"', tag).group(1)
        xml = z.read(targets[rid]).decode("utf-8")
        rows = []
        for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
            cells = {}
            for attrs, body in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", row, re.S):
                ref = re.search(r'r="([A-Z]+\d+)"', attrs).group(1)
                kind = re.search(r't="([^"]+)"', attrs)
                kind = kind.group(1) if kind else "n"
                if kind == "inlineStr":
                    val = "".join(re.findall(r"<t[^>]*>(.*?)</t>", body or "", re.S))
                else:
                    v = re.search(r"<v>(.*?)</v>", body or "", re.S)
                    val = v.group(1) if v else ""
                    if kind == "s" and val != "":
                        val = shared[int(val)]
                    elif kind == "b":
                        val = "TRUE" if val == "1" else "FALSE"
                cells[col_index(ref)] = html.unescape(val)
            width = max(cells) + 1 if cells else 0
            rows.append([cells.get(i, "") for i in range(width)])
        sheets[name] = rows
    return sheets


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sheets = read_workbook(sys.argv[1])

    missing = [s for s in SHEETS if s not in sheets]
    if missing:
        sys.exit(f"Sheets not found in the workbook: {missing}. Found: {list(sheets)}")

    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    for sheet, (fname, expected) in SHEETS.items():
        rows = [r for r in sheets[sheet] if any(c != "" for c in r)]
        header, data = rows[0], rows[1:]
        width = len(header)
        data = [r + [""] * (width - len(r)) for r in data]
        if any(len(r) > width for r in data):
            sys.exit(f"{sheet}: a row has more cells than the header")
        if expected is not None and len(data) != expected:
            sys.exit(f"{sheet}: expected {expected} data rows, found {len(data)}")
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header)
        w.writerows(data)
        (OUT / fname).write_bytes(buf.getvalue().encode("utf-8"))
        written.append(fname)
        print(f"{fname:40s} {len(data):4d} rows x {width} columns")

    # Fixed timestamps, so the archive only changes when the data change.
    with zipfile.ZipFile(OUT / ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as z:
        for fname in written:
            info = zipfile.ZipInfo(fname, date_time=(2026, 7, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (OUT / fname).read_bytes())
    print(f"{ZIP_NAME:40s} {len(written)} files")

    # The workbook itself, byte for byte, for people who work in Excel.
    shutil.copyfile(sys.argv[1], OUT / XLSX_NAME)
    print(f"{XLSX_NAME:40s} copy of the workbook")
    print(f"Written to {OUT}")


if __name__ == "__main__":
    main()
