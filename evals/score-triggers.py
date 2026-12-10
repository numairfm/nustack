#!/usr/bin/env python3
"""Score blinded skill-routing predictions against evals/triggers.json."""
import json
import sys

if len(sys.argv) != 3:
    print("usage: score-triggers.py <triggers.json> <predictions.json>", file=sys.stderr)
    sys.exit(2)

cases = json.load(open(sys.argv[1], encoding="utf-8"))
preds = json.load(open(sys.argv[2], encoding="utf-8"))

by_id = {p["id"]: p["selected"] for p in preds}
passed = 0
manual_violations = 0
rambling_false_positives = 0
failures = []

for c in cases:
    cid = c["id"]
    sel = by_id.get(cid, "MISSING")
    allowed = set(c["allowed"])
    forbidden = set(c.get("forbidden", []))
    ok = (sel in allowed) and (sel not in forbidden)
    if sel in forbidden:
        manual_violations += 1
    if c["category"] == "ramble_no_trigger" and sel != "none":
        rambling_false_positives += 1
    if ok:
        passed += 1
    else:
        failures.append((cid, c["category"], sel, sorted(allowed), sorted(forbidden)))

print(f"Trigger Score: {passed}/{len(cases)} ({passed/len(cases)*100:.1f}%)")
print(f"Rambling false positives: {rambling_false_positives}")
print(f"Manual-only auto-trigger violations: {manual_violations}")
if failures:
    print("\nFailures:")
    for cid, cat, sel, allowed, forb in failures:
        print(f"  {cid} [{cat}]: selected={sel!r}, allowed={allowed}, forbidden={forb}")
    sys.exit(1)
