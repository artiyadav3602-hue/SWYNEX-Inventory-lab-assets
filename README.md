# SWYNEX Task 1: Inventory Lab Assets

Simulated, authorized practice lab audit. All data is fictional.

## Workflow
`practice-data.csv` (original, unchanged) -> `make_register.py` -> `asset-register.csv`

## How to run
Put `practice-data.csv` in the same folder and run `python make_register.py` (Python 3, no extra packages).

## Files
- `practice-data.csv`, `data-dictionary.csv`: supplied inputs
- `asset-register.csv`: one row per asset
- `validation-results.csv`, `validation-log.txt`: test evidence

## Assumptions and decisions
- Each input row is one event, not one asset, so rows are grouped by `asset`.
- `event_id` must be unique and no field may be empty.
- Missing values are never filled in; bad input is rejected.

## Limitations
- The supplied data has no owner field, so owner is recorded as `Not supplied`.
- No asset type, IP address or location is available.
- Severity and decision counts describe fictional events only; they are not a risk assessment.
