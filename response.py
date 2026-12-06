"""
Response engine (Component B).

Workflow after a honeypot alert:
  1. confirm the event belongs to the demo sandbox
  2. look up the PID the simulator registered, verify its identity, terminate ONLY it
  3. confirm it stopped
  4. hash-compare every monitored file against the baseline
  5. restore changed files from Protected_Backup
  6. verify each restored file by SHA-256, then re-scan everything
  7. record an incident report built from what actually happened

Honest limits (also shown in the README/dashboard):
  * killing a process does not undo file changes - restoring is a separate step;
  * the PID comes from the simulator's own registration, not from Watchdog;
  * Protected_Backup is a demo backup, not an immutable one.
"""
import json
import re
import threading
import time
from datetime import datetime

import psutil

import config as C
import file_manager as fm
import sim_registry
from events import atomic_write_json, now_iso


class ResponseEngine:
    def __init__(self, store, state):
        self.store = store
        self.state = state

    # ======================================================================
    # Entry point called by the monitor
    # ======================================================================
    def start(self, alert):
        """Atomically begin an incident. Returns False if one is already running."""
        st = self.state
        reg = sim_registry.read_registry()
        pid = reg.get("pid") if reg else None
        with st.lock:
            if st.response_running:
                return False
            if not fm.is_within(C.BASE_DIR / alert["path"], C.CANARY_DIR):
                self.store.add(C.EV_ERROR, "Alert path is outside the demo sandbox — ignored", "error",
                               path=alert["path"])
                return False
            st.incident_count += 1
            incident_id = f"INC-{datetime.now():%Y%m%d-%H%M%S}-{st.incident_count:02d}"
            st.response_running = True
            st.sim_blocked = True          # no further simulation until recovered
            st.threat_status = C.THREAT_DETECTED
            st.last_incident_id = incident_id
            st.latest_alert = dict(alert, incident_id=incident_id, registered_simulator_pid=pid)
            resp = {"source": "automated", "incident_id": incident_id, "stage": "terminating",
                    "process_status": "In progress…", "process_detail": "", "modified": 0,
                    "restored": 0, "failed": 0, "verification": "Pending…", "final_status": "In progress…"}
            st.response = resp

        self.store.add(C.EV_ALERT,
                       f"Security Alert: honeypot {alert['honeypot']} was unexpectedly {alert['change']}. "
                       f"Classification: {C.CLASSIFICATION}",
                       "critical", incident_id=incident_id, honeypot=alert["honeypot"],
                       registered_simulator_pid=pid, explanation=alert["explanation"])
        threading.Thread(target=self._run, args=(alert, incident_id, pid), daemon=True,
                         name=f"response-{incident_id}").start()
        return True

    # ======================================================================
    # Process handling (only the registered simulator, only after identity check)
    # ======================================================================
    @staticmethod
    def _alive(proc):
        try:
            return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            return False
        except psutil.Error:
            return True  # cannot tell -> treat as alive (never report false success)

    def _verify_identity(self, reg):
        """The registered PID must still be the same process that registered itself."""
        import os
        pid = reg["pid"]
        if pid in (os.getpid(), os.getppid()) or pid <= 1:
            return None, "registered PID is CanaryGate itself or a system PID"
        try:
            proc = psutil.Process(pid)
        except psutil.NoSuchProcess:
            return None, "gone"
        try:
            if abs(proc.create_time() - reg["create_time"]) > 1.0:
                return None, "PID was reused by a different process (creation time differs)"
            cmd = " ".join(proc.cmdline())
            if "simulator.py" not in cmd:
                return None, f"process command line is not the simulator ({cmd[:60]!r})"
        except psutil.AccessDenied:
            return None, "access denied while verifying identity"
        except psutil.NoSuchProcess:
            return None, "gone"
        return proc, "ok"

    def terminate_registered_simulator(self):
        """Returns dict(status, detail, pid). Never raises."""
        reg = sim_registry.read_registry()
        if not reg or "pid" not in reg:
            return {"status": C.PROC_NONE_REGISTERED, "pid": None,
                    "detail": "No simulator PID is registered (honeypot may have been changed by something else)."}
        pid = reg["pid"]
        proc, why = self._verify_identity(reg)
        if proc is None:
            if why == "gone":
                return {"status": C.PROC_ALREADY_EXITED, "pid": pid,
                        "detail": f"PID {pid} had already exited before termination."}
            return {"status": C.PROC_IDENTITY_MISMATCH, "pid": pid, "detail": why}
        try:
            self.store.add(C.EV_PROCESS, f"Simulator process termination initiated (PID {pid})",
                           "warning", pid=pid)
            proc.terminate()
            deadline = time.time() + 3
            while time.time() < deadline and self._alive(proc):
                time.sleep(0.05)
            if self._alive(proc):
                proc.kill()
                deadline = time.time() + 2
                while time.time() < deadline and self._alive(proc):
                    time.sleep(0.05)
            if self._alive(proc):
                return {"status": C.PROC_FAILED, "pid": pid,
                        "detail": f"PID {pid} is still running after terminate and kill."}
            sim_registry.clear_registry()
            return {"status": C.PROC_TERMINATED, "pid": pid, "detail": f"PID {pid} confirmed stopped."}
        except psutil.NoSuchProcess:
            return {"status": C.PROC_ALREADY_EXITED, "pid": pid, "detail": f"PID {pid} exited on its own."}
        except psutil.AccessDenied as exc:
            return {"status": C.PROC_FAILED, "pid": pid, "detail": f"access denied: {exc}"}
        except Exception as exc:
            return {"status": C.PROC_FAILED, "pid": pid, "detail": f"{type(exc).__name__}: {exc}"}

    # ======================================================================
    # Shared recovery core (automated incident + manual restore button)
    # ======================================================================
    def _recover(self, source):
        """
        Compare to baseline, restore, verify. Returns dict with the real counts.
        """
        baseline = fm.load_baseline()
        if not baseline:
            return {"error": "No baseline hashes found — cannot verify anything.",
                    "modified": [], "restored": [], "failed": [], "rearmed": [], "remaining": None}
        self.state.update_response(stage="analyzing")
        changes = fm.find_changes(baseline)
        demo_changed = changes["demo"]
        canary_changed = changes["canary"]
        self.store.add(C.EV_ANALYSIS,
                       f"Modified files identified: {len(demo_changed)} of {changes['demo_total']} demo files "
                       f"differ from baseline" + (f"; {len(canary_changed)} honeypot(s) changed" if canary_changed else ""),
                       "warning" if demo_changed or canary_changed else "info",
                       modified=len(demo_changed), honeypots_changed=len(canary_changed),
                       files=[k for k, _ in demo_changed][:50])
        self.state.update_response(modified=len(demo_changed), stage="restoring")

        restored, failed, rearmed = [], [], []
        with self.state.lock:
            self.state.restoring = True     # monitor ignores our own writes
        try:
            for key, status in demo_changed:
                ok, detail = fm.restore_file(key, baseline)
                (restored if ok else failed).append((key, detail))
                if not ok:
                    self.store.add(C.EV_ERROR, f"Could not restore {key}: {detail}", "error", file=key)
            for key, status in canary_changed:
                ok, detail = fm.restore_file(key, baseline)
                if ok:
                    rearmed.append(key)
                else:
                    failed.append((key, detail))
                    self.store.add(C.EV_ERROR, f"Could not re-arm honeypot {key}: {detail}", "error", file=key)
        finally:
            self.state.end_self_writes()

        self.state.update_response(restored=len(restored), failed=len(failed), stage="verifying")
        if demo_changed or canary_changed:
            self.store.add(C.EV_RESTORE,
                           f"File restoration finished: {len(restored)} restored, {len(failed)} failed"
                           + (f", {len(rearmed)} honeypot(s) re-armed" if rearmed else ""),
                           "success" if not failed else "error",
                           restored=len(restored), failed=len(failed), rearmed=len(rearmed))

        # Independent verification: re-scan everything against the baseline.
        remaining = fm.find_changes(baseline)
        left = remaining["demo"] + remaining["canary"]
        return {"error": None, "modified": [k for k, _ in demo_changed], "restored": restored,
                "failed": failed, "rearmed": rearmed, "remaining": left}

    @staticmethod
    def _verification_text(rec):
        if rec["error"]:
            return "Failed — " + rec["error"]
        if rec["failed"] or rec["remaining"]:
            n = len(set([k for k, _ in rec["failed"]] + [k for k, _ in rec["remaining"]]))
            return f"Failed — {n} file(s) still differ from baseline"
        if not rec["modified"] and not rec["rearmed"]:
            return "Not needed — all files already matched baseline"
        if not rec["modified"]:
            return (f"Successful — no demo files had changed; {len(rec['rearmed'])} honeypot(s) "
                    f"re-armed and match baseline SHA-256")
        return (f"Successful — {len(rec['restored'])} restored file(s) match baseline SHA-256"
                + (f"; {len(rec['rearmed'])} honeypot(s) re-armed" if rec["rearmed"] else ""))

    # ======================================================================
    # Automated incident workflow
    # ======================================================================
    def _run(self, alert, incident_id, registered_pid):
        st = self.state
        run_id = st.current_run_id
        started = time.time()
        try:
            self.store.add(C.EV_RESPONSE, f"Response workflow started for {incident_id}", "warning",
                           incident_id=incident_id)
            st.threat_status = C.THREAT_RESPONDING
            proc_res = self.terminate_registered_simulator()
            proc_ok = proc_res["status"] in (C.PROC_TERMINATED, C.PROC_ALREADY_EXITED)
            self.store.add(C.EV_PROCESS, f"{proc_res['status']}: {proc_res['detail']}",
                           "success" if proc_ok else ("warning" if proc_res["status"] == C.PROC_NONE_REGISTERED else "error"),
                           pid=proc_res["pid"], status=proc_res["status"])
            st.update_response(process_status=proc_res["status"], process_detail=proc_res["detail"])
            if run_id and proc_res["status"] == C.PROC_TERMINATED:
                st.update_run(run_id, stopped_by_canarygate=True, outcome="Stopped by CanaryGate")

            rec = self._recover("automated")
            verification = self._verification_text(rec)
            all_ok = not rec["error"] and not rec["failed"] and not rec["remaining"]
            self.store.add(C.EV_VERIFY, f"Recovery verification: {verification}",
                           "success" if all_ok else "error")

            # Final status - success is only reported when verification confirms it.
            if proc_res["status"] in (C.PROC_FAILED, C.PROC_IDENTITY_MISMATCH):
                final = C.FINAL_NOT_CONTAINED
            elif not all_ok:
                final = C.FINAL_RECOVERY_INCOMPLETE
            elif proc_res["status"] == C.PROC_NONE_REGISTERED:
                final = C.FINAL_NO_SIMULATOR
            elif not rec["modified"]:
                final = C.FINAL_CONTAINED_NO_CHANGES
            else:
                final = C.FINAL_CONTAINED
            # "Contained" means a registered simulator was actually stopped (or already gone)
            # AND recovery verified. An alert with nothing to stop stays "attention required".
            contained = final in (C.FINAL_CONTAINED, C.FINAL_CONTAINED_NO_CHANGES)

            incident = {
                "incident_id": incident_id,
                "classification": C.CLASSIFICATION,
                "detection_method": C.DETECTION_METHOD,
                "detected_at": alert["detected_at"],
                "completed_at": now_iso(),
                "response_seconds": round(time.time() - started, 2),
                "triggered_file": alert["honeypot"],
                "honeypot_change": alert["change"],
                "simulator_pid": registered_pid,
                "process_status": proc_res["status"],
                "process_detail": proc_res["detail"],
                "modified_files": len(rec["modified"]),
                "modified_list": rec["modified"],
                "restored_files": len(rec["restored"]),
                "failed_files": [{"file": k, "reason": r} for k, r in rec["failed"]],
                "honeypots_rearmed": len(rec["rearmed"]),
                "remaining_differences": [k for k, _ in (rec["remaining"] or [])],
                "verification": verification,
                "final_status": final,
            }
            self._save_incident(incident)
            st.update_response(stage="complete", modified=len(rec["modified"]),
                               restored=len(rec["restored"]), failed=len(rec["failed"]),
                               verification=verification, final_status=final)
            with st.lock:
                st.threat_status = C.THREAT_CONTAINED if contained else C.THREAT_ATTENTION
                if all_ok and proc_ok:
                    st.sim_blocked = False   # safe to simulate again
            if run_id:
                st.update_run(run_id, incident_id=incident_id, modified_vs_baseline=len(rec["modified"]),
                              restored=len(rec["restored"]), verification=verification, final_status=final)
            sev = "success" if contained else ("warning" if all_ok else "error")
            self.store.add(C.EV_INCIDENT, f"Incident {incident_id}: {final}",
                           sev, incident_id=incident_id,
                           modified=len(rec["modified"]), restored=len(rec["restored"]))
        except Exception as exc:
            self.store.add(C.EV_ERROR, f"Response workflow crashed: {type(exc).__name__}: {exc}", "error")
            st.update_response(stage="complete", final_status=C.FINAL_ERROR,
                               verification=f"Failed — {exc}")
            with st.lock:
                st.threat_status = C.THREAT_ATTENTION
        finally:
            with st.lock:
                st.response_running = False
                st.restoring = False

    # ======================================================================
    # Manual "Restore Demo Files" button
    # ======================================================================
    def restore_demo_files(self):
        st = self.state
        with st.lock:
            if st.response_running:
                return False, "A response workflow is running."
            st.response_running = True      # reuse the flag as a mutual-exclusion guard
            st.response = {"source": "manual", "incident_id": None, "stage": "analyzing",
                           "process_status": "n/a (manual restore)", "process_detail": "",
                           "modified": 0, "restored": 0, "failed": 0,
                           "verification": "Pending…", "final_status": "In progress…"}
        try:
            self.store.add(C.EV_RESTORE, "Manual restore of demo files started", "info")
            rec = self._recover("manual")
            verification = self._verification_text(rec)
            all_ok = not rec["error"] and not rec["failed"] and not rec["remaining"]
            final = ("Manual Restore Complete — Demo Files Verified" if all_ok
                     else "MANUAL RESTORE INCOMPLETE — See Event Log")
            st.update_response(stage="complete", modified=len(rec["modified"]), restored=len(rec["restored"]),
                               failed=len(rec["failed"]), verification=verification, final_status=final)
            self.store.add(C.EV_VERIFY, f"Recovery verification: {verification}",
                           "success" if all_ok else "error")
            with st.lock:
                if all_ok:
                    st.threat_status = C.THREAT_NONE
                    st.sim_blocked = False
                else:
                    st.threat_status = C.THREAT_ATTENTION
            # Manual Restore is cleanup, not an automated response. Do NOT copy
            # its restored/verification values into a Scenario A run: that row must
            # stay blank because CanaryGate never responded in Scenario A.
            return all_ok, final
        except Exception as exc:
            self.store.add(C.EV_ERROR, f"Manual restore crashed: {type(exc).__name__}: {exc}", "error")
            return False, f"Restore error: {exc}"
        finally:
            with st.lock:
                st.response_running = False
                st.restoring = False

    # ======================================================================
    # Incident persistence + report rendering
    # ======================================================================
    def _save_incident(self, incident):
        try:
            try:
                with open(C.INCIDENTS_FILE, "r", encoding="utf-8") as fh:
                    items = json.load(fh)
            except (OSError, ValueError):
                items = []
            items.append(incident)
            atomic_write_json(C.INCIDENTS_FILE, items)
        except OSError as exc:
            self.store.add(C.EV_ERROR, f"Could not save incident report: {exc}", "error")


