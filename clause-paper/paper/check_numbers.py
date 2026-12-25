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
assert start_same and early == 16.75 and situations == sum(d(today)) and len(F) == sum(c(today)) and "2 " in tests
# ---------------------------------------------------------------- where they stand in the text
rules = [
 f"the same preview for all {len(forms)} clause forms of the standard and name the same {n(old, 'delivery starts', 'named')} functions. But only {n(old, 'delivery starts', 'look')} of these functions look at any fact in the older release, and {n(new, 'delivery starts', 'look')} in the newer one",
 "the contract for 30 days did not end in the older release, and in the newer one it ended almost 17 hours before 30 full days had passed",
 f"these two entries predicted all {d(both)[0]} deadline situations and all {c(both)[0]} contract outcomes on complete connectors. Today's preview settled {d(today)[0]} of the {situations} situations and none of the {len(F)} outcomes",
 f"in {words[runs.copy().pop()]} runs of each release",
 f"The standard has {len(types)} types of clauses", f"so we count {len(forms)} clause forms",
 f"Clause forms (of {len(forms)}) for which the preview names a function",
 f"the two releases give the same preview for all {len(forms)} clause forms and name the same {n(new, 'delivery starts', 'named')} functions. In the older release, {n(old, 'delivery starts', 'look')} of them look at a fact, in the newer one {n(new, 'delivery starts', 'look')}. The {words[n(new, 'delivery starts', 'look') - n(old, 'delivery starts', 'look')]} others",
 "after midnight on 14 April, almost 17 hours before 30 times 24 hours had passed", "went on delivering after day 30",
 f"the newer release names a function for {n(new, 'negotiation', 'named')} clause forms. Only {n(new, 'negotiation', 'look')} of these functions look at a fact. The other {n(new, 'negotiation', 'yes') + n(new, 'negotiation', 'no')} return a fixed value",
 f"For {n(new, 'negotiation', 'yes')} clause forms, it lets the contract pass. For the other {n(new, 'negotiation', 'no')}, all of them bans, it blocks",
 f"of the {n(new, 'negotiation', 'named')} functions that the newer release names for the negotiation, the project's own tests expect a no only from the {n(new, 'negotiation', 'look')} that look at a fact",
 f"It has {situations} situations: four deadline clauses, at the start of a delivery and while it runs, in two releases", f"({answers} answers in total)",
 f"The second set has {len(F)} outcomes on complete connectors: {len(on_new)} contracts with the newer release, and {len(on_old)} of them also with the older one. They cover {len(covered)} of the {len(types)} types of clauses. The other {words[len(types) - len(covered)]} types",
 f"The preview of today settles {d(today)[0]} of the {situations} deadline situations, and the manuals and release notes settle {three(W[docs])[0]}", f"trusts the names gets {three(W[trust])[1]} of the {situations} situations wrong", f"The preview settles none of the {len(F)} outcomes",
 f"With the facts, all {d(facts)[0]} are right", f"{c(facts)[1]} of the {len(F)} outcomes are predicted wrongly, {len(bans)} of them because of a ban and {len(wrong) - len(bans)} because of ``no end date''. With the effect, all {c(both)[0]} are right",
 f"With the right table, all {three(T['table for the installed release'])[0]} situations are right", f"With the table for the other release, all {three(T['table for the other release'])[1]} are wrong", f"the {len(F)} outcomes were already known",
 f"All {three(W[asked])[0]} situations were right, but only for the day of signing", f"When we asked eight hours before signing, {three(W['installed connector, asked 8 hours before the signature'])[1]} situations went wrong",
 f"{words[len(five)]} of the {len(on_new)} contracts follow worked examples",
 "& 16 deadline situations & 36 contract outcomes".replace("16", str(situations)).replace("36", str(len(F))),
 *[f"{m} & {n(old, p, 'named')} & {n(old, p, 'look')} & {n(new, p, 'named')} & {n(new, p, 'look')}" for m, p in (("Offer is listed", "offer is listed"), ("Negotiation", "negotiation"), ("Start of a delivery", "delivery starts"), ("Delivery runs", "delivery runs"))],
 *[f"{name} & " + " & ".join(map(str, d(r) + c(r))) for name, r in (("Preview of today", today), ("Preview with facts", facts), ("Preview with facts and effect", both), ("The same, but of the other release", other))],
 *[f"{name} & " + " & ".join(map(str, three(T[r]))) + " & (deadlines only)" for name, r in (("Handwritten table, installed release", "table for the installed release"), ("Handwritten table, other release", "table for the other release"))],
 *[f"{name} & " + " & ".join(map(str, three(W[r]))) + " & (deadlines only)" for name, r in (("Manuals and release notes", docs), ("Asking the connector, right day", asked), ("Asking it eight hours before signing", "installed connector, asked 8 hours before the signature"))],
 *[f"{a} & at {t} & " + " & ".join(yes[O[k, f"start, 14 April {t}", v]["observed"]] for v in (old, new)) for a, k, t in (("Use for 30 days", "use-30-days", "09:00"), ("", "use-30-days", "16:46"), ("Use until 14 April, 16:45", "use-until-date", "09:00"), ("", "use-until-date", "16:46"))],
 "no new delivery from 14 April, 00:00"]
# numbers that are not results: the story, names of releases, sources, layout
story = [r"30 days", r"30 times 24 hours", r"15 March( at 16:45)?", r"14 April( at 09:00)?", r"at 09:00", r"after 16:45", r"control contract until 2036", r"0\.13\.0", r"0\.12\.4", r"After 30 Days", r"``?EQ|\"'30'\"", r"the first of the 30", r"about the 30 days", r"for the 30 days", r"for our 30 days", r"the 30$"]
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
