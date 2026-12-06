"""
Thread-safe event store + shared application state.

The monitoring thread, response thread, simulator waiter thread and Flask
request threads all read/write through these two objects, so every access is
guarded by a lock. Events are persisted to logs/events.json (atomic replace).
"""
import copy
import json
import os
import sys
import threading
import time
from datetime import datetime

import config as C


def now_iso():
    return datetime.now().isoformat(timespec="milliseconds")


def _replace_with_retry(src, dst, attempts=10):
    """os.replace() can transiently fail on Windows while AV/indexers hold a handle."""
    last_exc = None
    for attempt in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError as exc:
            last_exc = exc
            time.sleep(min(0.05 * (attempt + 1), 0.4))
    if last_exc is not None:
        raise last_exc


def atomic_write_json(path, obj):
    path = os.fspath(path)
    tmp = f"{path}.tmp.{os.getpid()}.{threading.get_ident()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)
    _replace_with_retry(tmp, path)


class EventStore:
    def __init__(self, path=C.EVENTS_FILE, max_events=1000):
        self.path = path
        self.max_events = max_events
        self._lock = threading.Lock()
        self._events = []
        self._next_id = 1

    def add(self, etype, message, severity="info", **details):
        ts = datetime.now()
        with self._lock:
            ev = {
                "id": self._next_id,
                "ts": ts.isoformat(timespec="milliseconds"),
                "time": ts.strftime("%H:%M:%S"),
                "type": etype,
                "severity": severity,
                "message": message,
                "details": details,
            }
            self._next_id += 1
            self._events.append(ev)
            if len(self._events) > self.max_events:
                self._events = self._events[-self.max_events:]
            self._persist_locked()
        return ev

    def list(self, limit=300):
        with self._lock:
            return copy.deepcopy(self._events[-limit:])

    def clear(self):
        with self._lock:
            self._events = []
            self._persist_locked()  # id counter keeps increasing on purpose

    def _persist_locked(self):
        try:
            atomic_write_json(self.path, self._events)
        except OSError as exc:  # never crash the app because logging failed
            print(f"[CanaryGate] could not persist events: {exc}", file=sys.stderr)


def fresh_response():
    return {
        "source": None,          # "automated" | "manual"
        "incident_id": None,
        "stage": "idle",         # idle|terminating|analyzing|restoring|verifying|complete
        "process_status": "—",
        "process_detail": "",
        "modified": 0,
        "restored": 0,
        "failed": 0,
        "verification": "—",
        "final_status": "—",
    }


class AppState:
    def __init__(self):
        self.lock = threading.RLock()
        self.initialized = False
        self.init_message = ""
        self.monitoring_active = False
        self.threat_status = C.THREAT_NONE
        self.latest_alert = None
        self.response = fresh_response()
        self.response_running = False
        self.restoring = False          # CanaryGate itself is writing files
        self.suppress_until = 0.0
        self.sim_blocked = False        # set on incident, cleared after verified restore
        self.runs = []                  # one record per simulator run (scenario comparison)
        self.current_run_id = None
        self.incident_count = 0
        self.last_incident_id = None

    # -- generic helpers ---------------------------------------------------
    def set(self, **kw):
        with self.lock:
            for k, v in kw.items():
                setattr(self, k, v)

    def update_response(self, **kw):
        with self.lock:
            self.response.update(kw)

    def is_suppressed(self):
        """True while CanaryGate's own writes may still be producing fs events."""
        with self.lock:
            return self.restoring or time.time() < self.suppress_until

    def end_self_writes(self):
        with self.lock:
            self.restoring = False
            self.suppress_until = time.time() + C.SELF_EVENT_GRACE_SEC

    # -- scenario run bookkeeping -----------------------------------------
    def new_run(self, **fields):
        with self.lock:
            run = {"run_id": len(self.runs) + 1}
            run.update(fields)
            self.runs.append(run)
            self.current_run_id = run["run_id"]
            return run["run_id"]

    def update_run(self, run_id, **fields):
        with self.lock:
            for run in self.runs:
                if run["run_id"] == run_id:
                    run.update(fields)
                    return True
        return False

    def get_run(self, run_id):
        with self.lock:
            for run in self.runs:
                if run["run_id"] == run_id:
                    return copy.deepcopy(run)
        return None

    def snapshot(self):
        with self.lock:
            return {
                "initialized": self.initialized,
                "init_message": self.init_message,
                "monitoring_active": self.monitoring_active,
                "threat_status": self.threat_status,
                "latest_alert": copy.deepcopy(self.latest_alert),
                "response": copy.deepcopy(self.response),
                "response_running": self.response_running,
                "sim_blocked": self.sim_blocked,
                "runs": copy.deepcopy(self.runs),
                "last_incident_id": self.last_incident_id,
            }
