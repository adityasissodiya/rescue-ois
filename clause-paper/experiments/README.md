# The experiments

| Folder | What it shows | State |
|---|---|---|
| `engine-only/` | What the policy engine and the clause checks of the connector answer, without the rest of the connector. Both maintained releases, sources unchanged | Done. `python3 run_all.py` repeats it in a few seconds |
| `complete-connectors/` | The same contracts between two complete connectors that exchange messages | Done on 25 December 2026. 32 of 32 contracts as predicted on 0.13.0, 4 of 4 on 0.12.4 |
| `older-approaches/` | What the marking rules of older designs would have said about the same clauses | Done. A calculation on the saved results |
| `makers-own-tests/` | Which of the announced checks the makers themselves test with an answer that must be no | Done. Reads the source code and runs nothing |
| `after-the-second-review/` | Five further checks: what happens around the exact end of a deadline, which code gives the constant answers, where the previews of both releases are the same, what the developers' tests ask, and how many of the selected functions use a fact | Done. `./run.sh` repeats four of them in a few seconds |
| `added-functions/` | **Does the preview name the function that decides?** Release 0.13.0 with a few added functions: the default effects are then right for all 32 earlier contracts, and with two functions for one clause the preview names the one that is not asked. The policy engine alone | Done on 28 December 2026. All 10 expectations of the second check held |
| `start-after-the-end-date/` | The same contract with an end date, on two complete connectors of each release. The partner asks for the data after that date | Done on 25 December 2026. Three pairs of runs, all outcomes as predicted. One remark on the text of the preview |
| `deadlines/` | **The use case of the paper: a contract for 30 days.** Who can tell two companies before they sign what will happen to a contract with a deadline? Compares the connector's preview, the public documents, a preview with four more entries, and asking the connector. Engine alone and two complete connectors | Done on 25 December 2026. All as predicted |
| `deadlines/release-table/` | Would an ordinary table for each release do as well? Yes, for the installed release: 16 of 16. With the table for the other release, all 16 go wrong |
| `what-each-entry-adds/` | **The comparison in the paper.** What do the facts and the effect add to the preview of today? And how far do simpler solutions get: a list of the clauses that are checked, a trial run? Looks back at 16 deadline situations and 36 contracts. Since 27 December 2026 also: how far does the default get if the reader knows what the tested bans do? 35 of 36, in hindsight | Done. All counts of 25 December as expected |
| `where-in-the-code/` | File and line for each statement of the paper about the released code and the manuals | Done. A script looks them up in the sources |

## Engine only

```
cd engine-only
python3 run_all.py
```

Expected last line: `all 8 files are the same as the saved results`. It needs Java 17 or newer and Python 3.9 or newer.

- `results/summary.csv` and `announced-or-real.csv`: what the connector announces, and what it does. The basis for Fig. 3: "announced as checked" are the forms that the preview selects (`isFiltered=false`), and "look at partner or date" are those that use a fact. The column `by` holds the name of the function. A form that is left out can have one, too.
- `results/contracts.csv`: our 27 test contracts, for both releases, and for the new one with seven added constant functions. The files call this "after two repairs"; `added-functions/` says what was added and why the paper no longer uses this word.
- `results/record-examples.txt`: the clause record of contracts A to D, from an older design that the paper no longer uses. **The sketch asks at two fixed dates only and is wrong for some other end dates, see `after-the-second-review/`.**
- `results/answers-*.csv`: all single answers with the reasons that the engine gives.
- `official_examples.py`: turns the five worked examples of the official guidance into contracts. The guidance is protected, so the script reads it from the public repository. Its first lines say how.
- `python3 run_all.py --contract my-contract.json` shows the clause record for any contract.
- `build.py` builds the two jar files again from the released sources. You need it only if you change a test program in `src/`.

**What is ours, and what is not.** Unchanged: the engine, the clause checks, and the code with which the connector registers them. Ours: the test programs; a list with one known partner in place of the partner directory; empty copies of annotations and of a few interfaces. Not covered: the web interface and the messages between two connectors.

## Two complete connectors

`complete-connectors/README.md` has the steps.

| Contract | One clause differs from A | Predicted for 0.13.0 | Predicted for 0.12.4 |
|---|---|---|---|
| A | nothing: general rules accepted, passport purpose, use until 2036 | agreed, keeps running | the same |
| B | plus "do not pass the data on" | refused in the negotiation | the same |
| C | no end date instead of 2036 | agreed, started, then ended by the monitor | agreed, keeps running |
| D | the end date is reached after 30 seconds | agreed, started, then ended by the monitor, **at that date** | agreed, keeps running, **past the date** |

A shows that the set-up works. D shows that the monitor is awake: without D, a surviving A would prove nothing. All predictions were fixed on 25 December 2026, before any complete run (`complete-connectors/predicted.csv`).

### What the result means

| Result on 0.13.0 | Then |
|---|---|
| A to D as predicted | Findings 2 and 3 in `brief.md` hold for complete connectors. Go on |
| B is agreed | Something on the way changes or skips the ban. Compare "clauses of the offer" with "clauses of the signed contract" in the log. Drop claim 6, or say what compensates for it |
| B cannot be offered | Some check at the creation is stricter than we saw. Report its message. Claim 6 becomes smaller: the connector does warn |
| C keeps running, D ends | Something protects contracts without an end date. Find it in the log. Drop claim 7 |
| D keeps running, or A ends | The set-up is wrong. **Nothing can be concluded.** Repair the set-up first |
| B and C both work | The heart of the paper is then finding 1 alone: announced, but not checked. That may be too thin. Stop and talk to the author |

A timeout is never a result.

*Note of 28 December 2026: `brief.md` is no longer here. Finding 2 was that clauses which nobody checks still decide: a ban makes a contract impossible to sign, and "no end date" ends a running delivery. Finding 3 was that the answer depends on the release.*
