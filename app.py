"""
CanaryGate - local web dashboard + API (Flask).

Run:  python app.py      then open  http://127.0.0.1:5000

Monitoring (Watchdog thread), response (worker thread) and the simulator
(separate subprocess) all run off the request thread, so Flask never blocks.
Dashboard numbers come from the event store, the incident log and live
SHA-256 comparisons against the baseline - nothing is hardcoded.
"""
import re
import threading
from datetime import datetime

from flask import Flask, Response, jsonify, render_template, request

import config as C
import file_manager as fm
import risk
import sim_registry
import snapshot_manager as snaps
from events import EventStore, AppState, fresh_response
from monitor import MonitoringEngine
from response import (ResponseEngine, load_incidents, render_incident_text,
                      valid_incident_id)
from simulator import SimulatorLauncher

app = Flask(__name__)

store = EventStore()
state = AppState()
response_engine = ResponseEngine(store, state)
monitor = MonitoringEngine(store, state, response_engine.start)
launcher = SimulatorLauncher()
ops_lock = threading.Lock()      # one user-triggered operation at a time


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def reply(ok, message, code=None, **extra):
    body = {"ok": ok, "message": message}
    body.update(extra)
    return jsonify(body), (code if code else (200 if ok else 409))


def _modified_rows(changes):
    """Live list for the attack view, including when monitoring is OFF."""
    rows = []
    if not changes:
        return rows
    for key, status in changes["demo"]:
        path = C.BASE_DIR / key
        try:
            stamp = datetime.fromtimestamp(path.stat().st_mtime).strftime("%H:%M:%S")
        except OSError:
            stamp = ""
        rows.append({"file": key, "status": status, "time": stamp})
    return rows


@app.before_request
def _json_only_posts():
    # Cheap guard: browsers cannot send cross-site JSON POSTs without a CORS preflight.
    if request.method == "POST" and not request.is_json:
        return reply(False, "POST requests must be application/json.", 415)


@app.errorhandler(Exception)
def _unhandled(exc):
    from werkzeug.exceptions import HTTPException
    if isinstance(exc, HTTPException):
        return reply(False, exc.description, exc.code)
    store.add(C.EV_ERROR, f"Unhandled server error: {type(exc).__name__}: {exc}", "error")
    return reply(False, f"Internal error: {exc}", 500)


def bootstrap(start_monitoring=True):
    """Step 1 of the workflow: init environment, event log, monitor."""
    store.clear()
    sim_registry.clear_registry()
    sim_registry.clear_status()
    store.add(C.EV_SYSTEM, "CanaryGate starting — event log initialized", "info")
    res = fm.initialize_environment()
    state.set(initialized=fm.environment_initialized(), init_message=res["message"])
    sev = {"created": "success", "already_initialized": "info"}.get(res["status"], "error")
    store.add(C.EV_SYSTEM, res["message"], sev, status=res["status"])
    if state.initialized and start_monitoring:
        monitor.start()
    if state.initialized:
        snaps.start_scheduler()
    return res


def _sim_exited(run_id, incidents_before, code):
    """Runs in the launcher's waiter thread when the simulator process ends."""
    status = sim_registry.read_status() or {}
    reported = status.get("files_modified")
    run = state.get_run(run_id) or {}
    fields = {"exit_code": code, "sim_reported_modified": reported}
    if code == 0:
        fields["outcome"] = "Ran to completion"
    elif not state.response_running and not run.get("stopped_by_canarygate"):
        fields["outcome"] = f"Ended abnormally (exit code {code})"
    no_response = state.incident_count == incidents_before
    if no_response and code == 0 and not state.response_running:
        fields["modified_vs_baseline"] = len(fm.find_changes()["demo"])
    state.update_run(run_id, **fields)
    msg = (f"Simulator process ended (exit code {code}); simulator's own counter: "
           f"{reported if reported is not None else '?'} files written")
    if no_response and code == 0:
        msg += " — no automated response was triggered"
    store.add(C.EV_SIM_FINISHED, msg, "warning" if no_response and code == 0 else "info",
              exit_code=code, reported=reported)
    sim_registry.clear_registry()


