"""Check the synthetic withdrawal histories in withdrawal/histories.json.

    python -m withdrawal.check [--fixture PATH] [--tex DIR]

The fixture is a hand-written illustration of the worked example in the withdrawal draft
(paper/sections/04_histories.tex). It holds no field data, and its ticks only order
events: they are not seconds. Each history lists the messages between the dispatch
service and the volunteer's phone, with the tick at which each was sent and, if at all,
delivered; local events at the phone or the volunteer; and an observation record with the
volunteer's scripted outcome, which the console never reads.

The console of a history, up to a tick, is the list of messages that the dispatch service
sent and received up to that tick. Evidence at the console that a withdrawal (a, v)
reached the volunteer is graded "none" < "device receipt" < "person's ack". Under the
matching rule (paper, Section III), a reply counts only if it is a receipt or an
acknowledgment that names assignment a and version v or a later one. The naive rule,
used only for the negative control, counts any reply about assignment a that arrives
after the withdrawal was sent as an acknowledgment.

The checks, about this fixture only:

  PAIR-SAME-VIEW          the two histories of the pair give the console the same records
                          up to the decision tick
  PAIR-OUTCOMES-DIFFER    their scripted outcomes differ
  PAIR-NO-EVIDENCE        under the matching rule, the console holds no evidence of the
                          withdrawal in either history
  PAIR-RULES-WRONG        each named console rule decides the same in both histories and
                          contradicts the scripted outcome of at least one of them
  CONTROL-VIEW-DIFFERS    the control's console records differ from those of the pair
  CONTROL-ACK-MATCHES     the control's console holds a person's acknowledgment of the
                          withdrawal's assignment and version
  NC-STALE-IGNORED        in the negative control a reply arrives after the withdrawal was
                          sent, and the matching rule finds no evidence in it
  NC-NAIVE-RULE-CAUGHT    in the negative control the naive rule reports an acknowledgment
                          while the scripted volunteer is still on the way

The checks say nothing about real dispatch, real networks or real volunteers. Exit status
is 1 if a check fails and 2 if the fixture is malformed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "withdrawal" / "histories.json"

SENDER = {
    "alert": "dispatch",
    "withdraw": "dispatch",
    "accept": "phone",
    "receipt": "phone",
    "ack": "phone",
}
ENDPOINTS = {"dispatch", "phone"}
LOCAL_PARTIES = {"phone", "volunteer"}
OUTCOMES = {"stood-down": "stood down", "still-en-route": "still on the way"}
EVIDENCE = ["none", "device receipt", "person's ack"]

# One console record: (tick, "sent" or "received", kind, assignment, version).
Record = tuple[int, str, str, str, int]


class FixtureError(Exception):
    """The fixture itself is malformed. Never a check outcome."""


@dataclass(frozen=True)
class Result:
    check: str
    passed: bool
    detail: str


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise FixtureError(msg)


def _is_tick(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def validate(fx: dict) -> None:
    """Raise FixtureError unless the fixture is well formed and causally possible."""
    keys = ("assignment", "withdrawal_version", "decision_tick", "pair")
    for key in (*keys, "control", "negative_control", "histories"):
        _need(key in fx, f"missing top-level key {key!r}")
    _need(_is_tick(fx["decision_tick"]), "decision_tick must be a non-negative integer")
    ids = [h.get("id") for h in fx["histories"]]
    _need(len(ids) == len(set(ids)), "history ids must be unique")
    _need(len(fx["pair"]) == 2, "the pair must name two histories")
    for hid in (*fx["pair"], fx["control"], fx["negative_control"]):
        _need(hid in ids, f"unknown history {hid!r}")
    for h in fx["histories"]:
        _validate_history(fx, h)


def _validate_history(fx: dict, h: dict) -> None:
    hid = h["id"]
    for m in h["messages"]:
        kind = m.get("kind")
        _need(kind in SENDER, f"{hid}: unknown message kind {kind!r}")
        _need(
            m.get("from") == SENDER[kind],
            f"{hid}: {kind} must come from {SENDER[kind]}",
        )
        _need(
            m.get("to") in ENDPOINTS - {m["from"]}, f"{hid}: bad recipient for {kind}"
        )
        _need(
            isinstance(m.get("a"), str) and m["a"] != "",
            f"{hid}: {kind} names no assignment",
        )
        _need(_is_tick(m.get("v")) and m["v"] >= 1, f"{hid}: {kind} has no version")
        _need(_is_tick(m.get("sent")), f"{hid}: {kind} has no send tick")
        d = m.get("delivered")
        _need(
            d is None or (_is_tick(d) and d >= m["sent"]),
            f"{hid}: {kind} arrives early",
        )
        if m["from"] == "phone":
            # The phone can only answer a message that has reached it.
            answers = {
                "accept": {"alert"},
                "ack": {"withdraw"},
                "receipt": {"alert", "withdraw"},
            }
            _need(
                any(
                    x["to"] == "phone"
                    and x["kind"] in answers[kind]
                    and (x["a"], x["v"]) == (m["a"], m["v"])
                    and x["delivered"] is not None
                    and x["delivered"] <= m["sent"]
                    for x in h["messages"]
                ),
                f"{hid}: {kind} of {m['a']} v{m['v']} answers nothing the phone received",
            )
    sends = {m["sent"] for m in h["messages"] if m["from"] == "dispatch"}
    arrivals = {
        m["delivered"]
        for m in h["messages"]
        if m["to"] == "dispatch" and m["delivered"] is not None
    }
    _need(
        not sends & arrivals,
        f"{hid}: a reply reaches dispatch in a tick in which it sends",
    )
    withdrawals = [
        m
        for m in h["messages"]
        if (m["kind"], m["a"], m["v"])
        == ("withdraw", fx["assignment"], fx["withdrawal_version"])
    ]
    _need(
        len(withdrawals) == 1 and withdrawals[0]["sent"] < fx["decision_tick"],
        f"{hid}: needs exactly one withdrawal of the assignment, sent before the decision",
    )
    for e in h.get("local", []):
        ok = e.get("party") in LOCAL_PARTIES and _is_tick(e.get("tick"))
        _need(ok, f"{hid}: bad local event {e!r}")
    obs = h.get("observation", {})
    _need(obs.get("outcome") in OUTCOMES, f"{hid}: the observation needs an outcome")
    _need(
        "scripted" in obs.get("recorded_by", ""), f"{hid}: the outcome must be scripted"
    )
    _need(
        obs.get("visible_at_console") is False, f"{hid}: the outcome must stay unseen"
    )


def load(path: Path = FIXTURE) -> dict:
    fx = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(fx)
    return fx


def digest(path: Path = FIXTURE) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def console(h: dict, until: int) -> list[Record]:
    """What the dispatch console records up to tick `until`: what it sent, what reached it."""
    out: list[Record] = []
    for m in h["messages"]:
        if m["from"] == "dispatch" and m["sent"] <= until:
            out.append((m["sent"], "sent", m["kind"], m["a"], m["v"]))
        if (
            m["to"] == "dispatch"
            and m["delivered"] is not None
            and m["delivered"] <= until
        ):
            out.append((m["delivered"], "received", m["kind"], m["a"], m["v"]))
    return sorted(out)


def evidence(view: list[Record], a: str, v: int, naive: bool = False) -> str:
    """The strongest evidence in a console view that the withdrawal (a, v) reached the
    volunteer, under the matching rule or, with naive=True, under the naive rule."""
    sent = [t for t, d, k, x, w in view if (d, k, x, w) == ("sent", "withdraw", a, v)]
    if not sent:
        return EVIDENCE[0]
    level = 0
    for t, d, k, x, w in view:
        if d != "received" or t <= sent[0] or x != a:
            continue
        if naive:
            level = 2
        elif w >= v and k in ("receipt", "ack"):
            level = max(level, 1 if k == "receipt" else 2)
    return EVIDENCE[level]


def withdrawn_once_sent(view: list[Record], a: str, v: int) -> str:
    sent = any((d, k, x, w) == ("sent", "withdraw", a, v) for _, d, k, x, w in view)
    return "stood-down" if sent else "still-en-route"


def responding_until_acknowledged(view: list[Record], a: str, v: int) -> str:
    return "stood-down" if evidence(view, a, v) == "person's ack" else "still-en-route"


RULES: dict[str, Callable[[list[Record], str, int], str]] = {
    "withdrawn once sent": withdrawn_once_sent,
    "responding until acknowledged": responding_until_acknowledged,
}


def run_checks(fx: dict) -> list[Result]:
    a, v, tick = fx["assignment"], fx["withdrawal_version"], fx["decision_tick"]
    hist = {h["id"]: h for h in fx["histories"]}
    view = {hid: console(h, tick) for hid, h in hist.items()}
    outcome = {hid: h["observation"]["outcome"] for hid, h in hist.items()}
    p, q = fx["pair"]
    c, n = fx["control"], fx["negative_control"]
    res: list[Result] = []

    same = view[p] == view[q]
    res.append(
        Result("PAIR-SAME-VIEW", same, f"{len(view[p])} records each by tick {tick}")
    )
    differ = outcome[p] != outcome[q]
    res.append(Result("PAIR-OUTCOMES-DIFFER", differ, f"{outcome[p]} / {outcome[q]}"))
    ev = [evidence(view[p], a, v), evidence(view[q], a, v)]
    res.append(Result("PAIR-NO-EVIDENCE", ev == ["none", "none"], " / ".join(ev)))

    ok, notes = True, []
    for name, rule in RULES.items():
        verdict = {hid: rule(view[hid], a, v) for hid in (p, q)}
        wrong = [hid for hid in (p, q) if verdict[hid] != outcome[hid]]
        ok = ok and len(set(verdict.values())) == 1 and len(wrong) >= 1
        notes.append(f"'{name}' wrong in {', '.join(wrong) or 'neither'}")
    res.append(Result("PAIR-RULES-WRONG", ok, "; ".join(notes)))

    differs = view[c] != view[p] and view[c] != view[q]
    res.append(
        Result(
            "CONTROL-VIEW-DIFFERS", differs, f"{len(view[c])} records by tick {tick}"
        )
    )
    ev_c = evidence(view[c], a, v)
    ack_ok = ev_c == "person's ack" and outcome[c] == "stood-down"
    res.append(Result("CONTROL-ACK-MATCHES", ack_ok, f"{ev_c}; scripted {outcome[c]}"))

    sent_n = min(t for t, d, k, _, _ in view[n] if (d, k) == ("sent", "withdraw"))
    late = [r for r in view[n] if r[1] == "received" and r[0] > sent_n]
    ev_n = evidence(view[n], a, v)
    stale_ok = bool(late) and ev_n == "none"
    res.append(
        Result(
            "NC-STALE-IGNORED", stale_ok, f"{len(late)} late reply; matching: {ev_n}"
        )
    )
    naive = evidence(view[n], a, v, naive=True)
    caught = naive == "person's ack" and outcome[n] == "still-en-route"
    res.append(
        Result("NC-NAIVE-RULE-CAUGHT", caught, f"naive: {naive}; scripted {outcome[n]}")
    )
    return res


_LABEL = {
    ("sent", "alert"): "alert v{v} sent",
    ("received", "accept"): "accept v{v}",
    ("sent", "withdraw"): "withdrawal v{v} sent",
    ("received", "receipt"): "receipt v{v}",
    ("received", "ack"): "ack v{v}",
}


def _rows(fx: dict) -> tuple[list[str], list[list[str]], list[str], list[str]]:
    """Column names, one row per console tick (then the decision), evidence, outcomes."""
    a, v, tick = fx["assignment"], fx["withdrawal_version"], fx["decision_tick"]
    hist = {h["id"]: h for h in fx["histories"]}
    order = [*fx["pair"], fx["control"], fx["negative_control"]]
    view = {hid: console(hist[hid], tick) for hid in order}
    cells: dict[str, dict[int, list[str]]] = {}
    for hid in order:
        seen: set[tuple[str, str, str, int]] = set()
        by_tick: dict[int, list[str]] = {}
        for t, d, k, x, w in view[hid]:
            text = _LABEL.get((d, k), k + " v{v} " + d).format(v=w)
            if (d, k, x, w) in seen:
                text += " again"
            seen.add((d, k, x, w))
            by_tick.setdefault(t, []).append(text if x == a else f"{x}: {text}")
        cells[hid] = by_tick
    ticks = sorted({t for hid in order for t in cells[hid]})
    rows = [
        [str(t)] + ["; ".join(cells[hid].get(t, [])) or "--" for hid in order]
        for t in ticks
    ]
    rows.append([str(tick)] + ["decision"] * len(order))
    names = [hid.removeprefix("WD-") for hid in order]
    ev = [evidence(view[hid], a, v) for hid in order]
    out = [OUTCOMES[hist[hid]["observation"]["outcome"]] for hid in order]
    return names, rows, ev, out


def render_text(fx: dict) -> str:
    names, rows, ev, out = _rows(fx)
    table = [["tick", *names], *rows, ["evidence", *ev], ["scripted", *out]]
    widths = [max(len(r[i]) for r in table) for i in range(len(table[0]))]
    return "\n".join(
        "  ".join(c.ljust(w) for c, w in zip(r, widths, strict=True)) for r in table
    )


def render_tex(fx: dict, results: list[Result], fixture_digest: str) -> tuple[str, str]:
    names, rows, ev, out = _rows(fx)
    head = "% Generated by withdrawal/check.py from withdrawal/histories.json. Do not edit."
    cols = "@{}l" + ">{\\raggedright\\arraybackslash}X" * len(names) + "@{}"
    lines = [
        head,
        "\\begin{tabularx}{\\linewidth}{" + cols + "}",
        "\\toprule",
        "Tick & " + " & ".join(f"\\textbf{{{n}}}" for n in names) + " \\\\",
        "\\midrule",
        *(" & ".join(r) + " \\\\" for r in rows),
        "\\midrule",
        "Evidence & " + " & ".join(ev) + " \\\\",
        "Outcome$^{*}$ & " + " & ".join(out) + " \\\\",
        "\\bottomrule",
        "\\end{tabularx}",
    ]
    macros = [
        head,
        f"\\newcommand{{\\WdHistoryCount}}{{{len(fx['histories'])}}}",
        f"\\newcommand{{\\WdDecisionTick}}{{{fx['decision_tick']}}}",
        f"\\newcommand{{\\WdChecksRun}}{{{len(results)}}}",
        f"\\newcommand{{\\WdChecksPassed}}{{{sum(r.passed for r in results)}}}",
        f"\\newcommand{{\\WdFixtureDigest}}{{{fixture_digest}}}",
    ]
    return "\n".join(lines) + "\n", "\n".join(macros) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--fixture", type=Path, default=FIXTURE)
    ap.add_argument(
        "--tex", type=Path, help="write withdrawal_table.tex and _macros.tex here"
    )
    args = ap.parse_args(argv)
    try:
        fx = load(args.fixture)
    except (FixtureError, KeyError, TypeError, ValueError) as e:
        print(f"withdrawal: malformed fixture: {e}", file=sys.stderr)
        return 2
    results = run_checks(fx)
    print(render_text(fx))
    print()
    for r in results:
        print(f"{'PASS' if r.passed else 'FAIL'}  {r.check:<21} {r.detail}")
    passed = sum(r.passed for r in results)
    fd = digest(args.fixture)
    print(
        f"withdrawal: {passed} of {len(results)} checks pass (synthetic fixture {fd})"
    )
    if args.tex:
        table, macros = render_tex(fx, results, fd)
        args.tex.mkdir(parents=True, exist_ok=True)
        (args.tex / "withdrawal_table.tex").write_text(table, encoding="utf-8")
        (args.tex / "withdrawal_macros.tex").write_text(macros, encoding="utf-8")
        print(
            f"withdrawal: wrote {args.tex}/withdrawal_table.tex and withdrawal_macros.tex"
        )
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
