# Material for the paper "Will It Stop After 30 Days?"

This is the anonymous copy for the reviewers. It holds the test programs, the contracts, the predictions, the results and the logs.

## What you can repeat here

| Part | What happens if you follow the steps below |
|---|---|
| The policy engine alone | **It runs again** on your computer, with the unchanged program code of both releases |
| The policy engine with functions that we added | **It runs again.** For the 5 protected contracts, the program reads the saved outcomes |
| The small programs of Section 6 that play the provider, here called *readers* | **They run again**, for all 1008 answers about deadlines and for 31 of the 36 earlier cases |
| Two complete connectors | **They do not run again.** The programs count the results again from the stored logs. To run connectors yourself, see "Two complete connectors" |
| The other 5 earlier cases | Their contracts are protected and missing here. You find the saved answers of the readers, the observations and the number of banned clauses |

You need a JDK 17 or newer and Python 3.9 or newer. Nothing is downloaded, and nothing leaves your computer.

## Quick start

**Work in a copy**, because some programs write into their result folders. Start in the folder that holds `material/`:

```
cp -r material try && cd try
export PYTHONDONTWRITEBYTECODE=1

python3 engine-only/run_all.py                      # the policy engine: all 29 clause forms in all phases
bash further-checks/run.sh                          # where the previews of both releases are the same; the exact end of a deadline
bash deadlines/run.sh                               # the 1008 answers about deadlines, and who can foresee them
python3 deadlines/release-table/compare.py          # the handwritten release tables
python3 what-each-entry-adds/compare.py             # default effects and stated effects
python3 what-each-entry-adds/other_solutions.py     # names trusted, a list of active checks, the policy engine
python3 what-each-entry-adds/ban_rule.py            # the rule for bans, in hindsight
python3 what-each-entry-adds/check_31_cases.py      # are the counts for the 31 cases right?

# the policy engine with functions that we added
python3 added-functions/constant_functions.py       # how much does the value of stated effects depend on this release?
python3 added-functions/two_functions.py            # does the preview name the function that decides?

# counted again from the stored logs of the complete connectors
python3 deadlines/complete/compare.py               # the 30-day contract
python3 complete-connectors/compare.py 0.13.0 complete-connectors/results/clause-lifecycle-0.13.0.tsv
python3 complete-connectors/compare.py 0.12.4 complete-connectors/results/clause-lifecycle-0.12.4.tsv

cd .. && diff -r material try                       # prints nothing: all results are the same as the saved ones
```

On our computer, this takes about 25 seconds. We ran it in an empty folder, with this copy and nothing else.

**What you should see at the end of each program**

| Program | Result |
|---|---|
| `engine-only/run_all.py` | all 8 files are the same as the saved results |
| `further-checks/run.sh` | the exact end with 0.13.0: an end date passes up to its own second. A period of one day passes until 23:59:59 and is refused from midnight, in UTC. This program compares nothing; the last command above shows if a file changed |
| `deadlines/run.sh` | "yes" in all 12 rows of the column "as predicted?" |
| `deadlines/release-table/compare.py` | 16 / 0 / 0 for the installed release, 0 / 16 / 0 for the other one |
| `what-each-entry-adds/ban_rule.py` | right in 25, 30 and 31 of the 31 cases, and in 27, 35 and 36 of all 36 |
| `what-each-entry-adds/check_31_cases.py` | "every count agrees" |
| `added-functions/constant_functions.py` | "the same as the saved result" |
| `added-functions/two_functions.py` | "10 of 10 as predicted; all 4 files are the same as the saved results" |
| `deadlines/complete/compare.py` | "as predicted" |
| `complete-connectors/compare.py` | 32 of 32 contracts as predicted with 0.13.0, 4 of 4 with 0.12.4 |

`bash deadlines/run.sh reversed` is a test of the test. It turns one check around on purpose, and the comparison has to notice it (exit code 1 is right here).

