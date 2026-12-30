"""Export config/fireballs.xlsx to config/fireballs.csv.

python.console runs this whenever the spreadsheet changes. To run it by hand,
click the Export button or type this in the Python console:

    %run src/export_csv.py

It uses Celbridge to read the spreadsheet, so it only runs inside Celbridge.
If a value is wrong, the message names the row and the CSV file is not changed.
"""
import csv
import io

from celbridge import cel

import fireballs

SPREADSHEET = "config/fireballs.xlsx"
SHEET = "Fireballs"
CSV_FILE = "config/fireballs.csv"


def read_sheet():
    """Return (label, row) pairs, one for each fireball in the sheet."""
    rows = cel.spreadsheet.read_sheet(resource=SPREADSHEET, sheet=SHEET)["rows"]
    header = [fireballs.tidy(cell) for cell in rows[0]]
    missing = [c for c in fireballs.COLUMNS if c not in header]
    if missing:
        raise ValueError(f"Row 1 has no column named {', '.join(missing)}.")

    found = []
    for number, cells in enumerate(rows[1:], start=2):
        cells = list(cells) + [None] * (len(header) - len(cells))
        row = {c: fireballs.tidy(cells[header.index(c)]) for c in fireballs.COLUMNS}
        if any(row.values()):  # skip blank rows
            found.append((f"Row {number}", row))
    return found


def main():
    rows = read_sheet()
    fireballs.check_all(rows)
    text = io.StringIO()
    writer = csv.DictWriter(text, fireballs.COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(row for _, row in rows)
    cel.file.write(file_resource=CSV_FILE, content=text.getvalue())
    print(f"Wrote {len(rows)} fireballs to {CSV_FILE}.")


try:
    main()
except ValueError as error:
    print(f"Not exported. {error}")
