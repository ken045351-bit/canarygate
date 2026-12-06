# CanaryGate

Lightweight ransomware **detection & response** demo with a local web dashboard.
Honeypot files detect suspicious file activity; a controlled response stops a *safe simulator* and restores demo files from a backup copy, verifying every step by SHA-256.

> **This is a hackathon prototype, not an antivirus or EDR.** It only ever touches synthetic files it creates itself. No real ransomware is involved.

## Run it

```bash
pip install -r requirements.txt     # flask, watchdog, psutil
python app.py                       # then open http://127.0.0.1:5000
python test_e2e.py                  # (second terminal) 48 end-to-end checks against the running app
```

### Windows quickstart (tested)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
# second PowerShell window:
.\.venv\Scripts\python.exe test_e2e.py
```

Or run both from one PowerShell / VS Code terminal:

```powershell
.\run_tests.cmd
```

`run_tests.cmd` calls `run_tests.ps1`, starts the app, waits for `/api/status`,
runs all 48 checks, then kills the app process tree (including the venv redirector child).

Windows-specific handling in this build: Reset retries directory removal and clears
read-only bits; the simulator launcher accepts the registered PID even when a venv
`python.exe` redirector makes `Popen.pid` differ from the child PID; restore retries
`os.replace` around transient antivirus/indexer locks.

On launch it creates 40 demo files, 3 honeypots, a SHA-256 baseline and a backup, starts Watchdog, and serves the dashboard (localhost only). An existing backup is never overwritten without the explicit **Reset** confirmation.

## Demo script (≈3 minutes)

**Scenario A — CanaryGate disabled**
1. **Stop Monitoring** → **Run Safe Simulation**.
2. Watch "Files differing from baseline" climb to the full count. No alert, no response (the event log says so).
3. **Restore Demo Files** to put everything back (verified by hash).

**Scenario B — CanaryGate enabled**
1. **Reset Demo Environment** (confirm) → monitoring is on.
2. **Run Safe Simulation** → ordinary files change (logged as *suspicious*, not as incidents) → honeypot touched → **THREAT DETECTED** → simulator terminated → files restored → hash verification → **View Incident Report**.
3. Scenario Comparison panel shows the real numbers from both runs.

The **Live Attack View** mirrors this sequence as it happens: each demo file appears as
`ENCRYPTED (SIMULATED)` when the simulator overwrites it, then the honeypot row turns red,
then the response sequence (stop → analyse → restore → verify → contained) fills in.
When monitoring is OFF there are no Watchdog events, so the view falls back to the
hash-compared `modified_files` list in `/api/status` and still shows files changing.

The **Risk score** is a transparent 0-100 current-exposure score: modified-file ratio,
honeypot hits, monitoring off, restore failures, attention state, and snapshot age.
Factors are listed under the score. It is not a prediction.

The **Backup & Snapshots** panel lists `Protected_Backup` and timestamped copies under
`Snapshots/`. A snapshot copies `Demo_Files`, `Canary_Files` and `Protected_Backup`,
writes a SHA-256 manifest, and marks the copy read-only. One snapshot is created at
startup and every hour; **Create Snapshot Now** makes one on demand. Snapshots are
demo-level read-only copies, not an OS/cloud immutable backup.

## Architecture

```
 Browser ── polls /api/status, /api/events (1 s) ──► Flask (app.py)
                                                       │ actions: start/stop monitor, simulate, restore, reset
        ┌──────────────────────────────────────────────┤
        ▼                                              ▼
 monitor.py (Watchdog thread)  ──honeypot alert──►  response.py (worker thread)
   logs events to EventStore                          terminate registered PID → hash-compare →
                                                      restore from Protected_Backup → verify → incident
        ▲                                              ▲
        │ filesystem events                            │ reads PID registered by
 Demo_Files/ Canary_Files/                      simulator.py (separate subprocess)
