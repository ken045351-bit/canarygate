# CanaryGate — Windows test report

**Result: 48 passed, 0 failed.**

- OS: Windows 11
- Python: 3.12.10
- Flask 3.1.3, watchdog 7.1.1, psutil 7.2.2
- Command: `python app.py` in one terminal, `python test_e2e.py` in another
- Verified from a clean source folder (no pre-existing demo files)

## Windows fixes applied

1. **Reset could not delete `Demo_Files`** — `shutil.rmtree` failed with `WinError 5`
   because the directory had the read-only attribute and Watchdog could briefly hold
   a handle. Reset now clears read-only bits and retries with backoff.
2. **Simulator PID was rejected on Windows** — a venv `python.exe` is a redirector,
   so `subprocess.Popen.pid` differs from the simulator's real `os.getpid()`.
   The launcher now accepts the registered PID/run_id, verifies it, and uses the
   registered PID for `is_running()`.
3. **Restore could fail with `WinError 5` on `os.replace`** — antivirus/indexers can
   briefly lock the destination. Restore now retries `os.replace` with backoff.
4. **A late canary event created a second empty incident** — re-arming the honeypot
   produced a delayed `modified`/`deleted` event after the grace window, leaving the
   UI at `ATTENTION REQUIRED` with 0 changed files. Canaries are now re-armed in
   place, and a honeypot event is ignored when its current bytes already match the
   baseline. Added a regression check: `no duplicate incident after restore`.
5. **A transient lock could crash the simulator** — `os.replace` on
   `simulator_status.json` occasionally raised `WinError 5`. JSON writes now retry
   with backoff, and progress-status write failures no longer kill the simulation.
6. **Manual Restore polluted Scenario A's comparison row** — after Scenario A, the
   user must Restore/Reset before Scenario B. Restore was writing `restored` and
   `verification` into the current (Scenario A) run, so A appeared to have an
   automated recovery. Those writes are removed: Scenario A keeps blank response
   fields; manual Restore is cleanup only. Added a regression check.

## Added in this build

- **Live Attack View** — files appear as `ENCRYPTED (SIMULATED)`, then the honeypot
  row, then the response sequence. When monitoring is OFF it uses the status
  endpoint's hash-compared `modified_files`, so it still moves.
- **Risk score** — transparent 0-100 current-exposure score with listed factors.
- **Backup & Snapshots** — `Protected_Backup` inventory plus read-only timestamped
  snapshots with SHA-256 manifests; startup + hourly + manual creation.
- 48 checks cover snapshot create/list/verify, backup inventory, risk score,
  monitoring-off live file list, and Scenario A isolation from manual Restore.

## Reproduce

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_tests.cmd
```

`run_tests.cmd` starts `app.py`, waits for the dashboard, runs all 48 checks, and
cleans up the app process tree.

Expected final line:

```text
48 passed, 0 failed
```
