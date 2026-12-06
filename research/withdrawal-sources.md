# Sources for the assignment-withdrawal draft

Read on 2026-12-06 with AI assistance (Claude). This record says what each source was
used for, how much of it was read, and which statements in the draft depend on it.
Quotes are short and verbatim. The claim ledger is `withdrawal-claims.csv`.

## Used

### Pilemalm, Follin and Prytz (2025): the published observation

*Digitalized co-production of emergency response: ICT-enabled dispatch and coordination
of volunteers at the emergency site.* Journal of Humanitarian Logistics and Supply Chain
Management 15(1):34–47, doi:10.1108/JHLSCM-03-2024-0031 (online 29 Nov 2024; metadata
checked on Crossref). Open access, CC BY 4.0. **Read in full** (full text through the
Consensus connector, both parts).

Study design: case study inspired by action research, condensing about five years of
earlier work; data gathered in 2023: ten interviews with volunteers, participant
observation at two workshops (25–30 participants each) and two volunteer-network
meetings, and document analysis (Table 1). Limitation stated by the authors: data from
different stakeholders were collected on different occasions; volunteers were not mixed
with rescue-service representatives.

What the draft uses, with whose voice it is:

| Statement | Voice | Where in the article |
| --- | --- | --- |
| "several of the volunteers claimed that they do not receive updated information or withdrawal of an alert that has already been sent out" | volunteers (reported by the authors) | Requirements: dispatch coordination |
| "They think this might be because the existing withdrawal function is not sufficiently distinct in the app." | volunteers | same |
| "Currently, it is provided as an update in text, not with a noise or signal. This makes it easy to miss." | not separable (volunteers or authors); the draft says "the paper notes" | same |
| "When speaking to the rescue service personnel at the volunteers meeting, the problem rather seems to be that, again, they cannot access the API, and hence, the withdrawal function. Meanwhile, it is they who are supposed to alert and withdraw resources." | authors' interpretation of conversations; not a direct report by the personnel | same |
| "A functioning withdrawal function is therefore a central requirement." | authors | same |
| Table 3, priority 1: "Functionality to withdraw resources, e.g. if the situation turns into something dangerous must be accessed by the recue services and more distinct to the volunteers" | requested functionality | Table 3 |
| Receipt (accept) functionality exists but "cannot be accessed by the rescue services' own alarm operators" | authors, with a volunteer quote | Requirements: dispatch coordination |
| Rescue services "should ... be able to withdraw the volunteers if an incident escalate so the volunteers are exposed to potential danger" | authors' description of the intended function | Current app solution |
| Design proposal: a withdrawn alert is "accompanied by a distinct signal" | authors' proposal | Initial design proposal |
| Too many volunteers "on occasion" blocked the way for professional resources | volunteers' report and authors | Requirements: geofencing |
| Use case with two volunteers at one fire | authors' illustrative scenario | Use-case scenario |
| About 30 of about 300 rescue services, about 500 volunteers | authors | Study context |

Not in the article: any attribution of missed withdrawals to network faults, coverage or
message loss. The SMS alerts sent "causing some delay" are attributed by a volunteer to
distrust of the app, not to the network.

### OASIS EDXL Resource Messaging 1.0: existing message meanings

*Emergency Data Exchange Language Resource Messaging (EDXL-RM) 1.0*, OASIS Standard
incorporating Approved Errata, 22 December 2009 (174 pages). PDF from
`https://docs.oasis-open.org/emergency/edxl-rm/v1.0/EDXL-RM-SPEC-V1.0.pdf`, text
extracted locally. **Read**: abstract, Sec. 3.3 and Table 1 (message types), Sec. 3.11
to 3.13 and 3.16 to 3.17 (overviews and rules), element definitions of ResponseType,
PrecedingMessageID and DeploymentStatus. Not read: the rest.

* Sec. 3.3 (pp. 18–19): "the acknowledgement of an RM message is handled by the
  distribution mechanism"; "An acknowledgement is intended to inform the sender that the
  RM message has been received."
* 16 message types between Resource Consumers and Resource Suppliers (Table 1).
* ReleaseResource (Sec. 3.11.1): used "by authorities at the incident to “release”
  (demobilize) a resource back to its original point of assignment or to another
  location / assignment."
* ResponseToRequestReturn (Table 1): "indicating whether the resource may be released,
  with relevant time-line information."
* RequestResourceDeploymentStatus (Sec. 3.16.1): "e.g., to check the status of the
  resource after a “ReleaseResource” message".
* PrecedingMessageID: "identifies the message that immediately preceded the current
  message in the message sequence" (required in responses).
* DeploymentStatus: "Any value from a discrete managed list, used to specify the general
  state of a resource if known."
* ResponseType values: Accept, Decline, Provisional.

Scope: messages between organisations' information systems; "may be used over any data
transmission system". The parts read give no rule for when a release has taken effect.

### ROS 2 design article "Actions": software precedent

G. Biggs, J. Perron, S. Loretz, *Actions*, ROS 2 Design (written 2019-03, last modified
2020-05), `https://design.ros2.org/articles/actions.html`. **Read in full** (through a
fetch agent; quotes under 125 characters).

* CANCELING: the client requested cancellation and the server accepted the request.
* "Whether or not a goal transitions to the CANCELED state is indicated by the status
  topic and the result service."
* The cancel response lists goals that moved to CANCELING; codes include REJECTED.

### SRDS 2026 call for papers: venue orientation only

`https://srds-conference.org/index.php/call-for-papers/` (45th SRDS, Rome, 22–24 Sept
2026). Research papers, practical experience reports and tool papers; at most 10 pages
excluding references; optional clearly marked appendix; IEEE two-column; double-blind.
Criteria include "the quality and completeness of the substantiation of the paper's
claims, whether formal, analytical or experimental." **No SRDS 2027 call was found** on
the site or by web search on 2026-12-06; 2027 requirements are unverified.

### Classic references (metadata checked on Crossref where a DOI is given)

* Gray 1978, *Notes on data base operating systems* (LNCS 60): the generals problem.
* Halpern and Moses 1990, JACM 37(3):549–587, doi:10.1145/79147.79161: knowledge and
  coordinated attack.
* Saltzer, Reed and Clark 1984, ACM TOCS 2(4):277–288, doi:10.1145/357401.357402:
  end-to-end arguments.
* Gray and Cheriton 1989 (leases): already in `paper/refs.bib`.

## Not used

* **Australia's National Search and Rescue Manual, Appendix C** (February 2026
  appendices, AMSA). The server refused the fetch (HTTP 403) and the retry was not
  allowed, so the draft makes **no claim** about how outstanding tasks are listed in a
  handover message. The paragraph on a change of coordinator is stated as a modelling
  assumption and a question for practice. To use the source, open the PDF in a browser
  and check the worked transfer message on its page 17.
* No secondary summaries were used: every statement above comes from the primary
  sources listed.
