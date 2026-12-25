"""Compares every number in the paper with the result files. A number that no rule covers is an error too.
Usage: python3 check_numbers.py           checks main.tex, exit code 1 if something differs
       python3 check_numbers.py mutate    test of the test: changes each number in the text once and expects that the check notices it"""
import csv, json, re, sys
from datetime import datetime, timedelta
from pathlib import Path
here = Path(__file__).resolve().parent; X = here.parent / "experiments"; load = lambda p, s=",": list(csv.DictReader((X / p).open(encoding="utf-8"), delimiter=s))
# ---------------------------------------------------------------- the numbers, from the result files
S = {(r["release"], r["phase"]): r for r in load("engine-only/results/summary.csv")}; old, new = "0.12.4", "0.13.0"
n = lambda v, phase, col: int(S[v, phase][{"named": "announced as checked", "look": "of these: look at partner or date", "yes": "always yes", "no": "always no", "forms": "clause forms"}[col]])
A = load("engine-only/results/announced-or-real.csv"); forms = {(r["rule"], r["clause"]) for r in A}; types = {c for _, c in forms}
W = {r["reader"]: r for r in load("deadlines/results/who-can-tell.csv")}; E = {r["reader"]: r for r in load("what-each-entry-adds/results.csv")}; T = {r["reader"]: r for r in load("deadlines/release-table/results.csv")}
answers = sum(len(load(f"deadlines/results/answers-{v}.tsv", "\t")) for v in (old, new)); situations = len({(r["release"], r["clause"], r["moment"]) for r in load("deadlines/results/by-situation.csv")})
F = load("deadlines/results/fits-earlier-contracts.csv"); on_new = [r["contract"] for r in F if r["release"] == new]; on_old = [r["contract"] for r in F if r["release"] == old]; assert set(on_old) <= set(on_new)
C = {c["id"]: c["contract"] for c in json.loads((X / "complete-connectors/clause-contracts.json").read_text())}; five = [i for i in on_new if i not in C]
if (X / "engine-only/private/official-examples.json").exists(): C |= {c["id"]: c["contract"] for c in json.loads((X / "engine-only/private/official-examples.json").read_text())}
def used(x):
    if isinstance(x, dict): return ({x["leftOperand"].split("/")[-1].split(":")[-1]} if "leftOperand" in x else set()).union(*[used(y) for y in x.values()])
    return set().union(*[used(y) for y in x]) if isinstance(x, list) else set()