## All counts of the readers

Section 6 gives only the most important counts. Here are all of them, as **correct / wrong / open**. The names in the output of the programs are in the last table of this section.

| What the reader gets | 16 groups of deadlines | 31 cases that you can repeat | all 36 earlier cases |
|---|---|---|---|
| Preview of today, cautious reading | 4 / 0 / 12 | 0 / 0 / 31 | 0 / 0 / 36 |
| Preview of today, names trusted | 8 / 8 / 0 | 25 / 6 / 0 | 27 / 9 / 0 |
| Manuals and release notes, as we read them | 6 / 0 / 10 | not evaluated | not evaluated |
| A correct list of the active checks | 12 / 4 / 0 | 25 / 6 / 0 | 27 / 9 / 0 |
| A correct table for the installed release | 16 / 0 / 0 | not evaluated | not evaluated |
| The table for the other release | 0 / 16 / 0 | not evaluated | not evaluated |
| The policy engine itself | 16 / 0 / 0 | 31 / 0 / 0 | 36 / 0 / 0 |
| Always "the delivery goes on" | not evaluated | 24 / 7 / 0 | 26 / 10 / 0 |
| Facts and rule, with the default for the effect | 16 / 0 / 0 | 25 / 6 / 0 | 27 / 9 / 0 |
| The same, and the rule for bans | not evaluated | 30 / 1 / 0 | 35 / 1 / 0 |
| Facts and rule, with stated effects | 16 / 0 / 0 | 31 / 0 / 0 | 36 / 0 / 0 |

How to read it:

- **The 16 groups.** Four deadline clauses, start and monitoring, two releases. A group is wrong if one answer in it is wrong, otherwise open if one is missing, and otherwise correct.
- **The policy engine.** For the deadlines, its answers are the reference, so 16 of 16 is right by construction. For the 36 earlier cases, separate answers of the engine are compared with what complete connectors did.
- **Names trusted.** Of the 8 wrong groups, 4 have a constant function in 0.12.4, and 4 count calendar days in 0.13.0.
- **The list of active checks** takes 30 days as 30 times 24 hours. This is why it gets the 4 groups with days in 0.13.0 wrong.
- **The 9 errors of the default** are 8 contracts with a ban, one of them with 0.12.4, and the contract without an end date.
- **A strict reader** without the entry on the effect answers only if a selected check of a date passes: 144 correct answers, 864 open ones, and so all 16 groups open. With the default, the same reader gets all 16 right. So for the deadlines, the default decides, not the entry on the effect.
- **The signing eight hours too early.** If only the assumed time of the signing changes, 20 of the 1008 answers change, in 4 groups. All of them belong to contracts signed at 07:20: eight hours earlier is the day before, so every method that counts dates gets another result.

**A "yes" in the last column of the output of `compare.py` and `other_solutions.py` is no proof for the 36 cases.** `other_solutions.py` then compares only its counts for the deadlines with the expected ones. `check_31_cases.py` closes this gap: it compares every count for the 31 cases with a second count from the saved verdicts.

The saved verdicts for all 36 cases are in `what-each-entry-adds/contracts.csv`, `other-solutions-contracts.csv` and `ban-rule.csv`. The observations are in `complete-connectors/results/observed-0.13.0.csv` and `observed-0.12.4.csv`. The five cases without a contract are 1.a, 1.b.i, 1.b.ii, 2.a and 2.b.

| Name in the files and outputs | In the first table |
|---|---|
| preview of today; connector's preview, read with care | Preview of today, cautious reading |
| names trusted; connector's preview, names taken at their word | Preview of today, names trusted |
| public documents, read with care | Manuals and release notes, as we read them |
| correct list of checked clauses | A correct list of the active checks |
| dry run; trial run; installed connector, asked at the signature | The policy engine itself |
| facts without effect; preview + facts | Facts and rule, with the default for the effect |
| default + rule for bans | The same, and the rule for bans |
| facts and effect; preview + facts + effect | Facts and rule, with stated effects |

