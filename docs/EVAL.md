# How eta-csv was checked

Date order is ordinary calendar comparison on `YYYY-MM-DD` values.

- `examples/sail-clean.csv` has a future sailing and a completed sailing whose ATA equals the ETA. With `--today 2026-12-01`, CI requires a clean report.
- `examples/sail.csv` has an ETA before ETD, an ATA before ETD, an ATA eight days after ETA, an ETA already in the past with no ATA, and a bad ETD. The unit tests require those codes, and CI diffs the full output against `--today 2026-12-01`.
- A value such as `2026-12-01T08:00:00` is accepted as 2026-12-01.

This is not a test against a live booking system.