def _clamp(value, lo, hi, default, cast=int):
    try:
        return max(lo, min(hi, cast(value)))
    except (TypeError, ValueError):
        return default


def _sim_block_reason(changes):
    if not state.initialized:
        return "Demo environment is not initialized."
    if state.response_running:
        return "A response workflow is running."
    if launcher.is_running():
        return "A simulator is already running."
    if state.sim_blocked:
        return "Recovery is pending — use Restore Demo Files or Reset first."
    if changes and (changes["demo"] or changes["canary"]):
        return ("Scenario A files differ from baseline — use Restore Demo Files or Reset Demo Environment first. "
                "Restore is cleanup and does not change Scenario A's response fields.")
    return None


# --------------------------------------------------------------------------
# pages + read APIs
# --------------------------------------------------------------------------
@app.get("/")
def dashboard():
    return render_template("dashboard.html")


@app.get("/api/status")
def api_status():
    snap = state.snapshot()
    changes = fm.find_changes() if snap["initialized"] else None
    sim_running = launcher.is_running()
    sim_status = sim_registry.read_status() or {}
    if not sim_running and sim_status.get("state") == "running":
        # The process is gone but never wrote a final state: it was killed.
        sim_status["state"] = "terminated (did not finish)"
    reg = sim_registry.read_registry()
    events = store.list(1)
    block_reason = _sim_block_reason(changes)
    dirty = bool(changes and (changes["demo"] or changes["canary"]))
    busy = snap["response_running"] or sim_running
    resp = snap["response"]
    counts = {"monitored_files": changes["demo_total"] if changes else 0,
              "honeypots": changes["canary_total"] if changes else 0,
              "modified_now": len(changes["demo"]) if changes else 0,
              "honeypots_changed": len(changes["canary"]) if changes else 0}
    snapshot_items = snaps.list_snapshots(limit=1)
    snapshot_age = snaps.latest_snapshot_age_seconds()
    return jsonify({
        "initialized": snap["initialized"],
        "init_message": snap["init_message"],
        "monitoring": {"active": snap["monitoring_active"],
                       "label": "Monitoring Active" if snap["monitoring_active"] else "Monitoring Stopped"},
        "counts": counts,
        "modified_files": _modified_rows(changes),
        "risk": risk.compute_risk(counts, snap["monitoring_active"], snap["threat_status"], resp, snapshot_age),
        "snapshots": {
            "count": len(snaps.list_snapshots()),
            "latest": snapshot_items[0] if snapshot_items else None,
            "backup": snaps.backup_summary(),
            "interval_seconds": C.SNAPSHOT_INTERVAL_SEC,
        },
        "threat_status": snap["threat_status"],
        "latest_alert": snap["latest_alert"],
        "response": resp,
        "response_running": snap["response_running"],
        "simulator": {"running": sim_running,
                      "pid": (reg or {}).get("pid") if sim_running else sim_status.get("pid"),
                      "state": ("running" if sim_running else sim_status.get("state", "idle")),
                      "reported_modified": sim_status.get("files_modified"),
                      "planned": sim_status.get("planned"),
                      "honeypot_touched": sim_status.get("honeypot_touched", False)},
        "runs": snap["runs"],
        "last_event_time": events[-1]["time"] if events else None,
        "last_incident_id": snap["last_incident_id"],
        "flags": {
            "can_start_monitoring": snap["initialized"] and not snap["monitoring_active"] and not snap["response_running"],
            "can_stop_monitoring": snap["monitoring_active"] and not snap["response_running"],
            "can_simulate": block_reason is None,
            "simulate_blocked_reason": block_reason,
            "can_restore": snap["initialized"] and not busy and (dirty or snap["sim_blocked"]),
            "can_reset": not busy,
            "can_view_report": bool(snap["last_incident_id"]),
            "busy": busy,
        },
    })


