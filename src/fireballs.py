"""Shared helpers: check a row of settings, and read config/fireballs.csv.

Each row describes one fireball. The setting names match the options of
make_fireball.py, so make_fireball.py does the checking of each value.
"""
import contextlib
import csv
import io
import re
from pathlib import Path

import make_fireball

PROJECT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT / "config" / "fireballs.csv"
OUTPUT_FOLDER = PROJECT / "output"

SETTINGS = ["seed", "size", "spread", "opacity", "roughness", "puffs",
            "heat", "smoke", "core_color", "fire_color", "smoke_color"]
COLUMNS = ["name"] + SETTINGS


def tidy(value):
    """Turn a cell into text. Spreadsheets store 13 as 13.0, so write it as 13."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def check(row, where):
    """Return make_fireball settings for a row, or raise ValueError saying what to fix."""
    name = row["name"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError(f"{where}: the name '{name}' may only use letters, "
                         "digits, hyphens, and underscores.")
    # A blank cell uses the default from make_fireball.py.
    options = [f"--{key.replace('_', '-')}={row[key]}" for key in SETTINGS if row[key]]
    options.append(f"--output={OUTPUT_FOLDER / (name + '.png')}")
    errors = io.StringIO()
    try:
        with contextlib.redirect_stderr(errors):
            return make_fireball.read_settings(options)
    except SystemExit:
        problem = errors.getvalue().strip().splitlines()[-1].split("error: ")[-1]
        raise ValueError(f"{where} ({name}): {problem}") from None


def check_all(rows):
    """Check (label, row) pairs and return (row, settings) pairs."""
    checked, seen = [], set()
    for where, row in rows:
        settings = check(row, where)
        if row["name"].lower() in seen:
            raise ValueError(f"{where}: the name '{row['name']}' is used twice.")
        seen.add(row["name"].lower())
        checked.append((row, settings))
    return checked


def read_csv():
    """Read and check every fireball in fireballs.csv."""
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{CSV_FILE.name} has no column named {', '.join(missing)}.")
        rows = [(f"Line {reader.line_num}", {c: tidy(row[c]) for c in COLUMNS}) for row in reader]
    return check_all(rows)
