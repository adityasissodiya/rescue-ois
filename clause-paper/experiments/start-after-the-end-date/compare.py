"""Compares the logs in results/ with predicted.csv and predicted-reading.csv, and the previews of both releases with each other.
Usage: python3 compare.py        Writes results/observed.csv and results/previews.txt. Exit code 1 if an outcome differs from the prediction.
The partner tries to read the data in the third pair of runs only. The step was added after the first two pairs, with its own prediction.

The previews are compared twice. "Text": exactly as the connector's interface returns them, as the prediction says.
"Content": without three things of form, which are listed in previews.txt: the list of name spaces (@context), brackets around a list with
a single entry, and the technical part of the name of a helper (after "$$"), which changes with every start of the program."""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
here = Path(__file__).resolve().parent; releases = ("0.12.4", "0.13.0"); phases = {"transfer.process": "start of the delivery", "contract.negotiation": "negotiation", "policy.monitor": "while the delivery runs"}
predicted = {r["contract"]: r for r in csv.DictReader((here / "predicted.csv").open())}
reading = {r["contract"]: r for r in csv.DictReader((here / "predicted-reading.csv").open())}
seen, reads, reason, preview, runs = defaultdict(list), defaultdict(list), defaultdict(set), {}, defaultdict(list)
for v in releases:
    end = None
    for r in csv.DictReader((here / "results" / f"start-after-the-end-date-{v}.tsv").open(), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["event"] == "end date of the contracts": end = r["value"]; runs[end].append(v)        # one end date for each pair of runs
        if r["event"] == "outcome": seen[r["contract"], v].append(r["value"])
        if r["event"] == "reads the data": reads[r["contract"], v].append(r["value"].split(",")[0])
        if r["event"] in ("delivery", "running delivery") and " because: " in r["value"]:
            t = r["value"].split(" because: ", 1)[1]; reason[r["contract"], v].add(f"{r['side']}: " + ("; ".join(json.loads(t)["reason"]) if t.startswith("{") else t))
        if r["event"].startswith("complete preview for "): preview[end, r["contract"], r["event"].rsplit(" ", 1)[1], v] = json.loads(r["value"])
assert all(v == list(releases) for v in runs.values()), f"every end date needs one run of each release: {dict(runs)}"
def content(x, top=True):
    if isinstance(x, dict): return {k: content(y if isinstance(y, list) or k in ("@type", "isFiltered", "functionName") else [y], False) for k, y in x.items() if k != "@context"}
    if isinstance(x, list): return [content(y, False) for y in x]
    return x.split("$$")[0] if isinstance(x, str) else x
lines, bad = [f"{len(runs)} pairs of runs. In each pair both releases got the same contracts, with the same end date: {', '.join(runs)}", "", f"{'contract':20}{'preview for':26}{'text':12}content"], 0
for c in predicted:
    for phase, name in phases.items():
        pairs = [(preview[e, c, phase, releases[0]], preview[e, c, phase, releases[1]]) for e in runs]
        word = lambda same: "the same" if all(same) else "different" if not any(same) else "DIFFERS BETWEEN THE RUNS"
        lines.append(f"{c:20}{name:26}{word([a == b for a, b in pairs]):12}{word([content(a) == content(b) for a, b in pairs])}")
ends = list(runs); one = lambda e, v: preview[e, "control-2036", "transfer.process", v]
lines += ["", "What differs in form, although the content is the same (control-2036, start of the delivery):"]
for v in releases: p = one(ends[0], v); lines.append(f"  {v}: @context = {json.dumps(p['@context'])[:150]} | a single entry stands {'in a list' if isinstance(p['permissionSteps'], list) else 'without a list'} | helper = {' and then '.join(json.dumps(one(e, v)['preValidators']) for e in ends)}")
lines += ["", "The content of the preview of use-until-END for the start of the delivery, both releases:", json.dumps(content(preview[ends[-1], "use-until-END", "transfer.process", "0.13.0"]), indent=1)]
(here / "results" / "previews.txt").write_text("\n".join(lines) + "\n")
with (here / "results" / "observed.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["contract", "release", "predicted", "observed", "runs", "same", "predicted: partner reads the data", "observed: partner reads the data", "runs with this step", "same", "reasons"])
    for c, p in predicted.items():
        for v in releases:
            o = " / ".join(sorted(set(seen[c, v]))) or "no result"; ok = o == p[v] and len(seen[c, v]) == len(runs); d = " / ".join(sorted(set(reads[c, v]))) or "not tried"; ok2 = d == reading[c][v]; bad += (not ok) + (not ok2)
            w.writerow([c, v, p[v], o, len(seen[c, v]), "yes" if ok else "NO", reading[c][v], d, len(reads[c, v]), "yes" if ok2 else "NO", " | ".join(sorted(reason[c, v]))])
            print(f"{c:20}{v}  {'as predicted' if ok else 'DIFFERENT'} in {len(seen[c, v])} runs: {o}. Partner reads the data: {d} ({'as predicted' if ok2 else 'DIFFERENT'}, {len(reads[c, v])} run)"); [print(f"{'':28}{x[:300]}") for x in sorted(reason[c, v])]
print(); print("\n".join(lines[:16])); sys.exit(1 if bad else 0)
