#!/usr/bin/env python3
"""What would older approaches have told the two companies about our clauses?

    python3 what_older_approaches_would_say.py

A calculation on result files that already existed, not a new experiment and not a prediction. It reads three files:
  ../engine-only/results/announced-or-real.csv           what each release announces, and whether the answer can change
  ../complete-connectors/results/placeholders-*.csv      what the comment in the source code says about each function
  ../engine-only/results/contracts.csv, official-examples.csv and ../complete-connectors/results/observed-*.csv
                                                         what our sketch of the record said, and what then happened

Question 1, for every clause that a release announces as checked in the negotiation: does the installed software look at anything?
  The truth comes from the SOURCE CODE (a function is a placeholder if its comment says so), not from our own test.
  declared   "checked" if the software announces it. The rule behind Comuzzi and others 2009 and 2010, Foster and Spanoudakis
             2011, and the signed manifest of Huber and others 2022: a clause is compared with abilities that somebody declared.
             We take the connector's own announcement as this declaration. A list written by hand could be better or worse. For Huber
             an examiner confirms the list, and for the higher certificates tests the software, so such a list could be right.
  by kind    "checked" if the clause is of a kind that the Data Spaces Blueprint 3.0 (section 2.6) calls technically enforceable:
             credentials, purpose, geography. Only for clauses of these three kinds, all others are "not named".
  by test    "checked" only if the answer changed at least once in our test (rule 1 of our sketch).
Question 2, for every contract that ran on two complete connectors: is there a warning if the contract cannot be agreed or its
  delivery is ended, although nobody broke it? "declared" and "by kind" have no place for such a warning.
Writes older-approaches.txt beside this file.
"""
import csv, pathlib
HERE = pathlib.Path(__file__).resolve().parent; E, C = HERE.parent / "engine-only/results", HERE.parent / "complete-connectors/results"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
# Kinds named in the Blueprint, section 2.6. The assignment is ours: the clause names a credential, a purpose, or a region.
KIND = {"FrameworkAgreement": "credentials", "Membership": "credentials", "UsagePurpose": "purpose", "AffiliatesRegion": "geography"}
out = []; say = out.append

for release in ("0.13.0", "0.12.4"):
    source = {r["function"]: r["comment calls it a placeholder that always returns true"] == "no" for r in read(C / f"placeholders-{release}.csv")}
    rows = [r for r in read(E / "announced-or-real.csv") if r["release"] == release and r["phase"] == "negotiation" and r["announced"] == "will be checked"]
    truth = {(r["rule"], r["clause"]): source[r["by"]] for r in rows}
    tested = {(r["rule"], r["clause"]): r["real"].startswith("looks at") for r in rows}
    say(f"Release {release}: {len(rows)} clauses are announced as checked in the negotiation. By the source code, {sum(truth.values())} of these checks look at something.")
    for name, claims in (("declared", {k: True for k in truth}), ("by kind", {k: True for k in truth if k[1] in KIND}), ("by test", tested)):
        yes = [k for k, v in claims.items() if v]; right = [k for k in yes if truth[k]]; missed = [k for k in truth if truth[k] and not claims.get(k)]
        say(f"  {name:9} calls {len(yes):2} checked: {len(right)} rightly, {len(yes) - len(right):2} wrongly; real checks not named: {len(missed)}" + (f"; not named at all: {len(truth) - len(claims)}" if name == "by kind" else ""))
        if name == "by kind": say("            wrongly: " + ", ".join(f"{k[1]} ({k[0]})" for k in yes if not truth[k]))
    say("")

ran = {r["contract"]: r["observed"] for r in read(C / "observed-0.13.0.csv")}
record = {r["contract"]: r["record"] for r in read(E / "contracts.csv") if r["release"] == "0.13.0"}
record.update({r["example"]: r["record"] for r in read(E / "official-examples.csv") if r["release"] == "0.13.0"})
missing = sorted(set(ran) - set(record)); assert not missing, missing
# D ends because its date has passed. That is what the contract asks for, so it is not a failure.
failed = {c for c, o in ran.items() if c != "D" and o != "agreed, keeps running"}; warned = {c for c in ran if record[c] == "DO NOT OFFER"}
say(f"Release 0.13.0, {len(ran)} different contracts on two complete connectors: {len(failed)} fail although nobody broke them ({', '.join(sorted(failed))}).")
say(f"  declared  no place for such a warning: 0 of {len(failed)}\n  by kind   no place for such a warning: 0 of {len(failed)}")
say(f"  by test   warns of {len(warned & failed)} of {len(failed)}, false alarms: {len(warned - failed)}")
text = "\n".join(out) + "\n"; (HERE / "older-approaches.txt").write_text(text, encoding="utf-8"); print(text, end="")
