"""Compares every number in the paper, and every mark and number in its figures, with the result files. A number that no rule covers is an error too.
Usage: python3 check_numbers.py           checks main.tex and figures/*.tex, exit code 1 if something differs
       python3 check_numbers.py mutate    test of the test: changes each number, release and mark once, and expects that the check notices it"""
import csv, json, re, sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
here = Path(__file__).resolve().parent; X = here.parent / "experiments"
def load(path, sep=",", quoting=csv.QUOTE_MINIMAL):
    with (X / path).open(encoding="utf-8", newline="") as f: return list(csv.DictReader(f, delimiter=sep, quoting=quoting))
old, new = "0.12.4", "0.13.0"; words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 8: "eight", 9: "nine"}; Words = {k: v.capitalize() for k, v in words.items()}
# ---------------------------------------------------------------- the survey of the policy engine (abstract and Section 3)
S = {(r["release"], r["phase"]): r for r in load("engine-only/results/summary.csv")}; A = load("engine-only/results/announced-or-real.csv")
n = lambda v, phase, col: int(S[v, phase][{"named": "announced as checked", "fact": "of these: look at partner or date", "yes": "always yes", "no": "always no", "out": "announced as left out", "forms": "clause forms"}[col]])
forms = {(r["rule"], r["clause"]) for r in A}; types = {c for _, c in forms}; both_kinds = len(forms) - len(types); bans = [f for f in forms if f[0] == "prohibition"]
at_start = {v: {(r["rule"], r["clause"]): (r["announced"], r["by"], r["reason given"]) for r in A if r["release"] == v and r["phase"] == "delivery starts"} for v in (old, new)}
assert at_start[old] == at_start[new] and len(at_start[old]) == len(forms), "the previews of the start differ"
of = lambda v, phase, kind, answer: sum(r["real"] == answer for r in A if (r["release"], r["phase"], r["rule"]) == (v, phase, kind) and r["announced"] == "will be checked")
fact = lambda v, phase: {r["clause"] for r in A if r["release"] == v and r["phase"] == phase and r["real"].startswith("looks at") and r["announced"] == "will be checked"}
added = fact(new, "delivery starts") - fact(old, "delivery starts"); assert added == {"DataUsageEndDate", "DataUsageEndDurationDays", "DataProvisioningEndDate", "DataProvisioningEndDurationDays"} and fact(new, "delivery runs") == added
named_at_start = {v: {r["by"] for r in A if (r["release"], r["phase"], r["announced"]) == (v, "delivery starts", "will be checked")} for v in (old, new)}; same_names = len(named_at_start[new]); assert named_at_start[old] == named_at_start[new] and same_names == n(old, "delivery starts", "named") == n(new, "delivery starts", "named")      # the abstract: "the same 24 functions"
assert all(r["real"].split(" and ")[0] in ("looks at partner", "looks at date") for r in A if r["phase"] == "delivery starts" and r["real"].startswith("looks at"))      # the abstract: "look at the receiver or the date"
filtered = {v: [r["by"] for r in A if (r["release"], r["phase"], r["announced"]) == (v, "delivery starts", "left out")] for v in (old, new)}; still_named = sum(map(bool, filtered[new])); assert still_named == sum(map(bool, filtered[old])) and all(len(filtered[v]) == n(v, "delivery starts", "out") for v in filtered)
assert all(r["real"] == "always no" for r in A if r["rule"] == "prohibition" and r["announced"] == "will be checked")      # "the tested bans were always triggered", in both releases
permitted, blocked = of(new, "negotiation", "permission", "always yes"), of(new, "negotiation", "prohibition", "always no"); assert blocked == len(bans) and permitted + blocked == n(new, "negotiation", "named") - n(new, "negotiation", "fact")
name = {"catalog": "offer is listed", "contract.negotiation": "negotiation", "transfer.process": "delivery starts", "policy.monitor": "delivery runs"}
for v in (old, new):                                                              # "Only these functions also reacted to the value"
    asked_about = {}
    for r in load(f"engine-only/results/answers-{v}.csv"): asked_about.setdefault((r["rule"], r["clause"], name[r["phase"]]), {})[r["partner"], r["date"], r["value"]] = r["answer"]
    differs = lambda i: {k for k, a in asked_about.items() if any(a[x] != a[y] for x in a for y in a if x[i] != y[i] and x[:i] + x[i + 1:] == y[:i] + y[i + 1:])}
    assert differs(0) | differs(1) == differs(2) == {(r["rule"], r["clause"], r["phase"]) for r in A if r["release"] == v and r["real"].startswith("looks at")}
