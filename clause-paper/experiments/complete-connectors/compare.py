#!/usr/bin/env python3
"""Puts what happened on two complete connectors next to what the engine-only test had predicted.

    python3 compare.py 0.13.0 results/clause-lifecycle-0.13.0.tsv

Reads predicted.csv and the log of ClauseLifecycleEndToEndTest, prints a table and writes results/observed-<release>.csv.
"""
import csv, pathlib, sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent

def main(release, log):
    predicted = {r["contract"]: r for r in csv.DictReader(open(HERE / "predicted.csv", encoding="utf-8"))}
    head, *rows = [l.rstrip("\n").split("\t") for l in open(log, encoding="utf-8")]
    seen = defaultdict(lambda: defaultdict(list))
    for r in (dict(zip(head, row)) for row in rows): seen[r["contract"]][r["run"]].append(r)
    out = []
    for contract, p in predicted.items():
        if contract not in seen: continue
        runs = [[e for e in events if e["event"] == "outcome"] for events in seen[contract].values()]
        outcomes = sorted({e[-1]["value"] if e else "no outcome in the log" for e in runs}); last = list(seen[contract].values())[-1]
        why = lambda side: next((e["value"].split(" because: ", 1)[1] for e in reversed(last) if e["side"] == side and " because: " in e["value"]), "")
        out.append({"contract": contract, "text": p["text"], "predicted": p[release], "observed": " / ".join(outcomes), "same": "yes" if outcomes == [p[release]] else "NO", "runs": len(runs),
                    "reason at the provider": why("provider"), "reason at the partner": why("consumer")})
    if not out: sys.exit("no contract of predicted.csv is in this log")
    path = HERE / "results" / f"observed-{release}.csv"; path.parent.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    for o in out: print(f"{o['contract']:>3}  {o['same']:<3}  predicted: {o['predicted']:<43}  observed: {o['observed']:<43}  {o['text']}")
    print(f"\n{sum(o['same'] == 'yes' for o in out)} of {len(out)} contracts as predicted, {len(predicted) - len(out)} not in this log. Written: results/{path.name}")

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("0.13.0", "0.12.4"): sys.exit(__doc__)
    main(*sys.argv[1:])