_ID_RE = re.compile(r"^INC-[0-9]{8}-[0-9]{6}-[0-9]{2}$")


def valid_incident_id(s):
    return bool(_ID_RE.match(s or ""))


def load_incidents():
    try:
        with open(C.INCIDENTS_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def render_incident_text(inc):
    failed = inc.get("failed_files") or []
    lines = [
        "INCIDENT REPORT", "=" * 60,
        f"Incident ID:            {inc['incident_id']}",
        f"Detection Timestamp:    {inc['detected_at']}",
        "",
        "Threat Classification:", f"  {inc['classification']}",
        "Detection Method:", f"  {inc['detection_method']}",
        "Triggered File:", f"  {inc['triggered_file']} ({inc['honeypot_change']})",
        "Registered Simulator PID:", f"  {inc['simulator_pid'] if inc['simulator_pid'] else 'none registered'}",
        "Modified Files (hash differs from baseline):", f"  {inc['modified_files']}",
        "Restored Files:", f"  {inc['restored_files']}",
        "Honeypots Re-armed:", f"  {inc['honeypots_rearmed']}",
        "Process Status:", f"  {inc['process_status']} — {inc['process_detail']}",
        "Recovery Verification:", f"  {inc['verification']}",
        "Final Status:", f"  {inc['final_status']}",
        "",
        f"Response time: {inc['response_seconds']} s",
    ]
    if failed:
        lines += ["", "Files that could not be restored:"] + [f"  - {f['file']}: {f['reason']}" for f in failed]
    if inc.get("modified_list"):
        lines += ["", "Modified files identified:"] + [f"  - {k}" for k in inc["modified_list"][:40]]
    lines += ["", "-" * 60,
              "Scope notes: this is a controlled demonstration. The simulator PID came from the",
              "simulator's own registration (Watchdog cannot attribute changes to a process).",
              "A honeypot hit is an indicator, not proof of ransomware. Some files may be",
              "modified before detection. Protected_Backup is a demo backup, not an immutable one."]
    return "\n".join(lines) + "\n"
