# CanaryGate

**Lightweight ransomware detection and response demo for small and medium-sized businesses.**

CanaryGate places decoy ("honeypot") files among normal files. When a decoy is touched, it raises an alert, stops a *safe simulated attack process*, restores the affected demo files from a backup copy, and checks every restored file by SHA-256 hash. A local web dashboard shows what happened in plain language.

> **This is a hackathon prototype, not an antivirus or EDR.** It only touches synthetic files that it creates itself. No real ransomware is included or used.

---

## Team

| Name | Role |
|---|---|
| POH ZHE XIN | Web / dashboard design |
| DICKSON SEE ZE WEI | Slides and pitching |

Team size: 2 (limit: 4). Event: [MultiSun], Sunway University, 6 December 2026.

---

## What it does

- **Spot:** a file watcher (Watchdog) records file changes. Touching a decoy file raises a "threat detected" alert.
- **Understand:** the dashboard shows which files changed (by comparing SHA-256 hashes with a baseline), a risk score with its contributing factors, a live attack view, and an incident report built from real events.
- **Respond:** the registered simulator process is terminated, files are restored from `Protected_Backup`, and success is reported only after hashes match the baseline.
- **Compare:** a scenario panel shows two runs side by side: monitoring off (Scenario A) and monitoring on (Scenario B). Numbers come from the actual runs.
- **Snapshots:** timestamped read-only copies of the demo folders with a hash manifest (demo-level, not a real immutable backup).

---

## How to run (Windows)

Requirements: Python 3.11 or newer.

Open a terminal **inside the repository root** — the folder that contains `app.py`.

```
pip install -r requirements.txt
python app.py
```

Then open the address printed in the terminal, normally **http://127.0.0.1:5000**. Keep the terminal open while demoing; stop with `Ctrl+C`.

Optional end-to-end checks (second terminal, while the app is running):

```
python test_e2e.py
```

Result on our machine: **48 passed, 0 failed**.

### Demo steps

**Scenario A: monitoring off**
1. Click **Stop Monitoring**, then **Run Safe Simulation**.
2. Files change one by one; there is no alert and no response.
3. Click **Restore Demo Files** to put everything back.

**Scenario B: monitoring on**
1. Click **Reset Demo Environment** (confirm). Monitoring is on.
2. Click **Run Safe Simulation**. Ordinary files change, then a decoy is touched, the dashboard shows **THREAT DETECTED**, the simulator is terminated and files are restored and verified.
3. Open **View Incident Report** and the scenario comparison panel.

---

## Results from our own runs

All values are copied from the dashboard after real runs on our machine. They say nothing about real-world ransomware.

| Metric | Scenario A (monitoring off) | Scenario B (monitoring on) |
|---|---|---|
| Demo files + decoys | 40 + 3 | 40 + 3 |
| Files modified before stop | 12 | 8 |
| Detection time | not applicable | on the canary event (no separate timer) |
| Files restored and verified | 0 automated (manual cleanup only) | 8 |

Number of repeated runs: 3.

---

## What we used (declaration)

### Build timeline and starter code
- The project was created during the hackathon on 6 December 2026. [Confirm with teammate.]
- No starter code or earlier project was used. [Confirm with teammate.]

### Libraries
| Library | Purpose |
|---|---|
| Flask | Local web server and dashboard API |
| watchdog | File system event monitoring |
| psutil | Process lookup and termination (registered simulator only) |
| Python standard library | Hashing, copying, file handling |

[Confirm this list against `requirements.txt`.]

### AI tools
| Tool | How we used it |
|---|---|
| **DeepSeek** | A teammate used it to generate the project code (Flask app, monitor, simulator, response engine, dashboard, tests). [Confirm details.] |
| **Claude (Anthropic)** | Organising and comparing project ideas, scoping the demo, drafting prompts, explaining setup errors and helping write this README. Claude did not write the submitted project's code. |
| **ChatGPT (OpenAI)** | [Delete this row if not used. If used: idea exploration and background reading on honeyfile-based ransomware detection.] |

Kiro was **not** used to build this submission.

All AI-generated code was run and checked by the team. [Describe briefly what you personally checked or changed.]

### Prior art
Detecting ransomware with decoy files is an established idea in research and open-source projects. We do not claim to have invented it. This project is a small, reproducible demo that connects detection, a plain-language explanation and verified recovery.

---

## Authorised test environment

- Everything runs **locally on our own computers** (Windows 11, Python 3.12.10). No external system was scanned, accessed or attacked.
- The simulator writes only inside the demo folders and one designated decoy file. It refuses the backup folder and any other path.
- All sample data is **synthetic**, generated by the app, and can be shared freely. It contains no real personal data, no real credentials and no real malware.
- The dashboard listens on `127.0.0.1` only.

---

## Limitations

- **Detection is not prevention.** Decoy files trigger an alert; they cannot stop files from being stolen or copied.
- **Some damage happens before detection.** Ordinary files may already be modified when a decoy is touched. The dashboard shows the real count.
- **Privileges matter.** If an attacker already has full administrator rights on the machine, they could stop or bypass this tool. We cannot guarantee containment in that case.
- **No automatic network disconnect.** The prototype only terminates its own registered simulator process; it does not cut the machine or shared folders off the network.
- **Process attribution is simulated.** File watching alone cannot say which program changed a file. In this demo the simulator registers its own process ID.
- **A changed hash does not prove ransomware.** Ordinary edits are logged as suspicious, not as incidents.
- **Backups are plain folders.** `Protected_Backup` and the baseline hashes are not tamper-proof. Real deployments need offline or immutable backups.
- The risk score is a demo heuristic, not a validated standard.

---

## Links

- Repository: https://github.com/ken045351-bit/canarygate
- Live demo: https://very-blades-camel-imports.trycloudflare.com (temporary Cloudflare Quick Tunnel)
- Demo video: [add final YouTube link]
- License: [ask organisers whether one is required]