covered = set().union(*[used(C[i]) for i in on_new]); wrong = [r for r in load("what-each-entry-adds/contracts.csv") if r["reader"] == "preview + facts" and r["verdict"] == "wrong"]; bans = [r for r in wrong if C[r["contract"]].get("prohibition")]
O = {(r["contract"], r["question"], r["release"]): r for r in load("deadlines/complete/results/observed.csv")}; runs = {int(r["runs"]) for r in O.values()}; assert len(runs) == 1
start_same = all(a["announced"] == b["announced"] and a["by"] == b["by"] for a in A for b in A if a["phase"] == b["phase"] == "delivery starts" and (a["rule"], a["clause"]) == (b["rule"], b["clause"]))
signed = datetime(2027, 3, 15, 16, 45); full, midnight = signed + timedelta(days=30), datetime(2027, 3, 15) + timedelta(days=30); early = (full - midnight).total_seconds() / 3600
tests = (X / "makers-own-tests/what-the-makers-test.txt").read_text()
docs = "public documents, read with care"; trust, asked = "connector's preview, names taken at their word", "installed connector, asked at the signature"; words = {2: "two", 3: "three", 4: "four", 5: "Five", 8: "eight"}; three = lambda r, a="": tuple(int(r[a + k]) for k in ("right", "wrong", "silent"))
today, facts, both, other = (E[k] for k in ("preview of today", "preview + facts", "preview + facts + effect", "facts and effect of the other release"))
d = lambda r: three(r, "deadlines: "); c = lambda r: three(r, "contracts: "); yes = {"yes": "delivered", "no": "refused"}
Z = {r["reader"]: r for r in load("what-each-entry-adds/other-solutions.csv")}; z = lambda k: tuple(int(Z[k][f"{x}: {y}"]) for x in ("deadlines", "contracts") for y in ("right", "wrong")); names, listed, trial = z("names trusted"), z("correct list of checked clauses"), z("dry run")
ran = [int(r["runs"]) for v in (new, old) for r in load(f"complete-connectors/results/observed-{v}.csv") if r["contract"] in on_new]; thrice = [x for x in ran if x == 3]; assert len(ran) == len(F) and set(ran) == {1, 3}
nine = lambda file, reader: {(r["release"], r["contract"]) for r in load(file) if r["reader"] == reader and r["verdict"] == "wrong"}; ends = [r["observed on two complete connectors"] for r in F]; early8 = three(W["installed connector, asked 8 hours before the signature"])
entry = {(r["release"], r["moment"]): r for r in load("deadlines/four-entries.csv") if r["clause"] == "DataUsageEndDurationDays"}; table_right, table_other = three(T["table for the installed release"]), three(T["table for the other release"]); banned = sum(r == "prohibition" for r, _ in forms)
# the text also says that these things are the same, so they must be
assert start_same and early == 16.75 and situations == sum(d(today)) and len(F) == sum(c(today)) and "2 " in tests
assert nine("what-each-entry-adds/contracts.csv", "preview + facts") == nine("what-each-entry-adds/other-solutions-contracts.csv", "correct list of checked clauses") == nine("what-each-entry-adds/other-solutions-contracts.csv", "names trusted")
assert names[:2] == three(W[trust])[:2] and trial[:2] == three(W[asked])[:2] and n(old, "delivery starts", "forms") - n(old, "delivery starts", "named") == n(new, "delivery starts", "forms") - n(new, "delivery starts", "named")
assert entry[old, "running"]["when: asked at this moment"] == "no" and all(entry[new, "running"][k] == entry[new, "start"][k] for k in ("facts looked at",)) and midnight.strftime("%d %B, %H:%M") == "14 April, 00:00"
# ---------------------------------------------------------------- where they stand in the text
rules = [
 f"the same preview for all {len(forms)} clause forms of the standard and name the same {n(old, 'delivery starts', 'named')} functions. But many are placeholders whose answer never changes. Only {n(old, 'delivery starts', 'look')} look at a fact, such as the date, in the older release, and {n(new, 'delivery starts', 'look')} in the newer one",
 "the contract for 30 days did not end in the older release, and ended almost 17 hours before 30 full days had passed in the newer one",
 f"tell the outcome in all {d(both)[0]} deadline situations and all {c(both)[0]} cases with whole contracts, today's preview only in {d(today)[0]} situations",
 f"{words[runs.copy().pop()]} runs of each release",
 f"The standard has {len(types)} types of clauses", f"so we count {len(forms)} clause forms, {banned} of them bans",
 f"Clause forms (of {len(forms)}) for which the preview names a function",
 f"the two releases give the same preview for all {len(forms)} clause forms: both name the same {n(new, 'delivery starts', 'named')} functions and leave {n(new, 'delivery starts', 'forms') - n(new, 'delivery starts', 'named')} forms out",
 f"In the older release, {n(old, 'delivery starts', 'look')} of the functions look at a fact, in the newer one {n(new, 'delivery starts', 'look')}. The {n(new, 'delivery starts', 'look') - n(old, 'delivery starts', 'look')} additional ones are for deadlines",
 "just after midnight on 14 April, almost 17 hours before 30 times 24 hours had passed", "went on delivering after day 30",
 f"the newer release names a function for {n(new, 'negotiation', 'named')} clause forms. Only {n(new, 'negotiation', 'look')} of these functions look at a fact. The other {n(new, 'negotiation', 'yes') + n(new, 'negotiation', 'no')} return a fixed value",
 f"For {n(new, 'negotiation', 'yes')} clause forms, the placeholder lets the contract pass. The other {n(new, 'negotiation', 'no')} are the bans",
 f"of the {n(new, 'negotiation', 'named')} functions that the newer release names for the negotiation, they expect a no only from the {n(new, 'negotiation', 'look')} that look at a fact",
 f"The first set has {situations} situations with deadlines: four clauses, at the start of a delivery and while it runs, in two releases", f"({answers} answers in total)",
 f"The second set has {len(F)} test cases with whole contracts on complete connectors: {len(on_new)} contracts with the newer release, and {len(on_old)} of them also with the older one. They cover {len(covered)} of the {len(types)} types of clauses; the other {words[len(types) - len(covered)]} only decide",
 f"{len(thrice)} cases ran three times, the others once",
 f"In {ends.count('agreed, keeps running')} cases, the delivery went on; {ends.count('refused in the negotiation')} contracts were refused, and {ends.count('agreed, started, then ended by the monitor')} deliveries were ended",
 f"Today's preview settles only {d(today)[0]} of the {situations} situations", f"Who trusts the names of the functions gets {names[1]} wrong. With the facts, all {d(facts)[0]} are right",
 f"the facts alone get {c(facts)[1]} of the {len(F)} cases wrong: {len(bans)} contain a ban and {len(wrong) - len(bans)} says ``no end date''. With the effect, all {c(both)[0]} are right",
 f"Even a list without mistakes gets {listed[1]} situations wrong, because it does not say how days are counted, and the same {listed[3]} cases",
 f"With the right one, all {table_right[0]} situations are right", f"With the one for the other release, all {table_other[1]} are wrong",
 f"when we asked eight hours before signing, {early8[1]} situations went wrong",
 f"{words[len(five)]} of the {len(on_new)} contracts follow worked examples",
 f"& {situations} situations & {len(F)} cases & installed",
 *[f"{m} & {n(old, p, 'named')} & {n(old, p, 'look')} & {n(new, p, 'named')} & {n(new, p, 'look')}" for m, p in (("Offer is listed", "offer is listed"), ("Negotiation", "negotiation"), ("Start of a delivery", "delivery starts"), ("Delivery runs", "delivery runs"))],
 *[f"{name} & " + " & ".join(map(str, r)) for name, r in (("Preview of today", d(today)[:2] + c(today)[:2]), ("The same, names trusted", names), ("List of checked clauses", listed), ("Trial run on the right day", trial), ("Preview with facts", d(facts)[:2] + c(facts)[:2]), (r"\dots with facts and effect", d(both)[:2] + c(both)[:2]))],
 *[f"{name} & {r[0]} & {r[1]} & -- & --" for name, r in (("Manuals, release notes", three(W[docs])), ("Right table on deadlines", table_right))],
 *[f"{a} & at {t} & " + " & ".join(yes[O[k, f"start, 14 April {t}", v]["observed"]] for v in (old, new)) for a, k, t in (("Use for 30 days", "use-30-days", "09:00"), ("", "use-30-days", "16:46"), ("Use until 14 April, 16:45", "use-until-date", "09:00"), ("", "use-until-date", "16:46"))],
 f"Facts (new) & {entry[old, 'start']['facts looked at']} & {entry[new, 'start']['facts looked at']} Effect (new) & {entry[old, 'start']['effect']} & {entry[new, 'start']['effect']}", f"Effect (new) & {entry[old, 'running']['effect']} & {entry[new, 'running']['effect']}",
 "no data from 14 April, 00:00"]