## Where the numbers of the paper come from

| In the paper | File |
|---|---|
| Fig. 1, bars and marks | `deadlines/complete/results/observed.csv`: the rows "running, 14 April" for the bars, the rows "start, 14 April" for the marks. Every single event is in `thirty-days-*.tsv` |
| The same preview for the 30 days: Section 1 and Figs. 1, 2 and 5, which leave out the full name of the clause | `deadlines/complete/results/thirty-days-*.tsv`, event "complete preview for transfer.process" |
| Fig. 2, rows 1 and 2 | Function: `deadlines/four-entries.csv`. Engine: `added-functions/results/whole-contracts.csv`, column "decision without the added function". Service: `deadlines/complete/results/observed.csv` |
| Fig. 2, rows 3 and 4, and Section 4, *The engine gives the answer its meaning* | contracts 19 (ban), 03 (permission) and C ("no end date") in `complete-connectors/results/observed-0.13.0.csv`; names of the functions and reasons for filtering in `engine-only/results/announced-or-real.csv` |
| Our predictions for the complete connectors (Section 3) | `deadlines/complete/predicted.csv`, `complete-connectors/predicted.csv` |
| Fig. 3, and the numbers in Section 4, *The same names stand for different checks* | `engine-only/results/summary.csv` with all four moments, single answers in `announced-or-real.csv` |
| The same marks and names for all 29 kinds of clause (Section 4) | `further-checks/results/same-names-other-checks.txt`, `same-preview.txt` |
| Functions that always give the same answer, and the word "placeholder" in their code (Sections 3 and 4) | `further-checks/results/who-answers.txt`, `complete-connectors/results/placeholders-*.csv` |
| Fig. 4, and Section 4, *Even the name can be wrong* | `added-functions/results/whole-contracts.csv`, `every-clause.csv`, `shipped-registrations.csv` |
| What the manuals say: Section 4, *The documents leave this open* | `deadlines/documents.csv` |
| Fig. 5 | a design, not a measurement. Its two new lines are in `deadlines/four-entries.csv`, rows `DataUsageEndDurationDays`, with the place in the source code |
| Fig. 6 | the two tables: `deadlines/release-table/release-table.csv`. The lines of our preview: `deadlines/four-entries.csv`, rows `DataUsageEndDurationDays`. Whether each source is right: `deadlines/results/by-situation.csv` for the previews, `deadlines/release-table/results.csv` for the tables |
| Section 6, *For deadlines, yes* | `what-each-entry-adds/results.csv`, `deadlines/release-table/results.csv`, `deadlines/results/who-can-tell.csv` |
| Section 6, *For whole contracts, the effect matters, too*, and the 31 cases in Data Availability | `what-each-entry-adds/results.csv`, `ban-rule-counts.csv`, single contracts in `contracts.csv` and `ban-rule.csv` |
| What the engine says when it refuses: the last paragraph of Section 6 | `deadlines/complete/results/thirty-days-0.13.0.tsv`, event "reason": when the monitor ended the delivery, the engine listed the condition with the 30 days, but not how the days were counted |
| Statements about code and manuals, with file and line | `where-in-the-code/places.csv`; for the deadlines also the column `source` in `deadlines/four-entries.csv` and `deadlines/documents.csv` |

**Details that the paper leaves out:**

- *Times.* The contracts of Fig. 1 were signed 7 to 17 seconds after 16:45. For the running deliveries, we set the clock to 30 seconds after midnight on 14 April and looked about 25 seconds later (`thirty-days-*.tsv`, events "signed", "the clock is set to" and "outcome: running, 14 April 00:00").
- *The exact end.* We asked the policy engine alone, for a date and for a period of one day (`further-checks/ExpiryProbe.java`, `further-checks/results/limits-of-the-sketch-*.txt`).
- *Why the advantage of stated effects depends on the release* (Section 6). With added constant functions, the simple assumption is right in all 32 cases with 0.13.0, instead of 24 (`added-functions/results/constant-functions.txt`).

