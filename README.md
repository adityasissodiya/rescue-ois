# Rescue OIS

A small prototype of how an ambulance's patient record reaches a hospital when the network
is not always there. The crew writes the record, the ambulance service's centre passes it
on, and hospital staff read the hospital's own copy.

This is research code. All data in it is made up. Nothing here is evidence about real
ambulances or patients.

```text
   ambulance                 ambulance service's centre                hospital

  edge-resp-1   ------->   edge-cmd   ------->   core   <-------   edge-hosp
  saves every              puts the              keeps             asks the core once a
  entry locally            entries in            every             second and keeps its
  first                    order                 record            own copy
```

## Run it

You need Docker with Compose, GNU Make, curl and Python 3.12.

```bash
make up            # start the centre, one ambulance and one hospital
make down          # stop them and delete the test data
make test          # lint and unit tests, without Docker
make test-docker   # every test, including whole handovers; takes a few minutes
```

`scripts/dev-up.sh` lists the other settings, such as more ambulances.

## Ambulance Handover

One record is one `incident_id`. Two parts decide what the hospital sees:

| Part | What it does | Code |
| --- | --- | --- |
| Hold-until-finished switch | Off by default: every entry is sent as soon as it is saved. With `HOLD_UNTIL_FINISHED=true`, the entries stay on the ambulance until the crew submits an entry of the type `record_finished`. Then all of them are sent. Later entries are sent at once | `edge/syncd/src/outbox.py` |
| Hospital reader | A node with `EDGE_ROLE=hospital` copies the records it expects from the core, once a second. Staff read the hospital's own copy, so what has arrived stays readable while the core is down | `edge/syncd/src/hospital.py`, `edge/ops-api/src/routes/records.py` |

To play one handover, turn the switch on and paste the rest into the same shell:

```bash
HOLD_UNTIL_FINISHED=true make up

R=$(uuidgen)
entry() {
  curl -s http://127.0.0.1:18101/api/events -H 'Content-Type: application/json' -d "{
    \"client_event_id\": \"$(uuidgen)\", \"incident_id\": \"$R\", \"event_type\": \"$1\",
    \"payload\": {}, \"device_id\": \"tablet\", \"user_id\": \"crew\",
    \"occurred_at\": \"$(date -u +%FT%TZ)\"}"
}
curl -s -X PUT http://127.0.0.1:18301/api/records/$R   # the hospital expects the record
entry observation                                      # the crew writes an entry
sleep 5                                                # long enough for it to arrive
curl -s http://127.0.0.1:18301/api/records/$R          # the hospital opens it: "nothing"
entry record_finished                                  # the crew finishes the record
sleep 5
curl -s http://127.0.0.1:18301/api/records/$R          # now "finished", with both entries
```

Without `HOLD_UNTIL_FINISHED=true`, the first look says `unfinished` and shows the entry.

What the hospital's answer means:

- `status` is `nothing`, `unfinished` or `finished`. It describes the hospital's copy only:
  `nothing` does not mean that the crew wrote nothing.
- `last_contact_at` is the last time the core answered about this record. It does not say
  when the ambulance last reached the core.
- `first_opened_at` is the first time somebody opened the record, even if nothing was there.
- Each entry has `written_at` (the crew's time) and `received_at` (its arrival at the
  hospital). The ambulance keeps the time the centre confirmed it, in
  `outbox.device_outbox.forwarded_at`.

Records can also go straight to the hospital, without the centre. This needs only settings:
start the hospital's `syncd` and `ops-api` with `EDGE_ROLE=command` and
`CORE_BASE_URL=http://127.0.0.1:9` (an address that never answers), and the ambulance's
`syncd` with `COMMAND_PEER_URL=http://syncd.edge-hosp:8000`. `last_contact_at` then stays
empty. We tried this by hand with the core and the command edge stopped. No test covers it
yet.

### Cut a link

`scripts/inject-partition.sh` cuts one link for a number of seconds:

```bash
./scripts/inject-partition.sh mesh 30   # the ambulance is offline
./scripts/inject-partition.sh wan 30    # the command edge cannot reach the core
```

### Limits

- The hospital must know the record's id in advance.
- There are no login checks.
- If the command edge cannot reach the core for 90 seconds, it refuses new entries, and they
  wait on the ambulance. `LEASE_WINDOW_S` changes the time. The rule comes from the earlier
  work on changes of command.

## Where Things Are

| Path | What it holds |
| --- | --- |
| `edge/ops-api/` | The API that people use: the crew saves entries, hospital staff read records |
| `edge/syncd/` | The process that moves records: ambulance to command edge, command edge to core, core to hospital |
| `core/sync-api/` | The core's API: takes in entries and serves them in order |
| `core/db/`, `edge/db/` | The database tables |
| `scripts/` | Start, stop, create the tables, cut a link |
| `edge/syncd/tests/` | The whole handovers (`test_ambulance_handover.py`) and the older tests of cuts and crashes |

## Earlier Work

Until 22 December 2026 this repository also held earlier papers and their code. They are
complete under these tags. None of them is about ambulance records.

| Tag | What it holds |
| --- | --- |
| [`ecsa-2027`](https://github.com/adityasissodiya/rescue-ois/tree/ecsa-2027) | Everything, just before this repository was cut down to the handover prototype |
| [`withdrawal-draft`](https://github.com/adityasissodiya/rescue-ois/tree/withdrawal-draft) | The draft *When Can Dispatch Treat a Rescue Assignment as Withdrawn?* and its synthetic example |
| [`srds-2027-seed`](https://github.com/adityasissodiya/rescue-ois/tree/srds-2027-seed) | A draft on ending command authority at disconnected devices, with its simulator and TLA+ model |
| [`tcps-manuscript`](https://github.com/adityasissodiya/rescue-ois/tree/tcps-manuscript) | The journal manuscript on command succession, its testbed, data and documentation |

An older conference draft on the prototype is commit
[`d1b1eca`](https://github.com/adityasissodiya/rescue-ois/tree/d1b1ecae7d57aaf98d8348928c3e6f2704a954e1).

## License

Apache License 2.0. See [`LICENSE`](LICENSE).