@app.get("/api/events")
def api_events():
    limit = _clamp(request.args.get("limit"), 1, 500, 300)
    return jsonify(store.list(limit))


@app.get("/api/snapshots")
def api_snapshots():
    return jsonify({
        "ok": True,
        "snapshots": snaps.list_snapshots(refresh=True),
        "backup": snaps.backup_summary(),
        "interval_seconds": C.SNAPSHOT_INTERVAL_SEC,
        "keep": C.SNAPSHOT_KEEP,
    })


@app.post("/api/snapshots/create")
def api_snapshot_create():
    result = snaps.create_snapshot("manual")
    if not result.get("ok"):
        return reply(False, result.get("error", "Snapshot failed."))
    info = result["snapshot"]
    store.add(C.EV_SYSTEM, f"Read-only snapshot created: {info['id']}", "success", snapshot=info)
    return reply(True, f"Read-only snapshot created: {info['id']}", snapshot=info)


@app.get("/api/snapshots/<snapshot_id>/verify")
def api_snapshot_verify(snapshot_id):
    if not re.fullmatch(r"[0-9A-Za-z_.-]+", snapshot_id):
        return reply(False, "Invalid snapshot id.", 400)
    result = snaps.verify_snapshot(snapshot_id)
    return jsonify(result), (200 if result.get("ok") else 409)


@app.get("/api/backup")
def api_backup():
    return jsonify({
        "ok": True,
        "summary": snaps.backup_summary(),
        "files": snaps.backup_inventory(),
        "note": "Protected_Backup is a local demo backup folder, not an immutable backup.",
    })


@app.get("/api/incident/latest")
def api_incident_latest():
    items = load_incidents()
    if not items:
        return reply(False, "No incident has been recorded yet.", 404)
    return jsonify({"ok": True, "incident": items[-1], "text": render_incident_text(items[-1])})


@app.get("/api/incident/<incident_id>")
def api_incident(incident_id):
    if not valid_incident_id(incident_id):
        return reply(False, "Invalid incident id.", 400)
    for inc in load_incidents():
        if inc["incident_id"] == incident_id:
            return jsonify({"ok": True, "incident": inc, "text": render_incident_text(inc)})
    return reply(False, "Incident not found.", 404)


@app.get("/api/incident/<incident_id>/download")
def api_incident_download(incident_id):
    if not valid_incident_id(incident_id):
        return reply(False, "Invalid incident id.", 400)
    for inc in load_incidents():
        if inc["incident_id"] == incident_id:
            return Response(render_incident_text(inc), mimetype="text/plain",
                            headers={"Content-Disposition": f"attachment; filename={incident_id}.txt"})
    return reply(False, "Incident not found.", 404)


# --------------------------------------------------------------------------
# actions
# --------------------------------------------------------------------------
@app.post("/api/monitoring/start")
def api_monitoring_start():
    if not state.initialized:
        return reply(False, "Demo environment is not initialized.")
    if state.response_running:
        return reply(False, "A response workflow is running.")
    ok, msg = monitor.start()
    return reply(ok, msg)


@app.post("/api/monitoring/stop")
def api_monitoring_stop():
    if state.response_running:
        return reply(False, "A response workflow is running.")
    ok, msg = monitor.stop()
    return reply(ok, msg)


