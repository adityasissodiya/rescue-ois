# What does each new entry add to the preview of today?

25 December 2026, after the third review. It doubted that the entry "which release" is needed if one already knows what the software looks at and what follows. That is right. Looking again, we found the same kind of weakness in two other entries:

- **When?** The preview of today already says it. It is asked for one moment at a time, and it says for each clause whether a function is asked at this moment. For the deadlines it agrees with the source code in all 24 cases.
- **What effect?** In the first comparison (`../deadlines/`) our reader without this entry stayed silent everywhere, because we had told it to be very careful. A normal reader would follow the manual: a clause that cannot be evaluated counts as fulfilled. For deadlines this reader needs no entry on the effect. It needs one for other clauses.

So this comparison starts from the preview of today and adds one entry at a time, on two sets of results that we already had:

| Set | What it is |
|---|---|
| 16 deadline situations | 1008 answers of the engine, from `../deadlines/` |
| 36 contracts | what happened to them on two complete connectors, 32 with release 0.13.0 and 4 with release 0.12.4, from `../complete-connectors/`. They cover 25 of the 27 clause types |

**This looks back.** All results were known. The expected counts (`predicted.csv`) were still written down and committed before the script ran.
