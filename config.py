"""
CanaryGate shared configuration and the shared event/status schema.

Both developers import from here. Nothing in this file has side effects.

EVENT SCHEMA (every entry in logs/events.json):
{
  "id":       int,            # monotonically increasing
  "ts":       "ISO-8601",     # generated at the moment the event is recorded
  "time":     "HH:MM:SS",     # display time (local)
  "type":     one of the EV_* constants below,
  "severity": "info" | "warning" | "critical" | "success" | "error",
  "message":  str,            # human readable
  "details":  dict            # type-specific extras (file, pid, counts, ...)
}
"""
from pathlib import Path

# --------------------------------------------------------------------------
# Paths. Everything CanaryGate touches lives under BASE_DIR.
# --------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DEMO_DIR = BASE_DIR / "Demo_Files"
CANARY_DIR = BASE_DIR / "Canary_Files"
BACKUP_DIR = BASE_DIR / "Protected_Backup"
SNAPSHOT_DIR = BASE_DIR / "Snapshots"
LOGS_DIR = BASE_DIR / "logs"

EVENTS_FILE = LOGS_DIR / "events.json"
INCIDENTS_FILE = LOGS_DIR / "incidents.json"
BASELINE_FILE = LOGS_DIR / "baseline.json"
SIM_REGISTRY_FILE = LOGS_DIR / "simulator_registry.json"
SIM_STATUS_FILE = LOGS_DIR / "simulator_status.json"
SIM_LOG_FILE = LOGS_DIR / "simulator.log"

DEMO_SUBDIRS = ("Documents", "Finance", "Shared")
CANARY_NAMES = ("canary_01.txt", "canary_02.txt", "canary_03.txt")
NUM_DEMO_FILES = 40            # spec: roughly 30-100
TEMP_SUFFIX = ".cg_restore_tmp"  # CanaryGate's own temp files (ignored by monitor)

# Simulator defaults (all overridable from the dashboard)
SIM_DEFAULT_FILES = 20          # total ordinary files the simulator tries to modify
SIM_DEFAULT_HONEYPOT_AFTER = 5  # ordinary files modified before the honeypot is touched
SIM_DEFAULT_DELAY = 0.4         # seconds between file modifications

HOST = "127.0.0.1"             # local only, never exposed on the network
PORT = 5000

# Read-only point-in-time copies. One automatic snapshot per hour (and a manual
# button in the dashboard); files are marked read-only after the manifest is written.
SNAPSHOT_INTERVAL_SEC = 3600
SNAPSHOT_KEEP = 48             # keep two days of hourly snapshots
SNAPSHOT_MANIFEST = "manifest.json"
SNAPSHOT_INFO = "snapshot.json"

# Watchdog emits several events per write; ignore repeats inside this window.
DEDUP_WINDOW_SEC = 0.3
# After CanaryGate writes files itself (restore), ignore fs events for this long.
# Canaries are re-armed in place (not via os.replace), so a short grace is enough
# and a new simulation started immediately after Restore is not suppressed.
SELF_EVENT_GRACE_SEC = 1.0

# --------------------------------------------------------------------------
# Event types
# --------------------------------------------------------------------------
EV_SYSTEM = "SYSTEM"
EV_MONITOR_STARTED = "MONITOR_STARTED"
EV_MONITOR_STOPPED = "MONITOR_STOPPED"
EV_FILE_CREATED = "FILE_CREATED"
EV_FILE_MODIFIED = "FILE_MODIFIED"
EV_FILE_DELETED = "FILE_DELETED"
EV_FILE_MOVED = "FILE_MOVED"
EV_HONEYPOT = "HONEYPOT_TRIGGERED"
EV_ALERT = "SECURITY_ALERT"
EV_SIM_STARTED = "SIMULATOR_STARTED"
EV_SIM_FINISHED = "SIMULATOR_FINISHED"
EV_RESPONSE = "RESPONSE"
EV_PROCESS = "PROCESS_TERMINATION"
EV_ANALYSIS = "ANALYSIS"
EV_RESTORE = "RESTORE"
EV_VERIFY = "VERIFICATION"
EV_INCIDENT = "INCIDENT"
EV_ERROR = "ERROR"

# --------------------------------------------------------------------------
# Status vocabularies shown on the dashboard
# --------------------------------------------------------------------------
THREAT_NONE = "NO THREAT DETECTED"
THREAT_DETECTED = "THREAT DETECTED"
THREAT_RESPONDING = "RESPONDING"
THREAT_CONTAINED = "INCIDENT CONTAINED"
THREAT_ATTENTION = "ATTENTION REQUIRED"

CLASSIFICATION = "Potential Ransomware Activity"
DETECTION_METHOD = "Honeypot File Modification"

# Process termination outcomes
PROC_TERMINATED = "Terminated Successfully"
PROC_ALREADY_EXITED = "Simulator Had Already Exited"
PROC_NONE_REGISTERED = "No Registered Simulator Found"
PROC_IDENTITY_MISMATCH = "Not Terminated - PID Failed Identity Check"
PROC_FAILED = "Termination Failed"

# Final incident statuses
FINAL_CONTAINED = "Incident Contained — Demo Files Restored"
FINAL_CONTAINED_NO_CHANGES = "Incident Contained — No Demo Files Had Changed"
FINAL_NOT_CONTAINED = "NOT CONTAINED — Simulator Could Not Be Stopped"
FINAL_RECOVERY_INCOMPLETE = "RECOVERY INCOMPLETE — Some Files Not Restored"
FINAL_NO_SIMULATOR = "Alert Handled — No Registered Simulator To Stop"
FINAL_ERROR = "RESPONSE ERROR — See Event Log"
