"""
Tiny PID-registration module shared by the simulator and CanaryGate.

This is the *controlled demonstration* mechanism from the spec: the simulator
explicitly registers its own PID (plus its process creation time, so a recycled
PID can be told apart). It is NOT process attribution for arbitrary malware.

The simulator imports only this module and config constants - it has no code
path to the backup/restore logic in file_manager.py.
"""
import json
import os
from pathlib import Path

import psutil

import config as C
from events import atomic_write_json, now_iso


def register_self(run_id=None):
    proc = psutil.Process(os.getpid())
    record = {
        "pid": proc.pid,
        "create_time": proc.create_time(),
        "script": str(Path(__file__).resolve().parent / "simulator.py"),
        "run_id": run_id,
        "registered_at": now_iso(),
    }
    atomic_write_json(C.SIM_REGISTRY_FILE, record)
    return record


def read_registry():
    try:
        with open(C.SIM_REGISTRY_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def clear_registry():
    try:
        C.SIM_REGISTRY_FILE.unlink()
    except FileNotFoundError:
        pass
    except OSError:
        pass


def write_status(**fields):
    cur = read_status() or {}
    cur.update(fields)
    cur["updated_at"] = now_iso()
    try:
        atomic_write_json(C.SIM_STATUS_FILE, cur)
    except OSError:
        # Progress telemetry must never kill the simulator; the next write retries.
        pass


def read_status():
    try:
        with open(C.SIM_STATUS_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def clear_status():
    try:
        C.SIM_STATUS_FILE.unlink()
    except OSError:
        pass
