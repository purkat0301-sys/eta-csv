"""Command line for eta-csv."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

from . import __version__
from .check import audit


def _today(s: str) -> date:
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"not YYYY-MM-DD: {s!r}") from e


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="eta-csv",
        description="Check that ETD, ETA and arrival dates on a shipment CSV are in a consistent order.",
    )
    p.add_argument("--version", action="version", version=f"eta-csv {__version__}")
    p.add_argument("file")
    p.add_argument("--today", type=_today, help="comparison date for a passed ETA (default: system date). Use this in CI.")
    p.add_argument("--late-days", type=int, default=0, help="ATA this many days after ETA is still on time (default 0)")
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        findings, summary = audit(Path(a.file), today=a.today, late_days=a.late_days)
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"{summary['rows']} row(s): {summary['errors']} error(s), {summary['warnings']} warning(s)")
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
