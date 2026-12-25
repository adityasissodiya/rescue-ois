#!/usr/bin/env bash
# Repeats every check of this folder in a few seconds. Needs a JDK 17 or newer and Python 3.9 or newer. No connector is started, nothing leaves the computer.
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); E=../engine-only
for v in 0.13.0 0.12.4; do ( mkdir "$T/$v" && javac -nowarn -cp "$E/engine-$v.jar" -d "$T/$v" ExpiryProbe.java SamePreview.java 2> /dev/null \
  && java -cp "$T/$v:$E/engine-$v.jar" ExpiryProbe 2> /dev/null > "results/limits-of-the-sketch-$v.txt" && java -cp "$T/$v:$E/engine-$v.jar" SamePreview 2> /dev/null > "$T/preview-$v.txt" ) & done; wait
python3 compare_previews.py "$T/preview-0.12.4.txt" "$T/preview-0.13.0.txt" > results/same-preview.txt; python3 who_answers.py > results/who-answers.txt; python3 same_names_other_checks.py > results/same-names-other-checks.txt
cat results/same-preview.txt; echo; cat results/same-names-other-checks.txt; echo; cat results/who-answers.txt; echo; grep -v "^$" results/limits-of-the-sketch-0.13.0.txt; rm -r "$T"
