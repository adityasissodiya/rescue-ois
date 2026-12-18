# AAS minimum prototype and experiment

For the conference paper, use one authorized replacement during a data outage. First measure historical recovery against S1. Then hold the recovered evidence fixed to show what authority verification adds to an ordinary offline log. Use a bounded fallback exercise to test whether independently confirmed unavailability activates a pre-authorized grant while the same link outage alone leaves command unchanged. Throughout, preserve the current assignment when historical entries are replayed.

## ECSA 2027 Research Track

Target the full paper at ECSA 2027 in Porto. The mandatory abstract is due **12 March 2027** and the paper **19 March 2027**, both at **23:59:59 AoE**. The official call gives a provisional budget of **16 LNCS pages** including figures and tables, plus **2 pages total** for Data Availability, acknowledgments, and references. Check the final publisher limit before submission. The shortened full-paper build is the submission base. Keep the three comparisons in the paper and use the space freed by shortening the draft for the new results. The editorial build retains expanded supporting tables and shows the tracked prose reductions.

Frame the paper around an architectural decision: **separate command authority, current write permission, and historical recovery**. Each experiment should evaluate a consequence of that separation.

| Architectural question | Comparison | Evidence to report |
| --- | --- | --- |
| Can the core account for the outgoing backlog while fencing current writes? | S1 versus appointment plus historical recovery | Completeness, recovery time, retry consistency, and preservation of B's live assignment |
| What does the verifier establish from the same evidence? | Offline log versus verifier on the identical recovered fixture | Verdicts on valid, superseded, and unresolved records, with reasons and misclassifications |
| What triggers a pre-authorized change of command? | Same outage with and without authenticated confirmation | Activation, false activation, and time to verification |

