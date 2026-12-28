#!/usr/bin/env bash
# Builds the figures and main.pdf from a clean temporary folder, so that old files cannot hide a mistake. Usage: ./build.sh
cd "$(dirname "$0")" || exit 2; T=$(mktemp -d); trap 'rm -r "$T"' EXIT; mkdir "$T/figures"; cp main.tex references.bib "$T/"; cp figures/*.tex figures/*.sty "$T/figures/"
for f in "$T"/figures/*.tex; do
  ( cd "$T/figures" && pdflatex -interaction=nonstopmode -halt-on-error "$(basename "$f")" > "$f.txt" 2>&1 ) || { grep -n -A4 "^!" "$f.txt" | head -30; exit 1; }
  grep -n "Overfull\|Warning" "$f.txt"
done
( cd "$T" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex > build.log 2>&1 ) || { grep -n -A4 "^!" "$T/build.log" | head -30; exit 1; }
cp "$T"/figures/*.pdf figures/; cp "$T/main.pdf" main.pdf; pdfinfo main.pdf | grep Pages
grep -n "Overfull\|undefined\|multiply defined\|Citation.*undefined\|LaTeX Warning" "$T/main.log" | sort | uniq -c | head -20; grep -n "Warning\|error" "$T/main.blg" | head; exit 0
