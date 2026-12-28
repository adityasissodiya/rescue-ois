# Added functions: does the preview name the function that decides?

28 December 2026. Both releases, **the policy engine alone**. No connector was started and no data was delivered. Every added function is ours. In both releases, the connector itself never registers two functions for the same clause, phase and kind of rule. So nothing here says that an installation in real use behaves like this.

```
python3 constant_functions.py      # check 1, about 2 seconds
python3 two_functions.py           # check 2, about 3 seconds
```

Both compare their results with the saved ones and write nothing. You need a JDK 17 or newer and Python 3.9 or newer.

## 1. How much does the value of stated effects depend on this release?

For the 36 earlier contracts, a reader who assumes default effects is wrong 9 times. 8 of these errors belong to release 0.13.0. What happens to them if seven functions with a constant answer are added to its engine?

| Clause | Phase | Added function says |
|---|---|---|
| permission "no end date" (`DataUsageEndDefinition`), which has no function in monitoring | monitoring | yes |
| bans `UsageRestriction`, `AffiliatesRegion`, `AffiliatesBpnl`, whose own functions always say yes | negotiation and start, so six functions | no |

**What is old and what is new here.** The seven functions, and the outcomes of all 32 contracts with them, belong to the first survey of the engine of 25 December (`../engine-only/src/PreviewAndContracts.java`, method `repair()`; `../engine-only/results/contracts.csv` and `official-examples.csv`). New on 28 December: the saved predictions are scored against these outcomes, the printed previews are compared, and the 504 answers about deadlines are asked again. Nothing was predicted anew. (Older files call this engine "0.13.0 after two repairs". Whether the original behaviour is a fault depends on what the developers intended, so we no longer use this word.)

| 0.13.0 only | Contracts | Default right before | Default right after | Other outcome |
|---|---:|---:|---:|---|
| asked again | 27 | 22 | 27 | B, C, 19, 20, 21 |
| protected, from saved outcomes | 5 | 2 | 5 | 1.a, 1.b.i, 1.b.ii |
| together | 32 | **24** | **32** | seven contracts with a ban, one with a missing function |

- **On these contracts, the advantage of stated effects comes from two behaviours of this release.** Without them, the default does as well.
- The ninth error is contract B on release 0.12.4. It does not belong to these 32.
- **All 504 answers about deadlines stay the same.** The added functions do not touch the dates, so this is a control. The request at 09:00 is still refused under the 30 days and accepted under the named end.
- The printed preview stays the same in 80 of 81 pairs of contract and phase. In 8 of these 80, the decision changes: B, 19, 20 and 21, in the negotiation and at the start. In the last pair, C in monitoring, preview and decision both change. Each phase is asked on its own, also a start that the negotiation would have prevented. So these are answers of the engine and not deliveries.
- **What this does not show:** that a changed connector would keep more promises, or that new descriptions for the changed engine would be right. Nobody wrote any.

Result: `results/constant-functions.txt`.

## 2. What if one clause has two functions?

`TwoFunctions.java` starts a fresh engine with the connector's own functions, adds one of ours, and compares the printed preview and the decision before and after. Each function sits in a counter, so we see which one the engine calls. The expected results (`predicted.csv`) were written down before the first run; only the row for contract B was known from check 1. **All 10 came out as expected** (`results/predicted-and-observed.csv`).

| Case, release 0.13.0 | Printed preview | Function in the preview | Calls: own / added | Decision |
|---|---|---|---|---|
| Contract B, negotiation, added function says yes | unchanged | the connector's own | 0 / 1 | refused |
| Contract B, negotiation, added function says no | unchanged | the connector's own | 0 / 1 | **accepted** |
| 30 days, request at 09:00, added function counts 720 hours | unchanged | the connector's own | 0 / 1 | **accepted** (without it: refused) |
| the same, request at 16:46 | unchanged | the connector's own | 0 / 1 | refused |

Then every clause form in every phase in which the preview selects it (`results/every-clause.csv`):

| | 0.12.4 | 0.13.0 |
|---|---:|---:|
| Pairs of clause form and phase | 55 | 54 |
| The preview stays the same and names the connector's own function, but only the added one is called | 49 | **48** |
| The preview names the added function, and it is called | 6 | 6 |

The 6 pairs are `Membership` and `FrameworkAgreement`. Their functions are not registered under the name of a clause but choose their clauses themselves. The engine and the preview both ask such functions last.

**These are not 48 separate faults but one mechanism:** preview and engine select the function separately, by different rules. All registrations go into one list. The preview takes the first function in it (`PolicyEvaluationPlanner.java`, line 166). The engine puts them into a table with one place for each clause, so the last one stays (`PolicyEvaluator.java`, lines 256, 266 and 276 in the newer engine). If our function is registered first, everything turns around: the preview names ours, and the engine calls the connector's own (`added` = "before the connector's own" in `every-clause.csv`). File and line for both engines: `../where-in-the-code/places.csv`.

**Controls.** The counters alone change no preview and no decision (116 pairs in each release). While the preview is made, no function is called. The connector's own registrations contain no clause with two functions (`results/shipped-registrations.csv`: 52 names, 52 functions, and 9 functions that choose their clauses themselves). We also read the smaller extensions of both releases: they use other names or phases of their own.

**What this does not show:** that anybody registers two functions, that the project supports it, or that the answer of the web interface stays the same to the letter. "Printed preview" means all fields that `../after-the-second-review/SamePreview.java` prints.

## Who did what

- **The seven constant functions** and the first outcomes with them: Claude (Anthropic), 25 December.
- **The new score, the other comparisons of check 1, and the second function for contract B:** idea by ChatGPT (OpenAI), which wrote `RegistrationCheck.java` and most of `constant_functions.py` on 28 December.
- **All clause forms, both releases, the reversed order, and the 30 days:** Claude Code (Anthropic), which also ran ChatGPT's programs again with the same result, looked up the reason in the source code, and wrote `TwoFunctions.java` and `two_functions.py`.
