#!/usr/bin/env python3
"""Does the monitor of the provider look at a delivery? Reads its time stamps in the data base, from outside, read only.

    python3 watch_database.py tractusx-edc-0.12.4 results/monitor-stamps-0.12.4.tsv 600

First argument: the name of the clone whose test runs. Last: for how many seconds to look, every 3 seconds.
Release 0.12.4 writes no log line when its monitor looks at a delivery and finds nothing wrong. But it renews the time stamp
of that delivery in the table edc_policy_monitor. If the stamp moves on after the end date of a contract has passed, the
monitor has looked at this delivery and left it alone. State 100 means that the monitor still watches it, 200 that it is done.
"""
import datetime as dt, os, pathlib, re, subprocess, sys, time

QUERY = """select m.entry_id, m.state, m.state_time_stamp, m.updated_at, coalesce(a.policy::text, '') from testschema.edc_policy_monitor m
           left join testschema.edc_contract_agreement a on m.contract_id = a.agr_id or m.contract_id = a.agr_agreement_id"""
run = lambda *cmd: subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
iso = lambda ms: dt.datetime.fromtimestamp(int(ms) / 1000, dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z") if ms else ""

def belongs_to(container, clone):
    """The test program that talks to this data base runs in the folder of its clone."""
    port = re.search(r":(\d+)", run("docker", "port", container, "5432/tcp"))
    pids = set(re.findall(r"pid=(\d+)", run("ss", "-tnpH", f"dport = :{port[1]}"))) if port else set()
    return any(f"/{clone}/" in os.readlink(f"/proc/{p}/cwd") + "/" for p in pids if os.path.exists(f"/proc/{p}"))

def main(clone, out, seconds):
    out = pathlib.Path(out); known = {}
    if not out.exists(): out.write_text("looked at\tcontainer\tdelivery\tmonitor state\tlast look of the monitor\tupdated\tend of use in the contract\n", encoding="utf-8")
    until = time.time() + float(seconds)
    while time.time() < until:
        for c in run("docker", "ps", "--filter", "label=org.testcontainers=true", "--format", "{{.ID}} {{.Image}}").splitlines():
            cid, image = c.split(" ", 1)
            if "postgres" not in image: continue
            if not known.get(cid): known[cid] = belongs_to(cid, clone)
            if not known[cid]: continue
            for row in run("docker", "exec", cid, "psql", "-U", "postgres", "-d", "provider", "-At", "-F", "\t", "-c", QUERY).splitlines():
                entry, state, stamp, updated, policy = row.split("\t", 4)
                end = "no end date" if "unlimited" in policy else ", ".join(sorted(set(re.findall(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", policy)))) or "-"
                with out.open("a", encoding="utf-8") as f: f.write("\t".join((iso(time.time() * 1000), cid, entry, state, iso(stamp), iso(updated), end)) + "\n")
        time.sleep(3)

if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*sys.argv[1:])
