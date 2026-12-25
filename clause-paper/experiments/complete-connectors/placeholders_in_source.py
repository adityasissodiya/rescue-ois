#!/usr/bin/env python3
"""Does the source code itself say which clause checks look at nothing?

    python3 placeholders_in_source.py 0.13.0 <folder of the clone of tractusx-edc 0.13.0>

Takes every function that the connector names in its announcements (../engine-only/results/announced-or-real.csv) and reads
three things: does its answer ever change (from the engine-only test), does the comment above it call it a placeholder that
always returns true, and what do the project's own tests ask of its answer? Kind of evidence: read in the source code.
Writes results/placeholders-<release>.csv. Changes nothing in the clone.
"""
import csv, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent

def main(release, clone):
    code = pathlib.Path(clone) / "edc-extensions/cx-policy/src"
    sources = {p.stem: p.read_text(encoding="utf-8") for p in (code / "main").rglob("*.java")}
    tests = {p.stem: p.read_text(encoding="utf-8") for p in (code / "test").rglob("*.java")}
    answers, clauses = {}, {}
    for r in csv.DictReader(open(HERE.parent / "engine-only/results/announced-or-real.csv", encoding="utf-8")):
        if r["release"] == release and r["announced"] == "will be checked": answers.setdefault(r["by"], set()).add(r["real"]); clauses.setdefault(r["by"], set()).add(r["clause"])
    out = []
    for name in sorted(answers):
        text = re.sub(r"\s*\n\s*\*\s*", " ", sources[name]); own = "\n".join(t for t in tests.values() if re.search(rf"new {name}\b", t))
        out.append({"function": name, "clause": " ".join(sorted(clauses[name])), "answer": "never changes" if all(a.startswith("always") for a in answers[name]) else "changes",
                    "comment calls it a placeholder that always returns true": "yes" if re.search(r"placeholder constraint function[^/]*always returns true", text) else "no",
                    "tests ask for its answer": len(re.findall(r"function\.evaluate\(", own)), "and expect true": len(re.findall(r"assertThat\(function\.evaluate\([^;]*?\)\s*\.isTrue\(\)", own)), "and expect false": len(re.findall(r"assertThat\(function\.evaluate\([^;]*?\)\s*\.isFalse\(\)", own))})
    path = HERE / "results" / f"placeholders-{release}.csv"
    with open(path, "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    fixed = [o for o in out if o["answer"] == "never changes"]; real = [o for o in out if o not in fixed]; says = lambda group: sum(o["comment calls it a placeholder that always returns true"] == "yes" for o in group)
    print(f"{release}: the connector names {len(out)} functions in its announcements, for {len(set().union(*clauses.values()))} clause types")
    print(f"  the answer of {len(fixed)} never changes, and the source calls {says(fixed)} of them a placeholder that always returns true; of the other {len(real)} it calls {says(real)} so")
    print(f"  of the {len(fixed)}, the project's tests ask {sum(o['tests ask for its answer'] > 0 for o in fixed)} for an answer; {sum(o['and expect true'] > 0 for o in fixed)} are expected to say yes, {sum(o['and expect false'] > 0 for o in fixed)} to say no. Written: results/{path.name}")

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
