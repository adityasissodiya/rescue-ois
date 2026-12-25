#!/usr/bin/env python3
"""What did each company learn, in the words of the software?

    python3 what_each_side_was_told.py results/clause-lifecycle-0.13.0.tsv [A B C D]

For each contract: the states that each side went through, every reason that was given, and what the provider's connector had
announced before. Also checks two things that would change the meaning of a result: does every run tell the same story, and
does the signed contract hold the same clauses as the offer? Reads the log of ClauseLifecycleEndToEndTest, changes nothing.
"""
import csv, re, sys

no_dates = lambda words: tuple(re.sub(r"\d{4}-\d\d-\d\dT[\d:.]+Z", "<date>", w) for w in words)   # contract D gets a new end date in every run

def main(path, wanted):
    runs = {}
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE): runs.setdefault(r["contract"], {}).setdefault(r["run"], []).append(r)
    for contract in wanted or runs:
        if contract not in runs: print(f"=== {contract}: not in this log\n"); continue
        stories = {}
        for run, rows in runs[contract].items():
            story = []
            for side in ("provider", "consumer"):
                steps = [(r["event"], *(r["value"].split(" because: ", 1) + [""])[:2]) for r in rows if r["side"] == side and r["event"] in ("offer", "negotiation", "delivery", "running delivery")]
                story.append((side, tuple(dict.fromkeys(f"{state}" for _, state, _ in steps)), tuple(dict.fromkeys(why for *_, why in steps if why))))
            stories.setdefault((next((r["value"] for r in rows if r["event"] == "outcome"), "no outcome"), no_dates(story[0][2]), no_dates(story[1][2])), []).append((run, rows, story))
        print(f"=== {contract}: {' / '.join(k[0] for k in stories)}   ({sum(map(len, stories.values()))} runs, {'all with the same outcome and, apart from dates, the same words' if len(stories) == 1 else 'NOT all the same'})")
        run, rows, story = list(stories.values())[-1][-1]
        said = {(r["side"], r["event"]): r["value"] for r in rows}
        offer = said.get(("provider", "clauses of the offer"), ""); signed = {s: said.get((s, "clauses of the signed contract")) for s in ("provider", "consumer")}
        print(f"  clauses of the offer: {offer or '-'}")
        if any(signed.values()): print("  clauses of the signed contract: " + ("the same on both sides" if all(sorted(v.split("; ")) == sorted(offer.split("; ")) for v in signed.values()) else f"NOT the same: {signed}"))
        for phase in ("contract.negotiation", "transfer.process", "policy.monitor"):
            if ("provider", f"announced for {phase}") in said: print(f"  announced for {phase}: " + said["provider", f"announced for {phase}"])
        for side, states, why in story: print(f"  the {'partner' if side == 'consumer' else side:<8} went through: {' > '.join(states) or 'nothing recorded'}\n{'':19}was told: {' | '.join(why) or 'no reason'}")
        print()

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
