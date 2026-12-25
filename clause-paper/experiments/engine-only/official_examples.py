#!/usr/bin/env python3
"""Turns the five worked examples of the official Catena-X guidance into contracts and asks the engine about them.

The guidance is protected by copyright, so its text and the contracts made from it are not in this package, and they must
not go into the public copy of our material. Get the guidance from the public repository (this also works on Windows):

    git clone --depth 1 --no-checkout https://github.com/catenax-eV/catenax-ev.github.io catenax-docs
    git -C catenax-docs show "HEAD:docs/regulatory-framework/Contracting/Guidance: Contract Modularization.md" > guidance.md
    python3 official_examples.py guidance.md

Writes private/official-examples.json, in the same form as clause-contracts.json, and results/official-examples.csv, which
holds only numbers and may be shared.
"""
import json, pathlib, re, sys, tempfile
import run_all as R

WORDS = {"1.a": "official example 1.a: one contract for everything", "1.b.i": "official example 1.b.i: 1.a plus another contract, this one wins", "1.b.ii": "official example 1.b.ii: 1.a plus another contract, the other one wins",
         "2.a": "official example 2.a: the other contract has all terms", "2.b": "official example 2.b: 2.a with a few clauses more"}
FRAME = {"@context": ["https://w3id.org/dspace/2025/1/odrl-profile.jsonld", "https://w3id.org/catenax/2025/9/policy/context.jsonld"], "@type": "Set", "@id": "id", "profile": "https://w3id.org/catenax/2025/9/policy/schema/policy-schema.json"}

def read(text):
    """The clause tables below each example's heading: {example: {permission: [...], prohibition: [...], obligation: [...]}}"""
    found, example, rule = {}, None, None
    for line in text.splitlines():
        heading = re.match(r"#+ Example \(([\w.]+)\)", line); section = re.match(r"\*\*(Permission|Prohibition|Obligation) section of usage policy", line); row = [c.strip() for c in line.strip().strip("|").split("|")]
        if heading: example, rule = heading[1], None; found.setdefault(example, {"permission": [], "prohibition": [], "obligation": []})
        elif line.startswith("#") or "Resulting contract" in line: rule = None
        elif section and example: rule = section[1].lower()
        elif rule and line.startswith("|") and len(row) == 3 and row[1] in ("eq", "isAnyOf", "isAllOf", "isNoneOf"): found[example][rule].append(tuple(row))
    for more in ("1.b.i", "1.b.ii"): found[more] = {r: found["1.a"][r] + found[more][r] for r in found["1.a"]}
    return {k: v for k, v in found.items() if k in WORDS}

def contract(rules):
    c = lambda t: {"leftOperand": t[0], "operator": t[1], "rightOperand": [v.strip() for v in t[2].split(",")] if t[1].startswith("is") else t[2]}
    d = dict(FRAME, permission=[{"action": "use", "constraint": [{"and": [c(t) for t in rules["permission"]]}]}])
    for rule in ("prohibition", "obligation"):
        terms = [c(t) for t in rules[rule]]                    # the standard's schema wants one rule, and several terms joined by "and"
        if terms: d[rule] = [{"action": "use", "constraint": [{"and": terms}] if len(terms) > 1 else terms}]
    return d

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    examples = read(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    if sorted(examples) != sorted(WORDS): sys.exit(f"expected five examples, found {sorted(examples)}: the page has changed, look at it by hand")
    contracts = [{"id": k, "group": "official", "text": WORDS[k], "contract": contract(v)} for k, v in sorted(examples.items())]
    out = R.HERE / "private"; out.mkdir(exist_ok=True); (out / "official-examples.json").write_text(json.dumps(contracts, indent=1) + "\n", encoding="utf-8")
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "official.tsv"; path.write_text("".join(l for c in contracts for l in R.lines(c["id"], c["contract"])), encoding="utf-8")
        for release, option in (("0.13.0", []), ("0.12.4", []), ("0.13.0 after two repairs", ["repaired"])):
            jar = release.split()[0]; seen = R.table(R.java(jar, "PreviewAndContracts", "contracts", path, *option)); record = {r["contract"]: r for r in R.table(R.java(jar, "ClauseRecord", path, "short", *option))}
            print(f"\nRelease {release}\n  example, clauses, bans, creation, outcome, announced checks, real checks, record")
            for s in seen:
                rules, r = examples[s["contract"]], record[s["contract"]]
                rows.append({"release": release, "example": s["contract"], "clauses": sum(map(len, rules.values())), "bans": len(rules["prohibition"]), "creation": s["creation"].lower(), "outcome": R.outcome(s["contract"], s),
                             "announced checks": r["announced checks"], "of these: real": r["of these, real checks"], "record": r["record"]})
                print("  " + "  ".join(f"{v:<{w}}" for v, w in zip(list(rows[-1].values())[1:], (7, 2, 1, 8, 43, 2, 1, 13))))
    (R.RESULTS / "official-examples.csv").write_text(R.as_text(rows), encoding="utf-8")
    print("\nwritten: results/official-examples.csv and private/official-examples.json (do not publish the second one)")
