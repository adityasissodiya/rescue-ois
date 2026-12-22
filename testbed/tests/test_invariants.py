"""Invariants over random incidents, and the stale-heartbeat counterexample."""

from dataclasses import replace

import pytest

from aas_testbed.experiments import search_config
from aas_testbed.metrics import measure
from aas_testbed.model import Kind, Record, Status
from aas_testbed.network import PERSON_DEVICE, SERVER
from aas_testbed.policies import POLICIES, make_policy
from aas_testbed.sim import Config, Heartbeat, Sim, simulate


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize("mode", ["strict", "closing"])
def test_invariants_under_flapping(policy, mode):
    for seed in range(20_000, 20_004):
        _, cfg = search_config(policy, seed, mode)
        m = measure(simulate(cfg))
        assert m["converged"], seed
        assert m["lost"] == 0, seed
        assert m["auth_regressions"] == 0, seed
        assert m["misclassified"] == 0, seed
        assert not m["tradeoff_violated"], seed


# Seeds 10020 and 10095 once revoked authoritative verdicts (settlement ignored a pending
# appointee); 10046 and 10069 once misclassified (acceptance checked across two clocks).
@pytest.mark.parametrize("policy,seed", [
    ("S1", 20_000), ("S3", 20_001), ("S3", 10_020), ("S3", 10_095), ("S1", 10_046),
    ("S2", 10_069),
])
def test_invariants_with_acceptance_effect(policy, seed):
    _, cfg = search_config(policy, seed, "closing")
    m = measure(simulate(replace(cfg, effect="acceptance")))
    assert m["converged"] and m["lost"] == 0
    assert m["auth_regressions"] == 0 and m["misclassified"] == 0


def test_takeover_on_acceptance_removes_retroactive_residuals():
    # P-B, A fit but not answering: C's takeover cannot reach the scene. Effective on
    # signature, it turns A's later orders residual after the fact; on acceptance it
    # takes effect only once B's device holds it.
    cfg = Config(policy=make_policy("S3"), case="P-B", a_answers_voice=False, seed=1)
    signed = measure(simulate(cfg))
    accepted = measure(simulate(replace(cfg, effect="acceptance")))
    assert signed["residual"] > 0 and signed["reader_flips_to_residual"] > 0
    assert accepted["residual"] == 0 and accepted["reader_flips_to_residual"] == 0


def test_simulation_is_deterministic():
    cfg = Config(policy=make_policy("S4"), case="P-C", seed=7)
    assert measure(simulate(cfg)) == measure(simulate(replace(cfg)))


def test_stale_heartbeat_reopens_a_and_acknowledged_timeout_does_not():
    cfg = Config(policy=make_policy("S4"), relay_fault=True, seed=3)
    plain = measure(simulate(cfg))
    acked = measure(simulate(replace(cfg, acked=True)))
    assert plain["overlap_s"] > 30
    assert acked["overlap_s"] == 0 and acked["residual"] == 0


def _act(rid: str, kind: Kind, who: str, seq: int, t: float, **fields) -> Record:
    return Record(rid, kind, who, PERSON_DEVICE[who], seq, t, t, **fields)


@pytest.mark.parametrize("takeover_at", [58.0, 59.0, 59.5])
def test_confirmation_survives_a_late_handover_near_the_window_edge(takeover_at):
    # B activates at 12 under A's deputy rule, C appoints B again at `takeover_at`, and B
    # decides at 60 (eps 1, so the in-doubt window is [59, 61]). A's handover to S at 5
    # arrives only after the server has tried to confirm. Read as a reset, a takeover at
    # exactly 59 once dropped A from the required signers, so the decision was confirmed
    # and then turned in doubt when the handover arrived.
    sim = Sim(Config(policy=make_policy("S4", timeout=8, primary_timeout=6), clock="zero",
                     eps=1, case="none", settlement="closing"))
    srv = sim.devices[SERVER]
    d = _act("d", Kind.DECISION, "B", 2, 60, grant_ref="p")
    for rec in [_act("g", Kind.GRANT, "C", 1, 0, subject="A"),
                _act("r", Kind.RULE, "C", 2, 1, primary="A", subject="B", timeout=8),
                _act("a", Kind.ACTIVATION, "B", 1, 12, rule="r", last_heard=2, subject="B"),
                _act("p", Kind.TAKEOVER, "C", 3, takeover_at, subject="B"), d]:
        srv.add(rec, rec.ts, 1)
    srv.hb[(PERSON_DEVICE["B"], True)] = Heartbeat(62, 62, "B", 2, True)
    sim.t = 63
    sim._confirm()
    confirmed = "d" in sim.confirmed
    assert confirmed == (takeover_at < 59)
    late = _act("h", Kind.HANDOVER, "A", 1, 5, subject="S")
    srv.add(late, 70, 1)
    if confirmed:
        assert srv.verdict(d, 1).status is Status.AUTHORITATIVE


def test_strict_settlement_never_settles_without_the_lost_commander():
    base = Config(policy=make_policy("S3"), case="P-A", a_state="incapacitated",
                  a_device_lost=True, seed=2)
    strict = measure(simulate(replace(base, settlement="strict")))
    closing = measure(simulate(replace(base, settlement="closing")))
    assert strict["never_settled"] > 10
    assert closing["never_settled"] <= 1  # A's last decision before the cut
