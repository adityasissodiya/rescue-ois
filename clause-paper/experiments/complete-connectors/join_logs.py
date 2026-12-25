#!/usr/bin/env python3
"""Joins the logs of runs that went side by side into one, and makes a version that may be shared.

    python3 join_logs.py 0.13.0 <clause-lifecycle.tsv> <clause-lifecycle.tsv> ...

Writes private/clause-lifecycle-<release>.tsv (every line, unchanged) and results/clause-lifecycle-<release>.tsv (to share).
The two differ only for the five official examples 1.a to 2.b. Their contracts are made from a guidance that is protected by
copyright. So the shared version keeps what happened to them (states and outcome) and leaves out the lines and the reasons
that repeat their clauses. No line of any other contract is changed. Stops if two logs use the same run number.
"""
import pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
OFFICIAL = {"1.a", "1.b.i", "1.b.ii", "2.a", "2.b"}
KEEP = {"negotiation", "delivery", "running delivery", "outcome", "watched for"}

def main(release, logs):
    head, whole, runs = None, [], {}
    for log in logs:
        first, *rows = open(log, encoding="utf-8").read().splitlines()
        if head not in (None, first): sys.exit(f"{log} has other columns")
        head = first
        for row in rows:
            if runs.setdefault(row.split("\t")[0], log) != log: sys.exit(f"the run number {row.split(chr(9))[0]} is in two logs, so their lines would mix")
        whole += rows
    shared, dropped, shortened = [], 0, 0
    for row in whole:
        run, time, contract, side, event, value = row.split("\t", 5)
        if contract in OFFICIAL:
            if event not in KEEP: dropped += 1; continue
            if " because: " in value: value = value.split(" because: ", 1)[0] + " because: (left out here, it repeats clauses of the protected example)"; shortened += 1
        shared.append("\t".join((run, time, contract, side, event, value)))
    for folder, rows in (("private", whole), ("results", shared)):
        path = HERE / folder / f"clause-lifecycle-{release}.tsv"; path.parent.mkdir(exist_ok=True); path.write_text("\n".join([head, *rows]) + "\n", encoding="utf-8")
        print(f"{folder}/{path.name}: {len(rows)} lines from {len(runs)} runs")
    print(f"official examples: {dropped} lines left out of the shared version, {shortened} reasons shortened")

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
