"""
CanaryGate SAFE ransomware SIMULATOR  -  CONTROLLED DEMONSTRATION ONLY.

This is NOT ransomware. It does no encryption, no key handling, no spreading,
no persistence, no network access and does not touch security software.
It only overwrites harmless synthetic files with a plain-text simulation banner.

Safety rules enforced in code (not an OS permission boundary):
  * writes are allowed ONLY inside Demo_Files, plus exactly one designated
    honeypot (Canary_Files/canary_01.txt) so the demo can trigger detection;
  * any path resolving elsewhere - including Protected_Backup - is refused;
  * it imports only config constants and sim_registry, never the backup/restore code;
  * it refuses to run unless the demo environment has been initialized.

On start it registers its own PID (sim_registry.register_self). That explicit
registration is what lets CanaryGate stop *this* process in the demo. It is not
a general way of attributing file changes to arbitrary processes.

Also contains SimulatorLauncher, used by the dashboard backend to start it.
"""
import argparse
import random
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import psutil

import config as C
import sim_registry

BANNER = ("[CANARYGATE SAFE SIMULATION]\n"
          "This file was overwritten by the harmless CanaryGate simulator at {ts}.\n"
          "Original content is preserved in the protected demo backup.\n"
          "No real encryption was performed.\n")


# --------------------------------------------------------------------------
# Safety guard
# --------------------------------------------------------------------------
class SimulatorSafetyError(Exception):
    pass


def _resolved(path):
    return Path(path).resolve()


def _inside(path, root):
    try:
        _resolved(path).relative_to(_resolved(root))
        return True
    except ValueError:
        return False


def assert_allowed(path, allow_honeypot=False):
    p = _resolved(path)
    if _inside(p, C.BACKUP_DIR):
        raise SimulatorSafetyError(f"Simulator may never touch the backup: {p}")
    if _inside(p, C.DEMO_DIR):
        return p
    if allow_honeypot and p == _resolved(C.CANARY_DIR / C.CANARY_NAMES[0]):
        return p
    raise SimulatorSafetyError(f"Path outside the demo sandbox refused: {p}")