[Official ECSA 2027 Research Track call](https://conf.researchr.org/track/ecsa-2027/ecsa-2027-research-track)

## Prototype

1. **Fix one handover scenario.** Use P-A from the paper. A's vehicle loses its data path, while the regional core and the replacement commander B can receive an explicit appointment from officer C. Use one decision type, such as a vehicle assignment. In a short walkthrough with a municipal rescue service, confirm who may appoint B, when the appointment takes effect, and what evidence exists for offline orders. For the experiment, assume A's local journal survives and becomes reachable again.

2. **Add the minimum authority data.** Use three authenticated test identities. Record a signed appointment that identifies the incident, A's superseded grant, B's replacement grant, and the effective time. Give each decision a stable event ID across epochs and retain its author, grant, and issuance-time evidence. Use an explicit time interval for uncertain issuance. Keep timestamps used for scoring separate from the evidence available to the verifier.

3. **Add historical recovery to the existing prototype.** Reuse the journal, outbox, replay, and current-write fence. When A reconnects, send its durable backlog through a separate historical intake. Verify and preserve each record with its evidence, acknowledge it only after durable storage, and make retries idempotent by stable event ID. The historical intake must have no path to change the current assignment. The normal write path continues to reject stale epochs.

4. **Expose three authority verdicts.** Under an authenticated grant, an issuance interval wholly within A's tenure is **valid at issuance**. An interval wholly after confirmed supersession is **superseded at issuance**. Missing evidence or an interval overlapping the effective boundary is **unresolved**. A journal query or structured export is sufficient for the experiment.

## Conference experiment

5. **Compare historical recovery with S1.** Script one trace and run it against both systems. Use the same outage, effective transition time, and decision sequence for the existing S1 promotion baseline and the S3 appointment-and-recovery extension. In both runs, let B set a later active assignment. Record which decisions were durably stored at A before reconnection.

   | Entry recorded at A | Evidence available on recovery | Expected outcome in the extension |
   | --- | --- | --- |
   | X | Issued during the outage, before the appointment takes effect | Recovered and marked valid at issuance |
   | Z | Issued under A's grant after supersession | Preserved and marked superseded at issuance |
   | U | Issuance interval overlaps the effective boundary | Preserved and marked unresolved for review |

6. **Reconnect A and test one retry failure.** Compare A's durable backlog with the records accessible at the core in each run. In a second run of the extension, cut the recovery link after storage and before acknowledgement, then replay the same entries. Verify that there is one durable record per event ID, the verdicts remain correct, stale current writes are fenced, and B's active assignment is unchanged.

7. **Compare authority verification on identical recovered input.** Export one versioned fixture with X, Z, and U, their authors and grants, the signed appointment, and the same issuance-time evidence in both conditions. Use a read-only table or structured export as the offline-log comparator. Pair it with the verbal or recorded handover evidence represented in the fixture, using the same evidence in the verifier condition. The comparator exposes the records and appointment for manual interpretation. The verifier adds a verdict, its supporting evidence, and a review flag for U. Archive the scoring trace separately so neither condition sees hidden ground truth. Verify that both views read the same fixture and check the recorded verdicts against the expected outcomes above.

8. **Test conditional fallback with one control.** Reuse the same deployment, outage, authority verifier, and historical recovery path. Configure a pre-authorized grant for B and specify which independent evidence source may confirm A's unavailability and when the grant takes effect. Confirm those details with the rescue service, or describe the rule as exercise-specific if operational use is unverified. In the first run, supply an authenticated confirmation while A's link is down. In the control, use the same outage while A remains in command, and supply no qualifying confirmation. Expect the grant to activate in the first run and no transfer in the control. Persist the activation, effective boundary, and evidence in the same authority history used for recovery. Check that the verifier uses the applicable grant for recovered decisions, and record activation, any false activation, and time from qualifying evidence receipt to verification at B's edge.

9. **Report the three comparisons separately.** For the S1 comparison, report run counts, durable backlog entries recovered at the core, recovery time, retry outcomes, and whether B's assignment stayed intact. For the equal-input comparison, report per-record verdicts and grounds, false classifications, and unresolved entries flagged for review. Describe what each view provides on the same inputs. For fallback, report the outcomes with and without confirmation, the authority assigned to recovered records, and time from evidence receipt to verification where activation occurred. A claim about less review effort or fewer human errors would require a separate manual reconciliation study.

The conference scope ends after the explicit-appointment comparisons and the two fallback cases. Mesh-only operation and formal verification of recovery under partition are follow-on work.

## Internal milestones and submission

10. **By 19 February 2027, freeze the protocol and scenario.** Confirm the practitioner workflow, the authority evidence, the precise fallback trigger, and the pass criteria. Implement and smoke-test historical recovery first. Log decisions about timing uncertainty and assumptions in the experiment README.

11. **By 5 March, complete the experiment runs and prepare the replication package.** Include the implementation revision, configuration, commands, outage and retry traces, shared fixture, scoring trace, raw logs, analysis scripts, and expected outputs. Include the detailed S1 protocol and supporting Raft, CRDT, and replication checks retained in the extended TeX build where they help reproduce the setup. Anonymize the package for review and record restrictions on field data or code.

12. **By 10 March, review the architectural argument and freeze the abstract.** Replace the planned-evaluation placeholders with the methods and observed results. Explain the alternatives and trade-offs, what each comparison controls, how the results support the claims, and where the evaluation generalizes. Register the abstract by **12 March**.

13. **By 17 March, complete the submission preflight.** Build the manuscript in Springer LNCS with `\AASextendedtrue`, `\AASfinaltrue`, `\AASshownotesfalse`, `\AASanonymoustrue`, and `\AASbluebibfalse`. Check the 16-page body and the separate two-page allowance for Data Availability, acknowledgments, and references. Reserve space in the body for the new evidence. If further cuts are needed, shorten protocol detail and keep the three comparisons, the S1 observations needed to interpret them, and the evaluation limits. Check the PDF, including metadata, and the artifact for identifying information. Put **Data Availability** immediately after the final paper section, provide an anonymized artifact URL and explain any restrictions. Confirm the AI acknowledgment with the authors. Submit by **19 March**.

[Official ECSA 2027 publication ethics and AI policy](https://conf.researchr.org/track/ecsa-2027/ecsa-2027-publication-ethics-and-ai-policy)
