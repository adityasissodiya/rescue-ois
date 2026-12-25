#!/usr/bin/env bash
# Asks both releases of the policy engine about all cases and compares the ways to foresee the answers. A few seconds.
# Needs a JDK 17 or newer and Python 3.9 or newer. No connector is started, nothing leaves the computer.
# ./run.sh           writes results/ again and compares with predicted.csv
# ./run.sh reversed  the test of the test: one check is turned around on purpose. This has to be noticed, so exit code 1 is right here
cd "$(dirname "$0")" || exit 2; T=$(mktemp -d); trap 'rm -r "$T"' EXIT; E=../engine-only; what=${1:-answers}
python3 -c "import csv; [print('\t'.join(r)) for r in list(csv.reader(open('cases.csv')))[1:]]" > "$T/cases.tsv"
ask() { java -cp "$T/$1:$E/engine-$1.jar" AskTheEngine "$2" "$T/cases.tsv" 2> "$T/$1-$2.err" || { cat "$T/$1-$2.err"; exit 2; }; }
for v in 0.12.4 0.13.0; do ( mkdir "$T/$v" && javac -nowarn -cp "$E/engine-$v.jar" -d "$T/$v" AskTheEngine.java 2> "$T/$v.err" || { cat "$T/$v.err"; exit 2; }
  mkdir -p "$T/results"; ask $v "$what" > "$T/results/answers-$v.tsv"; ask $v previews > "$T/results/previews-$v.tsv"; ask $v sketch > "$T/results/sketch-$v.tsv" ) & done; wait
[ "$what" = reversed ] || cp "$T/results/"*.tsv results/
python3 evaluate.py "$T/results" $([ "$what" = reversed ] && echo "$T/results" || echo results)