# ---------------------------------------------------------------- the 30 days on complete connectors (Sections 1, 2, 3 and 5)
O = {(r["contract"], r["question"], r["release"]): r for r in load("deadlines/complete/results/observed.csv")}; runs = {int(r["runs"]) for r in O.values()}; assert len(runs) == 1 and {r["same"] for r in O.values()} == {"yes"}; runs = runs.pop()
start = lambda c, t, v: {"yes": "delivered", "no": "refused"}[O[c, f"start, 14 April {t}", v]["observed"]]; assert all(r["partner reads the data"] == r["observed"] for r in O.values() if r["question"].startswith("start"))
L = {v: load(f"deadlines/complete/results/thirty-days-{v}.tsv", "\t", csv.QUOTE_NONE) for v in (old, new)}; clock = "time for the connectors"; at = lambda r: datetime.fromisoformat(r[clock].replace("Z", "+00:00")).replace(tzinfo=None)
signed = datetime(2027, 3, 15, 16, 45); seconds = [round((at(r) - signed).total_seconds()) for v in L for r in L[v] if r["event"] == "signed" and r["contract"] in ("use-30-days", "use-until-date")]; assert len(seconds) == 2 * 2 * runs
day30 = datetime(2027, 3, 15) + timedelta(days=29); midnight = day30 + timedelta(days=1); full = signed + timedelta(days=30); hours = lambda d: divmod(int(d.total_seconds()) // 60, 60); left, early = hours(full - datetime(2027, 4, 14, 9)), hours(full - midnight)
ended = [at(r) - midnight for r in L[new] if r["contract"] == "use-30-days" and r["event"] == "outcome: running, 14 April 00:00" and r["value"] == "no"]; assert len(ended) == runs and all(timedelta(0) < d < timedelta(minutes=1) for d in ended)
def looked(v):                                                                    # seconds from midnight to the new time of the clock, and from there to our look, for each run
    out = []
    for run in sorted({r["run"] for r in L[v]}):
        of_run = [r for r in L[v] if r["run"] == run]; reset = [r for r in of_run if r["event"] == "the clock is set to" and r["value"].startswith("2027-04-14T00:00")]; look = [r for r in of_run if r["contract"] == "use-30-days" and r["event"] == "outcome: running, 14 April 00:00"]
        assert len(reset) == len(look) == 1 and look[0]["value"] == {old: "yes", new: "no"}[v]; to = datetime.fromisoformat(reset[0]["value"].replace("Z", "+00:00")).replace(tzinfo=None); out.append(((to - midnight).total_seconds(), (at(look[0]) - to).total_seconds()))
    assert len(out) == runs; return out
clock_at = {a for v in L for a, _ in looked(v)}; assert len(clock_at) == 1; clock_at = int(clock_at.pop()); after = {5 * round(b / 5) for v in L for _, b in looked(v)}; assert len(after) == 1; after = after.pop()
assert O["use-30-days", "running, 14 April 16:46", old]["observed"] == "yes" and all(O["control-2036", q, v]["observed"] == "yes" for c, q, v in O if c == "control-2036") and full == datetime(2027, 4, 14, 16, 45)
places = (X / "where-in-the-code/places.csv").read_text(); assert "PT5S" in places and "PT1H" in places
# ---------------------------------------------------------------- the readers (Section 4)
W = {r["reader"]: r for r in load("deadlines/results/who-can-tell.csv")}; E = {r["reader"]: r for r in load("what-each-entry-adds/results.csv")}; T = {r["reader"]: r for r in load("deadlines/release-table/results.csv")}; Z = {r["reader"]: r for r in load("what-each-entry-adds/other-solutions.csv")}
three = lambda r, a="": tuple(int(r[a + k]) for k in ("right", "wrong", "silent")); d = lambda k: three(E[k], "deadlines: "); c = lambda k: three(E[k], "contracts: ")
today, facts, effects = "preview of today", "preview + facts", "preview + facts + effect"; groups, cases = sum(d(today)), sum(c(today))
z = lambda k: tuple(x for s, total in (("deadlines", groups), ("contracts", cases)) for r, w in [(int(Z[k][f"{s}: right"]), int(Z[k][f"{s}: wrong"]))] for x in (r, w, total - r - w)); names, listed, asked = z("names trusted"), z("correct list of checked clauses"), z("dry run")
table, other_table, papers = three(T["table for the installed release"]), three(T["table for the other release"]), three(W["public documents, read with care"]); strict = three(W["four entries without: which effect"]); assert strict == (0, 0, groups); strict_right, strict_open = (int(W["four entries without: which effect"]["answers: " + k]) for k in ("right", "silent"))
answers = {(v, r["contract"], r["planned"], r["moment"]): r for v in (old, new) for r in load(f"deadlines/results/answers-{v}.tsv", "\t")}; changed = [k for k, r in answers.items() if r["answer"] != r["asked 8 hours before the signature"]]; changed_groups = {(v, k.split("=")[0], m) for v, k, _, m in changed}
M = {(r["contract"], r["planned"]): r for r in load("deadlines/cases.csv")}; iso = lambda t: datetime.fromisoformat(t.replace("Z", "+00:00")).replace(tzinfo=None); assert {(k, p) for _, k, p, _ in answers} == set(M) and len(answers) == 4 * len(M) and strict_right + strict_open == len(answers)
def ends_of(r):                                                                    # the end by the clock, and for a number of days also the midnight after the last day
    if r["clause"].endswith("Date"): return [iso(r["value"])]
    s = iso(r["signed"]); return [s + timedelta(days=int(r["value"])), datetime(s.year, s.month, s.day) + timedelta(days=int(r["value"]))]
assert all(abs(iso(r["planned"]) - e) >= timedelta(seconds=59) for r in M.values() for e in ends_of(r))                         # "none of them the exact end"
morning = {iso(M[k, p]["signed"]).strftime("%H:%M") for _, k, p, _ in changed}; assert len(morning) == 1 and all((iso(M[k, p]["signed"]) - timedelta(hours=8)).date() < iso(M[k, p]["signed"]).date() for _, k, p, _ in changed); morning = morning.pop()
G = load("deadlines/results/by-situation.csv"); trusted = [r for r in G if r["reader"] == "connector's preview, names taken at their word" and r["verdict"] == "wrong"]; assert len(trusted) == names[1] and all(r["clause"].endswith("Days") for r in trusted if r["release"] == new)
constant, calendar = sum(r["release"] == old for r in trusted), sum(r["release"] == new for r in trusted); assert {r["moment"] for r in trusted if r["release"] == old} == {"start"}
K = load("what-each-entry-adds/contracts.csv"); F = [r for r in K if r["reader"] == today]; on_new, on_old = ([r["contract"] for r in F if r["release"] == v] for v in (new, old)); assert set(on_old) <= set(on_new) and len(F) == cases
C = {x["id"]: x["contract"] for x in json.loads((X / "complete-connectors/clause-contracts.json").read_text())}; protected = [i for i in on_new if i not in C]; shown = [r for r in K if r["contract"] in C]
if (X / "engine-only/private/official-examples.json").exists(): C |= {x["id"]: x["contract"] for x in json.loads((X / "engine-only/private/official-examples.json").read_text())}
def used(x):
    if isinstance(x, dict): return ({x["leftOperand"].split("/")[-1].split(":")[-1]} if "leftOperand" in x else set()).union(*[used(y) for y in x.values()])
    return set().union(*[used(y) for y in x]) if isinstance(x, list) else set()
# The five protected contracts are not in every copy. Whether they hold a ban is in ban-rule.csv; where the contracts are there, the check after next compares both
banned_in = {(r["release"], r["contract"]): int(r["bans"]) for r in load("what-each-entry-adds/ban-rule.csv")}
covered = set().union(*[used(C[i]) for i in on_new if i in C]); missed = [r for r in K if r["reader"] == facts and r["verdict"] == "wrong"]; with_ban = [r for r in missed if banned_in[r["release"], r["contract"]]]; no_end = [r for r in missed if r not in with_ban and "DataUsageEndDefinition" in used(C[r["contract"]])]
assert len(with_ban) + len(no_end) == len(missed) == c(facts)[1] and all({(r["release"], r["contract"]) for r in missed} == {(r["release"], r["contract"]) for r in load("what-each-entry-adds/other-solutions-contracts.csv") if r["reader"] == k and r["verdict"] == "wrong"} for k in ("names trusted", "correct list of checked clauses"))
B = load("what-each-entry-adds/ban-rule.csv"); hit = lambda col, part=B: sum(r[col] == r["observed on two complete connectors"] for r in part); here_too = [r for r in B if r["contract is here"] == "yes"]; by_rule = "with the rule for bans"; assert len(B) == cases and {(r["release"], r["contract"]) for r in B} == {(r["release"], r["contract"]) for r in F}
def clauses_in(x): return ("leftOperand" in x) + sum(map(clauses_in, x.values())) if isinstance(x, dict) else sum(map(clauses_in, x)) if isinstance(x, list) else 0      # one ban can hold several clauses
assert all(clauses_in(C[r["contract"]].get("prohibition", [])) == int(r["bans"]) for r in B if r["contract"] in C) and all(r[by_rule] == ("refused in the negotiation" if int(r["bans"]) else r["default says"]) for r in B)
still_missed = [r for r in B if r[by_rule] != r["observed on two complete connectors"]]; assert hit("default says") == c(facts)[0] and hit("stated effects say (saved)") == c(effects)[0] and [(r["release"], r["contract"]) for r in still_missed] == [(r["release"], r["contract"]) for r in no_end]
mechanisms = bool(with_ban) + bool(no_end); outcome_of = {(r["release"], r["contract"]): r["observed on two complete connectors"] for r in F}
def values_of(x, clause):
    if isinstance(x, dict): return ([json.dumps(x["rightOperand"], sort_keys=True)] if str(x.get("leftOperand", "")).endswith(clause) else []) + [v for y in x.values() for v in values_of(y, clause)]
    return [v for y in x for v in values_of(y, clause)] if isinstance(x, list) else []
regions = [values_of(C[i][rule], "AffiliatesRegion") for i, rule in (("03", "permission"), ("19", "prohibition"))]; assert regions[0] == regions[1] != [] and (outcome_of[new, "03"], outcome_of[new, "19"]) == ("agreed, keeps running", "refused in the negotiation")      # "the same regions"
ends = Counter(r["observed on two complete connectors"] for r in F); ran = [int(r["runs"]) for v in (new, old) for r in load(f"complete-connectors/results/observed-{v}.csv") if r["contract"] in on_new]; assert len(ran) == cases and set(ran) == {1, 3}
assert {(r["release"], r["contract"]) for r in here_too} == {(r["release"], r["contract"]) for r in shown}; public = lambda k: sum(r["verdict"] == "right" for r in shown if r["reader"] == k); rest = sum(r["reader"] == today for r in shown)
# ---------------------------------------------------------------- which release does what: no number, but a release in the wrong place would be as bad
real = {(r["release"], r["rule"], r["clause"], r["phase"]): (r["announced"], r["real"]) for r in A}; days = ("permission", "DataUsageEndDurationDays"); H = {(r["release"], r["moment"]): r for r in load("deadlines/four-entries.csv") if r["clause"] == days[1]}
assert real[(old, *days, "delivery starts")] == ("will be checked", "always yes") and real[(new, *days, "delivery starts")][1].startswith("looks at date") and H[old, "start"]["facts looked at"] == "nothing" and "UTC" in H[new, "start"]["facts looked at"] == H[new, "running"]["facts looked at"]
assert real[new, "permission", "AffiliatesRegion", "negotiation"][1] == "always yes" and real[new, "prohibition", "AffiliatesRegion", "negotiation"][1] == "always no"      # a yes that blocks, because it is a ban
assert all(r["announced"] == "left out" for r in A if (r["release"], r["phase"]) == (old, "delivery runs")) and real[new, "permission", "UsagePurpose", "delivery runs"] == ("left out", "left out") and real[new, "permission", "DataUsageEndDefinition", "delivery runs"] == ("left out", "always no")
mentioned = sum(r["statement"] == "enforced" for r in load("deadlines/documents.csv") if r["release"] == new); bib = re.sub(r"[{}]", "", (here / "references.bib").read_text()); assert f"release {new}, 27 August 2026" in bib and f"release {old}, 18 December 2026" in bib and f"tractusx-edc-{new}" in next(z for z in places.split("\n") if "PT5S" in z)
# ---------------------------------------------------------------- complete connectors: the same step in both previews, and the predictions (Sections 1, 2 and 3, Fig. 1)
def steps(x):
    if isinstance(x, dict): return ([x] if x.get("@type") == "AtomicConstraintStep" else []) + [s for y in x.values() for s in steps(y)]
    return [s for y in x for s in steps(y)] if isinstance(x, list) else []
def step_at_start(v, contract, clause):                                           # the step for one clause in the saved previews of the start, one preview for each run
    found = [json.dumps(s, sort_keys=True) for r in L[v] if r["contract"] == contract and r["event"] == "complete preview for transfer.process" for s in steps(json.loads(r["value"])) if s["functionParams"][0].endswith(f"/{clause}'")]
    assert len(found) == runs and len(set(found)) == 1; return json.loads(found[0])
the_step = step_at_start(old, "use-30-days", "DataUsageEndDurationDays"); assert the_step == step_at_start(new, "use-30-days", "DataUsageEndDurationDays") and not the_step["isFiltered"]      # "both releases show the same step for the 30 days"
assert the_step["functionName"] in named_at_start[new]                                                                         # the abstract: "one of them for the 30 days"
assert not step_at_start(new, "use-until-date", "DataUsageEndDate")["isFiltered"]                                              # "0.13.0 checks both clauses"
earlier = {(v, r["contract"]): r for v in (old, new) for r in load(f"complete-connectors/results/observed-{v}.csv")}; assert all(r["predicted"] == r["observed"] for r in [*O.values(), *earlier.values()])      # "All predictions were right"
C_ended = earlier[new, "C"]; assert C_ended["observed"] == "agreed, started, then ended by the monitor"
reasons = {c: next(r["reason given"] for r in A if (r["release"], r["phase"], r["rule"], r["clause"]) == (new, "delivery runs", "permission", c)).split("; ") for c in ("UsagePurpose", "DataUsageEndDefinition")}
assert ["scope" in x and "function" not in x for x in reasons["UsagePurpose"]] == [True, False] and len(reasons["DataUsageEndDefinition"]) == 1 and all("is not bound to any function" in x[-1] for x in reasons.values())
# ---------------------------------------------------------------- added functions, the policy engine alone (Sections 2, 3 and 4)
every = load("added-functions/results/every-clause.csv"); V = [r for r in every if r["added"] == "after the connector's own"]; ours_first = [r for r in every if r["added"] == "before the connector's own"]; whole = load("added-functions/results/whole-contracts.csv"); shipped = load("added-functions/results/shipped-registrations.csv")
assert [r["count"] for r in shipped if r["what"] == "clause forms and phases with two or more functions of any kind"] == ["0", "0"]      # "the connector itself never registers two functions"
pair = lambda r: (r["rule"], r["clause"], name.get(r["phase"], r["phase"])); selected_pairs = {pair(r) for r in A if r["release"] == new and r["announced"] == "will be checked"}; tried_pairs = {pair(r) for r in V if r["release"] == new}
assert tried_pairs == selected_pairs and len(selected_pairs) == sum(n(new, p, "named") for p in name.values()); missed_pairs = {pair(r) for r in V if r["release"] == new and r["printed preview"] == "unchanged" and r["preview names"] == "the connector's own function"}
assert all((r["calls to the connector's own function"], r["calls to the added function"]) == ("0", "1") for r in [*V, *whole]) and all((r["decision with the added function"] == "accepted") == ((r["added function says"] == "yes") != (r["rule"] == "prohibition")) for r in V)
both_ours = {pair(r) for r in V if r["release"] == new and r["preview names"] == "the added function"}; by_name = {pair(r) for r in V if r["release"] == new and r["registered"] == "under a fixed name"}      # "in the other 6, both preview and engine took ours"
assert by_name == missed_pairs and both_ours == selected_pairs - missed_pairs == {pair(r) for r in V if r["release"] == new and r["registered"] == "chooses its clauses itself"} and {pair(r) for r in ours_first if r["release"] == new} == missed_pairs
assert all((r["preview names"], r["calls to the connector's own function"], r["calls to the added function"]) == ("the added function", "1", "0") for r in ours_first)      # "with the order reversed, the disagreement was reversed, too"
def with_ours(contract, what, at=""):
    r, = [r for r in whole if r["release"] == new and r["contract"].startswith(contract) and r["added function"] == what and r["request at"] == at]; assert (r["printed preview"], r["preview names"]) == ("unchanged", "the connector's own function"); return r["decision with the added function"]
verb = {"refused": "refused", "accepted": "accepted"}; ban_yes, ban_no = with_ours("B:", "says yes"), with_ours("B:", "says no"); nine = with_ours("use for 30 days", "counts 720 hours", "2027-04-14T09:00:00Z"); assert ("permission", "DataUsageEndDurationDays", "delivery starts") in missed_pairs
said = {(r["release"], r["request at"]): r["decision without the added function"] for r in whole if r["contract"].startswith("use for 30 days")}
constants = (X / "added-functions/results/constant-functions.txt").read_text(); counted = lambda what: [int(x) for x in re.search(rf"^{what} +([\d ]+)$", constants, re.M).group(1).split()]
before, later, saved = counted("all before"), counted("all after"), counted("saved outcomes only before"); same, same_of = map(int, re.search(r"Deadline answers that stay the same: (\d+) of (\d+)", constants).groups())
assert before == [len(on_new), *[sum(r[k] == r["observed on two complete connectors"] for r in B if r["release"] == new) for k in ("default says", by_rule, "stated effects say (saved)")]] and saved[0] == len(protected) and later[0] == before[0] and same == same_of == len(answers) / 2
missed_new = [r for r in missed if r["release"] == new]; ninth, = [r for r in missed if r["release"] == old]; assert ninth in with_ban and mechanisms == 2 and before[0] - before[1] == len(missed_new)
told = [r["value"] for r in L[new] if r["contract"] == "use-30-days" and r["event"] == "reason"]; assert len(told) == runs and all(f"Constraint 'https://w3id.org/catenax/2025/9/policy/DataUsageEndDurationDays' EQ '30'" in x and "Permission constraints" in x and not re.search(r"UTC|2027|day one|count", x) for x in told)      # "not how the days were counted"
# ---------------------------------------------------------------- what the figures and the new sentences say
running = lambda c, t, v: O[c, f"running, 14 April {t}", v]["observed"]                                          # a delivery that was running before
def bar(c, v):                                                                    # Fig. 1: where the bar ends, in hours after midnight. 24 means that the delivery still ran when we looked last
    if running(c, "16:46", v) == "yes": return "24"
    if running(c, "00:00", v) == "no": return "0"
    assert running(c, "16:46", v) == "no" and full - midnight == timedelta(hours=16, minutes=45); return "16.75"
ending = {"24": "goes on", "0": "ends early", "16.75": "on time"}; mark = lambda c, t, v: {"delivered": "yes", "refused": "no"}[start(c, t, v)]; wording = {"use for 30 days": "use-30-days", "use until 16:45": "use-until-date"}
asked_at = sorted({q.split()[-1] for c, q, v in O if q.startswith("start, 14 April")}); assert asked_at == ["09:00", "16:46"]
assert bar("use-30-days", old) == bar("use-until-date", old) == "24" and bar("use-30-days", new) == "0" and bar("use-until-date", new) == "16.75"      # "goes on delivering", "stops at midnight", "stops on time"
who = (X / "after-the-second-review/results/who-answers.txt").read_text(); assert "looks" not in who.replace("looks       FrameworkAgreement", "").replace("looks       MembershipCredential", "") and who.count("always no   BaseConstraintFunction                             always returns true") == 2      # the functions of the bans return yes, too
placeholders = {v: {r["function"]: r for r in load(f"complete-connectors/results/placeholders-{v}.csv")} for v in (old, new)}; yes_always = lambda f, v: placeholders[v][f]["answer"] == "never changes" and placeholders[v][f]["comment calls it a placeholder that always returns true"] == "yes"
by = {(r["release"], r["rule"], r["clause"], r["phase"]): r["by"] for r in A}
assert all(yes_always(r["by"], r["release"]) == (r["real"] in ("always yes", "always no")) for r in A if r["phase"] == "delivery starts" and r["announced"] == "will be checked")      # "The source code calls the others placeholders"
assert all(yes_always(by[v, "permission", "UsagePurpose", "delivery starts"], v) for v in (old, new)) and all(yes_always(by[new, rule, "AffiliatesRegion", "negotiation"], new) for rule in ("permission", "prohibition"))
assert strict_right < len(answers) and d(effects)[0] == table[0] == groups and groups == len(added) * 2 * 2                    # all 16 groups right means that all answers are right; 4 clauses, 2 moments, 2 releases
F = {f: (here / f"figures/{f}.tex").read_text() for f in ("last-day", "three-parts", "same-names", "one-look-up", "new-preview", "who-can-tell")}
def kinds_in_order():                                                             # Fig. 3: receiver, deadlines, the others that are marked, left out
    group = lambda k: 3 if real[(new, *k, "delivery starts")][0] == "left out" else 1 if k[1] in added else 0 if real[(new, *k, "delivery starts")][1].startswith("looks at") else 2
    return sorted(forms, key=lambda k: (group(k), k))
letter = lambda v, k: "L" if real[(v, *k, "delivery starts")][0] == "left out" else "F" if real[(v, *k, "delivery starts")][1].startswith("looks at") else "C"
def journeys():                                                                   # Fig. 2: clause, release and moment, function, answer, meaning, go or stop, outcome
    out = []
    for v in (old, new):
        yes = said[v, "2027-04-14T09:00:00Z"] == "accepted"; done = start("use-30-days", "09:00", v) == "delivered"; assert yes == done
        out.append(("Use for 30 days", f"{v}, start", "always says yes" if yes_always(the_step["functionName"], v) else r"counts dates\\in UTC" if "UTC" in H[v, "start"]["facts looked at"] else "?", "yes" if yes else "no", r"permission\\holds" if yes else r"permission\\fails", "go" if done else "stop", r"data\\delivered" if done else r"request\\refused"))
    assert outcome_of[new, "19"] == "refused in the negotiation"; out.append(("Ban on affiliates", f"{new}, negotiation", "always says yes", "yes", r"ban is\\triggered", "stop", r"contract\\refused"))
    assert real[new, "permission", "DataUsageEndDefinition", "delivery runs"] == ("left out", "always no") and C_ended["observed"].endswith("ended by the monitor"); out.append(("No end date", f"{new}, running", "there is none", "--", r"counts as\\failed", "stop", r"delivery\\ended"))
    return out
def sources():                                                                    # Fig. 6: picture, name, what it is, what it says about the 30 days, and whether that is right for a request on 14 April at 09:00 with the newer release
    clause = "DataUsageEndDurationDays"; by_table = {r["release"]: r for r in load("deadlines/release-table/release-table.csv") if r["clause"] == clause}; judged = {"right": "right", "wrong": "wrong", "silent": "none"}
    verdict = {r["reader"]: judged[r["verdict"]] for r in G if (r["release"], r["clause"], r["moment"]) == (new, clause, "start")}; whole = lambda t: {(groups, 0, 0): "right", (0, groups, 0): "wrong"}[t]      # both tables: the same judgement in every group
    assert by_table[old]["the period ends"] == "never" and by_table[new]["the period ends"].startswith("at 00:00 UTC, N days after the calendar day") and midnight == datetime(signed.year, signed.month, signed.day) + timedelta(days=30)
    assert (by_table[old]["kept at the start of a delivery"], by_table[new]["kept at the start of a delivery"]) == ("no", "yes") and start("use-30-days", "09:00", new) == "refused" and verdict["preview with the four entries"] == whole(d(effects))
    return [("preview", "Today's preview", "the same in both releases", "``A function checks the 30 days.''", verdict["connector's preview, read with care"]),
            ("table", f"A table for {old}", "the other release", "``The 30 days never end.''", whole(other_table)), ("table", f"A table for {new}", "the installed release", f"``The 30 days end on {midnight:%-d April, %H:%M}.''", whole(table)),
            ("ours", "Our preview", "with two more lines", rf"``It says no from {midnight:%-d April, %H:%M}.\\Then new requests are refused.''", whole(d(effects)))]
def check_figures(F):
    bad, P = [], {f: t[t.index(r"\begin{tikzpicture}"):t.index(r"\end{tikzpicture}")] for f, t in F.items()}
    def expect(f, *texts): bad.extend(f"not in figures/{f}.tex: {x}" for x in texts if x not in P[f])
    def same(f, what, shown, right):
        if shown != right: bad.append(f"figures/{f}.tex, {what}: shows {shown}, should be {right}")
    n30, times = f"{the_step['functionName']}", r"0/00:00, 9/09:00, 16.75/16:45"
    # Fig. 1
    place = lambda key: [(float(y), x) for y, x in re.findall(r"(-[\d.]+)/\{?([^,{}]+)\}?", re.search(rf"\\foreach \\y/\\{key} in \{{(.*?)\}} (?:\{{|\\node)", P["last-day"])[1])]; shown = []
    for y, end, nine_, later_, words_ in re.findall(r"\\lane\{(-[\d.]+)\}\{([\d.]+)\}\{(\w+)\}\{(\w+)\}\{([^}]*)\}", P["last-day"]):
        nearest = lambda key: min(place(key), key=lambda p: abs(p[0] - float(y)))[1]; shown.append((nearest("release"), nearest("wording"), end, nine_, later_, words_))
    same("last-day", "bars and marks", shown, [(v, w, bar(c, v), mark(c, "09:00", v), mark(c, "16:46", v), ending[bar(c, v)]) for v in (old, new) for w, c in wording.items()])
    expect("last-day", times, f"56/{old}, 90.6/{new}", f"{{{signed:%-d March, %H:%M}}}", "{Use for 30 days}", f"On {full:%-d April}: {words[len({bar(c, v) for c in wording.values() for v in (old, new)})]} different endings", f"{{{n30[:20]}}}", f"{{{n30[20:]}}}", r"30 times 24\\[-0.3mm]hours are over")
    # Fig. 2
    same("three-parts", "the four clauses", re.findall(r"\\journey\{-[\d.]+\}" + r"\{([^{}]*)\}" * 7, P["three-parts"]), journeys())
    expect("three-parts", rf"{{{n30[:12]}\\{n30[12:24]}\\{n30[24:]}}}", rf"{{{by[new, 'prohibition', 'AffiliatesRegion', 'negotiation'][:16]}\\{by[new, 'prohibition', 'AffiliatesRegion', 'negotiation'][16:27]}\ldots}}", r"{left out:\\no function}", "{the same for both}")
    # Fig. 3
    order = kinds_in_order(); rows = dict(re.findall(r"\\kinds\{([\d.]+)\}\{-[\d.]+\}\{([A-Z,]+)\}", P["same-names"])); same("same-names", "the boxes", rows, {v: ",".join(letter(v, k) for k in order) for v in (old, new)})
    differ = [i + 1 for i, k in enumerate(order) if letter(old, k) != letter(new, k)]; assert {order[i - 1][1] for i in differ} == added and differ == list(range(differ[0], differ[-1] + 1))
    left_x, right_x = 24 + (differ[0] - 1) * 3.3, 24 + (differ[-1] - 1) * 3.3 + 2.8
    expect("same-names", f"both previews mark the same {n(new, 'delivery starts', 'named')} kinds of clause for a check", f"{{{n(new, 'delivery starts', 'out')} left out}}", f"({left_x:.1f},-20.6) -- ({right_x:.1f},-20.6)", "{deadlines}")
    # Fig. 4: the preview named the first function, the engine called the last one (checked above, in both orders)
    expect("one-look-up", r"{the connector's own,\\registered first}", r"{the added one,\\registered last}", r"{names} (19.3,-15.2)", r"{calls} (46.3,-25.6)")
    # Fig. 5
    expect("new-preview", f"Start of a delivery, release {new}", f"{{{n30}}}", "Use for 30 days", "Counts dates in UTC. The day of signing is day 1.", rf"Says no from \textbf{{{midnight:%-d April, %H:%M}}}.", "Once it says no, new requests are refused.", rf"\textbf{{until {full:%-d April, %H:%M}}}")
    # Fig. 6: what four sources say about the 30 days
    same("who-can-tell", "the four sources", re.findall(r"\\source\{-[\d.]+\}" + r"\{([^{}]*)\}" * 5, P["who-can-tell"]), sources())
    expect("who-can-tell", f"``Will the car maker get the data on {full:%-d April} at 09:00?''", rf"{{Release {new} is installed\\and will refuse the request.}}")
    return bad
row_of = lambda clause: [i + 1 for i, j in enumerate(journeys()) if j[0] == clause]; first_two, last_two = row_of("Use for 30 days"), row_of("Ban on affiliates") + row_of("No end date")
# ---------------------------------------------------------------- where they stand in the text
listed_at = {n(v, "offer is listed", col) for v in (old, new) for col in ("named", "fact")}; assert len(listed_at) == 1      # in both releases, every function marked for the listing looks at a fact
rules = [
 f"For the start of a delivery, both previews named the same {same_names} functions, one of them for the 30 days",
 f"Only {n(old, 'delivery starts', 'fact')} of the {same_names} functions look at the receiver or the date in one release, and {n(new, 'delivery starts', 'fact')} in the other",
 f"one release still delivered after {30 * 24} hours, and the other stopped {early[0]} hours and {early[1]} minutes before that, because it counts calendar days",
 f"on {signed:%-d March %Y at %H:%M} (all times are in UTC). On the last morning, {full:%-d April} at 09:00, the car maker asks for the data once more",
 f"marks are new requests at {asked_at[0]} and {asked_at[1]} (check: delivered, cross: refused). Same results in {words[runs]} runs of each release",
 f"Release {old} goes on delivering, even after {30 * 24} hours (30 times 24). Release {new} has already stopped at midnight, because it counts calendar days and takes the day of signing as the first. If the contract names the end as a time, {full:%-d April at %H:%M}, release {new} stops on time",
 "for the start of a delivery, the previews of both releases look the same for the 30 days",
 f"two release lines that exist side by side: {new} of August 2026, and {old}, the December 2026 update of the earlier line",
 f"set the clock forward to {full:%-d April}, and asked for the data", f"In {new}, running deliveries were checked every five seconds, as in the developers' tests; the default is one hour", "all predictions were right",
 f"has {len(types)} types of clauses. {Words[both_kinds]} of them can be a permission or a ban, so we count {len(forms)} kinds of clause",
 f"The first thing that decides is the rule in the function (rows {first_two[0]} and {first_two[1]}). For the 30 days, both previews name the same function. In {old}, it says yes without looking at the clock. In {new}, it compares dates: {signed:%-d March} is day one, {day30:%-d April} is day 30, and from {midnight:%-d April at %H:%M} it says no",
 f"In {new}, ``until {full:%-d April, %H:%M}'' is marked for a check just like the 30 days, but lets the request at 09:00 {'pass' if start('use-until-date', '09:00', new) == 'delivered' else 'fail'}",
 f"The engine then gives the answer its meaning (rows {last_two[0]} and {last_two[1]})", f"In {new}, the functions for both always say yes", f"In {new}, ``no end date'' has no function while a delivery is running",
 f"All {len(forms)} kinds of clause at the start of a delivery",
 f"both previews agree on all {len(forms)} kinds of clause: they mark the same {n(new, 'delivery starts', 'named')} for a check and name the same functions. But only {n(old, 'delivery starts', 'fact')} of these functions look at a fact in {old}, and {n(new, 'delivery starts', 'fact')} in {new}. The {len(added)} new ones are the deadlines",
 f"In the negotiation, {new} marks {n(new, 'negotiation', 'named')} kinds, and again only {n(new, 'negotiation', 'fact')} functions look at a fact. When offers are listed, all {listed_at.pop()} marked functions do. While a delivery is running, the previews do differ: {old} leaves the deadlines out",
 f"Both manuals list the {words[len(added)]} deadline clauses", f"we gave the engine of {new} a second function for the same clause",
 f"We tried all {len(selected_pairs)} combinations of clause and moment that the preview marks for a check, and the name was wrong in {len(missed_pairs)}. Our 30 days are among these: with an added function that counts {30 * 24} hours, the engine {nine} the request at 09:00, under the same preview. These are not {len(missed_pairs)} faults but one mechanism",
 f"from the code and the tests of {new}", f"the request at 09:00 will be {start('use-30-days', '09:00', new)}. It can name {full:%-d April at %H:%M} instead, and show the preview to the car maker. With release {old}, the lines would say: always yes, stops nothing",
 f"about {words[len(added)]} deadline clauses at {len(M)} planned times in total, at the start and while running, in both releases. The correct table and our two lines foresee all {len(answers)} answers", f"Of the {groups} combinations of clause, moment, and release, today's preview settles only {d(today)[0]}. But the table has to be the right one. The table for the other release makes mistakes in all {other_table[1]} combinations",
 f"We looked back at {cases} earlier cases on complete connectors", f"Then {c(facts)[0]} predictions are right. With the stated effects, all {c(effects)[0]} are right. But with one more simple rule, found in hindsight, {hit(by_rule)} are right, too: the tested bans always block",
 f"what will happen on {full:%-d April} at 09:00? Not from today's preview",
 f"{Words[len(protected)]} of the {cases} earlier cases use protected examples", f"The other {rest} can be recalculated from the archive"]
assert hit("default says", here_too) == public(facts) and len(still_missed) == 1 and all(start(k, t, old) == "delivered" for k in ("use-30-days", "use-until-date") for t in ("09:00", "16:46")) and asked[0] == groups and len(protected) == cases - rest and public(effects) == rest
assert d(effects) == d(facts) == table == (groups, 0, 0) and later[1] == later[0] and len(missed) - len(missed_new) == 1 and other_table == (0, groups, 0)
# ---------------------------------------------------------------- the guide for the reviewers: the full scoreboard, which the paper leaves out
part = lambda k: tuple(sum(r["verdict"] == w for r in shown if r["reader"] == k) for w in ("right", "wrong", "silent")); others = [r for r in load("what-each-entry-adds/other-solutions-contracts.csv") if r["contract"] in C and (r["release"], r["contract"]) in {(x["release"], x["contract"]) for x in shown}]
part_of = lambda k: tuple(sum(r["verdict"] == w for r in others if r["reader"] == k) for w in ("right", "wrong", "silent")); goes_on = [r["observed on two complete connectors"] == "agreed, keeps running" for r in here_too]
slash = lambda t: "not evaluated" if t is None else " / ".join(map(str, t)); two = lambda right, total: (right, total - right, 0)
scores = [("Preview of today, cautious reading", d(today), part(today), c(today)), ("Preview of today, names trusted", names[:3], part_of("names trusted"), names[3:]), ("Manuals and release notes, as we read them", papers, None, None), ("A correct list of the active checks", listed[:3], part_of("correct list of checked clauses"), listed[3:]),
          ("A correct table for the installed release", table, None, None), ("The table for the other release", other_table, None, None), ("The policy engine itself", asked[:3], part_of("dry run"), asked[3:]), ("Always \"the delivery goes on\"", None, two(sum(goes_on), rest), two(ends["agreed, keeps running"], cases)),
          ("Facts and rule, with the default for the effect", d(facts), part(facts), c(facts)), ("The same, and the rule for bans", None, two(hit(by_rule, here_too), rest), two(hit(by_rule), cases)), ("Facts and rule, with stated effects", d(effects), part(effects), c(effects))]
in_guide = [*[f"| {what} | " + " | ".join(map(slash, cells)) + " |" for what, *cells in scores], f"{strict_right} correct answers, {strict_open} open ones", f"they cover {len(covered)} of the {len(types)} types of clauses", f"{ran.count(3)} cases ran three times", f"{len(changed)} of the {len(answers)} answers change, in {len(changed_groups)} groups", f"signed at {morning}",
            f"{len(missed_pairs)} of the {len(selected_pairs)} pairs with 0.13.0",
            f"Of the {names[1]} wrong groups, {constant} have a constant function in {old}, and {calendar} count calendar days in {new}", f"gets the {listed[1]} groups with days in {new} wrong", f"The {len(missed)} errors of the default are {len(with_ban)} contracts with a ban, one of them with {old}, and the contract without an end date", f"right in {hit('default says', here_too)}, {hit(by_rule, here_too)} and {public(effects)} of the {rest} cases, and in {hit('default says')}, {hit(by_rule)} and {hit('stated effects say (saved)')} of all {cases}"]
guide = re.sub(r"\s+", " ", (here / "reviewers-guide.md").read_text().replace("**", "")); wrong_labels = check_figures(F) + ["not in the guide: " + x for x in in_guide if x not in guide]
# numbers that are not results: the story, names of releases, sources
story = [r"\b30 days", r"\b30-day\b", r"\b720 hours", r"until 2036", r"After 30 Days", r"at 09:00\b", r"Font Awesome Free 5\b", r"CC BY 4\.0"]
def plain(tex):
    t = re.sub(r"(?<!\\)%.*", "", tex); t = t[t.index(r"\title{"):t.index(r"\bibliographystyle")]
    t = re.sub(r"~?\\(cite|label|ref|includegraphics|vspace|hspace|begin|end)(\[[^]]*\])?\{[^}]*\}(\[!?\w\])?(\{@\{\}[^\n]*)?", " ", t); t = re.sub(r"\\multicolumn\{\d\}\{[^{}]*(\{[^{}]*\}[^{}]*)*\}", " ", t)
    t = re.sub(r"\\(emph|textbf|para|section|subsection|caption|footnote|title|titlerunning|author|institute|authorrunning|todo|keywords|texttt|rlap)\*?", " ", t); t = re.sub(r"\\(toprule|midrule|bottomrule|addlinespace|allowbreak|centering|item|and|maketitle|quad|qquad|enspace|cmidrule|ldots)\b", " ", t)
    t = t.replace(r"\\", " ").replace("~", " ").replace(r"\ ", " "); t = re.sub(r"[{}]", "", t); t = re.sub(r"\((Table|Fig\.|Section)\s*\)", " ", t); return re.sub(r"\s+([.,;:)*])", r"\1", re.sub(r"\s+", " ", t))
def check(tex):
    t = plain(tex); bad = []
    for r in rules:
        q = re.sub(r"\s+", " ", r).strip()
        if q not in t: bad.append("not in the text: " + q[:190])
        t = t.replace(q, " # ", 1)
    for s in story: t = re.sub(s, " ", t)
    return bad + ["no rule for this number: ..." + t[max(0, m.start() - 50):m.end() + 30] + "..." for m in re.finditer(r"\d[\d.,:]*", t)]
tex = (here / "main.tex").read_text(); bad = check(tex) + wrong_labels
def noticed(change): return bool(check(tex[:change[0]] + change[1] + tex[change[2]:]))
def figure_changes():                                                             # each release, mark, letter, count, time and outcome in the lines that carry results, changed once
    swap = {old: new, new: old, "yes": "no", "no": "yes", "go": "stop", "stop": "go", "F": "C", "C": "F", "L": "C", "goes on": "on time", "on time": "goes on", "ends early": "on time", "holds": "fails", "fails": "holds", "delivered": "refused", "refused": "delivered", "right": "wrong", "wrong": "right", "none": "right", "never": "soon"}
    for f, t in F.items():
        for line in re.finditer(r"^.*$", t[:t.index(r"\end{tikzpicture}")], re.M):
            s = line.group()
            if s.lstrip().startswith("%"): continue
            if not re.match(r"\s*\\(lane|journey|kinds|source)\{-?\d", s) and not re.search(r"April|March, 1|/0\.1[23]|kinds of clause for|left out\}|[Rr]elease 0|DaysConstraint|DurationDays|AffiliatesRegion|day 1|hours are over|use until", s): continue
            skip = re.match(r"\s*\\(lane|journey|kinds|source)\{([\d.]+\}\{)?-?[\d.]+\}", s); begin = skip.end() if skip and not s.lstrip().startswith(r"\kinds") else 0      # the first argument is only a place on the page
            for m in re.finditer(r"0\.1[23]\.\d|(?<![-.\d(,+*/x])\b\d+(?::\d\d)?\b(?!\.\d|[-)*,]|mm)|\b(?:goes on|on time|ends early|holds|fails|delivered|refused|yes|no|go|stop|never)\b|(?<=\{)(?:right|wrong|none)(?=\})|(?<=[{,])[FCL](?=[,}])", s):
                if m.start() < begin or "node[" in s[:m.start()] and s[:m.start()].count("[") > s[:m.start()].count("]"): continue
                x = m.group(); yield f, line.start() + m.start(), swap.get(x) or str(int(x[0]) + 1) + x[1:], line.start() + m.end()
if len(sys.argv) > 1 and sys.argv[1] == "mutate":
    from concurrent.futures import ProcessPoolExecutor
    assert not bad, bad; body = tex.index(r"\begin{abstract}"); stop = tex.index(r"\bibliographystyle"); changes = []
    for m in re.finditer(r"\d+", tex):
        line = tex[tex.rfind("\n", 0, m.start()) + 1:tex.find("\n", m.end())]
        if not body < m.start() < stop or "begin{tabular}" in line or re.search(r"multicolumn\{\d$", tex[:m.end()][-14:]) or re.search(r"(cite\{|,)[a-z]+\d+$", tex[max(0, m.start() - 60):m.end()]): continue
        changes.append((m.start(), str(int(m.group()) + 1).zfill(len(m.group())), m.end()))
    for a, b in ((old, new), (new, old)): changes += [(m.start(), b, m.end()) for m in re.finditer(re.escape(a), tex) if body < m.start() < stop]
    with ProcessPoolExecutor() as pool: seen = list(pool.map(noticed, changes, chunksize=8))
    for (i, other, j), ok in zip(changes, seen):
        if not ok: print("NOT NOTICED:", tex[max(0, i - 60):j + 40].replace("\n", " "), "->", other)
    drawn = [(f, i, other, j, bool(check_figures({**F, f: F[f][:i] + other + F[f][j:]}))) for f, i, other, j in figure_changes()]
    for f, i, other, j, ok in drawn:
        if not ok: print(f"NOT NOTICED in figures/{f}.tex:", F[f][max(0, i - 40):j + 30].replace("\n", " "), "->", other)
    print(f"text: {len(changes)} numbers and releases changed one at a time, {sum(seen)} noticed, {len(seen) - sum(seen)} missed"); print(f"figures: {len(drawn)} marks, numbers and releases changed one at a time, {sum(x[-1] for x in drawn)} noticed, {sum(not x[-1] for x in drawn)} missed")
    sys.exit(0 if all(seen) and all(x[-1] for x in drawn) else 1)
print("\n".join(bad) or f"all numbers agree with the result files ({len(rules)} rules for the text, 6 figures, {len(in_guide)} rules for the guide)"); sys.exit(1 if bad else 0)