```

| Module | Responsibility |
|---|---|
| `config.py` | Paths, tunables, **event types and status strings** (the shared schema). |
| `events.py` | Thread-safe `EventStore` (persists `logs/events.json`) and `AppState`. |
| `file_manager.py` | File/honeypot generation, backup, SHA-256 baseline, change detection, verified restore, scoped reset. |
| `monitor.py` | Watchdog handler: logs events, hashes modified files vs baseline, raises honeypot alerts, de-duplicates events. |
| `response.py` | Identity-checked termination of the registered simulator, recovery, verification, incident report. |
| `simulator.py` | Safe simulator (overwrites demo files with a banner) + the launcher used by the dashboard. |
| `sim_registry.py` | The simulator's self-registration of PID + process creation time. |
| `app.py`, `templates/`, `static/` | Flask API and dashboard. |

**Interfaces between the two developers:** Developer A (engine) owns `file_manager / monitor / response / simulator`; Developer B (dashboard) owns `app.py / templates / static`. They meet at three points only: `config.py` (event types + statuses), the event schema documented at the top of `config.py`, and `ResponseEngine.start(alert)` (the one function the monitor calls to trigger a response).

## How it stays honest

- **Detection ≠ attribution.** Watchdog reports *that* a file changed, not *which process*. The simulator registers its own PID purely for this demo; CanaryGate then verifies the PID's creation time and command line before terminating it, and only that process. A reused PID or an unrelated process is refused (tested).
- **Hash ≠ intent.** A changed hash shows content changed — not whether a person or malware did it. Ordinary modifications are logged, not escalated.
- **Killing a process does not restore files.** Restore is a separate step from `Protected_Backup`, and success is only reported after each restored file's SHA-256 matches the baseline *and* a full re-scan is clean. Any failure shows as `RECOVERY INCOMPLETE` / `NOT CONTAINED`.
- **Damage before detection is real.** Some files are modified before the honeypot is touched; the dashboard reports the actual count.
- Every number on the dashboard and in the incident report comes from events or hash comparisons, never hardcoded text.

## Safety design

- Simulator writes only inside `Demo_Files` plus exactly one designated honeypot; it refuses the backup and any other path, and imports no restore/backup code. *(Code-level guard, not an OS permission boundary.)*
- Restore targets and Reset deletions are checked against the three demo folders; Reset requires explicit confirmation.
- Stop Monitoring only stops the Watchdog observer. Only the registered simulator can ever be terminated.
- Server binds to `127.0.0.1`; POSTs must be JSON (blocks cross-site form posts).
- One operation at a time; one simulator at a time; controls are disabled/refused during a response. A new simulation is refused while files differ from baseline so results are never mixed.

## Known limitations (say these out loud in the demo)

- `Protected_Backup` is a plain folder — **not immutable**; the baseline hashes are not tamper-proof either. Real deployments need offline/immutable backups.
- Real process attribution needs OS-level telemetry (ETW, auditd, EDR). Not attempted here.
- Honeypots catch only ransomware that touches them; some ordinary files are lost before detection. Honeypot names here (`canary_01.txt`) are obvious on purpose — real ones should blend in.
- Monitoring is a single local Watchdog observer; no burst/entropy heuristics, no network-share awareness, no auto-disconnect.

## Risks encountered / postponed

| Risk | Handling |
|---|---|
| Watchdog emits duplicate events | 0.3 s de-dup window; opened/closed events ignored |
| Our own restore writes look like attacks | Canaries re-armed in place; monitor ignores events while restoring + 1 s grace |
| Race: simulator keeps writing during response | Terminate and confirm stopped **before** hashing/restoring |
| PID reuse / killing the wrong process | Creation-time + command-line identity check |
| Windows: Watchdog handle / read-only dir blocks Reset | Clear read-only bits and retry `rmtree` with backoff |
| Windows: venv `python.exe` redirector PID differs from child PID | Accept the registered run_id/PID, verify creation time, use the registered PID for `is_running` |
| Windows: AV/indexer transiently locks a restore target | Retry `os.replace` with backoff |
| Postponed (not needed for the MVP) | Entropy/burst heuristics, multiple watched roots, auth on the dashboard |

## Acceptance checklist

All items below are exercised by `test_e2e.py` (48 checks) and the phase tests: launch, demo files, honeypots, backup, baseline hashes, ordinary-modification and honeypot detection, dashboard alerts, simulator launch + PID registration, registered-only termination, modified-file identification, restore + SHA-256 verification, incident report from real values, no duplicate incident after restore, read-only snapshot creation/list/verification, backup inventory, risk score, monitoring-off live file list, manual restore does not fill Scenario A response fields, safe reset, Scenario A and B, no files outside the demo folders touched, no real ransomware.

Tested on Linux / Python 3.13 and Windows 11 / Python 3.12: `48 passed, 0 failed`. macOS should work (pathlib, psutil, Watchdog are cross-platform) but was not tested here.
