"""Check that ETD, ETA and arrival dates on a shipment CSV are in a consistent order."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

ALIASES = {
    "id": ("shipment", "shipment_id", "booking", "bl", "container", "id"),
    "etd": ("etd", "ship_date", "departure", "departed", "sailed", "atd"),
    "eta": ("eta", "arrive_date", "arrival_eta"),
    "ata": ("ata", "arrival", "arrived", "actual_arrival"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    shipment: str
    message: str

    def line(self) -> str:
        who = self.shipment or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None = None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(explicit.lower().replace(" ", "_"))
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def parse_date(raw: str) -> date:
    text = raw.strip()
    if "T" in text:
        text = text.split("T", 1)[0]
    if " " in text:
        text = text.split(" ", 1)[0]
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"not YYYY-MM-DD: {raw!r}") from None


def audit(
    path: Path,
    *,
    today: date | None = None,
    late_days: int = 0,
) -> tuple[list[Finding], dict]:
    if late_days < 0:
        raise ValueError("late-days must be zero or positive")
    if today is None:
        today = date.today()
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_id = _col(headers, ALIASES["id"])
        c_etd = _col(headers, ALIASES["etd"])
        c_eta = _col(headers, ALIASES["eta"])
        c_ata = _col(headers, ALIASES["ata"])
        if c_etd is None or c_eta is None:
            raise ValueError(f"{path}: need etd and eta columns")
        findings: list[Finding] = []
        rows = 0
        for i, rec in enumerate(reader, start=1):
            rows += 1
            sid = ((rec.get(c_id) or "").strip() if c_id else "") or f"row {i}"
            raw_etd = (rec.get(c_etd) or "").strip()
            raw_eta = (rec.get(c_eta) or "").strip()
            raw_ata = (rec.get(c_ata) or "").strip() if c_ata else ""
            etd = eta = ata = None
            if raw_etd == "":
                findings.append(Finding("error", "missing-etd", sid, f"row {i}: ETD is empty"))
            else:
                try:
                    etd = parse_date(raw_etd)
                except ValueError as e:
                    findings.append(Finding("error", "bad-date", sid, f"row {i}: ETD {e}"))
            if raw_eta == "":
                findings.append(Finding("error", "missing-eta", sid, f"row {i}: ETA is empty"))
            else:
                try:
                    eta = parse_date(raw_eta)
                except ValueError as e:
                    findings.append(Finding("error", "bad-date", sid, f"row {i}: ETA {e}"))
            if c_ata and raw_ata:
                try:
                    ata = parse_date(raw_ata)
                except ValueError as e:
                    findings.append(Finding("error", "bad-date", sid, f"row {i}: ATA {e}"))
                    ata = None
            if etd and eta and eta < etd:
                findings.append(Finding("error", "eta-before-etd", sid, f"row {i}: ETA {eta.isoformat()} is before ETD {etd.isoformat()}"))
            if etd and ata and ata < etd:
                findings.append(Finding("error", "ata-before-etd", sid, f"row {i}: ATA {ata.isoformat()} is before ETD {etd.isoformat()}"))
            if eta and ata:
                limit = eta + timedelta(days=late_days)
                if ata > limit:
                    findings.append(
                        Finding(
                            "warning",
                            "late-arrival",
                            sid,
                            f"row {i}: ATA {ata.isoformat()} is after ETA {eta.isoformat()}",
                        )
                    )
            elif eta and not raw_ata and eta < today:
                findings.append(
                    Finding(
                        "warning",
                        "eta-passed",
                        sid,
                        f"row {i}: ETA {eta.isoformat()} is before {today.isoformat()} and ATA is empty",
                    )
                )
        summary = {
            "rows": rows,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
