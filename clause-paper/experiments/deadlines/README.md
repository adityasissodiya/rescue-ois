# A contract for 30 days

**The use case.** A battery maker gives a carmaker data. The contract says: *you may use the data for 30 days.* Both sign on 15 March 2027 at 16:45 UTC. The carmaker plans to fetch the data one last time on the morning of 14 April. Will that work? And will the software really stop the delivery after 30 days?

The two companies exchange the data through a program, the *connector*. Before they sign, the battery maker can ask its own connector for a *preview*. The preview names the function that will look at each clause. This experiment asks whether the preview, or anything else, tells the two companies what will happen.

## Who could tell them?

We call every way to foresee the outcome a *reader*. Each reader answers two questions for a planned moment: **Will a delivery start? Will a running delivery go on?** It may also say nothing. The rules are in `readers.py` and were fixed before the first run.

| Reader | How it answers |
|---|---|
| **The connector's preview, read with care** | A clause that is left out has no effect, because the manual says so. If a function is named, the reader stays silent, because the preview does not say what the function looks at |
| **The connector's preview, names taken at their word** | The same, but a function that carries the name of the clause is trusted to enforce the clause |
| **The public documents, read with care** | `documents.csv`: manual, notes on the release, text of the clause. Every hint is used in favour of the documents. The last day of a period in days stays open, because no document says when it ends |
| **The public documents, clause taken at its word** | The software does what the clause says: 30 days are 30 times 24 hours from the moment of the signature |
| **The preview with four more entries** | `four-entries.csv`: for each clause, **which facts** are looked at, **when** in the life of the contract, with **what effect**, and in **which release**. This is what we propose. We filled it in by reading the source code |
| **The installed connector, asked for the planned moment** | We put the contract, a time of signature and the planned moment into the engine and take its answer. Once at the time of the signature, and once eight hours earlier, as if it were signed at that moment |
| Our old sketch | For comparison only. The second review found it wrong for some end dates |

**Is each of the four entries needed?** We hide one entry at a time. The reader then answers only if every possible content of the hidden entry leads to the same answer.

## What decides who is right

**1. The policy engine alone** (`run.sh`, a few seconds). 36 contracts: four kinds of deadline, dates and periods of 1, 2, 30 and 365 days, each signed in the morning, in the afternoon and late in the evening. 252 planned moments, two questions, two releases: 1008 answers. All cases are new.

We count by *situation*: four kinds of deadline, two questions, two releases, so 16 situations. A reader is **right** in a situation if all its answers are right, **wrong** if one answer is wrong, and **silent** if no answer is wrong but one is missing. This number does not grow when we add more planned moments.

**2. Two complete connectors** (`complete/`). Five contracts, signed on 15 March 2027 at 16:45 UTC:

| Contract | Text |
|---|---|
| `use-30-days` | the partner may use the data for 30 days |
| `use-until-date` | the partner may use the data until 14 April, 16:45, which is 30 times 24 hours later |
| `delivery-30-days` | the provider delivers for 30 days |
| `delivery-until-date` | the provider delivers until 14 April, 16:45 |
| `control-2036` | control: use until 2036 |

The connectors take every date from the clock of the computer. For the test program, and only for it, a small library of ours (`complete/set-clock.c`) sets this clock forward. The connectors themselves are unchanged. The control shows whether the jump does any harm. The partner asks for the data on the evening of 13 April, on the morning of 14 April and after 16:45, and it reads the data each time.

## Predictions, fixed and committed before the first run

**The engine alone** (`predicted.csv`), of 16 situations:

| Reader | right | wrong | silent |
|---|---|---|---|
| The connector's preview, read with care | 4 | 0 | 12 |
| The connector's preview, names taken at their word | 8 | 8 | 0 |
| The public documents, read with care | 6 | 0 | 10 |
| The public documents, clause taken at its word | 4 | 12 | 0 |
| **The preview with four more entries** | **16** | 0 | 0 |
| The installed connector, asked at the signature | 16 | 0 | 0 |
| The installed connector, asked eight hours before | 12 | 4 | 0 |
| Our old sketch | 12 | 4 | 0 |
| Four entries without *which facts* | 4 | 0 | 12 |
| Four entries without *when* | 8 | 0 | 8 |
| Four entries without *what effect* | 0 | 0 | 16 |
| Four entries without *which release* | 0 | 0 | 16 |

"Asked at the signature" is nearly certain in advance, because the same engine decides later. The other rows are not.

**Two complete connectors** (`complete/predicted.csv`). In release 0.12.4 every delivery starts and goes on, also after the 30 days. In release 0.13.0:

| | evening of 13 April | after midnight | morning of 14 April | after 16:45 |
|---|---|---|---|---|
| `use-30-days`, `delivery-30-days` | starts | **ended** | **refused** | refused |
| `use-until-date`, `delivery-until-date` | starts | goes on | starts | ended, and refused |
| `control-2036` | starts | goes on | starts | goes on, and starts |

**The test of the test.** `./run.sh reversed` turns one check around on purpose. The comparison has to notice it.

## What would count against our proposal

- The connector's own preview, or the public documents, are right in all 16 situations. Then nothing is missing.
- The four entries are wrong or silent somewhere. Then they are not enough.
- One entry can be hidden without loss. Then it is not needed.

---

# Result

25 December 2026. Everything came out as predicted, and nothing was changed after the first run. `./run.sh` repeats the part with the engine in a few seconds, `complete/run.sh` the part with the complete connectors in about three minutes.

