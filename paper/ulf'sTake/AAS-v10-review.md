# Who was in command when the order was given?

**Review of Authority-Aligned Sequencing, v10**  ·  ECSA 2027 Research Track  ·  18 December 2026

> **Go only after changes. Aim for a short paper.** I found no incident that establishes the whole sequence on p. 2. Call it a hypothetical scenario built from documented problems. Pause the full-paper experiment until a service can show which decision the result would change.

## Where the example loses me

At step 3, officer C replaces commander A with B. A misses the message. That is plausible. What needs evidence is that **B’s appointment already ends A’s authority for this particular decision, before anyone reaches A**. A rule requiring acknowledgement could give the opposite answer for the very same signed records. The draft supplies a time without establishing what makes it effective.

A second objection may come even earlier in northern Sweden. In the [Gällivare fire, §§5.1–5.2](https://rib.msb.se/Filer/pdf/30795.pdf#page=18), the duty officer at the Luleå control centre initially held the formal role. A different officer directed work on site. If the vehicle goes offline, the authors must establish whose record has gone missing. Swapping the two vehicles in Figure 2 cannot answer that.

## The version worth testing

Use a relief handover during a long incident. The officers agree the change over radio or in person. One device is offline. By the time a recorder enters A’s earlier spoken instruction, B has already changed the assignment. The system needs to recover the earlier evidence, show the grounds for attribution and leave B’s board alone. A reviewer can then correct the account or request corroboration. Nobody needs to behave recklessly for that example to work.

At [Tångaskolan, pp. 20–21](https://rib.msb.se/Filer/pdf/27696.pdf#page=20), the control centre never learned when either of two command changes happened. The [Linköping investigation](https://rib.msb.se/Filer/pdf/30790.pdf#page=46) found wrong decision-maker and time fields. Neither report establishes the proposed digital workflow. Both give a service something concrete to challenge in a walkthrough.

> **Suggested research question.** When handover evidence and offline records arrive in different orders, how much of the decision history can be attributed reliably without changing live assignments, and what evidence makes the difference?

**Scope.** I read the 16-page PDF and working example first, formed an independent assessment, then checked the supplied source review, its 22 evidence pages and the experiment plan. I read the linked incident passages in the underlying reports. This is a targeted document review. I did not consult a rescue service or run the authors’ software. I ran a separate check of the interval rule.

---

## The ten assumptions

The judgments address operational realism. A proposed data format can be reasonable engineering even when its use in a service remains unverified. A is the outgoing commander, B the incoming commander and C the appointing officer.

| # | Assumption | Judgment | Reason |
| --- | --- | --- | --- |
| 1 | One designated commander | Fine | For one Swedish municipal operation, the [ELS handbook, pp. 119–120](https://rib.msb.se/filer/pdf/30557.pdf#page=119) allows one *räddningsledare* and several concurrent delegations. A single role holder does not monopolise every decision. |
| 2 | C can replace A | Fine | The rescue chief or an authorised delegate can designate a replacement. Establish C’s mandate and B’s eligibility. Seniority alone is inadequate. See [LSO, ch. 3 §§8a, 16](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2003778-om-skydd-mot-olyckor_sfs-2003-778/) and [ELS, p. 119](https://rib.msb.se/filer/pdf/30557.pdf#page=119). |
| 3 | B takes over before A learns | Needs support | Give a reason for relief, attempts to contact A, B’s location and a rule making the change effective despite missed notice. |
| 4 | Nobody can reach A | Wrong | Wrong as an inference or requirement. The PDF isolates a data node. It leaves voice open. A may miss one message and still reach nearby personnel by [Rakel direct mode](https://www.mcf.se/sv/amnesomraden/samhallsviktiga-kommunikationstjanster/rakel/tackning-och-teknik/tips-for-forstarkt-rakeltackning/) or in person. Total isolation would need separate evidence. |
| 5 | A continues ordering and logging | Needs support | [Lupp](https://www.mcf.se/sv/verktyg--tjanster/lupp/) supports offline field work. Establish who speaks, who types, what nearby crews hear and whether logging continues under load. S1 stops accepting when the lease expires. |
| 6 | Signed, precisely timed transfer | Needs support | A reasonable design choice. The [legislative explanation, pp. 30–31](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/proposition/en-effektivare-kommunal-raddningstjanst_h703176/html/) says a delegation may be conveyed orally but must be documented in writing. Signing, announcing, acknowledging and taking effect may occur at different times. |
| 7 | Person, grant and bounded issue time per decision | Needs support | [Lupp 7, p. 5](https://www.mcf.se/siteassets/dokument/verktyg-och-tjanster/rib/anvisningar/kom-i-gang-med-lupp7.0.pdf#page=5) identifies the person entering a note. A recorder may represent someone else. A signature on a later entry cannot bound the earlier speech without additional evidence. |
| 8 | Records survive and reach the core | Fine | Conditional on durable capture, eventual connectivity and working retry. S1 leaves the old batch on A after HTTP 409. This is a proposed recovery guarantee for surviving entries only. |
| 9 | A and B give one crew conflicting orders | Needs support | Plausible as two entries. To claim a crew conflict, specify who transmitted, received and acknowledged each instruction, in what order. A unit receiving both may relay the change. |
| 10 | B needs validity labels | Needs support | B needs current task and crew status. A report reviewer has a plausible attribution task. Show one action that changes when the label is added to the same evidence. |

**Scope the action first.** [MSBFS 2021:4, ch. 2 §§5–6, 10–11](https://www.mcf.se/siteassets/dokument/regler/forfattningar/msbfs-2021-4-foreskrifter-och-allmanna-rad-om-ledning-av-kommunal-raddningstjanst.pdf#page=4) distributes resource responsibilities. A hazard observation is useful whoever reports it. Select a service-confirmed reserved decision, such as a particular change to the incident objective. Treat observations and authorised sector work separately.

---

## Six cases the source check missed

These are partial matches, each with a different missing fact. The first three give a much better basis for a Swedish exercise than a generic loss of connectivity. Links open the investigation reports.

### Tångaskolan, Falkenberg  ·  25 September 2012

[Municipal evaluation, pp. 20–21](https://rib.msb.se/Filer/pdf/27696.pdf#page=20). An officer took command at the incumbent’s request. The outgoing officer became site manager. Command changed twice in all, yet HILL, the alarm and command centre, never learned when the changes happened. Several sector chiefs and many firefighters were unsure who led. Firefighters perceived different directions from different officers.

**Closest Swedish notification failure.** The missing knowledge was at HILL and among crews. The report does not show two incumbents issuing opposite orders to one unit. Importantly, the outgoing officer still had work to direct under a different role.

### Gällivare locomotive depot  ·  25–26 November 2022

[Investigation, §§5.1–5.2, 6.3 and 7.1](https://rib.msb.se/Filer/pdf/30795.pdf#page=18). At 13:40, a decision moved command from the duty officer in Luleå to Gällivare’s rescue chief to free capacity. It returned to the duty officer at 07:02 the next day. SOS staff were unsure who should handle radio traffic. Most phone calls between the commander and site lead went undocumented. They also understood an extra officer’s assignment differently. These are distinct problems. A precise change time cannot recover what was never written down.

### Rönnskärsverket, Skellefteå  ·  2023

[Evaluation, §§5.1–5.4](https://rib.msb.se/Filer/pdf/31122.pdf#page=32). Formal takeover took about three hours. Section 5.1 describes substantial practical direction from Skellefteå earlier, while §5.2 stresses the staff’s support remit. Relief personnel reported losing earlier information and partly starting over. Communications were judged satisfactory overall. This supports a real continuity cost. It does not prove unauthorised acts or a data outage.

### Three useful tests of the other assumptions

**[Renmarkstorget, Umeå, July 2023, §§4–4.3](https://rib.msb.se/Filer/pdf/30607.pdf#page=14).** A regional officer first became site lead, then also took the formal role in dialogue with the duty rescue chief. Documentation gaps emerged afterwards. Field command is possible. Its scope can change while the same person stays on site.

**[Linköping, November 2022, pp. 46–49 and recommendations 5–6](https://rib.msb.se/Filer/pdf/30790.pdf#page=46).** Investigators found incorrect start times and decision-makers in two incident reports. An end decision was radio-logged at 20:58:59. The later written rationale included subsequent actions. They distinguished record defects from operational error. This is direct evidence for an audit task, outside a succession scenario.

**[Maine apartment fire, March 2019, NIOSH F2019-02, timeline](https://www.cdc.gov/niosh/firefighters/programs/pdfs/face201902.pdf#page=8).** The initial captain’s Mayday went unacknowledged at 11:13. Engine 4’s officer assumed command at 11:14. The log lacked a time for Car 1’s assumption of command. This is a genuine missing boundary during distress, with no evidence of A continuing to issue offline orders.

---

## What the three cited incidents establish

The source check identifies the weak step. Its count of eight assumptions with some support mixes evidence for a tool feature, an institutional rule, a human behaviour and a user need. That count tells us little about how likely they are to occur together.

### Grenfell Tower, London  ·  14 June 2017

The [Phase 1 inquiry, vol. 4, §§28.60–28.64](https://assets.publishing.service.gov.uk/media/66d822e07a73423428aa2ee9/Grenfell_Tower_Inquiry_-_Phase_1_report_-_volume_4.pdf#page=111) places O’Loughlin’s assumption of command at about 01:56. Welch mistakenly believed he was relieving Loft, who had never held command. At about 02:03 a request to bring the total to 40 pumps went out, followed roughly 30 seconds later by a message naming Welch. A major incident was declared at about 02:06. O’Loughlin encountered Welch, clarified command and accepted the substance of the two decisions. A radio confirmation followed at 02:11. See [vol. 2, §§14.18–14.22 and 14.50–14.52](https://assets.publishing.service.gov.uk/media/66d822b97a73423428aa2ee8/Grenfell_Tower_Inquiry_-_Phase_1_report_-_volume_2.pdf#page=185).

The source check correctly rules out contradictory orders between the two officers. **It overstates what the conversation solved.** The inquiry reports that the Command Support System failed to start, depriving both command units of information. The senior ambulance officer apparently still did not know who commanded until around 02:23. See [vol. 4, §§28.95 and 30.73(a)](https://assets.publishing.service.gov.uk/media/66d822e07a73423428aa2ee9/Grenfell_Tower_Inquiry_-_Phase_1_report_-_volume_4.pdf). The inquiry does not attribute the parallel command to a data partition or describe a remote appointment.

### Ljusdal wildfires  ·  July 2018

[Investigation, pp. 19, 25–27, 43–45, 68 and 70](https://rib.msb.se/Filer/pdf/30058.pdf#page=25). On 18 July the inner staff made decisions when the field commander’s phone was busy. Staff travelled to Lassekrog. Robert Strid offered to take over and did so on 19 July. Saying there was no replacement is accurate only for the busy-phone episode. No evidence ties the later change to an unnotified incumbent. Coverage gaps, staff workload, incompatible access to logs and non-use of tools are distinct causes.

**The survey cannot measure demand.** I checked the chart images. [Figure 37, p. 78](https://rib.msb.se/Filer/pdf/30058.pdf#page=78) prints 12 + 47 + 5 + 2 + 43 = 109%. The report gives 149 participants overall, but gives no clear denominator for this item. Do not repair the chart by guessing. The item measures perceptions of a function’s authority. It does not measure disputes at transfer. [Figure 26, p. 74](https://rib.msb.se/Filer/pdf/30058.pdf#page=74) lists information channels. A briefing could itself rely on software.

### Västmanland wildfire  ·  2014

The [government inquiry, pp. 50–51, 94 and 116](https://www.regeringen.se/contentassets/ba8bf19ab7394bfeb2bc2a18b0751c54/rapport-fran-skogsbrandsutredningen#page=116) documents two initially separate operations, changes after six to eight hours and gaps in documentation. It criticises the failure to arrange joint command under the law then in force. Separate leaders do not establish that the overall arrangement was proper. The shifts motivate a relief scenario. No delayed digital backlog is documented.

**The field studies support narrower claims.** [Jones et al.](https://hcitang.org/papers/2020-hcio-jones-dt4wsar.pdf) observed management staff logging field radio messages. [Westman et al.](https://link.springer.com/article/10.1186/s13049-021-00910-5) describe information flow during mobilisation. [Zimbelman and Keefe](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0278645) measured forest mesh connectivity. Explain the engineering steps from those observations to restart survival on p. 3 and the chosen network settings on p. 11.

---

## Where the source check needs revision

### A rule for takeover without contact does exist

[Phoenix Regional MP 201.01, p. 10](https://www.phoenix.gov/content/dam/phoenix/firesite/documents/20101.pdf#page=10) and [Frisco Procedure 301, p. 9](https://www.friscofiresafetytown.com/DocumentCenter/View/863/Procedure-301-Incident-Mgmt-and-Command-Procedures-Issued-12-17-24-PDF#page=9) provide for a later arriving officer to assume and announce command after repeated unsuccessful radio attempts to locate or communicate with command, with a check on the missing crew. [California FIRESCOPE ICS 500, p. 14](https://firescope.caloes.ca.gov/ICS%20Documents/ICS%20500.pdf#page=14) gives a related rescue case. These are procedures, separate from the incident count. Phoenix also bars passing command to an officer off scene.

The source check found no such rule. These two procedures use nearly identical wording, so count them as one pattern. Neither shows C remotely replacing an active A who keeps logging. The source check also gives injury too much weight. Overload or escalation can justify relief.

### Normal transfers and exceptional transfers need different evidence

**Sweden.** [ELS, pp. 119–120 and 385](https://rib.msb.se/filer/pdf/30557.pdf#page=119) separates delegation from appointment and calls for planning for loss of communication between levels. [MSBFS, ch. 2 §§18–19](https://www.mcf.se/siteassets/dokument/regler/forfattningar/msbfs-2021-4-foreskrifter-och-allmanna-rad-om-ledning-av-kommunal-raddningstjanst.pdf#page=9) discusses redundancy. Independent action appears in advice under §19 on control locations. It supplies no succession trigger. A [Räddningstjänsten Väst instruction, §2.1](https://www.rvast.se/download/18.2255a5de18320ae0c851218/1662712502262/Ledningssystem%20RV%C3%A4st.pdf#page=2) required recording and notifying affected parties, SOS Alarm and fellow officers. Its stated validity ended in 2024. It illustrates one local practice.

**Elsewhere.** [London §§8.62–8.67](https://www.london-fire.gov.uk/media/x2bodlwx/pn0987-281024.pdf#page=83) combines required escalation above a threshold with a structured, communicated handover. The [2023 US Red Book, p. 255](https://www.nifc.gov/sites/default/files/redbook-files/Chapter11.pdf#page=19) concerns planned team transitions. They cannot establish a Swedish rule for digital cutover. [Katrina](https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-06-903/html/GAOREPORTS-GAO-06-903.htm) supports local initiative. [Abisko](https://shk.se/engelska/the-swedish-accident-investigation-authority/search-investigation/other-incidents/2025-04-04-avalanche-accident-in-connection-with-heliskiing-activities-near-abisko) concerns police-led mountain rescue. [PACE guidance](https://www.cisa.gov/sites/default/files/2024-10/2024_NCSWICPTE_Leveraging_PACE_Plan_Emergency_Comms_Ecosystems.pdf) supports independent backup channels. None establishes the draft’s transfer rule.

### Which smaller version survives?

| Version | Recommendation | What the change costs |
| --- | --- | --- |
| 1 · Norway | Keep as an optional exercise | [DSB §12 and guidance](https://www.dsb.no/brannsikkerhet/brannberedskap/regelverk-prosedyrer-og-veiledning/veiledning-til-brann--og-redningsvesenforskriften/) name the response leader and senior duty arrangements. Loss of one connection does not define unavailability, an independent witness, an exact boundary or continuing rival authority. |
| 2 · Grenfell | Use as a stress test | A mistaken assumption of command may lack a valid predecessor chain altogether. Disputed roles fall outside v10. The 02:11 announcement clarified an earlier assumption of command. |
| 3 · Ljusdal | Separate study | Test delegated powers and emergency discretion. Nobody needs to cross a succession boundary in the phone episode. |
| 4 · Relief and late log | Build on this | Allow the control room to receive handover evidence late too. Keep post-transfer A orders as an exceptional test only. If every issue time is certain, this may reduce to routine synchronisation. |

---

## What the labels actually buy

### A radio check can solve the live problem

Suppose a unit was sent north by A. B later records a move south. A reliable exchange can establish the current commander, the unit’s actual location, the last instruction it understood and whether it acted. If that exchange and the ordinary log answer the only questions anyone has, the extra verifier adds little. Waiting for reconnection would be a poor design for an urgent conflict.

The stronger user is the incident-report author or investigator. [Swedish guidance on reporting](https://www.mcf.se/sv/amnesomraden/skydd-mot-olyckor-och-farliga-amnen/stod-till-kommunal-raddningstjanst/statistik-och-larande-fran-olyckor/olycksutredning/) calls for correcting and resubmitting reports when an investigation finds errors or omissions. It also warns against pasting the SOS log into report text. This is a real workflow. Whether staff want automated labels remains open.

| Evidence about A’s grant | Proposed use by the reviewer | Limit on the inference |
| --- | --- | --- |
| X · In force | Include the attributable instruction in the reconstructed chronology. Check delivery separately. | An earlier valid order can already have been replaced. |
| Z · Superseded | Retain it and check for a different delegation, a late transcription or later confirmation. Document any subsequent decision separately. | No automatic cancellation, allegation of misconduct or inference that crews ignored it. |
| U · Unresolved | Identify the missing evidence, request the radio record or witness account and keep uncertainty visible if it never arrives. | Missing authority evidence cannot justify suppressing a hazard report. |

### When a timestamp is enough

Assume one authenticated, in-scope grant already active, one complete succession record and a rule giving B authority at the transfer instant. With reliable issue and effective times, a direct comparison is sufficient. If the issue could occur anywhere in **[d₀, d₁]** and the transfer anywhere in **[h₀, h₁]**, with all combinations possible, two comparisons suffice. I assign a tie to B explicitly. The draft should specify this convention.

| X · Before | Z · At or after | U · Ambiguous |
| --- | --- | --- |
| d₁ < h₀ | d₀ ≥ h₁ | All other pairs |

I enumerated every closed integer interval on ticks 0 through 4. Across 15 × 15 pairs, the endpoint rule always agreed with a separate check of all possible instants in each pair. Of 225 cases, there were 35 X, 70 Z and 120 U under this tie rule. These counts describe the constructed grid. They say nothing about field prevalence or the authors’ implementation.

> **A counterexample with perfect clocks.** At 14:00 command changes. A scribe enters A’s instruction at 14:00:20. A could have spoken at 13:59:50 or 14:00:10. The same row supports both histories, so the correct answer is U. A recording that establishes the utterance preceded an agreed handover can resolve it even if wall-clock intervals overlap. If the software defines signing as issuance, limit the claim to digital decisions.

---

## A field example to take to a service

This is a proposed exercise. It combines documented failure modes without claiming this sequence occurred. The service must confirm the reserved action and transfer rule. For this exercise, A holds the formal role at the scene, B arrives to relieve A, and C has the relevant appointment mandate at the control centre.

| Example time | What the people do | What the software can establish |
| --- | --- | --- |
| 13:59:30 | A loses backhaul and any mesh route to B. Local voice and Rakel to C still work. B can reach the core. | Record the last renewal and the evidence for clock bounds. The outage alone has no effect on the role. |
| 13:59:50 | A issues an incident-wide change of priority. A recorder hears it. | An independent observer knows the time for scoring. The verifier has no such knowledge yet. |
| 14:00:00 | C designates B for relief. A and B complete an acknowledged handover. The exercise makes completion decisive. | The core registers B. The old device may remain unaware. Keep the appointment, completion, notification and write permission distinct. |
| 14:00:20 | A recorder adds the earlier instruction to the disconnected log. B issues a later priority. | A recorder’s login authenticates the note at most. Record the claimed issuer and evidence separately. Flag U for review. |
| On return | The log arrives twice after a lost acknowledgement. A corroborating radio record arrives later. | Preserve one logical event and its evidence. Revise U to X only if the new evidence establishes order and scope. No replay changes B’s priority. |

The late note needs an evidence intake that remains usable after A stops commanding. The design on p. 4 requires each decision to be signed by its maker. Accommodating a scribe changes that contract. Keep a distinct record of an alleged instruction, link any later attestation and never silently convert a transcriber into the decision-maker. A post-transfer note by A in a new site role might be entirely legitimate. Keep a genuine Z for the missed-notice stress case.

### The baseline is stronger than the source check suggests

**Lupp.** The [product page](https://www.mcf.se/sv/verktyg--tjanster/lupp/), [installation guide, §11.1](https://www.mcf.se/siteassets/dokument/verktyg-och-tjanster/rib/anvisningar/installationsanvisningar_Lupp_avancerad.pdf#page=95) and [DRIVER+ report, pp. 71–72](https://www.driver-project.eu/wp-content/uploads/2018/02/DRIVER-_D934.18_D440.22-Experiment-43b-design-and-report.pdf#page=71) describe the same tool. Preconfigured replicas can continue independently. Joining two existing databases does not merge them. The guide also documents [one-way or stalled synchronisation](https://www.mcf.se/siteassets/dokument/verktyg-och-tjanster/rib/anvisningar/installationsanvisningar_Lupp_avancerad.pdf#page=110). The product description is evidence of capability. It supplies neither a reliability measurement nor this grant check.

**Resgrid IC.** Its [README](https://github.com/Resgrid/IC/blob/master/README.md) describes server role checks, transfer notifications, a timestamped history and offline replay. Notification does not prove receipt. Silence about this corner case cannot establish novelty. Compare with a functioning ordinary log, or state exactly which documented behaviours a proxy reproduces.

---

## What the architecture could contribute

**The labels alone are too thin a contribution.** A person may hold command while a device cannot write. A device may accept data after its user’s role has changed. A recovered record may be worth retaining even if it should never change the active board. The contribution could be a tested design that keeps these decisions separate as evidence arrives.

### How the three claims fare

**C1 · Authority and recovery.** Keep it, narrowed to what a specified rule and the available records support. A model that checks only A’s named grant cannot decide that A lacked every other power. Preserve the observed record, who attested it, the rule version and each later assessment. In a separate live path, require a fresh authorised action for any change of assignment.

**C2 · The trade-off on p. 5 needs repair.** As written, C can designate B without contacting A and B can wait to write. A alone keeps recording. All three literal properties could then hold. Also, in P-A, B can reach the core, so ‘one disconnected edge’ may count only A. Define acceptance identically at both edges, excluding tentative notes. Require immediate acceptance at B and exclusive acceptance across mutually isolated edges. A’s local observations can then be identical whether C acts or not. If A must still accept without replacement, it can also accept after replacement. This is a useful application of a familiar argument. Split S3 into acknowledged transfer and unilateral appointment. They have different overlap guarantees.

**C3 · Prototype.** The single-host S1 result demonstrates fencing and stranded entries. Vehicle promotion supplies no evidence about the appointing person. The 540 submissions test a different path. The TLA+ checks concern coordinated, lease-free handover. Raft and last-writer-wins have no input telling them who was appointed. Neither experiment tests an equally informed alternative.

### Prior work that raises the bar

| Neighbouring work | Implication for the paper |
| --- | --- |
| [Wobber et al., EuroSys 2010](https://www.microsoft.com/en-us/research/publication/policy-based-access-control-for-weakly-consistent-replication/) and [Jacob & Hartenstein, CODASPY 2025](https://publikationen.bibliothek.kit.edu/en/1000182337) | Weak replication with changing authorisation and distinct conditions for storing and executing actions already have substantial treatment. Explain what an external, possibly oral appointment changes. |
| [Garg, Jia & Datta, 2011](https://people.mpi-sws.org/~dg/papers/ccs11-policy.pdf) and [Basin et al.](https://arxiv.org/abs/1909.11593) | Incomplete audit logs and three-valued reasoning over out-of-order observations have precedents. Demonstrate how later evidence revises an assessment safely. |
| [Bitemporal history](https://martinfowler.com/articles/bitemporal-history.html) and [A. Garg’s December 2026 Internet-Draft](https://datatracker.ietf.org/doc/html/draft-garg-audit-authorization-in-force-02) | Separate effective time from recording time and from the evidence available to an actor. The latter is a payments analogy and work in progress, with no standards status. |
| [Naja et al.](https://openprovenance.susx.ac.uk/people/luc.moreau/bib/lm2010_bib.html) and [Hanssen](https://www.ntnu.no/ojs/index.php/nikt/article/download/6540/5825) | Emergency decision provenance in simulation and offline replication are relevant starting points. Neither citation is evidence that a Swedish crew needs X/Z/U. |

---

## What the experiments could establish

Keep the separate recovery test and hidden scoring timeline. A scripted test can reveal defects. It cannot demonstrate a benefit that follows just from enabling a feature in one arm.

| Planned comparison | Predetermined by the setup | What remains informative |
| --- | --- | --- |
| S1 against S3 plus historical intake | S1 has no route for the old backlog. Changing the appointment and the intake together also confounds them. | Count actual omissions, duplicate effects and time to durable recovery. Record S1 as unrecovered at the observation limit. It has no successful drain time. |
| Raw log against verifier | Only one view emits labels. A blank column tells us nothing about a human judgment. X, Z and U were chosen to exercise branches. | Test soundness against an independent oracle. A human benefit requires people interpreting the same evidence in both views. |
| Confirmation against no confirmation | Activation follows the configured trigger. One negative example supplies no false-activation rate. | Test stale, duplicated, mis-scoped, missing and out-of-order evidence. Measure processing delay separately from time to obtain evidence. Drop this arm unless a service owns the rule. |

### A comparison that can lose

**1. Give the baseline a fair chance.** Keep S1 as a regression check. Compare a recoverable append-only log with a separate current-state view and a simple interval query against the proposed design. Use the same signed evidence, permissions, durable acknowledgements, deduplication and failure schedule. If the query already meets every requirement at lower cost, report that. To isolate the value of separate intake, run the same verifier over one log with rules controlling updates to the live view.

**2. Vary what a real handover hides.** Include a late scribe, an unknown issue time, a surviving delegation, a retry after commit but before acknowledgement, restart, repeated sequence numbers across epochs, a concurrent B update and a second transfer. Vary the cut relative to lease expiry. In Figure 2, Z requires promotion and a subsequent A write before the remaining lease expires. The 90-second default has no field basis.

**3. Score evidence separately from truth.** Generate full timelines, then hide or degrade evidence. For small traces enumerate all histories consistent with the visible facts. A definitive verdict must hold in every such history. An empty set signals inconsistent evidence. Track false certainty, avoidable U, time to justified resolution, recovery coverage of surviving IDs, latency and stale effects on B’s board or outbound messages. Rebuild from the same evidence in every delivery order. Require one retained record per ID, identical final assessments and zero replay effects. Report unrecorded actions separately.

> **A test that can expose false certainty.** Show the same A record twice. In one run there is no replacement. In the other, an already effective appointment arrives late. Until the verifier can establish that the appointment history is complete through issuance, the same evidence fits both histories. An immediate X is unjustified even if the final result is correct.

---

## Where to spend the next week

> **First ask for a walkthrough, a redacted example and the rule used to judge it.** Include a person who has held the formal role, a site lead and someone who records or checks the incident report. A disagreement over the example is useful evidence about what the software cannot infer.

### Five questions for the rescue service

1. On a recent incident where command changed, who held the formal role, who led on site, and which one decision could only the role holder make at that point?

2. Who could replace that person, and what exact event would make the replacement effective if the outgoing officer did not acknowledge it?

3. In the last communication gap, which people could still reach one another by radio, phone, relay or in person, and what happened before anyone considered changing command?

4. Can you walk us through one redacted order and handover across the vehicle log, dispatch record and final report, including who spoke, who recorded it, what each time means and what arrived late?

5. With the same recovered entry marked in force, superseded or uncertain, which person would take a different action, and what would an ordinary radio check or timestamp comparison leave unresolved?

### Submission decision

**Short paper after revision.** Before the plan’s 19 February freeze, anchor the argument in acknowledged relief and delayed evidence. Give one worked counterexample to a naive implementation, a precise rule for uncertainty, a diagram separating human roles from devices and a credible evaluation plan. If no service is available, make the example explicitly hypothetical and restrict claims to the architectural design.

**Upgrade to full only with results.** Show an independently defensible workflow or narrow the claim to software properties. Implement the recovery contract and report a meaningful difference, cost or failure boundary against a capable alternative. Use the 5 March run milestone to decide. A rigorous negative finding can count. A comparison of review time or mistakes would additionally require a controlled study with reviewers.

**Stop the authority claim** if the service never uses such a distinction, or if routine recovery plus an interval query solves it with no further trade-off. Restore the original unnotified appointment as the main case only with a rule or trace showing effective replacement before notice, ongoing scoped acts by A, and a downstream consequence.

### ECSA 2027 checks

The [Research Track call and review criteria](https://conf.researchr.org/track/ecsa-2027/ecsa-2027-research-track) list **12 March 2027** for the mandatory abstract and **19 March** for the paper, both 23:59:59 AoE. The provisional limits are 16+2 and 8+2 LNCS pages. The extra pages cover Data Availability, acknowledgments and references. Full work needs evaluation. Short ideas need convincing motivation and a sound plan.

The data statement on p. 13 gives no package or reason. Supply an anonymised artifact link or justify restrictions and share the synthetic parts. Under the [AI policy](https://conf.researchr.org/track/ecsa-2027/ecsa-2027-publication-ethics-and-ai-policy), name each tool used for substantive work and describe its contribution, including any use of this review or the companion notes. Verify the sources manually.
