"""Task 2: group sample alerts by asset and identify likely false positives.
Usage: python analyze_logs.py practice-data.csv
"""
import csv
import sys
from collections import Counter
from pathlib import Path

FIELDS = ["event_id", "asset", "service", "severity", "event_type", "decision"]
LABELS = ["Likely false positive", "Confirmed (denied)", "Needs review", "Invalid record"]


def classify(row, seen):
    """Return (label, reason) for one record. First matching rule wins."""
    v = {f: (row.get(f) or "").strip() for f in FIELDS}
    missing = [f for f in FIELDS if not v[f]]
    if missing:
        return "Invalid record", "Missing: " + ", ".join(missing)
    if v["event_id"] in seen:
        return "Invalid record", "Duplicate event_id"
    seen.add(v["event_id"])
    sev, dec, kind = v["severity"].lower(), v["decision"].lower(), v["event_type"].lower()
    if sev not in ("low", "medium", "high"):
        return "Invalid record", "Unknown severity: " + sev
    if dec not in ("allow", "deny", "review"):
        return "Invalid record", "Unknown decision: " + dec
    if dec == "deny":
        return "Confirmed (denied)", "Event was denied"
    if dec == "review":
        return "Needs review", "Decision is still pending"
    if kind.startswith("access_de"):
        return "Needs review", "Conflict: access-denied event marked allow"
    if sev == "high":
        return "Needs review", "High severity is not dismissed automatically"
    return "Likely false positive", "Allowed, " + sev + " severity"


def analyze(rows):
    seen, out = set(), []
    for row in rows:
        label, reason = classify(row, seen)
        out.append({**{f: row.get(f, "") for f in FIELDS}, "classification": label, "reason": reason})
    return sorted(out, key=lambda r: (r["asset"] or "", r["event_id"] or ""))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def validate():
    """Three validation cases on SYNTHETIC records (not part of the supplied data)."""
    base = dict(zip(FIELDS, ["SYN-1", "LAB-99", "Repair", "low", "login", "allow"]))
    cases = [
        ("T01", "Normal input", [base], "Likely false positive"),
        ("T02", "Missing or empty input", [{**base, "asset": ""}], "Invalid record"),
        ("T03", "Constraint violation", [{**base, "severity": "critical"}], "Invalid record"),
    ]
    results = []
    for tid, name, rows, expected in cases:
        got = analyze(rows)[0]
        results.append({"test_id": tid, "test_case": name, "expected": expected,
                        "observed": got["classification"],
                        "pass_fail": "PASS" if got["classification"] == expected else "FAIL",
                        "evidence": f"synthetic input {rows[0]} -> {got['reason']}"})
    return results


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python analyze_logs.py <csv file>")
    with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        absent = [x for x in FIELDS if x not in (reader.fieldnames or [])]
        if absent:
            sys.exit("Missing columns: " + ", ".join(absent))
        rows = list(reader)
    if not rows:
        sys.exit("Input file has no records.")

    results = analyze(rows)
    out = Path("output")
    out.mkdir(exist_ok=True)
    write_csv(out / "log_analysis.csv", results, FIELDS + ["classification", "reason"])

    summary = []
    for asset in sorted({r["asset"] for r in results}):
        counts = Counter(r["classification"] for r in results if r["asset"] == asset)
        summary.append({"asset": asset, "total": sum(counts.values()),
                        **{label: counts[label] for label in LABELS}})
    write_csv(out / "asset_summary.csv", summary, ["asset", "total"] + LABELS)

    tests = validate()
    write_csv(out / "validation_results.csv", tests, list(tests[0]))

    print(f"Records analysed: {len(results)}")
    for s in summary:
        print(s)
    for t in tests:
        print(t["test_id"], t["pass_fail"], "-", t["observed"])


if __name__ == "__main__":
    main()
