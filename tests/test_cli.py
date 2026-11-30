import json
from pathlib import Path
from eta_csv.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    assert main([str(EX / "sail-clean.csv"), "--today", "2026-12-01"]) == 0


def test_messy(capsys):
    # errors present so exit 1 even without --strict
    assert main([str(EX / "sail.csv"), "--today", "2026-12-01", "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["summary"]["errors"] >= 1


def test_missing():
    assert main(["/no/sail.csv"]) == 2
