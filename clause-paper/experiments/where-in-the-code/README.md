# Where to check the statements about code and manuals

`places.csv` names the file and the line for each statement of the paper about the released code and manuals. `find_lines.py` looks them up again in the public sources; its first lines say which tags are needed.

The rows from "The developers call the connector the reference implementation" on were added for the revised text. Three statements were added on 27 December 2026 and twelve on 28 December 2026; `find_lines.py` marks the last twelve. A few older rows support statements that the paper no longer makes.

Other places:

| Statement | Where |
|---|---|
| What each function for a deadline looks at | `../deadlines/four-entries.csv`, column `source` |
| What the manuals and release notes say about the four deadlines | `../deadlines/documents.csv`, column `source` |
| Which functions the code calls placeholders | `../complete-connectors/results/placeholders-*.csv` |
| What the developers' own tests expect | `../makers-own-tests/what-the-makers-test.txt` |
| For which clause types the standard demands a check | CX-0152, section "Validation mechanism of constraints" (protected text, so only named here) |
