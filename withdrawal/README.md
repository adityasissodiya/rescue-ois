# Synthetic withdrawal histories

A small, hand-written fixture for the worked example of the withdrawal draft
(`paper/sections/04_histories.tex`), and a standalone checker for it. Nothing here is
field data: no dispatcher, volunteer, log or exercise was consulted. Ticks only order
events; they are not seconds.

It does not use the seed's kernel or simulator (`src/mandate/`, `sim/`). Their events are
signed commands and verifier acceptances, and they were not changed for this example.

## Files

| File | Contents |
| --- | --- |
| `histories.json` | The fixture. Assignment `A-17`; the alert is version 1 and its withdrawal version 2; dispatch decides at tick 6. Each history lists its messages (kind, assignment, version, sender, recipient, tick sent, tick delivered or `null` if lost), local events, and an observation record with the volunteer's scripted outcome, marked as scripted and invisible at the console. The file also states what each party and message kind means |
| `check.py` | Validates the fixture, computes what the console records up to the decision, grades the evidence, runs eight checks and prints a trace table. With `--tex DIR` it writes `withdrawal_table.tex` and `withdrawal_macros.tex` for the paper |
| `../tests/test_withdrawal_fixture.py` | Runs the checks; applies four mutations to the fixture and requires the matching check to fail each time; rejects two malformed fixtures; checks that the generated paper files are current |

## The histories

| Id | Role | What happens |
| --- | --- | --- |
| `WD-H1` | pair | The notice reaches the phone; the volunteer reads it and stands down; the receipt and the acknowledgment reach dispatch only after the decision |
| `WD-H2` | pair | The notice is lost; the volunteer is still on the way |
| `WD-C1` | control | As H1, but the receipt and the acknowledgment of version 2 arrive before the decision |
| `WD-NC1` | negative control | The notice is lost; a repeated acceptance of version 1 arrives after the withdrawal was sent |

## Commands

From the repository root:

```bash
make withdrawal        # .venv/bin/python -m withdrawal.check --tex paper/generated
make test              # includes tests/test_withdrawal_fixture.py
```

`make withdrawal` exits with status 1 if a check fails and 2 if the fixture is malformed.
`make paper` and `make paper-anon` run the same checker first whenever
`paper/generated/withdrawal_*.tex` is missing or older than the fixture or the checker;
[`../paper/BUILDING.md`](../paper/BUILDING.md) describes the builds.

## What the checks show, and what they do not

They show that the fixture behaves as the paper says: H1 and H2 give the console the
same records up to the decision while their scripted outcomes differ; neither of two
simple console rules is right in both; the control is distinguishable; and the matching
rule of Section III ignores the stale reply that a version-blind rule would count. They
show nothing about real dispatch, how often such histories occur, how long replies take,
or what volunteers do.
