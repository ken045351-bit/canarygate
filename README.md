# CanaryGate

**Lightweight ransomware detection, containment and recovery — for teams without a security team.**

CanaryGate watches a folder, keeps a SHA-256 baseline, and plants canary files that no legitimate user or process should ever change. When a canary is touched, it stops the registered process, restores affected files from a protected backup, and verifies every restore by SHA-256.

> **Hackathon prototype — not an antivirus or EDR.** It only touches synthetic demo files it creates itself. Process attribution is demo-level: the simulator registers its own PID. No real ransomware is involved.

---

## Live demo

**[https://very-blades-camel-imports.trycloudflare.com](https://very-blades-camel-imports.trycloudflare.com)**

No login. Synthetic files only.

> The live link is a temporary Cloudflare Quick Tunnel and may go offline. If it is unavailable, run the app locally with the steps below.

---

## What it does

- **Monitor** — Watchdog watches `Demo_Files/` and `Canary_Files/`.
- **Detect** — a canary file change is a high-signal event; ordinary edits are logged separately, not treated as incidents.
- **Alert** — dashboard shows the file, timestamp, risk score and incident state.
- **Contain** — verifies the registered simulator PID, terminates the process, and confirms it stopped.
- **Recover** — restores changed files from `Protected_Backup/`, then verifies every restored file against the SHA-256 baseline.
- **Prove** — incident report, event timeline, risk factors, and read-only snapshots with manifests.
- **Compare** — Scenario A (monitoring OFF) vs Scenario B (monitoring ON) using the real numbers from each run.

### Extra features

- **Live Attack View** — files appear as `ENCRYPTED (SIMULATED)`, the canary turns orange, then the response sequence fills in. When monitoring is OFF it falls back to the hash-compared `modified_files` list, so the view still moves.
- **Risk score** — transparent 0–100 current-exposure score with visible factors. Not a prediction.
- **Backup & Snapshots** — `Protected_Backup` inventory plus timestamped read-only snapshots with SHA-256 manifests, created at startup, hourly, and on demand.
- **Scenario isolation** — a manual Restore is cleanup, not an automated response, so it does not fill Scenario A's response fields.

---

## Screenshots

### Live attack view

![Live attack view](assets/live_after.png)

### Risk score and snapshots

![Risk score and snapshots](assets/ui_risk_snap.png)

---

## Quick start

```bash
python -m venv .venv
# Windows:
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py

# macOS / Linux:
# source .venv/bin/activate
# pip install -r requirements.txt
# python app.py
```

Open **http://127.0.0.1:5000**.

The app creates 40 demo files, 3 canaries, a SHA-256 baseline and a protected backup on first launch. It binds to localhost only.

### Run the tests

In a second terminal, with the app running:

```bash
python test_e2e.py
```

Expected:

```text
48 passed, 0 failed
```

Or use the Windows helper:

```powershell
.\run_tests.cmd
```

`run_tests.cmd` starts the app, waits for `/api/status`, runs all 48 checks, and cleans up the process tree.

---

## Demo in 3 minutes

### Scenario A — CanaryGate OFF

1. **Stop Monitoring**.
2. **Run Safe Simulation** with defaults.
3. Watch files change with no response; the event log records that no automated response was triggered.
4. **Restore Demo Files** to clean up.

### Scenario B — CanaryGate ON

1. **Reset Demo Environment** (confirm), or Restore after Scenario A.
2. Confirm **Monitoring: Active**.
3. **Run Safe Simulation**.
4. Watch: files change → canary touched → **THREAT DETECTED** → simulator terminated → files restored → SHA-256 verification → **INCIDENT CONTAINED**.
5. Open **View Incident Report** and **Backup & Snapshots** to inspect the evidence.

---

## Architecture

```text
Browser ── polls /api/status, /api/events ──► Flask dashboard (app.py)
                                                   │
              ┌────────────────────────────────────┤
              ▼                                    ▼
   Watchdog monitor thread                 Response worker thread
   - file events                           - verify registered PID
   - canary detection                      - terminate simulator
   - SHA-256 change detection              - restore from Protected_Backup
              │                             - verify SHA-256
              └──────────► EventStore ◄─────┘
                              │
                              ▼
                    Incident report + timeline
```

### Components

| File | Responsibility |
|---|---|
| `app.py` | Flask routes, dashboard bootstrap, API |
| `monitor.py` | Watchdog observer, canary detection, event ingestion |
| `file_manager.py` | Demo file creation, baseline hashes, backup, restore |
| `response.py` | Containment workflow, restore, verification, incident report |
| `risk.py` | Transparent 0–100 current-exposure score |
| `snapshot_manager.py` | Read-only point-in-time snapshots + manifests |
| `simulator.py` | Safe synthetic-file simulator |
| `sim_registry.py` | Demo-only PID registration |
| `events.py` | Event store and run records |
| `config.py` | Paths and constants |

**Stack:** Python 3.12, Flask, Watchdog, psutil. No cloud dependency.

---

## Project docs

- [Test report](docs/TEST_REPORT.md) — 48 checks, Windows fixes, measured results.
- [Design system](docs/DESIGN_SYSTEM.md) — palette, typography, icons, slide direction, demo screen.
- [Submission pack](docs/SUBMISSION_PACK.md) — pitch, 3-minute video script, live demo script, 20 Q&A, grand-final version.
- [Bilingual slide script](docs/BILINGUAL_SLIDE_SCRIPT.md) — 8 slides, 3–4 sentences each, English + 中文.
- [Pitch deck](assets/CanaryGate_Pitch_Deck_Final.pdf) — 8 slides, 16:9.

---

## Safety and limitations

- This is a **controlled simulation**. The simulator overwrites synthetic files with a banner; it does not encrypt anything.
- **Not an antivirus or EDR.** It is a tripwire + containment + recovery workflow.
- **Process attribution is demo-level.** The simulator registers its own PID; production would use OS telemetry such as ETW or auditd.
- **`Protected_Backup` is a local demo folder**, not an immutable backup. Snapshots are read-only copies with SHA-256 manifests; they are not OS/cloud immutable storage.
- **Real ransomware does not always touch a canary first.** CanaryGate is defense-in-depth, not a guarantee.
- The public demo uses synthetic files only. Do not point it at real user data.

---

## Tested on

- Windows 11, Python 3.12.10
- Flask 3.1.3, watchdog 7.1.1, psutil 7.2.2
- Linux / Python 3.13 (phase tests)
- macOS not tested

---

**CanaryGate** — _Detect early. Respond faster. Recover smarter._
