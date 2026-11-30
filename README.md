> **Need to see whether an ETA is still after the ETD, or an arrival date has slipped, before you update the customer? Start here.**
> eta-csv reads ETD, ETA and optional ATA columns, and flags dates that are out of order, unparseable, or an ETA that has already passed with no arrival. Dates are `YYYY-MM-DD`.

<div align="center">

# eta-csv

**Are the ETD, ETA and arrival dates on this shipment file still in a consistent order?**

[![CI](https://github.com/purkat0301-sys/eta-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/eta-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="eta-csv reporting an ETA before ETD, an arrival before ETD, a late arrival and a passed ETA with no ATA" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A booking extract can still carry an ETA that is earlier than the departure, or an arrival that nobody updated after the window passed. eta-csv is a local check on that CSV, with a fixed `--today` so CI does not depend on the clock.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/eta-csv

eta-csv sailings.csv
eta-csv sailings.csv --today 2026-12-01 --late-days 0
```

Default columns (with aliases): `etd` / `ship_date` / `departure`, `eta`, optional `ata` / `arrival`, optional `shipment` / `booking` / `container`. Dates must be `YYYY-MM-DD` (a time suffix is ignored).

## What it checks

| Code | Meaning |
|---|---|
| `eta-before-etd` | ETA is earlier than ETD |
| `ata-before-etd` | ATA is earlier than ETD |
| `late-arrival` | Warning: ATA is after ETA plus `--late-days` (default 0) |
| `eta-passed` | Warning: ETA is before `--today` (or the system date) and ATA is empty |
| `missing-etd`, `missing-eta`, `bad-date` | A required date is empty or not `YYYY-MM-DD` |

An early arrival (ATA on or before ETA, and still on or after ETD) is clean.

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/eta-csv
- run: eta-csv sailings.csv --today 2026-12-01
```

## Limitations

- Only `YYYY-MM-DD` dates are accepted in 0.1.0 (a time suffix is ignored). Time zones are not applied.
- "Late" is a window you choose, not a carrier liability rule.
- Tested on made-up files, not on a live booking extract.

## Compared with other options

[lot-csv](https://github.com/purkat0301-sys/lot-csv) checks expiry dates on a packing list. eta-csv checks the order of sailing dates. A GitHub search on 2026-12-01 found no dedicated ETD/ETA/ATA CSV linter. Related: [pack-csv](https://github.com/purkat0301-sys/pack-csv), [unlocode-check](https://github.com/purkat0301-sys/unlocode-check).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
