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
