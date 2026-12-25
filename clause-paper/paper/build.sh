#!/usr/bin/env bash
# Builds main.pdf from a clean temporary folder, so that old files cannot hide a mistake. Usage: ./build.sh
cd "$(dirname "$0")" || exit 2; T=$(mktemp -d); trap 'rm -r "$T"' EXIT; cp main.tex references.bib "$T/"
( cd "$T" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex > build.log 2>&1 ) || { grep -n -A4 "^!" "$T/build.log" | head -30; exit 1; }
cp "$T/main.pdf" main.pdf; pdfinfo main.pdf | grep Pages
grep -n "Overfull\|undefined\|multiply defined\|Citation.*undefined\|LaTeX Warning" "$T/main.log" | sort | uniq -c | head -20; grep -n "Warning\|error" "$T/main.blg" | head; exit 0