@app.post("/api/simulate")
def api_simulate():
    if not ops_lock.acquire(blocking=False):
        return reply(False, "Another operation is in progress.")
    try:
        changes = fm.find_changes() if state.initialized else None
        reason = _sim_block_reason(changes)
        if reason:
            return reply(False, reason)
        body = request.get_json(silent=True) or {}
        files = _clamp(body.get("files"), 1, C.NUM_DEMO_FILES, C.SIM_DEFAULT_FILES)
        after = _clamp(body.get("honeypot_after"), 0, files, C.SIM_DEFAULT_HONEYPOT_AFTER)
        delay = _clamp(body.get("delay"), 0.05, 2.0, C.SIM_DEFAULT_DELAY, float)
        touch = bool(body.get("touch_honeypot", True))
        monitoring = monitor.is_running()
        # A new run starts from a clean slate so a previous incident's banner/numbers
        # are never mistaken for this run's results (the old report stays downloadable).
        # Done BEFORE launch so a very fast alert cannot be wiped afterwards.
        with state.lock:
            state.threat_status = C.THREAT_NONE
            state.latest_alert = None
            state.response = fresh_response()
        run_id = state.new_run(monitoring=monitoring, planned=files, honeypot_after=after,
                               touch_honeypot=touch, outcome="Running…", stopped_by_canarygate=False)
        before = state.incident_count
        ok, msg, pid = launcher.launch(files, after, delay, touch, run_id,
                                       on_exit=lambda code: _sim_exited(run_id, before, code))
        if not ok:
            state.update_run(run_id, outcome=f"Not started: {msg}")
            store.add(C.EV_ERROR, msg, "error")
            return reply(False, msg)
        store.add(C.EV_SIM_STARTED,
                  f"CONTROLLED SIMULATION started (PID {pid} registered) — monitoring "
                  f"{'ON' if monitoring else 'OFF'}; will modify up to {files} demo files"
                  + (f", touching a honeypot after {after}" if touch else ", honeypot untouched"),
                  "warning", pid=pid, monitoring=monitoring, files=files, honeypot_after=after)
        return reply(True, f"Safe simulation started (PID {pid}). Monitoring is {'ON' if monitoring else 'OFF'}.")
    finally:
        ops_lock.release()


@app.post("/api/restore")
def api_restore():
    if not ops_lock.acquire(blocking=False):
        return reply(False, "Another operation is in progress.")
    try:
        if not state.initialized:
            return reply(False, "Demo environment is not initialized.")
        if launcher.is_running():
            return reply(False, "The simulator is still running — wait for it to finish or let CanaryGate stop it.")
        ok, msg = response_engine.restore_demo_files()
        return reply(ok, msg)
    finally:
        ops_lock.release()


@app.post("/api/reset")
def api_reset():
    body = request.get_json(silent=True) or {}
    if body.get("confirm") is not True:
        return reply(False, "Reset requires explicit confirmation.", 400)
    if not ops_lock.acquire(blocking=False):
        return reply(False, "Another operation is in progress.")
    try:
        if state.response_running or launcher.is_running():
            return reply(False, "Cannot reset while the simulator or a response is running.")
        was_monitoring = monitor.is_running()
        if was_monitoring:
            monitor.stop()
        with state.lock:
            state.restoring = True
        try:
            res = fm.reset_environment()
        finally:
            state.end_self_writes()
        store.clear()
        sim_registry.clear_registry()
        sim_registry.clear_status()
        with state.lock:
            state.threat_status = C.THREAT_NONE
            state.latest_alert = None
            state.response = fresh_response()
            state.runs = []
            state.current_run_id = None
            state.sim_blocked = False
            state.last_incident_id = None
            state.initialized = fm.environment_initialized()
            state.init_message = res["message"]
        store.add(C.EV_SYSTEM, "Demo environment reset: " + res["message"],
                  "success" if res["status"] == "created" else "error")
        if res["status"] != "created":
            return reply(False, res["message"])
        if was_monitoring:
            monitor.start()
        return reply(True, "Demo environment reset. " + res["message"])
    finally:
        ops_lock.release()


if __name__ == "__main__":
    bootstrap()
    print(f"\n  CanaryGate dashboard: http://{C.HOST}:{C.PORT}\n"
          "  (local only — controlled demonstration, uses synthetic files only)\n")
    app.run(host=C.HOST, port=C.PORT, threaded=True, debug=False, use_reloader=False)
