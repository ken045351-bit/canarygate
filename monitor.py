"""
Monitoring engine (Component A) built on Watchdog.

What it does:  watches Demo_Files and Canary_Files, records events, hashes
modified ordinary files against the baseline, and raises an alert when a
honeypot is modified / deleted / moved.

What it does NOT do: Watchdog reports *that* a file changed, not *which process*
changed it. This module never claims to know the responsible process.
"""
import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

import config as C
import file_manager as fm
from events import now_iso


class _Handler(FileSystemEventHandler):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine

    # Only these four are handled; opened/closed events are ignored on purpose.
    def on_created(self, event):
        self.engine.handle("created", event)

    def on_modified(self, event):
        self.engine.handle("modified", event)

    def on_deleted(self, event):
        self.engine.handle("deleted", event)

    def on_moved(self, event):
        self.engine.handle("moved", event)


class MonitoringEngine:
    def __init__(self, store, state, on_honeypot):
        """
        on_honeypot(alert: dict) -> bool   (True if a response workflow was started)
        """
        self.store = store
        self.state = state
        self.on_honeypot = on_honeypot
        self._observer = None
        self._lock = threading.Lock()
        self._recent = {}
        self._baseline = {}

    # -- lifecycle ---------------------------------------------------------
    def is_running(self):
        with self._lock:
            return self._observer is not None and self._observer.is_alive()

    def start(self):
        with self._lock:
            if self._observer is not None and self._observer.is_alive():
                return False, "Monitoring is already running."
            missing = [d for d in (C.DEMO_DIR, C.CANARY_DIR) if not d.is_dir()]
            if missing:
                return False, "Demo directories are missing. Reset the demo environment first."
            self._baseline = fm.load_baseline()
            try:
                obs = Observer()
                handler = _Handler(self)
                obs.schedule(handler, str(C.DEMO_DIR), recursive=True)
                obs.schedule(handler, str(C.CANARY_DIR), recursive=True)
                obs.daemon = True
                obs.start()
            except Exception as exc:  # watchdog backend problems must not crash the app
                self.store.add(C.EV_ERROR, f"Could not start file monitor: {exc}", "error")
                return False, f"Could not start monitor: {exc}"
            self._observer = obs
        self.state.set(monitoring_active=True)
        n_demo = sum(1 for k in self._baseline if not fm.is_canary_key(k))
        n_can = len(self._baseline) - n_demo
        self.store.add(C.EV_MONITOR_STARTED,
                       f"Monitoring started — watching {n_demo} demo files and {n_can} honeypots",
                       "success", monitored_files=n_demo, honeypots=n_can)
        return True, "Monitoring started."

    def stop(self):
        """Stops the Watchdog observer only. Never touches any other process."""
        with self._lock:
            obs, self._observer = self._observer, None
        if obs is None:
            return False, "Monitoring is not running."
        try:
            # On Windows the observer can still hold directory handles briefly
            # after stop(); unschedule and wait for the thread to actually exit
            # before callers delete/recreate the watched directories.
            obs.unschedule_all()
            obs.stop()
            obs.join(timeout=10)
            deadline = time.time() + 5
            while obs.is_alive() and time.time() < deadline:
                time.sleep(0.1)
        except Exception as exc:
            self.store.add(C.EV_ERROR, f"Error while stopping monitor: {exc}", "error")
        self.state.set(monitoring_active=False)
        self.store.add(C.EV_MONITOR_STOPPED, "Monitoring stopped", "warning")
        return True, "Monitoring stopped."

    # -- event handling ----------------------------------------------------
    def _is_duplicate(self, kind, path):
        now = time.time()
        key = (kind, path)
        with self._lock:
            last = self._recent.get(key)
            self._recent[key] = now
            if len(self._recent) > 500:
                self._recent = {k: t for k, t in self._recent.items() if now - t < 5}
        return last is not None and now - last < C.DEDUP_WINDOW_SEC

    def handle(self, kind, event):
        try:
            if event.is_directory or self.state.is_suppressed():
                return
            src = event.src_path
            dest = getattr(event, "dest_path", None) or None
            if str(src).endswith(C.TEMP_SUFFIX) or (dest and str(dest).endswith(C.TEMP_SUFFIX)):
                return
            if self._is_duplicate(kind, src):
                return
            canary_path = next((p for p in (src, dest) if p and fm.is_within(p, C.CANARY_DIR)), None)
            if canary_path and kind != "created":
                self._honeypot(kind, canary_path, src, dest)
            else:
                self._ordinary(kind, src, dest)
        except Exception as exc:  # a bad event must never kill the observer thread
            self.store.add(C.EV_ERROR, f"Monitor error handling {kind} event: {exc}", "error")

    def _rel(self, path):
        try:
            return fm.rel_key(path)
        except (ValueError, OSError):
            return str(path)

    def _ordinary(self, kind, src, dest):
        rel = self._rel(src)
        if kind == "created":
            self.store.add(C.EV_FILE_CREATED, f"File created: {rel}", "info", file=rel)
        elif kind == "deleted":
            self.store.add(C.EV_FILE_DELETED, f"File deleted: {rel}", "warning", file=rel)
        elif kind == "moved":
            self.store.add(C.EV_FILE_MOVED, f"File moved: {rel} → {self._rel(dest) if dest else '?'}",
                           "warning", file=rel, dest=self._rel(dest) if dest else None)
        elif kind == "modified":
            expected = self._baseline.get(rel)
            current = fm.sha256_file(src)
            if expected is None:
                self.store.add(C.EV_FILE_MODIFIED, f"File modified: {rel} (no baseline hash)",
                               "info", file=rel)
            elif current is None:
                self.store.add(C.EV_FILE_MODIFIED, f"File modified: {rel} (could not read to hash)",
                               "warning", file=rel)
            elif current != expected:
                self.store.add(
                    C.EV_FILE_MODIFIED,
                    f"Suspicious file modification: {rel} — content differs from baseline "
                    f"(hash cannot tell a user edit from malware)",
                    "warning", file=rel, hash_differs=True, attribution="unknown")
            else:
                self.store.add(C.EV_FILE_MODIFIED,
                               f"File touched: {rel} — content matches baseline", "info",
                               file=rel, hash_differs=False)

    def _honeypot(self, kind, canary_path, src, dest):
        name = Path(canary_path).name
        rel = self._rel(canary_path)
        # A restore/re-arm can produce a late "modified" or "deleted" event.
        # If the canary's current bytes already match the baseline, this is our
        # own write, not an attacker. Do not create a second, empty incident.
        expected = self._baseline.get(rel)
        if expected is not None and fm.sha256_file(canary_path) == expected:
            self.store.add(C.EV_FILE_MODIFIED,
                           f"Honeypot event ignored: {name} still matches baseline (self-write)",
                           "info", honeypot=name, change=kind)
            return
        detected_at = now_iso()
        self.store.add(C.EV_HONEYPOT, f"Honeypot {kind}: {name}", "critical",
                       honeypot=name, path=rel, change=kind)
        alert = {
            "honeypot": name,
            "path": rel,
            "change": kind,
            "detected_at": detected_at,
            "classification": C.CLASSIFICATION,
            "detection_method": C.DETECTION_METHOD,
            "explanation": (f"A protected honeypot file was unexpectedly {kind}. "
                            "This activity may indicate unauthorized or suspicious file access. "
                            "It is an indicator, not proof of ransomware."),
        }
        started = self.on_honeypot(alert)
        if not started:
            self.store.add(C.EV_RESPONSE,
                           f"Additional honeypot event ({name}) during an active response — logged only",
                           "info", honeypot=name)
