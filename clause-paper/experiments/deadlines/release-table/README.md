# Would an ordinary table do as well?

*Question of the third review, 25 December 2026.* We read the source code of two releases and wrote down three things for each clause. Could we not simply have written a good table on how deadlines work, one for each release? If this table tells the outcome just as well, the paper has to say so.

**The table** (`release-table.csv`) holds the same knowledge as `../four-entries.csv`, but written as in a manual: when does the period end, and is this end kept at the start of a delivery and while it runs?

**Four readers**, with the same cases, the same answers of the engine and the same way to count as before:

| Reader | Prediction: right / wrong / silent | Why |
|---|---|---|
| has the table for the installed release | 16 / 0 / 0 | the same knowledge in another form |
| has the table for the other release | 0 / 16 / 0 | the two releases differ in every one of the 16 situations |
| has both tables, but does not know the installed release | 0 / 0 / 16 | the same reason |
| gets the three entries (facts, moment, effect) from the installed connector, without a release number | 16 / 0 / 0 | true by construction |

**The last two rows correct our own earlier reading.** We had written that the entry "which release" is needed like the three others. It is not a fact about the clause. It says for which software the description holds. Whoever gets the description from the installed connector can do without the number. Whoever gets it from anywhere else cannot.

The second reader also stands for a contract whose connector is updated after the signature. We compared two releases side by side and did not update a running connector.

Predictions are fixed and committed before the first run.

# Result

25 December 2026. All as predicted (`results.csv`). The complete connectors give the same counts wherever they can be compared.

| Reader | right | wrong | silent |
|---|---|---|---|
| has the table for the installed release | 16 | 0 | 0 |
| has the table for the other release | 0 | 16 | 0 |
| has both tables, but does not know the installed release | 0 | 0 | 16 |
| gets facts, moment and effect from the installed connector, without a release number | 16 | 0 | 0 |

**An ordinary table does as well as our entries, if it belongs to the installed release.** So the information counts, not our format. The table for the other release is wrong everywhere, and nothing warns its reader: for the start of a delivery, the preview is the same in both releases. That is the reason why the connector itself should hand out the description.

*Test of the test:* a table that counts a period as "N times 24 hours" was noticed (12 right, 4 wrong, exit code 1).
