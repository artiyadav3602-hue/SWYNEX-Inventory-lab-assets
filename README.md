# Task 2: Analyze supplied network logs

Simulated practice lab audit. All data is fictional.

## Workflow (original to output)
`practice-data(1).csv` (never edited) -> `analyze_logs.py` -> `output/`
- `log_analysis.csv`: each alert, grouped by asset, with classification and reason
- `asset_summary.csv`: counts per asset
- `validation_results.csv`: three test cases

## Setup and run
Python 3.8 or later, no extra packages. Put both files in one folder:

    py analyze_logs.py "practice-data (1).csv"

## Rules (first match wins)
1. Missing field, duplicate event_id, or unknown severity/decision: Invalid record
2. deny: Confirmed (denied)
3. review: Needs review
4. allow on an access-denied event: Needs review (conflicting)
5. allow with high severity: Needs review
6. allow with low or medium severity: Likely false positive

## Results (24 records)
| Asset | Total | Likely false positive | Denied | Needs review |
|---|---|---|---|---|
| LAB-01 | 8 | 0 | 2 | 6 |
| LAB-02 | 10 | 2 | 1 | 7 |
| LAB-03 | 6 | 1 | 2 | 3 |

## Validation
T01 normal input, T02 missing asset, T03 unknown severity. These use synthetic records
defined in the script. Expected, observed and evidence are in `output/validation_results.csv`.

## Assumptions and limitations
- The data has no ground-truth label, so "likely false positive" is a rule-based judgement, not proof.
- There are no timestamps or IP addresses, so repeated or correlated activity cannot be checked.
- "Denied" means the event was blocked, not that an attack was proven.
