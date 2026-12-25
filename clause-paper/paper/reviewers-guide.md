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
| Table 4, deadline situations | `deadlines/results/who-can-tell.csv`, `deadlines/release-table/results.csv`, `what-each-entry-adds/results.csv` |
| Table 4, contract outcomes | `what-each-entry-adds/results.csv`, single contracts in `contracts.csv` |
| What the project's own tests expect | `makers-own-tests/what-the-makers-test.txt` |

## Two complete connectors

The logs of all runs are here, so you need not repeat them. If you want to, `complete-connectors/README.md` and `deadlines/README.md` say how. You need the released source code of the connector, and the scripts need its place on your computer: write it wherever they say `/path/to/connectors`.

## What is missing, and why

Five of the 32 contracts follow worked examples in a protected guidance document of the data space. We may not share them. `engine-only/official_examples.py` creates them from the public web page of the data space, and its first lines say how. Without them, `what-each-entry-adds/compare.py` checks the other 31 of the 36 outcomes.

## Words

The folders use a few words that the paper does not use. "0.12.4" is the older release and "0.13.0" the newer one. A "reader" is a way to foresee the outcome. "Silent" is the same as "open" in the paper. "Four entries" is our earlier list. The paper uses two of them, because today's preview already gives the third (when), and the fourth (the release) only says for which software a description holds. "Internal reviews" are reviews of the idea by an AI tool, as the acknowledgments say.