# --------------------------------------------------------------------------
# Simulator process
# --------------------------------------------------------------------------
def run_simulation(total_files, honeypot_after, delay, touch_honeypot, run_id):
    if not C.DEMO_DIR.is_dir() or not C.BASELINE_FILE.exists():
        print("Demo environment is not initialized - refusing to run.", file=sys.stderr)
        return 2

    sim_registry.clear_status()
    reg = sim_registry.register_self(run_id)
    sim_registry.write_status(pid=reg["pid"], state="running", run_id=run_id,
                              planned=total_files, files_modified=0,
                              honeypot_touched=False, started_at=reg["registered_at"])

    targets = sorted(p for p in C.DEMO_DIR.rglob("*") if p.is_file())
    random.Random(42).shuffle(targets)           # fixed seed -> repeatable demo
    targets = targets[:max(0, total_files)]

    modified = 0
    honeypot_done = not touch_honeypot
    try:
        for path in targets:
            if not honeypot_done and modified >= honeypot_after:
                hp = assert_allowed(C.CANARY_DIR / C.CANARY_NAMES[0], allow_honeypot=True)
                with open(hp, "a", encoding="utf-8") as fh:
                    fh.write("[SIMULATION] honeypot touched\n")
                honeypot_done = True
                sim_registry.write_status(honeypot_touched=True)
                time.sleep(delay)
            safe = assert_allowed(path)
            with open(safe, "w", encoding="utf-8") as fh:
                fh.write(BANNER.format(ts=datetime.now().isoformat(timespec="seconds")))
            modified += 1
            sim_registry.write_status(files_modified=modified, last_file=safe.name)
            time.sleep(delay)
        if not honeypot_done:        # fewer files than honeypot_after: still trigger once
            hp = assert_allowed(C.CANARY_DIR / C.CANARY_NAMES[0], allow_honeypot=True)
            with open(hp, "a", encoding="utf-8") as fh:
                fh.write("[SIMULATION] honeypot touched\n")
            sim_registry.write_status(honeypot_touched=True)
        sim_registry.write_status(state="completed", files_modified=modified)
        return 0
    except SimulatorSafetyError as exc:
        sim_registry.write_status(state="refused", error=str(exc))
        print(f"SAFETY STOP: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        sim_registry.write_status(state="error", error=str(exc))
        print(f"Simulator error: {exc}", file=sys.stderr)
        return 1


# --------------------------------------------------------------------------
# Launcher (used by app.py; contains no restore/backup logic)
# --------------------------------------------------------------------------
def _terminate_process_tree(proc):
    """Best-effort cleanup for the venv redirector and any real child."""
    try:
        parent = psutil.Process(proc.pid)
        children = parent.children(recursive=True)
    except psutil.Error:
        children = []
        parent = None
    for child in children:
        try:
            child.terminate()
        except psutil.Error:
            pass
    try:
        if parent is not None and parent.is_running():
            parent.terminate()
        elif proc.poll() is None:
            proc.terminate()
    except (psutil.Error, OSError):
        pass
    try:
        psutil.wait_procs(children, timeout=3)
    except psutil.Error:
        pass


class SimulatorLauncher:
    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._registered_pid = None

    def is_running(self):
        with self._lock:
            if self._proc is not None and self._proc.poll() is None:
                return True
            # On Windows, venv python.exe is a small redirector: Popen.pid is
            # the redirector, while the simulator registers the real child PID.
            # Fall back to the registered PID so the dashboard and Reset still
            # see a running simulation.
            reg = sim_registry.read_registry()
            if reg and self._registered_pid and reg.get("pid") == self._registered_pid:
                try:
                    return (psutil.pid_exists(self._registered_pid)
                            and psutil.Process(self._registered_pid).create_time()
                            == reg.get("create_time"))
                except psutil.Error:
                    return False
            return False

    def launch(self, total_files, honeypot_after, delay, touch_honeypot, run_id, on_exit=None):
        """Returns (ok, message, pid). Refuses a second concurrent instance."""
        with self._lock:
            if self._proc is not None and self._proc.poll() is None:
                return False, "A simulator is already running.", self._proc.pid
            self._registered_pid = None
            sim_registry.clear_registry()
            sim_registry.clear_status()
            cmd = [sys.executable, str(Path(__file__).resolve()),
                   "--files", str(int(total_files)),
                   "--honeypot-after", str(int(honeypot_after)),
                   "--delay", str(float(delay)),
                   "--run-id", str(run_id)]
            if not touch_honeypot:
                cmd.append("--no-honeypot")
            try:
                log = open(C.SIM_LOG_FILE, "w", encoding="utf-8")
                proc = subprocess.Popen(cmd, cwd=str(C.BASE_DIR), stdin=subprocess.DEVNULL,
                                        stdout=log, stderr=subprocess.STDOUT)
            except OSError as exc:
                return False, f"Could not start simulator: {exc}", None
            self._proc = proc

        # Wait for the simulator to register its own PID. Accept the run_id as
        # well as the PID: on Windows a venv python.exe redirector means Popen's
        # pid can differ from the simulator's own os.getpid().
        deadline = time.time() + 10
        reg = None
        while time.time() < deadline:
            reg = sim_registry.read_registry()
            if reg and (reg.get("pid") == proc.pid
                        or str(reg.get("run_id")) == str(run_id)):
                break
            if proc.poll() is not None:
                # The redirector may have exited after spawning the real child;
                # give the registry one final read before declaring failure.
                reg = sim_registry.read_registry()
                break
            time.sleep(0.05)
        if not reg or (reg.get("pid") != proc.pid
                       and str(reg.get("run_id")) != str(run_id)):
            _terminate_process_tree(proc)
            return False, "Simulator did not register its PID; aborted.", proc.pid
        self._registered_pid = reg.get("pid")

        def _wait():
            code = proc.wait()           # also reaps the child (no zombie)
            if on_exit:
                try:
                    on_exit(code)
                except Exception as exc:
                    print(f"on_exit error: {exc}", file=sys.stderr)

        threading.Thread(target=_wait, daemon=True).start()
        return True, "Simulator started and registered its PID.", proc.pid


def _main():
    ap = argparse.ArgumentParser(description="CanaryGate SAFE simulator (demo only)")
    ap.add_argument("--files", type=int, default=C.SIM_DEFAULT_FILES)
    ap.add_argument("--honeypot-after", type=int, default=C.SIM_DEFAULT_HONEYPOT_AFTER)
    ap.add_argument("--delay", type=float, default=C.SIM_DEFAULT_DELAY)
    ap.add_argument("--no-honeypot", action="store_true")
    ap.add_argument("--run-id", default="manual")
    a = ap.parse_args()
    sys.exit(run_simulation(a.files, a.honeypot_after, a.delay, not a.no_honeypot, a.run_id))


if __name__ == "__main__":
    _main()
