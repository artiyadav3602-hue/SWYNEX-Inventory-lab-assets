"""SWYNEX Task 1 - build an asset register from practice-data.csv and run 3 validation tests."""
import csv
from collections import Counter

FIELDS = ["event_id", "asset", "service", "severity", "event_type", "decision"]
OUT_FIELDS = ["asset", "owner", "event_count", "services", "low", "medium", "high",
              "event_types", "allow", "deny", "review"]


def validate(rows):
    """Return a list of problems. An empty list means the input is accepted."""
    if not rows:
        return ["input has no records"]
    problems, seen = [], set()
    for line, row in enumerate(rows, start=2):
        for f in FIELDS:
            if not (row.get(f) or "").strip():
                problems.append(f"line {line}: missing {f}")
        eid = (row.get("event_id") or "").strip()
        if eid and eid in seen:
            problems.append(f"line {line}: duplicate event_id {eid}")
        seen.add(eid)
    return problems


def build_register(rows):
    register = []
    for asset in sorted({r["asset"] for r in rows}):
        group = [r for r in rows if r["asset"] == asset]
        sev = Counter(r["severity"] for r in group)
        dec = Counter(r["decision"] for r in group)
        register.append({
            "asset": asset,
            "owner": "Not supplied",
            "event_count": len(group),
            "services": "; ".join(sorted({r["service"] for r in group})),
            "low": sev["low"], "medium": sev["medium"], "high": sev["high"],
            "event_types": "; ".join(sorted({r["event_type"] for r in group})),
            "allow": dec["allow"], "deny": dec["deny"], "review": dec["review"],
        })
    return register


def write_csv(name, fields, rows):
    with open(name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    with open("practice-data.csv", newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))

    log = [f"Records read: {len(rows)}"]
    problems = validate(rows)
    if problems:
        print("\n".join(problems))
        raise SystemExit("Input rejected. Register not created.")

    register = build_register(rows)
    write_csv("asset-register.csv", OUT_FIELDS, register)
    total = sum(a["event_count"] for a in register)

    # Test inputs are copies; the original file is never changed.
    missing = [dict(r) for r in rows]
    missing[0]["asset"] = ""
    duplicate = [dict(r) for r in rows] + [dict(rows[0])]

    tests = [
        ("T01", "Normal input", "No problems; register total equals records read",
         f"{len(problems)} problems; total {total} of {len(rows)}", total == len(rows)),
    ]
    for tid, case, expected, data, word in [
        ("T02", "Missing or empty input", "Rejected with 'missing asset'", missing, "missing asset"),
        ("T03", "Constraint violation", "Rejected with 'duplicate event_id'", duplicate, "duplicate event_id"),
    ]:
        found = validate(data)
        tests.append((tid, case, expected, "; ".join(found) or "accepted",
                      any(word in p for p in found)))

    results = [{"test_id": t, "test_case": c, "expected": e, "observed": o,
                "pass_fail": "PASS" if ok else "FAIL", "evidence": "validation-log.txt"}
               for t, c, e, o, ok in tests]
    write_csv("validation-results.csv", list(results[0]), results)

    log += [f"{r['test_id']} {r['pass_fail']}: {r['observed']}" for r in results]
    log += [f"{a['asset']}: {a['event_count']} events" for a in register]
    text = "\n".join(log) + "\n"
    with open("validation-log.txt", "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
