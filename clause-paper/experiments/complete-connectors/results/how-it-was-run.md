# How the experiment on two complete connectors was run

Run on 25 December 2026, between 11:14 and 11:26 UTC. The logs in this folder use UTC. The console logs use local time, one hour later.

## Versions

| Part | Release 0.13.0 | Release 0.12.4 |
|---|---|---|
| Connector (Tractus-X EDC) | 964d33d7 | b2953822 |
| Its foundation (Eclipse Dataspace Components), as named by the release | 0.17.0 | 0.15.1 |
| Data base in Docker | postgres:18.6 | postgres:18.3 |
| Time between two looks of the monitor | 5 seconds, set by the project's own test set-up. The normal value is one hour | no such setting, it looks all the time. Whenever we read its time stamp, its last look was less than 3 seconds ago |

Ubuntu 24.04.5 (kernel 7.0.0-44), 12 cores, 31 GB memory, Java 21.0.13.1, Docker 27.3.1, Python 3.12.3.

Two connectors run in one process and exchange real messages. The certificates of the two companies are simulated by the project's own test helper.

## What ran

| Run | Contracts | Tests passed | Console log |
|---|---|---|---|
| 0.13.0, the project's own test of the monitor | - | 2 of 2 | `console/0.13.0-own-test.log.gz` |
| 0.12.4, the project's own test of the monitor | - | 1 of 1 | `console/0.12.4-own-test.log.gz` |
| 0.13.0, the four contracts, three times | A to D | 4 of 4, each time | `console/0.13.0-four-1`, `-2`, `-3` |
| 0.13.0, every other clause, once | 01 to 23 | 23 of 23 | `console/0.13.0-every-01-12`, `-13-23` |
| 0.13.0, the official examples, once | 1.a to 2.b | 5 of 5 | not in git, see below |
| 0.12.4, the four contracts, once | A to D | 4 of 4 | `console/0.12.4-four.log.gz` |

"Passed" only means that the test ran to its end and wrote down what happened. It does not know what should happen. Whether that agrees with the prediction is the job of `compare.py`.

## What was changed

- **The connector: nothing.** Only our test class and our contracts were added to its test folder.
- **The test class on 0.13.0: nothing.**
- **The test class on 0.12.4:** the two changes that the README names, because the older helper has another form. The changed file is in `for-0.12.4/`.
- **Contracts and predictions: nothing.**

## What was done differently from the README

- **The connector's source code lies outside this repository**, in `/home/aditya/clause-external/`. The path of the repository has a space, and the project's test tool cannot take that.
- **The build gets an empty folder for Maven, a tool that stores Java libraries.** The first build of both releases failed, because the normal folder on this computer (`~/.m2`) holds one library only in part. That folder was not touched. `env.sh` has the setting.
- **Runs went side by side** in three copies of the same source code, to save time. For this, the file with the contracts was split. A script confirmed that the parts together are exactly the original. No connector came near the limit of 30 seconds for its start: they needed 3 to 7 seconds.
- **Small scripts were added.** They only read. Each one says in its first lines what it does: `monitor_awake.py`, `watch_database.py`, `what_each_side_was_told.py`, `same_announcements.py`, `placeholders_in_source.py`, `join_logs.py`.

## Was the monitor awake?

This matters, because a monitor that sleeps ends no delivery either.

- **0.13.0:** yes, for every delivery that was watched. `monitor_awake.py` compares the monitor's own log lines with the number of running deliveries. In all three runs it also ended contract D 2 to 4 seconds after its end date, and not before.
- **0.12.4:** yes. This release writes no line when it looks, so `watch_database.py` read the time stamps in the provider's data base from outside (`monitor-stamps-0.12.4.tsv`). They show at least 40 looks at contract C, and at least 12 looks at contract D after its end date had passed. Both kept running.

## The official examples

The contracts of the five official examples come from a guidance that is protected by copyright. So their full log and their console log stay in `private/`, which git ignores. The shared log keeps what happened to them, without the text of their clauses.

## How to repeat the tables

```
python3 compare.py 0.13.0 results/clause-lifecycle-0.13.0.tsv
python3 compare.py 0.12.4 results/clause-lifecycle-0.12.4.tsv
python3 what_each_side_was_told.py results/clause-lifecycle-0.13.0.tsv A B C D
python3 same_announcements.py 0.13.0 results/clause-lifecycle-0.13.0.tsv
gunzip -k results/console/0.13.0-*.gz && python3 monitor_awake.py results/clause-lifecycle-0.13.0.tsv results/console/0.13.0-*.log
```
