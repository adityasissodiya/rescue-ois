# What does each new entry add to the preview of today?

25 December 2026, after the third review. It doubted that the entry "which release" is needed if one already knows what the software looks at and what follows. That is right. Looking again, we found the same kind of weakness in two other entries:

- **When?** The preview of today already says it. It is asked for one moment at a time, and it says for each clause whether a function is asked at this moment. For the deadlines it agrees with the source code in all 24 cases.
- **What effect?** In the first comparison (`../deadlines/`) our reader without this entry stayed silent everywhere, because we had told it to be very careful. A normal reader would follow the manual: a clause that cannot be evaluated counts as fulfilled. For deadlines this reader needs no entry on the effect. It needs one for other clauses.

So this comparison starts from the preview of today and adds one entry at a time, on two sets of results that we already had:

| Set | What it is |
|---|---|
| 16 deadline situations | 1008 answers of the engine, from `../deadlines/` |
| 36 contracts | what happened to them on two complete connectors, 32 with release 0.13.0 and 4 with release 0.12.4, from `../complete-connectors/`. They cover 25 of the 27 clause types |

**This looks back.** All results were known. The expected counts (`predicted.csv`) were still written down and committed before the script ran.

# Result

25 December 2026. All counts came out as expected (`results.csv`, each single contract in `contracts.csv`). `python3 compare.py` repeats it in a few seconds.

| What the reader gets | 16 deadline situations: right / wrong / silent | 36 contracts: right / wrong / silent |
|---|---|---|
| the preview of today | 4 / 0 / 12 | 0 / 0 / 36 |
| the preview and the facts | 16 / 0 / 0 | 27 / 9 / 0 |
| the preview, the facts and the effect | **16 / 0 / 0** | **36 / 0 / 0** |
| facts and effect of the other release | 0 / 16 / 0 | 32 / 4 / 0 |

- **Two new entries are enough in our cases: the facts and the effect.** The moment is already in the preview of today. The release says for which software the description holds, so the installed connector should hand out the description itself.
- **The effect matters for two kinds of clause.** With the facts alone, 9 of the 36 contracts are predicted wrongly: eight contain a ban, and one says "no end date".
- **What this does not show:** that these are the only two entries that would do, or the smallest description, or that developers would fill them in correctly.

The paper uses this table. The older list of four entries in `../deadlines/` stays as it was, with a note that points here.

# Three simpler solutions

A strict test reader of the first draft asked how far simpler solutions get. `other_solutions.py` looks back at the same two sets. The expected counts (`predicted-other-solutions.csv`) were written down and committed before it ran, and all came out as expected (`other-solutions.csv`, single contracts in `other-solutions-contracts.csv`).

| What the reader gets | 16 deadline situations: right / wrong | 36 cases with whole contracts: right / wrong |
|---|---|---|
| today's preview, and the reader trusts the names of the functions | 8 / 8 | 27 / 9 |
| a list without mistakes of the clauses that a release checks | 12 / 4 | 27 / 9 |
| a dry run: the policy engine is asked about the contract on the right day | 16 / 0 | 36 / 0 |

- **The list** is our reading of an idea from older designs: which rules can this component enforce? It fails for clauses in days, because it does not say how days are counted, and for bans and "no end date", because it does not say what happens.
- **The dry run** is always right on the day of signing. Asked eight hours earlier, it is wrong in 4 of the 16 situations (`../deadlines/results/who-can-tell.csv`). It also gives no hint that nobody looks at a clause.
- For the 36 cases, the dry run is a real forecast: its answers were our predictions for the complete connectors. It did not replay the times of the later requests. It asked at fixed dates, among them one in 2040 for contract D, whose end date lies 30 seconds ahead.

# One more rule, in hindsight: what if the reader knew what the bans do?

27 December 2026. ChatGPT (OpenAI) proposed this comparison while it reviewed the paper, and had already counted it. So **this is no forecast**: we knew the outcomes and the counts. `ban_rule.py` is our own program for it.

The reader with default effects treats a constant answer as harmless. But the contract says which clauses are bans, and in both releases the functions of all tested bans always say yes. So we changed one assumption: a contract with a ban is refused in the negotiation. All other answers stay as they were.

| Cases | default effects | default effects and the rule for bans | stated effects |
|---|---|---|---|
| 31 whose contract is here | 25 | 30 | 31 |
| 5 whose contract is protected, from saved answers | 2 | 5 | 5 |
| all 36 | 27 | **35** | 36 |

- **The one case left is C on 0.13.0**, the contract without an end date. Its clause belongs to monitoring, but this release has no function for it there. The engine counts this as a failure, and the monitor ends the delivery.
- **What this means.** Compared with the default, stated effects add two mechanisms: triggered bans and the missing function. Compared with this stronger rule, they add one case. A reader who also knew how the engine treats a missing function would get that one, too.
- **What it is not:** a test of today's preview alone, a general rule about bans, or a new row for the 16 deadline situations. Somebody first had to find out what the functions of these bans do.

For the 31 cases, the program works the default answer out again from the contract and compares it with the saved one. For the five others, it takes the saved default answer and the number of banned clauses from `../engine-only/results/official-examples.csv`, column "bans". It reads the observed outcomes last. Results: `ban-rule.csv` (one line for each case) and `ban-rule-counts.csv`. `python3 ban_rule.py` compares with them and writes nothing.

# If the five protected contracts are missing

Then `compare.py` and `other_solutions.py` count 31 instead of 36 cases. The "yes" of `other_solutions.py` then only means that its counts for the *deadlines* are as expected. `check_31_cases.py`, added on 27 December 2026, closes this gap: it runs both programs and compares their counts for the 31 cases with a second count from the saved verdicts.
