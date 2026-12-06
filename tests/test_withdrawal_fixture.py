"""The synthetic withdrawal fixture (withdrawal/histories.json): its checks, mutations
that each check must notice, and the generated paper files. See withdrawal/README.md."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

from withdrawal.check import (
    FIXTURE,
    FixtureError,
    digest,
    load,
    render_tex,
    run_checks,
    validate,
)

GENERATED = Path(__file__).resolve().parent.parent / "paper" / "generated"


def _history(fx: dict, hid: str) -> dict:
    return next(h for h in fx["histories"] if h["id"] == hid)


def _message(h: dict, kind: str, v: int) -> dict:
    return next(m for m in h["messages"] if (m["kind"], m["v"]) == (kind, v))


def test_every_check_passes():
    results = run_checks(load())
    assert len(results) == 8
    assert [r.check for r in results if not r.passed] == []


def _pair_reply_before_decision(fx: dict) -> None:
    # H1's device receipt now reaches dispatch before the decision.
    _message(_history(fx, "WD-H1"), "receipt", 2)["delivered"] = fx["decision_tick"] - 1


def _pair_same_outcome(fx: dict) -> None:
    _history(fx, "WD-H2")["observation"]["outcome"] = "stood-down"


def _control_ack_lost(fx: dict) -> None:
    _message(_history(fx, "WD-C1"), "ack", 2)["delivered"] = None


def _stale_reply_made_genuine(fx: dict) -> None:
    # The notice now arrives, and the late reply is a real acknowledgment of version 2.
    h = _history(fx, "WD-NC1")
    _message(h, "withdraw", 2)["delivered"] = 4
    late = [m for m in h["messages"] if m["kind"] == "accept"][-1]
    late.update(kind="ack", v=2, sent=4)


MUTATIONS = [
    (_pair_reply_before_decision, "PAIR-SAME-VIEW"),
    (_pair_same_outcome, "PAIR-OUTCOMES-DIFFER"),
    (_control_ack_lost, "CONTROL-ACK-MATCHES"),
    (_stale_reply_made_genuine, "NC-STALE-IGNORED"),
]


@pytest.mark.parametrize(("mutate", "check"), MUTATIONS, ids=[c for _, c in MUTATIONS])
def test_mutation_fails_its_check(mutate, check):
    fx = copy.deepcopy(load())
    mutate(fx)
    validate(fx)  # the mutated fixture is still well formed
    assert check in {r.check for r in run_checks(fx) if not r.passed}


def test_reply_to_an_undelivered_notice_is_rejected():
    fx = copy.deepcopy(load())
    # H2's notice is lost, so its phone cannot acknowledge it.
    h = _history(fx, "WD-H2")
    h["messages"].append(
        {"kind": "ack", "a": "A-17", "v": 2, "from": "phone", "to": "dispatch", "sent": 4,
         "delivered": 5}
    )  # fmt: skip
    with pytest.raises(FixtureError):
        validate(fx)


def test_delivery_before_send_is_rejected():
    fx = copy.deepcopy(load())
    _message(_history(fx, "WD-H1"), "withdraw", 2)["delivered"] = 1
    with pytest.raises(FixtureError):
        validate(fx)


def test_generated_paper_files_are_current():
    fx = load()
    table, macros = render_tex(fx, run_checks(fx), digest(FIXTURE))
    assert (GENERATED / "withdrawal_table.tex").read_text(encoding="utf-8") == table
    assert (GENERATED / "withdrawal_macros.tex").read_text(encoding="utf-8") == macros
