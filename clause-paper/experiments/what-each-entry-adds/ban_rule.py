#!/usr/bin/env python3
"""One more rule for the reader with default effects: what if it also knew how the tested bans behave? A look back, 27 December 2026.

This is no forecast. All outcomes were known, and ChatGPT (OpenAI) had proposed and counted this comparison while it reviewed the paper.
It is no test of today's preview either, and no general rule about bans: somebody first had to find out that in both releases the functions
of all tested bans say yes, whatever the contract says (../after-the-second-review/results/who-answers.txt).

  default     the reader "preview + facts" of compare.py: a clause that is filtered, or whose function returns a constant, does no harm
  ban rule    the same reader, but it expects that a contract with a ban is refused in the negotiation

For 31 of the 36 cases the contract is here (../complete-connectors/clause-contracts.json). Their default answer is worked out again from the
contract and has to agree with the saved one. The contracts of the five other cases are protected. For them the program takes the saved default
answer (contracts.csv) and the number of bans (../engine-only/results/official-examples.csv, column "bans").
The observed outcomes are read last, when all 36 answers are fixed. They never decide which answer changes.

Usage: python3 ban_rule.py          compares with ban-rule.csv and ban-rule-counts.csv and writes nothing. Exit code 1 if something differs
       python3 ban_rule.py write    writes these two files"""
import csv, json, sys
from pathlib import Path

me = Path(__file__).resolve().parent
up = me.parent
REFUSED, ENDED, GOES_ON = "refused in the negotiation", "agreed, started, then ended by the monitor", "agreed, keeps running"


def load(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def clauses(contract):
    """Every single condition of a contract: (kind of rule, clause, value)"""
    def walk(x):
        if isinstance(x, dict):
            if "leftOperand" in x:
                yield x["leftOperand"].split("/")[-1].split(":")[-1], str(x["rightOperand"])
            for y in x.values():
                yield from walk(y)
        elif isinstance(x, list):
            for y in x:
                yield from walk(y)
    return [(rule, *c) for rule in ("permission", "prohibition", "obligation") for c in walk(contract.get(rule, []))]


def saved_answers(reader):
    """What a reader of compare.py said. The two columns with the outcome and the verdict stay unread."""
    rows = [r for r in load(me / "contracts.csv") if r["reader"] == reader]
    answers = {(r["release"], r["contract"]): r["the reader says"] for r in rows}
    assert len(answers) == len(rows) == 36, reader
    return answers


# ---------------------------------------------------------------- 1. the answers
measured = {(r["release"], r["rule"], r["clause"], r["phase"]): r["real"] for r in load(up / "engine-only/results/announced-or-real.csv")}
contracts = {c["id"]: c["contract"] for c in json.loads((up / "complete-connectors/clause-contracts.json").read_text(encoding="utf-8"))}
counted = {r["example"]: int(r["bans"]) for r in load(up / "engine-only/results/official-examples.csv") if r["release"] == "0.13.0"}
saved_default, stated = saved_answers("preview + facts"), saved_answers("preview + facts + effect")
assert saved_default.keys() == stated.keys()


def default(release, contract):
    """Only a check of the date can say no, and only when the date has passed. One end date passed while these contracts were watched: NOW+30s."""
    ended = any(value == "NOW+30s" and "date" in measured[release, rule, clause, "delivery runs"] for rule, clause, value in clauses(contract))
    return ENDED if ended else GOES_ON


rows = []
for release, name in saved_default:
    here = name in contracts
    if here:
        bans, first = sum(rule == "prohibition" for rule, _, _ in clauses(contracts[name])), default(release, contracts[name])
        assert first == saved_default[release, name], f"the default answer for {name} on {release} is not the saved one"
    else:
        bans, first = counted[name], saved_default[release, name]
    rows.append({"release": release, "contract": name, "contract is here": "yes" if here else "no", "bans": bans, "default says": first,
                 "with the rule for bans": REFUSED if bans else first, "stated effects say (saved)": stated[release, name]})

# ---------------------------------------------------------------- 2. the outcomes, only now
seen = {(v, r["contract"]): r["observed"] for v in ("0.12.4", "0.13.0") for r in load(up / f"complete-connectors/results/observed-{v}.csv") if r["contract"] != "contract"}
assert seen.keys() == saved_default.keys(), "a case without an observation, or an observation without a case"
READERS = ("default says", "with the rule for bans", "stated effects say (saved)")
for r in rows:
    r["observed on two complete connectors"] = seen[r["release"], r["contract"]]
right = lambda some, reader: sum(r[reader] == r["observed on two complete connectors"] for r in some)
parts = (("contract is here", [r for r in rows if r["contract is here"] == "yes"]), ("only the saved answer is here", [r for r in rows if r["contract is here"] == "no"]), ("all cases", rows))
counts = [{"cases": name, "how many": len(some), **{f"right: {reader}": right(some, reader) for reader in READERS}} for name, some in parts]

print(f"{'':32}{'cases':>6}{'default':>10}{'+ rule for bans':>18}{'stated effects':>17}")
for c in counts:
    n = list(c.values())
    print(f"{n[0]:32}{n[1]:>6}{n[2]:>10}{n[3]:>18}{n[4]:>17}")
print("\nanswers that the rule changes:", ", ".join(f"{r['contract']} ({r['release']})" for r in rows if r["default says"] != r["with the rule for bans"]))
for r in rows:
    if r["with the rule for bans"] != r["observed on two complete connectors"]:
        print(f"still wrong: {r['contract']} ({r['release']}). The reader says '{r['with the rule for bans']}', observed was '{r['observed on two complete connectors']}'")

# ---------------------------------------------------------------- 3. the saved files
bad = 0
for file, table in (("ban-rule.csv", rows), ("ban-rule-counts.csv", counts)):
    if sys.argv[1:] == ["write"]:
        with (me / file).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(table[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    elif load(me / file) != [{k: str(v) for k, v in r.items()} for r in table]:
        bad = 1
        print(f"DIFFERS from the saved {file}")
if not bad:
    print("\nwritten: ban-rule.csv, ban-rule-counts.csv" if sys.argv[1:] == ["write"] else "\nthe same as the saved files")
sys.exit(bad)
