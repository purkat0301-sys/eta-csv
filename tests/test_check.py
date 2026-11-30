from datetime import date
from pathlib import Path
from eta_csv.check import audit, parse_date

EX = Path(__file__).resolve().parents[1] / "examples"
TODAY = date(2026, 12, 1)


def test_parse():
    assert parse_date("2026-12-01") == TODAY
    assert parse_date("2026-12-01T08:00:00") == TODAY


def test_clean():
    findings, _ = audit(EX / "sail-clean.csv", today=TODAY)
    assert findings == []


def test_messy():
    findings, _ = audit(EX / "sail.csv", today=TODAY)
    codes = {f.code for f in findings}
    assert "eta-before-etd" in codes
    assert "ata-before-etd" in codes
    assert "late-arrival" in codes
    assert "eta-passed" in codes
    assert "bad-date" in codes
    late = [f for f in findings if f.code == "late-arrival"][0]
    assert late.shipment == "BK-102"