## What happened to the 30-day contract

*Two complete connectors, three runs of each release, all alike (`complete/results/observed.csv`).* Signed on 15 March 2027 at 16:45 UTC.

| | Release 0.12.4 | Release 0.13.0 |
|---|---|---|
| Preview for the start, before the signature | names the function `DataUsageEndDurationDaysConstraintFunction` with the value 30 | the same, character for character |
| Preview for the time while a delivery runs | says that the clause is left out, because no function is connected with it | names the same function |
| Evening of 13 April | delivers | delivers |
| 14 April, just after midnight UTC | goes on | **the running delivery is ended** |
| 14 April, 9:00. Less than 30 times 24 hours are over | delivers | **a new delivery is refused** |
| 14 April, after 16:45. The 30 days are over in any case | **still delivers, and the partner reads the data** | refuses |
| What the partner reads when the running delivery is ended | | the name of the clause and the value 30, but not how the days were counted |
| What the partner reads when a new delivery is refused | | "agreement not found or not valid". Neither the clause nor the day |

So the same clause gives three different ends: its text says 16:45 on 14 April if one takes it at its word, the newer release says midnight, and the older release has no end at all. The preview for the start does not show any of this. For the running delivery the older preview is more open: it says that the clause is left out. It does not say what follows from that, and in the newer release "left out" can also mean that a delivery is ended (`after-the-second-review/`, check 5).

*How soon is "just after midnight"?* The part of the connector that looks after running deliveries, the monitor, looks from time to time. The project's own test set-up lets it look every 5 seconds. The normal value in release 0.13.0 is once an hour. We read in its code what follows, and did not measure it: in real use the delivery ends within about an hour after midnight UTC, and within about two hours if it was started shortly before midnight, because the monitor leaves a delivery alone during its first hour. A new delivery is refused from midnight on in any case.

The same holds for the duty of the provider to deliver for 30 days. The two contracts with an end *date* end at the minute that they name in the newer release, and never in the older one. The control contract ran on in both, so the jump of the clock did no harm.

**A simple advice follows:** with the newer release, write an end date and not a number of days.

## Who could have told the two companies?

*The engine alone, 1008 answers. All twelve rows are as predicted. On the complete connectors, the nine readers that can be compared there have the same counts.*

| Reader | right | wrong | silent |
|---|---|---|---|
| The connector's preview, read with care | 4 | 0 | 12 |
| The connector's preview, names taken at their word | 8 | 8 | 0 |
| The public documents, read with care | 6 | 0 | 10 |
| The public documents, clause taken at its word | 4 | 12 | 0 |
| **The preview with four more entries** | **16** | **0** | **0** |
| The installed connector, asked at the signature | 16 | 0 | 0 |
| The installed connector, asked eight hours before | 12 | 4 | 0 |

- **Today's preview is not enough.** Whoever reads it with care learns nothing in 12 of 16 situations. Whoever trusts the names is wrong in 8 of 16, in both directions: in the older release data still flow after the end. In the newer one the delivery stops up to a day before the period is over, if one counts from the moment of the signature, as the clause says.
- **The public documents are not enough either.** The best hint is one line in the notes on release 0.13.0.
- **The four entries are enough.** All 1008 answers are right.
- **Asking the connector is as good, but only for the right day.** If the signature comes eight hours later and midnight lies in between, the answers for periods in days are wrong. A rule holds for every day of signature, an answer only for one. This is also why our old sketch failed: it asked at two dates and took the answers for a rule.

## Is each entry needed?

| Hidden entry | right | silent | The case that shows why |
|---|---|---|---|
| which facts | 4 | 12 | Two functions with the same name: one looks at the day, the other at nothing |
| when | 8 | 8 | The newer release asks at the start and while the delivery runs, the older one only at the start |
| what effect | 0 | 16 | A clause that is left out can be harmless, or it can end the delivery (`after-the-second-review/`, check 5) |
| which release | 0 | 16 | The same preview for the start, another end |

**Yes.** Without any one of them, at least half of the situations stay open.

> **Corrected later on 25 December 2026, after the third review.** This table was read too generously. The *moment* is already in the preview of today. The *release* is not a fact about the clause, it says for which software the description holds. And the 16 open situations without the *effect* came from a reader that we had told to be very careful. The fair comparison starts from the preview of today and is in `../what-each-entry-adds/`: two new entries, the facts and the effect, are enough. The numbers above are unchanged.

## Beyond deadlines

*This looks back and is no prediction, because we knew the outcomes.* `fits_earlier_contracts.py` takes the entries of every clause and goes through the 36 outcomes that we had already seen on complete connectors: 32 contracts on release 0.13.0 and 4 on release 0.12.4, with 25 of the 27 clause types. **All 36 fit**, among them the seven contracts that release 0.13.0 refuses in the negotiation and the two whose delivery it ends.

## The test of the test

`./run.sh reversed` turns the check of the end date at the start around. The comparison notices it: the four entries drop from 16 right situations to 10.

## Limits

- One connector in two releases. Both companies always had the same release.
- We set the clock. The connectors were unchanged, and the control contract behaved as usual.
- We filled in both tables ourselves. Somebody else may read the documents in another way, so `documents.csv` gives a source for every line.
- The situations are our choice. The counts say in how many kinds of case a reader fails, not how often this happens in practice.