`makers-own-tests/` and `start-after-the-end-date/` hold earlier checks. The paper does not use them. In the second one, a forecast was not right as it was written: the text of two previews was expected to be identical, but it differs in three points of form. The README there says how. The predictions that the paper mentions are those about negotiations and deliveries.

### Marked for a check is not the same as named

For each step, the preview says whether it is filtered. Separately, it can name a function. A filtered step can still have a name. Fig. 3 counts only the steps that are **not** filtered (`isFiltered=false`) as marked for a check.

| Phase | Release | Filtered, and still with the name of a function |
|---|---|---|
| start of a delivery | 0.12.4 and 0.13.0 | `ContractTermination`, `ConfidentialInformationMeasures`, `ConfidentialInformationSharing` |
| negotiation | 0.13.0 | `DataUsageEndDefinition` |

In `announced-or-real.csv`, "left out" in the column `announced` means filtered, and `by` holds the name.

## The functions that we added

Both checks use the policy engine alone. No connector was started, and no data was delivered. `added-functions/README.md` has the method, all results and the limits.

- **Constant functions.** They belong to the first survey of 25 December; new on 28 December is the score of the saved predictions against them. Seven functions that always give the same answer: one yes for the missing check of "no end date" in monitoring, and six times no for three bans in the negotiation and at the start. They check nothing. Older files call this engine "0.13.0 after two repairs". The paper does not use this word, because we do not know what the developers intended.
- **A second function for one clause.** We constructed this case. In both releases, the connector itself never registers two functions for the same clause form and phase. The preview named the connector's own function, while the engine called only ours, for 48 of the 54 pairs with 0.13.0. With the order reversed, the preview named ours, and the engine called the connector's own. For the other 6, the functions choose their clauses themselves; there, both preview and engine took the added function. This is one mechanism and not 48 faults.

## How the cases were built, and how the readers decide

- **The 1008 answers.** `deadlines/cases.csv` lists 252 planned moments: a clause, its value, the time of the signature and the planned time. 12 inputs name an end date and have five moments each. 24 inputs name a number of days and have eight each. The engine was asked about each moment for the start of a delivery and for a running delivery, in both releases: 252 x 2 x 2.
- **The exact end** is not among these moments. The nearest ones are one minute away. `further-checks/ExpiryProbe.java` asks at the exact end, of the policy engine alone.
- **The 36 earlier cases.** 32 contracts with release 0.13.0, and four of them also with 0.12.4. Together, they cover 25 of the 27 types of clauses. 4 cases ran three times with the same outcome, the others once. `complete-connectors/clause-contracts.json` holds 27 of the 32. `complete-connectors/predicted.csv` describes each contract in one line.
- **The rules of the readers.** `deadlines/readers.py` and `what-each-entry-adds/*.py`. Each way to foresee an outcome is one short function with a comment. The programs were written for these contracts. They do not read arbitrary contracts.
- **What a reader of the 36 cases gets.** The measured answer for each clause and phase, from the survey of the engine. With stated effects, it stops at the first phase with an answer that blocks. Each of these readers knows the one contract whose end date lies 30 seconds ahead (contract D, value `NOW+30s`).
- **The default** counts what is filtered or constant as fulfilled, and a failed comparison of times stops the request or the delivery. `what-each-entry-adds/compare.py` uses it. It was added after the strict reader, which is in `deadlines/readers.py`.
- **One more rule, in hindsight.** `what-each-entry-adds/ban_rule.py` keeps this default and adds that a contract with a ban is refused in the negotiation. In both releases, the functions of all tested bans always say yes. This is knowledge about these functions, not about bans in general. "Bans" counts the banned clauses, so one ban with two clauses counts as two.
- **The policy engine, asked about the 36 cases.** The test program gives it the certificates of the receiver and a fixed date: one day after the signing, and for the end of contract D a day in 2040. It does not replay the time of each request.

