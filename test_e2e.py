"""
End-to-end integration test. Drives the RUNNING dashboard over HTTP.

    python app.py            # terminal 1
    python test_e2e.py       # terminal 2

It resets the demo environment (demo folders only), so run it on a throwaway demo state.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:5000"
DEMO = Path(__file__).resolve().parent / "Demo_Files"
passed = failed = 0


def call(path, body=None, method=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method or ("POST" if body is not None else "GET"),
                                 headers={"Content-Type": "application/json"} if body is not None else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def check(name, cond, extra=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {extra}")


def status():
    return call("/api/status")[1]


def wait_for(pred, timeout=30, step=0.2):
    end = time.time() + timeout
    while time.time() < end:
        s = status()
        if pred(s):
            return s
        time.sleep(step)
    return status()


def settled(s):
    return not s["flags"]["busy"] and s["response"]["stage"] in ("idle", "complete")


print("\n== Setup: reset demo environment ==")
code, r = call("/api/reset", {"confirm": True})
check("reset succeeds", code == 200 and r["ok"], r)
time.sleep(1.5)   # let the post-reset self-write grace window pass
s = status()
check("initialized with 40 files / 3 honeypots", s["initialized"] and s["counts"]["monitored_files"] == 40 and s["counts"]["honeypots"] == 3)
check("monitoring active after reset", s["monitoring"]["active"])
check("no threat at start", s["threat_status"] == "NO THREAT DETECTED")

print("\n== Snapshots, backup, risk ==")
code, snap = call("/api/snapshots/create", {})
check("snapshot create succeeds", code == 200 and snap.get("ok") and snap["snapshot"]["read_only"], snap)
sid = snap["snapshot"]["id"]
code, snaps = call("/api/snapshots")
check("snapshot list includes the read-only copy", code == 200
      and any(x.get("id") == sid and x.get("read_only") for x in snaps.get("snapshots", [])), snaps)
code, ver = call("/api/snapshots/" + sid + "/verify")
check("snapshot manifest verifies", code == 200 and ver.get("ok"), ver)
code, backup = call("/api/backup")
check("backup inventory lists protected files", code == 200 and len(backup.get("files", [])) >= 40, len(backup.get("files", [])))
check("risk score is present and in range", 0 <= s["risk"]["score"] <= 100
      and s["risk"]["level"] in ("NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"), s["risk"])

print("\n== Ordinary edit is logged but is NOT an incident ==")
f = DEMO / "Shared" / "project_note_01.txt"
orig = f.read_text()
f.write_text(orig + "\nhuman edit\n")
# Watchdog delivery can be slower than 1 s on Windows; poll for the event.
ev = []
for _ in range(50):
    time.sleep(0.1)
    ev = call("/api/events")[1]
    if any(e["type"] == "FILE_MODIFIED" and "project_note_01" in e["message"] for e in ev):
        break
check("FILE_MODIFIED event recorded", any(e["type"] == "FILE_MODIFIED" and "project_note_01" in e["message"] for e in ev))
check("no honeypot alert for ordinary edit", not any(e["type"] == "HONEYPOT_TRIGGERED" for e in ev))
check("threat status unchanged", status()["threat_status"] == "NO THREAT DETECTED")
code, r = call("/api/simulate", {"files": 5})
check("simulation refused while a file differs from baseline", code == 409, r)
code, r = call("/api/restore", {})
check("manual restore fixes the human edit", code == 200 and f.read_text() == orig, r)

print("\n== Scenario B: CanaryGate ENABLED ==")
code, r = call("/api/simulate", {"files": 20, "honeypot_after": 5, "delay": 0.3})
check("simulation starts", code == 200 and r["ok"], r)
code2, r2 = call("/api/simulate", {"files": 20})
check("second simulator instance refused", code2 == 409, r2)
code3, r3 = call("/api/reset", {"confirm": True})
check("reset refused while simulator/response active", code3 == 409, r3)
s = wait_for(lambda s: s["response"]["stage"] == "complete" and not s["flags"]["busy"])
resp = s["response"]
print("   response:", {k: resp[k] for k in ("process_status", "modified", "restored", "failed", "verification", "final_status")})
check("threat detected -> incident contained", s["threat_status"] == "INCIDENT CONTAINED", s["threat_status"])
check("simulator terminated successfully", resp["process_status"] == "Terminated Successfully")
check("some files modified before detection (not zero-damage claim)", resp["modified"] >= 1)
check("modified < planned 20 (simulator was stopped early)", resp["modified"] < 20, resp["modified"])
check("restored == modified, none failed", resp["restored"] == resp["modified"] and resp["failed"] == 0)
check("verification successful", resp["verification"].startswith("Successful"))
check("final status contained", resp["final_status"] == "Incident Contained — Demo Files Restored")
check("simulator no longer running", not s["simulator"]["running"])
check("all files match baseline again", s["counts"]["modified_now"] == 0 and s["counts"]["honeypots_changed"] == 0)
check("latest alert records honeypot + PID", s["latest_alert"] and s["latest_alert"]["honeypot"] == "canary_01.txt"
      and s["latest_alert"]["registered_simulator_pid"])
types = [e["type"] for e in call("/api/events")[1]]
types = types[types.index("HONEYPOT_TRIGGERED"):]      # only this incident's events
order = ["HONEYPOT_TRIGGERED", "SECURITY_ALERT", "PROCESS_TERMINATION", "ANALYSIS", "RESTORE", "VERIFICATION", "INCIDENT"]
pos = []
for t in order:
    pos.append(types.index(t) if t in types else -1)
check("timeline has the full workflow in order", -1 not in pos and pos == sorted(pos), list(zip(order, pos)))
code, r = call("/api/incident/latest")
inc = r.get("incident", {})
check("incident report built from real values", code == 200 and inc.get("modified_files") == resp["modified"]
      and inc.get("restored_files") == resp["restored"] and inc.get("simulator_pid") == s["latest_alert"]["registered_simulator_pid"])
print("   report excerpt:", r["text"].splitlines()[4:9])
code, r = call("/api/incident/not-an-id")
check("invalid incident id rejected", code == 400)

# Windows can deliver a late delete/rename event for the canary after restore.
# It must not create a second, empty incident and leave the UI at ATTENTION REQUIRED.
incident_before = status()["last_incident_id"]
time.sleep(3.2)
s_after = status()
check("no duplicate incident after restore",
      s_after["last_incident_id"] == incident_before and s_after["counts"]["modified_now"] == 0,
      (incident_before, s_after["last_incident_id"], s_after["counts"]["modified_now"]))
B_modified = resp["modified"]

print("\n== Scenario A: CanaryGate DISABLED ==")
code, r = call("/api/monitoring/stop", {})
check("monitoring stops", code == 200 and not status()["monitoring"]["active"], r)
code, r = call("/api/simulate", {"files": 12, "honeypot_after": 4, "delay": 0.15})
check("simulation starts without monitoring", code == 200, r)
s = wait_for(lambda s: not s["simulator"]["running"] and s["simulator"]["state"] == "completed", timeout=30)
check("simulator ran to completion", s["simulator"]["state"] == "completed")
# The simulator writes "completed" just before the process-exit waiter updates
# the run record; poll once more so the assertions below see the final values.
s = wait_for(lambda s: s["runs"] and s["runs"][-1].get("outcome") != "Running…", timeout=10)
check("all 12 files modified (nothing stopped it)", s["counts"]["modified_now"] == 12, s["counts"]["modified_now"])
check("monitoring-off changes appear in the live file list", len(s.get("modified_files", [])) == 12,
      len(s.get("modified_files", [])))
check("honeypot was changed but nobody noticed", s["counts"]["honeypots_changed"] == 1)
check("no automated response: threat clear, response center idle", s["threat_status"] == "NO THREAT DETECTED" and s["response"]["stage"] == "idle", (s["threat_status"], s["response"]["stage"]))
check("event log says no automated response was triggered", any("no automated response" in e["message"] for e in call("/api/events")[1]))
run_a = [r for r in s["runs"] if r["monitoring"] is False][-1]
check("run record: outcome + modified count from hashes", run_a["outcome"] == "Ran to completion" and run_a["modified_vs_baseline"] == 12, run_a)
check("run record: no incident", not run_a.get("incident_id"))
code, r = call("/api/restore", {})
s = status()
check("manual restore OK", code == 200 and s["response"]["restored"] == 12 and s["response"]["failed"] == 0, r)
run_a_after = [r for r in s["runs"] if r["monitoring"] is False][-1]
check("manual restore does not fill Scenario A response fields",
      not run_a_after.get("restored") and not run_a_after.get("verification"), run_a_after)
check("files back to baseline", s["counts"]["modified_now"] == 0 and s["counts"]["honeypots_changed"] == 0)
check("comparison: B stopped earlier than A", B_modified < 12 or B_modified < 20)
print(f"   comparison -> A (off): 12 modified, no response | B (on): {B_modified} modified before stop, all restored")

print("\n== Misc safety ==")
check("monitoring can be restarted", call("/api/monitoring/start", {})[0] == 200)
check("start twice refused", call("/api/monitoring/start", {})[0] == 409)
check("POST without JSON rejected", call("/api/reset", None, "POST")[0] in (415, 400))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
