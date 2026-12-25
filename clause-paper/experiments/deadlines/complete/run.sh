#!/usr/bin/env bash
# One run on two complete connectors, for both releases side by side. About 4 minutes. Usage: ./run.sh <name of the run>
# Needs the released source code of the connector and the set-up that ../../complete-connectors/README.md describes, and gcc.
# The clock is set for the test program only (TEST_CLOCK_ONLY). Every other program on the computer keeps the real time.
H=$(cd "$(dirname "$0")" && pwd); W=${WORK:-/home/aditya/clause-external}; name=$1; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
gcc -Wall -shared -fPIC -O2 -o "$T/set-clock.so" "$H/set-clock.c" -ldl || exit 2
for v in 0.12.4 0.13.0; do
  P=$W/tractusx-edc-$v/edc-tests/e2e/policy-tests; S=$H; [ $v = 0.12.4 ] && S=$H/for-0.12.4
  cp "$S/ThirtyDaysTest.java" "$P/src/test/java/org/eclipse/tractusx/edc/tests/policy/" && cp "$H/thirty-days.json" "$P/src/test/resources/" || exit 2
  python3 -c "import struct, sys, time, calendar; open(sys.argv[1], 'wb').write(struct.pack('<q', calendar.timegm((2027, 3, 15, 16, 40, 0)) - int(time.time())))" "$T/clock-$v"     # the connectors start at 16:40 on 15 March 2027
  ( cd "$W" && LD_PRELOAD="$T/set-clock.so" TEST_CLOCK_FILE="$T/clock-$v" TEST_CLOCK_ONLY=GradleWorkerMain bash run.sh tractusx-edc-$v "$v-thirty-days-$name" "*ThirtyDaysTest" ) &
done; wait
for v in 0.12.4 0.13.0; do cp "$W/tractusx-edc-$v/edc-tests/e2e/policy-tests/build/thirty-days.tsv" "$H/results/thirty-days-$v.tsv"; gzip -9 -n -c "$W/console/$v-thirty-days-$name.log" > "$H/results/console/$v-$name.log.gz"; done
