# When can dispatch treat a rescue assignment as withdrawn? (working draft)

On the branch `withdrawal-draft`, this directory holds the active SRDS paper, a working
draft revised on 6 December 2026 from the SRDS seed of 24 November 2026. It asks when
communication is intermittent, what evidence allows dispatch to treat a volunteer's
accepted assignment as withdrawn for a particular operational decision, and what waiting
for that evidence costs. No SRDS 2027 call was out on 6 December 2026, so the format
follows the SRDS 2026 call: 10 pages excluding references, IEEE two-column, double-blind,
and an optional, clearly marked appendix.

**Status:** not a submission. The worked example is hypothetical, the fixture is
synthetic, and the evaluation in Section V is proposed, not carried out. No dispatcher,
volunteer or rescue service was consulted, and the draft reports no field data. The
text and the fixture were drafted with an AI assistant (Claude) and no person has
reviewed them. The status box on the first page says the same. The claims are listed in
`../research/withdrawal-claims.csv`, and `../research/withdrawal-sources.md` records
what each source was used for.

The MANDATE seed paper (*Ending Command Authority at Disconnected Devices When the
Holder May Be Hostile*) is kept in `history/2026-11-24-mandate-seed/`; the root
[README](../README.md#historical-the-mandate-seed-24-november-2026) says how to reproduce
it, and Appendix A of the draft summarises it. On `srds-2027-seed` this
directory still holds the seed paper, and on `main` the TCPS manuscript (sources at
commit `3ebd585`).

## Layout

| Path | Contents |
| --- | --- |
| `main.tex` | Preamble (`IEEEtran`, conference) and the order of the sections. If `\seedanon` is defined, it makes the review build |
| `main-anon.tex` | The review build: defines `\seedanon` and inputs `main.tex` |
| `authors.tex`, `authors_meta.tex`, `acks.tex` | Names and affiliations, the PDF author field, and the acknowledgment. Only the author build reads them; the review export never contains them |
| `sections/` | Status box and abstract (`00_*`), sections 01 to 07, and appendices A (provenance: the earlier seed) and B (reproduction) |
| `generated/` | Generated numbers and tables. Do not edit. The draft reads `withdrawal_macros.tex` and `withdrawal_table.tex` (from `make withdrawal`, and rewritten by `make paper` and `make paper-anon` when stale) and `seed_macros.tex` (from `make seed`, for the seed's scenario count in Appendix A); the other files belong to the seed paper |
| `refs.bib` | The bibliography, shared with the seed and the TCPS manuscript; the draft cites eight entries |
| `scripts/page_count.py` | Counts the main-text pages and checks the PDF metadata; `make paper` and `make paper-anon` run it |
| `scripts/ste_check.py`, `ste/` | The advisory style check (below) |
| `history/2026-11-24-mandate-seed/` | The MANDATE seed paper's `main.tex`, `main-anon.tex` and sections, byte-identical to commit `0d12a41`. Not built in place: the root README says how to rebuild its PDF |
| `history/2026-11-11-hostile-commander/` | The 11 November 2026 draft, unchanged; its list of known problems is on `srds-2027-seed` |
| `data/`, `tables/`, `figures/`, `model/`, `build.ps1`, other `scripts/` | Files of the TCPS manuscript, whose documentation is on `main`. The draft does not use them |

## Building

[`BUILDING.md`](BUILDING.md) says how to build the author and anonymous PDFs and the
review package; the root [`README.md`](../README.md#quick-start) has the short version.

## Numbers

No generated number is typed by hand. `make withdrawal` runs `../withdrawal/check.py`
on `../withdrawal/histories.json` and writes `generated/withdrawal_macros.tex` (the
number of histories and checks, the decision tick and the fixture digest) and
`generated/withdrawal_table.tex` (Table II); `make paper` and `make paper-anon` do the
same first when either file is missing or older than the fixture or its checker.
`make test` fails if these files differ from a fresh rendering. `make seed` writes the seed's files, `seed_macros.tex`,
`seed_table.tex`, `comparison_table.tex` and `removal_figure.tex`, from
`../experiments/results/`, and `make tla` writes `tla_macros.tex` from
`../spec/tla/logs/`.

## Style check (advisory)

`python3 scripts/ste_check.py` checks the prose against Simplified Technical English
rules; `STE.md`, which documents them, is on `main`. The check is advisory: it does not
stop the build, and it was not run on this draft. The ASD-STE100 dictionary file
`ste/dict.local.json` is copyrighted. It is excluded locally (`.git/info/exclude`) and
must never be committed, shared or put in an export.
