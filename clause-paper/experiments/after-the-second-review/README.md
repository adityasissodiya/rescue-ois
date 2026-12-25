# Checks after the second review

On 25 December 2026 a second review of the idea arrived, written by another AI (ChatGPT). This folder repeats its technical points and adds two checks of our own. Everything here asks the policy engine alone or reads program files. No connector is started. `./run.sh` repeats it all in about half a minute.

## 1. Two contracts for which our sketch of the clause record is wrong

`ExpiryProbe.java` is the reviewer's program, unchanged. Results: `results/limits-of-the-sketch-0.13.0.txt` and `-0.12.4.txt`.

| Contract, release 0.13.0 | What our sketch says about the start | What the engine does |
|---|---|---|
| Use until 2050 | "always says yes" | says yes until the end date, and no one second later |
| Use for one day | "always refuses", so "do not offer" | says yes on the day of the signature, and no from midnight on |

**The reviewer is right.** The sketch asks at two fixed dates only, 2 January 2026 and 1 January 2040. For the first contract both dates are too early, for the second both are too late. The sketch then turns a few answers into a general statement.

This concerns our sketch, not the measurement: the 32 contracts that ran on complete connectors stay as they were, and check 2 shows that the number "20 of 22" does not depend on the two dates.

A third case: one day, signed at 23:59 UTC. The engine refuses one minute later, because the code counts calendar days in UTC and the day of the signature is the first one. The text of the clause starts the period "from the moment of concluding the Agreement". The makers talked in public about how to count (pull request 2668, March 2026), so this looks like a choice and not like a slip. The manual does not mention it.

## 2. Which code gives the answer?

`who_answers.py` reads the compiled classes. Result: `results/who-answers.txt`.

In release 0.13.0 the preview of the negotiation names a function for 22 clause forms. For 20 of them the code that answers consists of two steps: take "true", return it. So "always" is exact here. It comes from the code and not from a few tries.

**19 of the 20 share one piece of code**, as the reviewer says. So count clause forms, and do not write "20 faults".

"True" lets a permission pass and sets off a ban. This is why 17 of the 20 always say yes and 3 always say no.

## 3. Is the preview the same in both releases?

`SamePreview.java` prints the complete preview of a contract with one deadline, with every field. `compare_previews.py` compares the two releases. Result: `results/same-preview.txt`.

**For the start of a delivery, the complete preview is the same, word for word, for all four kinds of deadline.** But only release 0.13.0 looks at the date there. Release 0.12.4 says yes on every date (`engine-only/results/answers-0.12.4.csv`).

For the negotiation and for the running delivery the previews differ between the releases. So this holds for the start only.

`start-after-the-end-date/` repeats the case with two complete connectors.

## 4. Do other tests of the makers ask these functions?

`other_tests.py` goes through all test files of release 0.13.0. Result: `results/other-tests-of-the-makers.txt`. It needs the released source code, so `run.sh` does not start it: `python3 other_tests.py <folder of the source code>`.

`makers-own-tests/` had only counted the small test that belongs to each function. The reviewer rightly said that this cannot rule out other tests. **Of all 281 test files, four others mention one of the clauses, and none of them asks a function for its answer.** The search goes by names. A test that reaches a function in a roundabout way, without naming the clause, would be missed.

At the place where a refused start of a delivery would be tested, the makers left a note that this test is still to be added.

## 5. The same names, but how many of the functions look at something?

`same_names_other_checks.py` counts this in the saved results of the engine test. Result: `results/same-names-other-checks.txt`.

**At the start of a delivery, both releases say the same about all 29 clause forms and name the same 24 functions.** In release 0.12.4, 2 of these functions look at something. In release 0.13.0 it is 6. The four others are the deadlines.

Over the whole life of a contract, the preview names 55 functions in the older release and 54 in the newer one. 8 and 16 of them look at something. So the number of named functions says nothing about the number of real checks.

**"Left out" is no clear statement either.** While a delivery runs, release 0.13.0 leaves out the clause on the purpose and the clause "no end date". The first has no effect, the second ends the delivery. An expert could see a difference in the reasons: one is missing for the second clause.

## Who did what

The reviewer proposed the cases of check 1, the remark about shared code, and the comparison of one function name between the releases. Ours: reading the compiled code of all 20 functions, the comparison of the complete previews for all four deadlines, the search through all tests, and the count of check 5.
