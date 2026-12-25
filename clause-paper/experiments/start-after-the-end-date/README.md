# Start after the end date

**Question.** Two companies sign a contract that ends at a certain time. This time passes. Only then does the partner ask for the data. Does the delivery start? And could the provider's connector have told them before the signature?

**Why.** A reviewer proposed this case as the first example of the paper. Until now it was known only from the policy engine alone. In the runs with complete connectors, the end date always passed while a delivery was already running.

**Set-up.** The same as in `complete-connectors/`: two complete connectors in one process, once with release 0.12.4 and once with release 0.13.0, both unchanged. Both releases get exactly the same three contracts, with the same end date:

| Contract | Text |
|---|---|
| `use-until-END` | the partner may use the data until END |
| `delivery-until-END` | the provider delivers until END. The partner may use the data until 2036 |
| `control-2036` | the partner may use the data until 2036 |

All three are signed before END. The test waits until three seconds after END, and then asks for the data, one contract after the other. The control shows that the waiting itself does no harm. Before the signature, the provider asks its own connector for the complete preview of each contract, over the normal management interface.

**Predictions** (`predicted.csv`), fixed and committed before the first run. They come from the answers of the engine alone. A result that differs is reported, and nothing is changed to make it fit.

| Contract | 0.12.4 | 0.13.0 | Preview for the start |
|---|---|---|---|
| `use-until-END` | starts, keeps running | never starts | the same text in both releases |
| `delivery-until-END` | starts, keeps running | never starts | the same text in both releases |
| `control-2036` | starts, keeps running | starts, keeps running | the same text in both releases |

**Fair play.** The newer release does the right thing. The older one says in its source code that this check is a placeholder. The point is not that one release is bad. The point is that the preview of the start does not show the difference.

## Result

25 December 2026, 15:15 to 15:26 UTC, three pairs of runs. In each pair both releases got the same contracts with the same end date. `python3 compare.py` repeats the comparison from the logs, `results/observed.csv` has the details.

| Contract | 0.12.4 | 0.13.0 |
|---|---|---|
| `use-until-END` | starts and keeps running. The partner reads the data | never starts. The partner gets nothing |
| `delivery-until-END` | starts and keeps running. The partner reads the data | never starts. The partner gets nothing |
| `control-2036` | starts and keeps running. The partner reads the data | starts and keeps running. The partner reads the data |

**All six outcomes are as predicted, in all three pairs of runs.**

**The step "the partner reads the data" is newer.** In the first two pairs the test stopped at the state of the delivery. For the third pair the partner also asks for the data, with its own prediction (`predicted-reading.csv`, committed before that run). All six answers are as predicted. In release 0.13.0 no request for one of the two refused contracts reached the provider's data.

**One prediction was not right as it was written.** I predicted "the same text" for the preview of the start. The text differs in three points of form: the list of name spaces at the top, brackets around a list with a single entry, and the technical name of a helper, which is new after every start of the program. What the preview says about the clauses is the same: the same functions with the same values, no clause left out, no reason given. `results/previews.txt` shows text and content side by side. In the engine alone the text is the same word for word (`after-the-second-review/results/same-preview.txt`).

**For the other two moments the content of the previews differs too,** so the example holds for the start of a delivery, and only for that:

- *In the negotiation*, the older release names a function for the end date, and this function always says yes. The newer one openly leaves the end date out.
- *While the delivery runs* it is the other way round. The older release openly leaves the end date out, and the newer one names its function.

So a careful reader of the older preview can learn that the date does not count while a delivery runs. For the start, the same reader would expect a refusal that does not come.

**What the partner reads when the start is refused** (0.13.0): "Cannot process TransferRequestMessage because agreement not found or not valid". The message names neither the clause nor the date. The connector uses the same words if there is no such contract at all (EDC 0.17.0, `TransferProcessProtocolServiceImpl.java`, lines 264 and 276). The provider's own log has the same sentence and no more.

**Limits.** One connector in two releases, side by side. No running system was upgraded. Both connectors of a pair have the same release. The log of the program is in `results/console/`.
