# CanaryGate

**Lightweight ransomware detection and response demo for small and medium-sized businesses.**

CanaryGate places decoy ("honeypot") files among normal files. When a decoy is touched, it raises an alert, stops a *safe simulated attack process*, restores the affected demo files from a backup copy, and checks every restored file by SHA-256 hash. A local web dashboard explains what happened in plain language.

> **This is a hackathon prototype, not an antivirus or EDR.** It only touches synthetic files that it creates itself. No real ransomware is included or used.

Note: this project is unrelated to other tools that share the name "Canary Gate" (for example a Kubernetes deployment tool and a PyPI package).

**Demo video:** https://youtu.be/-p2KcjPg1yc
**Repository:** https://github.com/ken045351-bit/canarygate

---

## Team

| Name | Role |
|---|---|
| POH ZHE XIN | Web / dashboard design |
| DICKSON SEE ZE WEI | Slides and pitching |

Team size: 2 (limit: 4). Event: MultiSun, Sunway University, 6 December 2026.

---

## The problem

Small businesses often keep important documents on shared folders or a NAS, have no dedicated security staff, and cannot afford enterprise security products. One infected computer can damage a whole shared folder before anyone notices. CanaryGate shows how a low-cost early-warning layer could shorten that window and make recovery easier.

---

## What it does

- **Spot:** a file watcher (Watchdog) records file changes. Touching a decoy file raises a "Potential Ransomware Activity" alert.
- **Understand:** the dashboard shows monitoring state, monitored files, honeypots, how many files differ from a SHA-256 baseline, a risk score with the factors behind it, the triggered honeypot, the detection timestamp and an incident report built from real events.
- **Respond:** the registered simulator process is terminated, changed files are restored from `Protected_Backup`, and success is reported only after every restored file matches its baseline hash. Honeypots are re-armed afterwards.
- **Snapshots:** timestamped copies of the demo folders with a hash manifest (demo-level, not a real immutable backup).

Example risk score from one of our runs (monitoring off, after the simulation): 67 (HIGH), made up of "20 of 40 demo files differ from baseline (+22)", "1 honeypot file changed (+30)" and "monitoring is stopped (+15)".

---

## How to run (Windows)

Requirements: Python 3.11 or newer.

Open a terminal in the repository folder (the one that contains `app.py`):

```
pip install -r requirements.txt
python app.py
```

Then open the address printed in the terminal, normally **http://127.0.0.1:5000**. Keep the terminal open while demoing; stop with `Ctrl+C`.

On launch the app creates the synthetic demo files, honeypots, baseline hashes and backup automatically.

An end-to-end check script is included (`test_e2e.py`). Run it in a second terminal while the app is running.

### Demo steps

Simulation settings are on the dashboard (**Files to modify**, **Touch honeypot after**, **Delay**, and the **Touch honeypot** checkbox). We used 20 files, honeypot after 5 files and a 0.4 s delay.

**Scenario A: monitoring off**
1. Click **Stop Monitoring**, then **Run Safe Simulation**.
2. Demo files change one by one. There is no alert and no response.
3. Click **Restore Demo Files** (or **Reset Demo Environment**) to clean up before the next run.

**Scenario B: monitoring on**
1. Click **Reset Demo Environment** and confirm. Make sure monitoring is active (**Start Monitoring**).
2. Click **Run Safe Simulation**. Ordinary files change, then a honeypot is touched. The dashboard raises the alert, terminates the simulator, restores the changed files and verifies them.
3. Click **View Incident Report**.

---

## Results from our own runs

All values are copied from the dashboard after a real run of each scenario on our machine. They say nothing about real-world ransomware.

Test settings (both runs): files to modify 20, honeypot touched after 5 files, delay 0.4 s between writes.

| Metric | Scenario A (monitoring off) | Scenario B (monitoring on) |
|---|---|---|
| Demo files + decoys | 40 + 3 honeypots | 40 + 3 honeypots |
| Files modified | 20 of 40 demo files + 1 honeypot (simulator finished all 20 planned writes) | 7 of 40 demo files + 1 honeypot (simulator stopped at 7 of 20 planned writes) |
| Detection | None: monitoring stopped, latest alert "None" | Honeypot `canary_01.txt` touched; alert logged at 2026-12-06T16:03:21.204 as "Potential Ransomware Activity" |
| Process termination | None | Simulator (PID 4788) terminated and confirmed stopped |
| Files restored and verified | Not applicable (no automatic response) | 7 restored, 0 failed; all 7 match baseline SHA-256; 1 honeypot re-armed |
| Final state | 20 demo files differ from baseline; risk score 67 (HIGH) | "Incident Contained, Demo Files Restored"; risk score 0 |

The values above come from one recorded run per scenario. The simulator's write counter is deterministic for a given delay and honeypot setting, so results can repeat but depend on those settings.

---

## What we used (declaration)

### Build timeline and starter code
- The project was created during the hackathon on 6 December 2026.
- No starter code, template or earlier project was used.

### Libraries
| Library | Purpose |
|---|---|
| Flask | Local web server and dashboard API |
| watchdog | File system event monitoring |
| psutil | Process lookup and termination (registered simulator only) |
| Python standard library | Hashing, copying, file handling |

### AI tools
| Tool | How we used it |
|---|---|
| **DeepSeek** | A teammate used it to generate the project code (Flask app, file monitor, simulator, response engine, dashboard, tests). |
| **Claude (Anthropic)** | Organising and comparing project ideas, scoping the demo, drafting prompts, explaining setup and upload errors, and helping write this README. |
| **ChatGPT (OpenAI)** | Early idea exploration and background reading on honeyfile-based ransomware detection. |

Kiro was **not** used to build this submission.

All AI-generated code was run and checked by the team on our own machines.

### Prior art
Detecting ransomware with decoy files is an established idea in research and open-source projects. We do not claim to have invented it. This project is a small, reproducible demo that connects detection, a plain-language explanation and verified recovery.

---

## Authorised test environment

- Everything runs **locally on our own computers** (Windows 11, Python 3.15.2). No external system was scanned, accessed or attacked.
- The simulator is designed to write only inside the demo folders and one designated decoy file, and to refuse the backup folder and any other path.
- All sample data is **synthetic**, generated by the app, and can be shared freely. It contains no real personal data, no real credentials and no real malware.
- The dashboard is designed to listen on `127.0.0.1` only.

---

## Limitations

- **Detection is not prevention.** Decoy files trigger an alert; they cannot stop files from being stolen or copied.
- **Some damage happens before detection.** In our Scenario B run, 7 demo files had already changed before the simulator was stopped.
- **Privileges matter.** If an attacker already has full administrator rights on the machine, they could stop or bypass this tool. We cannot guarantee containment in that case.
- **No automatic network disconnect.** The prototype only terminates its own registered simulator process; it does not cut the machine or shared folders off the network.
- **Process attribution is simulated.** File watching alone cannot say which program changed a file. In this demo the simulator registers its own process ID.
- **A changed hash does not prove ransomware.** A honeypot hit is an indicator, not proof, which is why the dashboard says "Potential Ransomware Activity".
- **Backups are plain folders.** `Protected_Backup` and the baseline hashes are not tamper-proof. Real deployments need offline or immutable backups.
- **Results depend on the simulation settings** (files to modify, honeypot timing, delay) and come from a controlled simulator, not real malware.
- The risk score is a demo heuristic, not a validated standard.

---

## Links

- Repository: https://github.com/ken045351-bit/canarygate
- Demo video: https://youtu.be/-p2KcjPg1yc
- License: not specified
