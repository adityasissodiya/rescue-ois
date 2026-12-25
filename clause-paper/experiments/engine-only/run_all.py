#!/usr/bin/env python3
"""Asks the policy engine and the clause checks of the connector, without the rest of the connector. Takes a few seconds.

    python3 run_all.py                     runs everything and compares it with the saved files in results/
    python3 run_all.py --write             runs everything and writes the files in results/ again
    python3 run_all.py --contract X.json   shows the clause record for a contract of your own, for both releases

Needs Java 17 or newer and Python 3.9 or newer, nothing else.
"""
import csv, io, json, os, pathlib, subprocess, sys, tempfile
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
RESULTS, CASES, CONTRACTS = HERE / "results", HERE / "input/cases.tsv", HERE.parent / "complete-connectors/clause-contracts.json"
RELEASES = ("0.13.0", "0.12.4")
PHASES = {"catalog": "offer is listed", "contract.negotiation": "negotiation", "transfer.process": "delivery starts", "policy.monitor": "delivery runs"}
SOON = "2026-01-02T00:00:30Z"      # these tests sign on 1 January 2026 and look at midnight on 2 January, 30 seconds before this date

def java(release, program, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
    r = subprocess.run(["java", "-Dstdout.encoding=UTF-8", "-cp", str(HERE / f"engine-{release}.jar"), program, *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=env)
    if r.returncode: sys.exit(f"{program} {args} failed on {release}:\n{r.stderr[-1500:]}")
    return r.stdout

def table(text):
    head, *rows = [line.split("\t") for line in text.splitlines()]
    return [dict(zip(head, row)) for row in rows]

def clauses(contract):
    """One line per clause of a contract in the usual web format: rule, clause, operator, value."""
    def walk(x):
        if isinstance(x, dict):
            if "leftOperand" in x: yield x
            for v in x.values(): yield from walk(v)
        elif isinstance(x, list):
            for v in x: yield from walk(v)
    for rule in ("permission", "prohibition", "obligation"):
        for c in walk(contract.get(rule, [])):
            v = c["rightOperand"]
            yield rule, c["leftOperand"].split("/")[-1], c["operator"], "|".join(map(str, v)) if isinstance(v, list) else str(v).replace("NOW+30s", SOON)

def lines(name, contract): return ["\t".join((name, *c)) + "\n" for c in clauses(contract)]

def outcome(name, r):
    if r["creation"] != "ALLOWED": return "the offer cannot be created"
    if r["contract.negotiation"] == "REFUSED": return "refused in the negotiation"
    if r["transfer.process"] == "REFUSED": return "agreed, never starts"
    if r["policy.monitor"] == "REFUSED" or (name == "D" and r["policy.monitor in 2040"] == "REFUSED"): return "agreed, started, then ended by the monitor"
    return "agreed, keeps running"

def everything(tmp):
    files, single = {}, {}
    # 1. every clause alone, in 4 phases and 8 situations: 2 partners, 2 dates, 2 values
    for release in RELEASES:
        answers = table(java(release, "ReleaseCheck", "clauses", CASES)); files[f"answers-{release}.csv"] = answers
        for a in answers: single.setdefault((release, a["rule"], a["clause"], a["phase"]), {})[a["partner"], a["date"], a["value"]] = a["answer"]
    # 2. what the connector announces beforehand (its "evaluation plan"), next to what it really does
    both = []
    for release in RELEASES:
        for p in table(java(release, "PreviewAndContracts", "plan", CASES)):
            s = single[release, p["rule"], p["clause"], p["phase"]]
            differs = lambda i: any(s[k] != s[tuple(o if j == i else k[j] for j in range(3))] for k in s for o in {q[i] for q in s})
            looks = [w for i, w in enumerate(("partner", "date", "value")) if differs(i)]
            real = "left out" if p["really left out"] == "true" else "looks at " + " and ".join(looks) if looks else "always yes" if set(s.values()) == {"ACCEPTED"} else "crashes" if "CRASHED" in s.values() else "always no"
            both.append({"release": release, "rule": p["rule"], "clause": p["clause"], "phase": PHASES[p["phase"]], "announced": "left out" if p["plan: left out"] == "true" else "will be checked",
                         "by": "" if p["plan: check named"] == "null" else p["plan: check named"], "real": real, "reason given": p["plan: reasons"]})
    files["announced-or-real.csv"] = both
    files["summary.csv"] = []
    for release in RELEASES:
        for phase in [*PHASES.values(), "all phases"]:
            r = [b for b in both if b["release"] == release and phase in (b["phase"], "all phases")]; a = [b for b in r if b["announced"] == "will be checked"]
            files["summary.csv"].append({"release": release, "phase": phase, "clause forms": len(r), "announced as checked": len(a), "of these: look at partner or date": sum(b["real"].startswith("looks") for b in a),
                                         "always yes": sum(b["real"] == "always yes" for b in a), "always no": sum(b["real"] == "always no" for b in a),
                                         "announced as left out": len(r) - len(a), "of these: refuse all the same": sum(b["announced"] == "left out" and b["real"] != "left out" for b in r)})
    # 3. the same clause in both maintained releases
    new, old = ({(b["rule"], b["clause"], b["phase"]): b["real"] for b in both if b["release"] == r} for r in RELEASES)
    name = {v: k for k, v in PHASES.items()}; other = lambda k: single["0.13.0", k[0], k[1], name[k[2]]] != single["0.12.4", k[0], k[1], name[k[2]]]
    files["changed-between-releases.csv"] = [{"rule": k[0], "clause": k[1], "phase": k[2], "0.12.4": old[k], "0.13.0": new[k], "another answer in at least one situation": "yes" if other(k) else "no"} for k in new if new[k] != old[k] or other(k)]
    # 4. may the clause be offered at all?
    files["creation-check.csv"] = [{"release": r, **{k: c[k] for k in ("rule", "clause", "value", "creation", "negotiation")}} for r in RELEASES for c in table(java(r, "PreviewAndContracts", "creation", CASES))]
    # 5. whole contracts, and what a clause record would have said before anybody signed
    contracts = json.loads(CONTRACTS.read_text(encoding="utf-8")); path = pathlib.Path(tmp) / "contracts.tsv"
    path.write_text("".join(l for c in contracts for l in lines(c["id"], c["contract"])), encoding="utf-8"); files["contracts.csv"] = []
    for release, option in (("0.13.0", []), ("0.12.4", []), ("0.13.0 after two repairs", ["repaired"])):
        jar = release.split()[0]; seen = {r["contract"]: r for r in table(java(jar, "PreviewAndContracts", "contracts", path, *option))}; record = {r["contract"]: r for r in table(java(jar, "ClauseRecord", path, "short", *option))}
        for c in contracts:
            s, r = seen[c["id"]], record[c["id"]]
            files["contracts.csv"].append({"release": release, "contract": c["id"], "text": c["text"], "creation": s["creation"].lower(), "negotiation": s["contract.negotiation"].lower(), "start": s["transfer.process"].lower(),
                                           "monitor": s["policy.monitor"].lower(), "monitor in 2040": s["policy.monitor in 2040"].lower(), "outcome": outcome(c["id"], s),
                                           "announced checks": r["announced checks"], "of these: real": r["of these, real checks"], "record": r["record"], "because": r["because"]})
    # 6. the record of a few contracts in full, as both parties would see it
    text = []
    for release, names in (("0.13.0", "ABCD"), ("0.12.4", "D")):
        path.write_text("".join(l for c in contracts if c["id"] in names for l in lines(c["id"], c["contract"])), encoding="utf-8"); text.append(f"Release {release}\n\n" + java(release, "ClauseRecord", path))
    files["record-examples.txt"] = "\n".join(text)
    return files

def as_text(content):
    if isinstance(content, str): return "\n".join(l.rstrip() for l in content.splitlines()) + "\n"
    out = io.StringIO(); w = csv.DictWriter(out, list(content[0]), lineterminator="\n"); w.writeheader(); w.writerows(content); return out.getvalue()

def main(args):
    with tempfile.TemporaryDirectory() as tmp:
        if args[:1] == ["--contract"]:
            path = pathlib.Path(tmp) / "own.tsv"; contract = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8")); path.write_text("".join(lines(pathlib.Path(args[1]).stem, contract.get("policy", contract))), encoding="utf-8")
            for release in RELEASES: print(f"Release {release}\n\n" + java(release, "ClauseRecord", path)); print(*(f"  {k}: {v}" for r in table(java(release, "PreviewAndContracts", "contracts", path)) for k, v in r.items()), "", sep="\n")
            return
        files = everything(tmp)
    different = []
    for name, content in files.items():
        new, path = as_text(content), RESULTS / name
        if args[:1] == ["--write"]: path.write_text(new, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != new: different.append(name)
    for s in files["summary.csv"]:
        if s["phase"] in ("negotiation", "all phases"): print(f"{s['release']}, {s['phase']}: {s['announced as checked']} checks announced, {s['of these: look at partner or date']} look at anything")
    changed = [c for c in files["changed-between-releases.csv"] if c["another answer in at least one situation"] == "yes"]
    print(f"{len(changed)} of 116 clause and phase pairs give another answer in the other release, {sum('End' in c['clause'] for c in changed)} of them about dates")
    for release in ("0.13.0", "0.12.4", "0.13.0 after two repairs"): print(f"27 contracts, {release}:", dict(Counter(c["outcome"] for c in files["contracts.csv"] if c["release"] == release)))
    print("written" if args[:1] == ["--write"] else "DIFFERENT from the saved results: " + ", ".join(different) if different else f"all {len(files)} files are the same as the saved results")
    sys.exit(1 if different else 0)

if __name__ == "__main__": main(sys.argv[1:])
