#!/usr/bin/env python3
"""Rebuild the Alpha Pacific dashboard.

Drop the new pulseMax PowerPoint and the new Meta lead export into the
source-reports folder, then run this file. It does everything else.

    python update.py

Nothing here needs editing, ever. The report's date range and the month
tabs are read off the deck itself.
"""
import subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "source-reports"
PY = sys.executable

STEPS = [
    ("Reading the PowerPoint report", "parse.py"),
    ("Folding in any single-month reports", "merge_months.py"),
    ("Reading the lead spreadsheet", "parse_leads.py"),
    ("Reading the keyword exports", "parse_keywords.py"),
    ("Building the dashboard", "build.py"),
]


def fail(*lines):
    print()
    for l in lines:
        print(l)
    print()
    sys.exit(1)


def ensure_deps():
    """Install the two libraries the parsers need, the first time only."""
    need = []
    try:
        import pptx  # noqa: F401
    except ImportError:
        need.append("python-pptx")
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        need.append("openpyxl")
    if not need:
        return
    print("First run - installing what's needed (about a minute) ...")
    cmd = [PY, "-m", "pip", "install", "--quiet"] + need
    if subprocess.run(cmd).returncode != 0:
        # Some Python installs refuse to write without this flag.
        subprocess.run(cmd + ["--break-system-packages"])
    try:
        import pptx, openpyxl  # noqa: F401
    except ImportError:
        fail("Couldn't install the two libraries this needs.",
             "Run this once in a terminal, then try again:",
             f"    {PY} -m pip install python-pptx openpyxl")
    print("Installed.\n")


def main():
    ensure_deps()
    if not SRC.is_dir():
        fail("Can't find the source-reports folder.",
             "Make sure you are running this from inside the dashboard folder.")

    decks = [p for p in SRC.glob("*.pptx") if not p.name.startswith("~$")]
    leads = [p for p in SRC.glob("*.xlsx") if not p.name.startswith("~$")]

    if not decks:
        fail("There is no PowerPoint report in the source-reports folder.",
             "Save the pulseMax report there (it ends in .pptx) and run this again.")
    if not leads:
        fail("There is no lead spreadsheet in the source-reports folder.",
             "Save the Meta lead export there (it ends in .xlsx) and run this again.")

    print("Found:")
    for p in sorted(decks) + sorted(leads):
        print(f"  {p.name}")
    print()

    for label, script in STEPS:
        print(f"{label} ...")
        r = subprocess.run([PY, str(ROOT / "scripts" / script)], cwd=ROOT)
        if r.returncode != 0:
            fail(f"Something went wrong while {label.lower()}.",
                 "The message just above says what.",
                 "If it isn't clear, send that message to Taylor.")

    out = ROOT / "index.html"
    size = out.stat().st_size / 1024
    print()
    print(f"Done. index.html rebuilt ({size:,.0f} KB).")
    print("Open it in your browser to check it, then upload it.")


if __name__ == "__main__":
    main()
