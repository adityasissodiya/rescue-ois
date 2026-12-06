# Rescue OIS

This branch, `withdrawal-draft`, holds the active SRDS paper, *When Can Dispatch Treat a
Rescue Assignment as Withdrawn?* It asks what evidence lets dispatch treat a volunteer's
accepted assignment as withdrawn when communication is intermittent, and what waiting for
that evidence costs. Its worked example uses synthetic, scripted histories, and its field
evaluation is proposed, not carried out: the repository holds no field data.

The rest of the repository holds earlier work on command succession in rescue-service
incident response over intermittent links: the MANDATE seed (historical, below), a
succession testbed, an incident-information prototype, and the TCPS journal manuscript on
`main` ([Other Work in This Repository](#other-work-in-this-repository)).

## Quick Start

You need GNU Make 4.3 or later, Python 3.12 (with network access for the first
`make venv`), TeX Live with `latexmk` and the `IEEEtran` class, and `pdfinfo` and
`pdftotext` (poppler-utils). [`paper/BUILDING.md`](paper/BUILDING.md) lists the TeX
packages and is the reference for every build and for the export. From the repository
root:

```bash
make venv          # .venv from requirements/seed.lock, hash-checked
make withdrawal    # run the checks of the synthetic histories and print each history
make test          # all tests, including the fixture's
make paper         # author PDF:     paper/build/main.pdf
make paper-anon    # anonymous PDF:  paper/build/main-anon.pdf
make export        # review package: artifact/out/review/ and artifact/out/review.tar.gz
```

`make paper` and `make paper-anon` regenerate the fixture's table and macros
(`paper/generated/withdrawal_*.tex`) when they are missing or older than the fixture or
its checker.

## Where Things Are

| Path | What it is |
| --- | --- |
| [`paper/main.tex`](paper/main.tex), [`paper/main-anon.tex`](paper/main-anon.tex), [`paper/sections/`](paper/sections/) | The manuscript: the author build, the anonymous build, and the sections (status box, abstract, Sections I to VII, Appendices A and B) |
| [`paper/README.md`](paper/README.md), [`paper/BUILDING.md`](paper/BUILDING.md) | What else is in `paper/`; how to build the PDFs and the review package |
| [`withdrawal/histories.json`](withdrawal/histories.json), [`withdrawal/check.py`](withdrawal/check.py) | The scripted histories of the worked example and their standalone checker; [`withdrawal/README.md`](withdrawal/README.md) says what the checks show and what they do not |
| [`tests/test_withdrawal_fixture.py`](tests/test_withdrawal_fixture.py) | The fixture's tests: the checks, mutations that must make a check fail, malformed fixtures, and the freshness of the generated files |
| `paper/generated/withdrawal_*.tex` | Table II and the fixture's macros, generated from the fixture. Do not edit |
| [`research/withdrawal-claims.csv`](research/withdrawal-claims.csv), [`research/withdrawal-sources.md`](research/withdrawal-sources.md) | Every claim of the paper with its status and evidence, and what each source was read for; [`research/README.md`](research/README.md) lists the other records |
| [`artifact/`](artifact/) | The review export: its allowlist (`export_review.sh`), its anonymity checks (`check_export.py`), and the package's README and Makefile |

## Historical: The MANDATE Seed (24 November 2026)

The previous SRDS seed, *Ending Command Authority at Disconnected Devices When the Holder
May Be Hostile*, is on the branch `srds-2027-seed` (commit `0d12a41`), together with its
specification (`spec/protocol.md`), positioning record, roadmap and migration record. On
this branch its paper sources are kept in `paper/history/2026-11-24-mandate-seed/`, and
its code, evidence and claim ledger (`src/mandate/`, `sim/`, `experiments/`, `tests/`,
`spec/tla/`, `research/claims.csv`) are unchanged; their comments still cite
`spec/protocol.md` and other records that are only on that branch. Every time in its
experiments is a synthetic integer, and no person has reviewed its arguments. To
reproduce it, from the repository root:

```bash
make seed          # lint, tests and all directed scenarios; nonzero exit on any failure
make tla-tools     # pinned tla2tools.jar, SHA-256 checked (needs Java and network)
make tla           # optional: bounded model check, 9 to 14 minutes with 4 workers
# the seed's review PDF of 24 November 2026, byte for byte:
mkdir -p /tmp/seed && git archive 0d12a41 paper | tar -x -C /tmp/seed
(cd /tmp/seed/paper && latexmk -pdf -interaction=nonstopmode -halt-on-error \
  -outdir=build -jobname=main-anon main-anon.tex && sha256sum build/main-anon.pdf)
# expected: 0f67e4e294be88db90a7b8c10ed84260bc7e6547179d47da216e4e0503024513
```

The seed's own review export is `make export` at commit `0d12a41`, for example in a
separate worktree; on this branch `make export` packages the active paper.

## Other Work in This Repository

Besides the active paper, this branch still holds the code of four earlier bodies of
work. Their documentation was removed from this branch on 6 December 2026: it is on
`main`, and the MANDATE seed's on `srds-2027-seed`. To work on the testbed, the
prototype or the TCPS manuscript, use `main`. None of them is evidence about volunteer
dispatch.

| Part | What it is | What it can show |
| --- | --- | --- |
| **Testbed** (`testbed/`) | A discrete-event model of a forest-fire incident: succession policies S0 to S5 (and S3 with a lease), three partition cases, a truth oracle and a randomized search for invariant violations. Pure Python, no dependencies; the committed results cover 8,950 simulated incidents. | The evaluation in the TCPS manuscript: policy semantics, counterexamples and the fixes for them. Latencies are parameters, not measurements. |
| **Prototype** (`core/`, `edge/`, `scripts/`) | An incident information system run as a Docker Compose emulation: a regional core, a command vehicle edge and responder edges, with a CRDT baseline (`baseline/`) and a Raft baseline (`baseline-raft/`). | The evaluation in the WONS draft. Implements one policy, S1, and has no notion of a person. |
| **Formal models** (`formal/`) | A TLA+ model of the prototype's single-writer rule, mirrored by Hypothesis state-machine tests. | Safety of the prototype's rule. No persons, no lease, no relaying yet; the manuscript's two propositions are still to be model-checked. Not a model of the MANDATE seed. |
| **MANDATE seed**, historical ([above](#historical-the-mandate-seed-24-november-2026)) | Rules for ending and passing authority when the holder may be hostile, a rule kernel, a deterministic simulator, directed scenarios with an independent trace checker, and a bounded TLA+ model (`spec/tla/`). | Whether the candidate rules behave as stated in the directed runs and in a small bounded model. Times are synthetic integers: no measurements, and no person has reviewed the arguments. |

## Branches

| Branch | What `paper/` holds |
| --- | --- |
| `withdrawal-draft` | The active SRDS paper. Created from `0d12a41` on 6 December 2026 |
| `srds-2027-seed` | The MANDATE seed of 24 November 2026 (commit `0d12a41`), made from `3ebd585`; pushed, not merged into `main` |
| `main` | The TCPS journal manuscript (`acmart`), next to the code and data behind it. CI runs on pushes and pull requests to `main` |

Until October 2026 the manuscript (`tcps`), the WONS conference draft (`paper`) and
AI-assisted changes (`claude/*`) had branches of their own. They were merged into `main`
with their history, then deleted:

- On `main`, the manuscript is in `paper/`, with the scenario and
  system model document in `paper/model/` and the prototype's datasets in `paper/data/`.
- The WONS draft, as it was left, is commit
  [`d1b1eca`](https://github.com/adityasissodiya/rescue-ois/tree/d1b1ecae7d57aaf98d8348928c3e6f2704a954e1)
  (`git worktree add ../wons-draft d1b1eca` checks it out next to this repository).
- Commit hashes from the old branches still resolve: every one of those commits is in
  `main`'s history.

## Names You Will Meet

The work has been renamed as its framing changed, and older files keep older names.

| Name | Meaning |
| --- | --- |
| AAS, Authority-Aligned Sequencing | The approach, as named in the WONS draft. The TCPS manuscript describes it without the acronym. |
| AAL, Authority-Aligned Linearization; authority-aligned synchronization | Earlier names for AAS, in older documents and commits. |
| Tiered Sync | The first name of the prototype's architecture. It survives in the design mock-ups in `preview/` and `ui_kits/`. |
| WONS | The conference draft for WONS 2027, kept as commit `d1b1eca`. |
| NCA | The venue of an earlier, double-blind version of the prototype paper (2026); the name appears in old commits. The Android namespace `org.review.rescueois` is left over from anonymizing the code for double-blind review. |
| TCPS | ACM Transactions on Cyber-Physical Systems, the journal the manuscript in `paper/` targets. |
| Command edge, responder edge | The prototype's vehicle roles: the vehicle that accepts the incident's decisions, and the vehicles that queue field submissions and forward them to it. |
| A, B, S, C, OP | The scenario's people: incident commander, deputy (sector North), sector South leader, duty chief at the regional centre, operator. |
| S0 to S5, S3L | Succession policies, from no succession (S0) to pre-authorized deputy activation (S4, S5); S3L is S3 with a lease. S1 is the prototype's policy. `testbed/README.md` on `main` defines each. |
| P-A, P-B, P-C | Partition cases: the commander's handheld cut off; all cellular down while the vehicle mesh stays up; P-B plus the mesh split between commander and deputy. |
| Authoritative, provisional, residual, in doubt | The four statuses of an order, as the people who act on it see them. |

## Repository Map

| Path | Contents | Status |
| --- | --- | --- |
| [`paper/`](paper/README.md) | On `withdrawal-draft`: the active paper (`IEEEtran`) and its generated inputs, the earlier drafts in `history/`, and the TCPS files other than its sources. On `srds-2027-seed`: the MANDATE seed paper. On `main`: the TCPS manuscript (`acmart`), the system model document (`model/`), the prototype's datasets and the scripts that turn them into tables | Active paper: working draft. TCPS: see `main` |
| `src/mandate/`, `sim/`, `experiments/`, [`tests/`](tests/README.md) | The MANDATE seed's kernel, simulator, scenarios, checker, results and tests; its specification is on `srds-2027-seed` | Historical seed (November 2026); still runs |
| [`withdrawal/`](withdrawal/README.md), `tests/test_withdrawal_fixture.py` | The active paper's synthetic fixture (four histories), its standalone checker and tests | Active paper (December 2026) |
| `spec/tla/` | Bounded TLA+ model of the seed's rules, its configurations and the logs of our run | Historical seed; bounded |
| [`research/`](research/README.md) | The active paper's claim ledger and source log, and the seed's claim ledger | Active and historical; its README says which |
| `artifact/`, `Makefile`, `requirements/seed.*`, `ruff-seed.toml` | The review export of the active paper and its checks, the commands, pinned dependencies and lint settings (shared with the seed) | Active |
| [`testbed/`](testbed/) | Succession testbed: model, simulator, experiments and results | Current; CI runs its tests |
| [`core/`](core/) | Regional core services and database migrations | Prototype; measured in Docker |
| [`edge/`](edge/) | Vehicle-edge services (`ops-api`, `syncd`, local Postgres with outbox and journal) and WireGuard, Nginx and nftables configuration | Prototype; measured in Docker |
| [`scripts/`](scripts/) | Docker stack helpers, promotion script, evaluation harnesses | Prototype |
| [`baseline/`](baseline/) | CRDT-LWW baseline service and its harness | Prototype baseline |
| [`baseline-raft/`](baseline-raft/) | Three-voter Raft baseline (Go `raftd`) | Prototype baseline |
| [`formal/`](formal/) | TLA+ model (`tla/`) and Hypothesis mirrors (`python/`) | Covers the prototype's rule, not the seed |
| [`infra/`](infra/) | Ansible, router and mesh-radio templates for the target hardware | Never deployed or measured |
| [`tablet/`](tablet/) | Android tablet app scaffold | Scaffold; not built in CI or evaluated |
| [`ui_kits/`](ui_kits/), [`preview/`](preview/) | Click-through tablet UI mock-up and static design previews | Design mock-ups from the first framing; not maintained |

## Working on the Code

- **Testbed:** Python 3.12, no runtime dependencies. From `testbed/`, `python -m pytest`
  runs the tests and `ruff check .` the lint that CI runs. After a change to the model or
  the simulator, re-run the experiments (`python -m aas_testbed all`, about 10 minutes on
  four cores; runs are deterministic, so unchanged code reproduces `results/` byte for
  byte), and commit the new `results/`. The TCPS manuscript's numbers, and
  `FINDINGS.md`, which interprets the results, are on `main`.
- **Prototype services:** each of the eight Python services under `core/` and `edge/` is
  a package with its own tests; CI runs `ruff check .` and `pytest` in each. The
  end-to-end harnesses need the Docker stack (`docs/prototype.md` on `main`).
- Pre-commit hooks (`.pre-commit-config.yaml`) run ruff and reject new files over 500 KB.

## Working on the Manuscript

On `withdrawal-draft`, `paper/` is the active paper: see [Quick Start](#quick-start) and
[`paper/BUILDING.md`](paper/BUILDING.md). The TCPS manuscript's sources (`3ebd585`), its
build instructions and its traceability records are on `main`.

## License

Apache License 2.0. See [`LICENSE`](LICENSE).
