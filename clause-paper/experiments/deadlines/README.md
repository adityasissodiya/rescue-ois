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
