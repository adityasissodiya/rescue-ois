# Two complete connectors: how to run it

`ClauseLifecycleEndToEndTest.java` goes into the test folder of the connector's own project and uses the project's own set-up: two connectors in one process, a PostgreSQL data base in Docker, and simulated certificates. It writes down every change on both sides. It does not know what should happen.

**State: it has run.** On 25 December 2026, the test ran on both releases: two instances of the unchanged connector in one process, on one computer, exchanging real messages, with test certificates. It was not a deployment in real use. `results/how-it-was-run.md` says which contracts ran, how often, with which versions, and what was changed. The logs are next to it.

> *Earlier note, written before that run and kept as a record. It no longer holds:* Compiled here against the released sources of both releases, with small stand-ins for the project's test helpers. Its logic ran in a rehearsal in which the messages were simulated. It has never run against real connectors. Expect one or two small repairs. Change the test class or its set-up if you must, but never the connector, and write down every change.

The rest of this file is the plan from before the run. It still says how to repeat it. **To count the results again, you need no connector:** `python3 compare.py 0.13.0 results/clause-lifecycle-0.13.0.tsv` and the same with `0.12.4` read the stored logs.

## You need

- Java 21, Docker (running), several GB of free disk space, the internet
- A folder whose path has **no space and no colon**. The project's test tool splits paths there. On Windows, work inside WSL 2
- No other heavy program: a connector that needs more than 30 seconds to start counts as failed

## Release 0.13.0

```
mkdir -p external && cd external
git clone --depth 1 --branch 0.13.0 https://github.com/eclipse-tractusx/tractusx-edc tractusx-edc-0.13.0
git -C tractusx-edc-0.13.0 rev-parse --short=8 HEAD          # must be 964d33d7

T=$PWD/tractusx-edc-0.13.0/edc-tests/e2e/policy-tests/src/test
cp <this folder>/ClauseLifecycleEndToEndTest.java $T/java/org/eclipse/tractusx/edc/tests/policy/
mkdir -p $T/resources && cp <this folder>/clause-contracts.json $T/resources/

cd tractusx-edc-0.13.0
./gradlew compileJava compileTestJava                          # the first time this can take 10 minutes or more
```

**First the project's own test.** It must pass. If it does not, the set-up is the problem, not our contracts.

```
./gradlew -p edc-tests/e2e/policy-tests test --rerun -DincludeTags="EndToEndTest" -PverboseTest=true --no-build-cache --tests "*PolicyMonitorEndToEndTest"
```

**Then the four contracts** (about 4 minutes), and every other clause (about 12 minutes):

```
./gradlew -p edc-tests/e2e/policy-tests test --rerun -DincludeTags="EndToEndTest" -PverboseTest=true --no-build-cache --tests "*ClauseLifecycleEndToEndTest.fourContracts" 2>&1 | tee four.log
./gradlew -p edc-tests/e2e/policy-tests test --rerun -DincludeTags="EndToEndTest" -PverboseTest=true --no-build-cache --tests "*ClauseLifecycleEndToEndTest.everyClause" 2>&1 | tee every.log
```

`--rerun` matters: without it, Gradle skips a test that it has already run. If `--tests` with a method name finds nothing, use `--tests "*ClauseLifecycleEndToEndTest"`. It runs everything.

**The five official examples.** Make the file first with `engine-only/official_examples.py`, copy `engine-only/private/official-examples.json` into `$T/resources/`, and run the method `officialExamples` in the same way. Without the file this method is skipped.

The log is `edc-tests/e2e/policy-tests/build/clause-lifecycle.tsv`. Every run adds lines to it. Copy it to `results/clause-lifecycle-0.13.0.tsv` here and compare:

```
python3 compare.py 0.13.0 results/clause-lifecycle-0.13.0.tsv
```

## Was the monitor awake?

Look for `watchdog completed` in the output. It says how many deliveries the monitor looked at. The project's set-up lets it look every 5 seconds. In real use the default is once an hour.

## Release 0.12.4

The same steps with the tag `0.12.4` (b2953822) and only the four contracts. Two places in the test class change, because the older helper has another form:

```
.protocol(DSP_2025, DSP_2025_PATH)      becomes      .protocol(DSP_2025).protocolVersionPath(DSP_2025_PATH)
```

This release has no "every 5 seconds": its monitor looks all the time. Its own test uses another kind of end date, so D has no positive control here. Say so. The project's own `PolicyMonitorEndToEndTest` shows that the monitor works.

## Repeat

Run the four contracts three times on 0.13.0. All runs go into the same log, and `compare.py` shows if they differ.

## What to keep

The logs, the console output, the exact commits, the version of Java and Docker, the operating system, and every change to the test class.
