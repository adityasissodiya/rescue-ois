"""Compares the complete previews that SamePreview.java prints for both releases. Usage: python3 deadline_examples.py <file for 0.12.4> <file for 0.13.0>"""
import re, sys
def parts(f): t = re.sub(r"\$\$Lambda/0x[0-9a-f]+(@[0-9a-f]+)?", "$$Lambda", open(f).read()); return dict(re.findall(r"##### (.*?)\n(.*?)(?=##### |\Z)", t, re.S))   # the memory address of a helper object of ours changes with every run
a, b = parts(sys.argv[1]), parts(sys.argv[2]); assert list(a) == list(b) and len(a) == 12
print("The complete preview of a contract with one deadline, release 0.12.4 against 0.13.0 (engine alone)\n")
for k in a: print(f"{k.split(' @ ')[0]:33}{k.split(' @ ')[1]:22}" + (f"the same, all {len(a[k].splitlines())} lines" if a[k] == b[k] else "different"))
