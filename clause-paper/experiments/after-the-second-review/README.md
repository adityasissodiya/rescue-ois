# Further checks

25 December 2026. Five checks that follow the first survey of the policy engine. All of them ask the policy engine alone or read program files. No connector is started. `./run.sh` repeats checks 1, 2, 3 and 5 in a few seconds.

| Check | Question | Finding |
|---|---|---|
| 1 | What happens around the exact end of a deadline? | An end date passes up to its own second. A period counts calendar days in UTC, and the day of signing is the first |
| 2 | Are the constant answers really constant? | Yes, for 20 of the 22 functions that the preview of the negotiation selects in 0.13.0. 19 of the 20 share one piece of code |
| 3 | Is the preview the same in both releases? | For the start of a delivery, word for word, for all four deadline clauses. Not for the negotiation and for monitoring |
| 4 | Do the developers' tests ask these functions for an answer? | None of the four other test files that mention one of the clauses |
| 5 | How many of the selected functions use a fact? | At the start, the same 24 functions are selected in both releases. 2 of them use a fact in 0.12.4 and 6 in 0.13.0 |

## 1. Around the end of a deadline

`ExpiryProbe.java`. Results: `results/limits-of-the-sketch-0.13.0.txt` and `-0.12.4.txt`.

| Contract, release 0.13.0 | What the engine says |
|---|---|
| Use until 2050 | yes until the end date, and no one second later |
| Use for one day | yes on the day of signing, no from midnight in UTC on |
| Use for one day, signed at 23:59 UTC | no one minute later |

**Counting is set by the code and by its tests.** `AbstractDataEndDurationDaysConstraintFunction.java` cuts the time of signing and the present time down to the day, in UTC, and adds the number of days (lines 64 to 66). Its tests say the same: on the day of signing, a period of one day passes and a period of zero days fails (`AbstractDataEndDurationDaysConstraintFunctionTest.java`, lines 40 and 47). The guidance of the data space lets the period start "from the moment of concluding the Agreement". The manual of the connector does not say how days are counted.

**What this corrected.** An older design, the clause record, asked at two fixed dates only, 2 January 2026 and 1 January 2040. So it said "always says yes" about the first contract and "always refuses" about the second. Both are wrong. The paper no longer uses this design. The runs with complete connectors do not depend on it, and check 2 shows that the count "20 of 22" does not depend on the two dates.

## 2. Which code gives the constant answers

`who_answers.py` reads the compiled classes. Result: `results/who-answers.txt`.

In release 0.13.0, the preview of the negotiation selects 22 clause forms. For 20 of them, the code that answers consists of two steps: take "true", return it. So these functions say yes in every case, and not only in the cases that we tried.

19 of the 20 share one piece of code. So this is a count of clause forms and not of separate faults.

"True" lets a permission pass and triggers a ban. This is why the engine lets 17 of the 20 clauses pass and refuses the 3 bans.

## 3. The previews of both releases

`SamePreview.java` prints the complete preview of a contract with one deadline, with every field. `compare_previews.py` compares the two releases. Result: `results/same-preview.txt`.

For the start of a delivery, the printed preview is the same, word for word, for all four deadline clauses. But only release 0.13.0 looks at the date there. Release 0.12.4 says yes on every date (`../engine-only/results/answers-0.12.4.csv`). For the negotiation and for monitoring, the previews differ between the releases.

`../start-after-the-end-date/` repeats the case with two complete connectors.

## 4. The developers' tests

`other_tests.py` goes through all 281 test files of release 0.13.0. Result: `results/other-tests-of-the-makers.txt`. It needs the released source code, so `run.sh` does not start it: `python3 other_tests.py <folder of the source code>`.

`../makers-own-tests/` counts only the unit test that belongs to each function. This check looks for all others: four more files mention one of the clauses, and none of them asks a function for its answer. The search goes by names. A test that reaches a function without naming the clause would be missed. Where a refused start of a delivery would be tested, the developers left a note that this test is still to be added.

## 5. The same names, but how many functions use a fact?

`same_names_other_checks.py` counts this in the saved results of the engine test. Result: `results/same-names-other-checks.txt`.

At the start of a delivery, the previews of both releases agree for all 29 clause forms and select the same 24 functions. In release 0.12.4, 2 of these functions use a fact. In release 0.13.0 it is 6. The four others are the deadlines. Over all phases, the preview selects 55 functions in the older release and 54 in the newer one; 8 and 16 of them use a fact.

A filtered step can mean two things. In monitoring, release 0.13.0 filters the clause on the purpose and the clause "no end date". The first has no effect, the second ends the delivery. The preview shows the difference only in its reasons: the purpose is not bound to this phase and has no function there; for "no end date", only the second reason is given.

## Origin

`ExpiryProbe.java` is a program by ChatGPT (OpenAI), unchanged. ChatGPT also pointed to the shared code in check 2 and to the comparison between the releases. The other programs are by Claude Code (Anthropic). The files in `results/` are those of 25 December.
