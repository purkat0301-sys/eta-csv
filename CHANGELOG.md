# Changelog

## 0.1.0 - 2026-12-01

- Check that ETD, ETA and optional ATA dates on a shipment CSV are in a consistent order.
- `--today` for a passed ETA with no arrival (use this in CI). `--late-days` for how late an ATA may be. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
