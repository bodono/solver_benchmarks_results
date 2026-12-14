#!/usr/bin/env python3
"""The list-tables of the SCS documentation's benchmarks page, one file per table (standard library only).

Usage: python3 -I -B tools/rst_tables.py PAGE     (prints each table's file name, caption and size)

tools/build_folder.py writes tables/docs/<name>.rst from the page (docs/src/benchmarks/index.rst of cvxgrp/scs) with
tables_by_name(); tools/check_folder.py extracts the tables again, from the page and from fill.py's output, and
compares them with the folder's files.

A table is a `.. list-table::` directive that starts a line, with everything after it up to the first non-empty line
that is not indented; blank lines at its end are not part of it. Its text is kept byte for byte (trailing spaces
included) and written with one newline at the end. The caption, the directive's argument, gives the file name
(name_of()).
"""
import re
import sys
from pathlib import Path

DIRECTIVE = ".. list-table::"
# caption -> file name: (how the caption is matched, the text, the file)
CAPTIONS = [("prefix", "Solvers", "solvers.rst"),
            ("prefix", "QP:", "qp.rst"),
            ("prefix", "LP:", "lp.rst"),
            ("prefix", "Mittelmann LP set", "mittelmann.rst"),
            ("prefix", "Netlib infeasible LPs", "infeas.rst"),
            ("prefix", "SDPLIB infeasible SDPs", "infsdp.rst"),
            # fill.py's drafts (docs_tables/ in the release archive) caption these two tables as before the page's edit
            ("prefix", "Infeasibility detection, Netlib", "infeas.rst"),
            ("prefix", "Infeasibility detection, SDPLIB", "infsdp.rst"),
            ("prefix", "SDP:", "sdp.rst"),
            ("suffix", "at the 1e-4 and 1e-5 targets", "sens.rst")]
FILES = list(dict.fromkeys(f for _, _, f in CAPTIONS))
DATA_FILES = [f for f in FILES if f != "solvers.rst"]    # filled by fill.py; the solver table was edited by hand


def numbers(block):
    """The numbers of a list-table's rows (its caption line left out), in order: fill.py --check-numbers' pattern."""
    return re.findall(r"(?<![\w.])\d+(?:[.,]\d+)*(?![\w])", block.split("\n", 1)[1])


def list_tables(text):
    """[(caption, block text)] of every list-table of text, in page order. The block runs from the directive's line
    to the last non-empty line before the first non-empty line that is not indented; it ends with one newline."""
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.startswith(DIRECTIVE):
            if DIRECTIVE in line:
                raise ValueError(f"line {i + 1}: a list-table that does not start its line")
            i += 1
            continue
        j = i + 1
        while j < len(lines) and (lines[j].strip() == "" or lines[j][0] in " \t"):
            j += 1
        k = j
        while k > i + 1 and lines[k - 1].strip() == "":
            k -= 1
        out.append((line[len(DIRECTIVE):].strip(), "\n".join(lines[i:k]) + "\n"))
        i = j
    return out


def name_of(caption):
    """The file name of a table with this caption, or None if the caption is none of the page's tables."""
    hits = [f for how, t, f in CAPTIONS if (caption.startswith(t) if how == "prefix" else caption.endswith(t))]
    return hits[0] if len(hits) == 1 else None


def tables_by_name(text):
    """{file name: block text} of the page's list-tables. Raises ValueError unless every table has a known caption,
    no file name is given twice, and every file name of FILES is there."""
    found = {}
    for caption, block in list_tables(text):
        name = name_of(caption)
        if name is None:
            raise ValueError(f"a list-table with an unknown caption: {caption[:80]!r}")
        if name in found:
            raise ValueError(f"two list-tables for {name}")
        found[name] = block
    missing = [f for f in FILES if f not in found]
    if missing:
        raise ValueError(f"no list-table for {', '.join(missing)}")
    return found


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    for caption, block in list_tables(Path(sys.argv[1]).read_text(encoding="utf-8")):
        print(f"{name_of(caption) or '?'}\t{len(block.splitlines())} lines\t{caption[:70]}")


if __name__ == "__main__":
    main()