# numbers that are not results: the story, names of releases, sources, layout
story = [r"30 days", r"30 times 24 hours", r"15 March( at 16:45)?", r"14 April( at 09:00)?", r"at 09:00", r"after 16:45", r"which runs until 2036", r"0\.13\.0 of August 2026", r"0\.12\.4, the December 2026 update", r"After 30 Days", r"``?EQ|\"'30'\"", r"the first of the 30"]
def plain(tex):
    t = re.sub(r"(?<!\\)%.*", "", tex); t = t[t.index(r"\title{"):t.index(r"\bibliographystyle")]
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)
    t = re.sub(r"\\(cite|label|ref|includegraphics|vspace|hspace|begin|end)(\[[^]]*\])?\{[^}]*\}(\{@\{\}[^\n]*)?", " ", t); t = re.sub(r"\\multicolumn\{\d\}\{[^{}]*(\{[^{}]*\}[^{}]*)*\}", " ", t)
    t = re.sub(r"\\(emph|textbf|para|section|subsection|caption|footnote|title|titlerunning|author|institute|authorrunning|todo|keywords|texttt)\*?", " ", t); t = re.sub(r"\\(toprule|midrule|bottomrule|addlinespace|centering|item|and|maketitle|footnotesize|quad|qquad|enspace)\b", " ", t)
    t = t.replace(r"\\", " ").replace("~", " ").replace(r"\ ", " "); t = re.sub(r"[{}]", "", t); return re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"\s+", " ", t))
def check(tex):
    t = plain(tex); bad = []
    for r in rules:
        q = re.sub(r"\s+", " ", r).strip()
        if q not in t: bad.append("not in the text: " + q[:170])
        t = t.replace(q, " # ", 1)
    for s in story: t = re.sub(s, " ", t)
    return bad + ["no rule for this number: ..." + t[max(0, m.start() - 50):m.end() + 30] + "..." for m in re.finditer(r"\d[\d.,:]*", t)]
tex = (here / "main.tex").read_text(); bad = check(tex)
if len(sys.argv) > 1 and sys.argv[1] == "mutate":
    assert not bad, bad; body = tex.index(r"\begin{abstract}"); stop = tex.index(r"\bibliographystyle"); missed = tried = 0
    for m in re.finditer(r"\d+", tex):
        around = tex[max(0, m.start() - 12):m.end() + 8]; line = tex[tex.rfind("\n", 0, m.start()) + 1:tex.find("\n", m.end())]
        if not body < m.start() < stop or "\\node" in line or "\\draw" in line or "tikzpicture" in line or "begin{tabular}" in line or re.search(r"multicolumn\{\d$", tex[:m.end()][-14:]) or re.search(r"(cite\{|,)[a-z]+\d+$", tex[max(0, m.start() - 60):m.end()]) or tex[m.start() - 1].isalpha() and "cx" in around: continue
        tried += 1; changed = tex[:m.start()] + str(int(m.group()) + 1).zfill(len(m.group())) + tex[m.end():]
        if not check(changed): missed += 1; print("NOT NOTICED:", around.replace("\n", " "))
    print(f"{tried} numbers changed one at a time, {tried - missed} noticed, {missed} missed"); sys.exit(1 if missed else 0)
print("\n".join(bad) or f"all numbers agree with the result files ({len(rules)} rules)"); sys.exit(1 if bad else 0)
