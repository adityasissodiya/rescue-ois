# Material for the paper "Will It Stop After 30 Days?"

This is the anonymous copy for the reviewers. It holds the test programs, the contracts, the predictions, the results and the logs.

## Repeat the main results in about one minute

You need a JDK 17 or newer and Python 3.9 or newer. Nothing is downloaded, and nothing leaves your computer.

```
cd engine-only           && python3 run_all.py     # what the policy engine answers for all 29 clause forms
cd ../further-checks     && ./run.sh               # where the previews of both releases are the same
cd ../deadlines          && ./run.sh               # the 1008 answers about deadlines, and who can foresee them
cd release-table         && python3 compare.py     # the handwritten tables
cd ../../what-each-entry-adds && python3 compare.py     # what the two new entries add
python3 other_solutions.py                              # names trusted, a list of checked clauses, a trial run
```

Each program compares its result with the saved results or with the predictions, and says so if something differs.

`deadlines/run.sh reversed` is a test of the test. It turns one check around on purpose, and the comparison has to notice it (exit code 1 is right here).

## Where the numbers of the paper come from

| In the paper | File |
|---|---|
| Table 1, the contract for 30 days on complete connectors | `deadlines/complete/results/observed.csv` |
| Figure 2, the line of the preview | `deadlines/complete/results/thirty-days-*.tsv` |
| Table 2, functions that are named and functions that look at a fact | `engine-only/results/summary.csv`, single answers in `announced-or-real.csv` |
| The same preview and the same 24 functions for the start of a delivery | `further-checks/results/same-names-other-checks.txt`, `same-preview.txt` |
| The 20 placeholders | `complete-connectors/results/placeholders-0.13.0.csv`, `further-checks/results/who-answers.txt` |
| Contracts with a ban, and the contract without an end date | contracts B, C and 19 to 21 in `complete-connectors/results/observed-*.csv` |
| Table 3, the two new entries | `deadlines/four-entries.csv` for the deadlines, with the place in the source code; `engine-only/results/announced-or-real.csv` for all clause forms |
| Table 4, today's preview and the two entries | `what-each-entry-adds/results.csv`, single contracts in `contracts.csv` |
| Table 4, names trusted, list, trial run | `what-each-entry-adds/other-solutions.csv`, single contracts in `other-solutions-contracts.csv` |
| Table 4, manuals and release notes; asking eight hours before signing | `deadlines/results/who-can-tell.csv` |
| Table 4, handwritten table, for the right and for the other release | `deadlines/release-table/results.csv` |
| What the project's own tests expect | `makers-own-tests/what-the-makers-test.txt` |
| Statements about code and manuals, with file and line | `where-in-the-code/places.csv` |

## How the cases were built, and how the reader decides

- **The 1008 answers.** `deadlines/cases.csv` lists 252 cases: a clause, its value, the time of the signature and the planned time. Each case was asked for the start of a delivery and for a running delivery, in both releases: 252 x 2 x 2.
- **The 32 contracts.** `complete-connectors/clause-contracts.json` holds 27 of them. The other five are missing, see below. `complete-connectors/predicted.csv` describes each contract in one line.
- **The rules of the reader.** `deadlines/readers.py` and `what-each-entry-adds/*.py`. Each way to foresee an outcome is one short function with a comment.

## Expected outcomes, written down before the runs

All times are in UTC on 25 December 2026. They are the times at which the files were stored in the version control system, whose history we leave out because it holds names.

| Expected outcomes or counts | Stored | Results stored |
|---|---|---|
| `complete-connectors/predicted.csv` | 11:01 | 11:18 (older release), 11:26 (newer release) |
| `deadlines/predicted.csv`, `deadlines/complete/predicted.csv`, `deadlines/four-entries.csv` | 16:08 | 16:18 |
| `deadlines/release-table/predicted.csv` | 16:30 | 16:33 |
| `what-each-entry-adds/predicted.csv` | 16:33 | 16:55 |
| `what-each-entry-adds/predicted-other-solutions.csv` | 17:09 | later the same day |

The last two compare with outcomes that were already known. The paper says so.

## Two complete connectors

The logs of all runs are here, so you need not repeat them. If you want to, `complete-connectors/README.md` and `deadlines/README.md` say how. You need the released source code of the connector, and the scripts need its place on your computer: write it wherever they say `/path/to/connectors`.

## What is missing, and why

Five of the 32 contracts follow worked examples in a protected guidance document of the data space. We may not share them. `engine-only/official_examples.py` creates them from the public web page of the data space, and its first lines say how. Without them, the programs in `what-each-entry-adds/` check the other 31 of the 36 cases.

## Words

The folders use a few words that the paper does not use. "0.12.4" is the older release and "0.13.0" the newer one. A "reader" is a way to foresee the outcome. "Silent" is the same as "open" in the paper. "Dry run" is the trial run of the paper. "Four entries" is our earlier list. The paper uses two of them, because today's preview already gives the third (when), and the fourth (the release) only says for which software a description holds. "Internal reviews" are reviews of the idea by an AI tool, as the acknowledgments say.
