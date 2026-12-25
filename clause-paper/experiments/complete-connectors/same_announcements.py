#!/usr/bin/env python3
"""Does a complete connector announce the same checks as the engine-only test?

    python3 same_announcements.py 0.13.0 results/clause-lifecycle-0.13.0.tsv

For every clause of every contract in the log and for three phases: "checked by <function>" or "left out". Compares this with
../engine-only/results/announced-or-real.csv. The phase in which an offer is listed is not in the log, so it is not compared.
Also shows for how many of the announced checks the engine-only test had found that the answer never changes.
"""
import csv, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
PHASE = {"announced for contract.negotiation": "negotiation", "announced for transfer.process": "delivery starts", "announced for policy.monitor": "delivery runs"}

def main(release, log):
    engine = {(r["rule"], r["clause"], r["phase"]): r for r in csv.DictReader(open(HERE.parent / "engine-only/results/announced-or-real.csv", encoding="utf-8")) if r["release"] == release}
    seen, different, unknown = {}, [], []
    for r in csv.DictReader(open(log, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["event"] not in PHASE: continue
        for entry in filter(None, r["value"].split("; ")):
            rule, clause, said = re.fullmatch(r"(\w+) (\S+) = (.*)", entry).groups()
            seen.setdefault((rule, clause, PHASE[r["event"]]), set()).add(said)
    for key, said in sorted(seen.items()):
        e = engine.get(key) or engine.get((key[0], key[1].split(".")[-1], key[2]))
        if not e: unknown.append(key); continue
        expected = "left out" if e["announced"] == "left out" else "checked by " + e["by"]
        if said != {expected}: different.append((key, sorted(said), expected))
    checks = [k for k, s in seen.items() if any(x.startswith("checked by") for x in s)]
    never = [k for k in checks if k in engine and engine[k]["real"].startswith("always")]
    print(f"{release}: {len(seen)} pairs of clause and phase seen on the complete connector, {len(seen) - len(different) - len(unknown)} announced as in the engine-only test, {len(different)} differently, {len(unknown)} not in that test")
    for d in different: print("  different:", *d)
    for u in unknown: print("  not in the engine-only test:", u)
    print(f"{len(checks)} of them announced as checks. By the engine-only test the answer of {len(never)} never changes")
    for phase in PHASE.values(): print(f"  {phase}: {sum(k[2] == phase for k in checks)} announced, {sum(k[2] == phase for k in never)} never change")
    sys.exit(1 if different or unknown else 0)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