## What was written down before, and what was known

All times are in UTC. Those of 25 December 2026 are the times at which the files were stored in the version control system, whose history we leave out because it holds names. Those of 28 December are the times of the files themselves.

| Expected outcomes or counts | Written | Results | Were the outcomes known? |
|---|---|---|---|
| `complete-connectors/predicted.csv` | 25 December, 11:01 | 11:18 and 11:26 | no |
| `deadlines/predicted.csv`, `deadlines/complete/predicted.csv`, `deadlines/four-entries.csv` | 25 December, 16:08 | 16:18 | no |
| `deadlines/release-table/predicted.csv` | 25 December, 16:30 | 16:33 | yes |
| `what-each-entry-adds/predicted.csv` | 25 December, 16:33 | 16:55 | yes |
| `what-each-entry-adds/predicted-other-solutions.csv` | 25 December, 17:09 | 17:23 | yes |
| the rule for bans, `what-each-entry-adds/ban_rule.py` | no expected counts | 27 December | yes, and the counts, too |
| the score with constant functions, `added-functions/constant_functions.py` | no expected counts | 28 December | yes: the outcomes with these functions since 25 December (`engine-only/results/contracts.csv`, `official-examples.csv`), and the counts from an earlier run of the same check |
| the second function for one clause, `added-functions/predicted.csv` | 28 December, 07:53 | 07:58 | only for the ban, contract B |

In the third to fifth row, only the counts were written down before the program ran. The outcomes that they are compared with were already there. Section 6 of the paper says that most of its comparisons look back at known outcomes.

## Two complete connectors

They ran on 25 December 2026: two instances of the unchanged connector in one process, on one computer, with test certificates. This was no deployment in real use. `complete-connectors/results/how-it-was-run.md` is the record of the runs, with the versions and with everything that was changed in the test class. The logs of all runs are here, so you need not repeat them.

If you want to run them again, `complete-connectors/README.md` and `deadlines/README.md` say how. You need Java 21, Docker, the internet, several GB of free space and the released source code of the connector. The scripts need its place on your computer: write it wherever they say `/path/to/connectors`.

## What is missing, and why

Five of the 32 contracts follow worked examples in a protected guidance document of the data space. We may not share them. `engine-only/official_examples.py` creates them from the public web page of the data space, and its first lines say how. With them, `compare.py`, `other_solutions.py` and `ban_rule.py` work out all 36 cases.

## Words

Many files are older than the last version of the paper. We left their words as they are, because they belong to the record of what was predicted. Some differ from the paper:

| In the files | In the paper |
|---|---|
| older release, newer release | release 0.12.4, release 0.13.0 |
| moment, phase | moment |
| offer is listed, delivery starts, delivery runs | listing, start of a delivery, running |
| partner | receiver |
| clause form | kind of clause |
| announced as checked, selected | marked for a check (`isFiltered=false`) |
| filtered | left out |
| looks at the partner or the date, uses a fact | looks at a fact |
| placeholder, a function that returns a constant | a function that always gives the same answer |
| situation, group | combination of clause, moment, and release |
| silent, open | no answer |
| facts | facts and rule |
| entry | line |
| default, default effect | the assumption that a constant answer or a missing check stops nothing |
| after two repairs, with added constant functions | not in the paper |

**Four entries became two.** `deadlines/four-entries.csv` still has four: when, which facts, which effect, and which release. The paper adds only two of them to each clause and calls them lines. Today's preview already belongs to one phase, so it already says when. In all 24 rows for the deadlines, it agrees with the entry "when". The release is named once for the whole preview.

"Internal reviews" are reviews of the idea by an AI tool, as the acknowledgments say.
