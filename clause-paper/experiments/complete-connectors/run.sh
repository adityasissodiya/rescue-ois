#!/usr/bin/env bash
# run.sh <clone> <name for the logs> <test filter> [<test filter> ...]
# One call of the project's own test command, exactly as in complete-connectors/README.md. Keeps the console output and the report.
. /home/aditya/clause-external/env.sh
clone=$1; name=$2; shift 2; filters=(); for t in "$@"; do filters+=(--tests "$t"); done
cd "/home/aditya/clause-external/$clone" || exit 2
echo "$(date -u +%FT%TZ) start  $name"
./gradlew --console=plain -p edc-tests/e2e/policy-tests test --rerun -DincludeTags="EndToEndTest" -PverboseTest=true --no-build-cache "${filters[@]}" > "../console/$name.log" 2>&1
code=$?
mkdir -p "../reports/$name" && cp edc-tests/e2e/policy-tests/build/test-results/test/*.xml "../reports/$name/" 2>/dev/null
echo "$(date -u +%FT%TZ) end    $name, exit code $code: $(grep -hoE '<testsuite name="[^"]*" tests="[0-9]+" skipped="[0-9]+" failures="[0-9]+" errors="[0-9]+"' "../reports/$name/"*.xml | sed 's/<testsuite name="org.eclipse.tractusx.edc.tests.policy.//; s/"//g' | tr '\n' ' ')"
exit $code
