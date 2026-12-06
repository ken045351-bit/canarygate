"""
File management: demo-file generation, honeypots, backup, SHA-256 baseline,
change detection, verified restore, and the (strictly scoped) reset.

Every path CanaryGate writes or deletes is checked against the sandbox
(Demo_Files, Canary_Files, Protected_Backup) before use.
"""
import hashlib
import json
import os
import random
import shutil
import stat
import time
from pathlib import Path

import config as C
from events import atomic_write_json, now_iso


class SafetyError(Exception):
    pass


# --------------------------------------------------------------------------
# Path safety
# --------------------------------------------------------------------------
def is_within(path, root):
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except (ValueError, OSError):
        return False


def assert_restore_target(path):
    """Restore targets must be inside Demo_Files or Canary_Files. Nothing else."""
    if not (is_within(path, C.DEMO_DIR) or is_within(path, C.CANARY_DIR)):
        raise SafetyError(f"Refusing to touch path outside demo sandbox: {path}")


def rel_key(path):
    """Stable key used in baseline/backup: posix path relative to BASE_DIR."""
    return Path(path).resolve().relative_to(C.BASE_DIR).as_posix()


def is_canary_key(key):
    return key.startswith("Canary_Files/")


# --------------------------------------------------------------------------
# Hashing
# --------------------------------------------------------------------------
def sha256_file(path, retries=3):
    """SHA-256 of a file, or None if it cannot be read (e.g. locked mid-write)."""
    for attempt in range(retries):
        try:
            h = hashlib.sha256()
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    h.update(chunk)
            return h.hexdigest()
        except (PermissionError, OSError):
            time.sleep(0.05)
    return None


# --------------------------------------------------------------------------
# Content generation (deterministic, harmless)
# --------------------------------------------------------------------------
_WORDS = ("quarterly budget vendor schedule review draft approved pending meeting "
          "action item client report forecast inventory shipment contract invoice "
          "policy training audit roadmap milestone summary notes update").split()


def _sentence(rng, n=9):
    return " ".join(rng.choice(_WORDS) for _ in range(n)).capitalize() + "."


def _document_text(i, rng):
    lines = [f"MEETING NOTES #{i:02d}", "(synthetic demo data - not a real document)", ""]
    lines += [f"- {_sentence(rng)}" for _ in range(14)]
    return "\n".join(lines) + "\n"


def _finance_text(i, rng):
    lines = ["date,account,description,amount"]
    for d in range(1, 22):
        lines.append(f"2026-01-{d:02d},ACC-{rng.randint(1000, 9999)},"
                     f"{rng.choice(_WORDS)} {rng.choice(_WORDS)},{rng.randint(50, 9000)}.{rng.randint(0, 99):02d}")
    return "\n".join(lines) + "\n"


def _shared_text(i, rng):
    lines = [f"SHARED PROJECT NOTE #{i:02d}", "(synthetic demo data)", ""]
    lines += [f"* {_sentence(rng, 11)}" for _ in range(12)]
    return "\n".join(lines) + "\n"


def _canary_text(name):
    return (f"CANARYGATE HONEYPOT FILE ({name})\n"
            "This file is a decoy. No legitimate user or program needs to change it.\n"
            "Any modification, deletion or move of this file raises a security alert.\n")


def generate_demo_files(count=C.NUM_DEMO_FILES):
    n_docs = int(count * 0.4)
    n_fin = int(count * 0.4)
    n_shared = count - n_docs - n_fin
    plan = (("Documents", "meeting_notes", "txt", n_docs, _document_text),
            ("Finance", "ledger_export", "csv", n_fin, _finance_text),
            ("Shared", "project_note", "txt", n_shared, _shared_text))
    created = []
    for sub, stem, ext, n, maker in plan:
        folder = C.DEMO_DIR / sub
        folder.mkdir(parents=True, exist_ok=True)
        for i in range(1, n + 1):
            path = folder / f"{stem}_{i:02d}.{ext}"
            if not path.exists():
                rng = random.Random(f"{sub}-{i}")
                path.write_text(maker(i, rng), encoding="utf-8")
            created.append(path)
    return created


def generate_canaries():
    C.CANARY_DIR.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in C.CANARY_NAMES:
        path = C.CANARY_DIR / name
        if not path.exists():
            path.write_text(_canary_text(name), encoding="utf-8")
        paths.append(path)
    return paths


# --------------------------------------------------------------------------
# Baseline + backup
# --------------------------------------------------------------------------
def list_monitored_files():
    files = []
    for root in (C.DEMO_DIR, C.CANARY_DIR):
        if root.exists():
            files += [p for p in sorted(root.rglob("*")) if p.is_file()]
    return files


def compute_baseline():
    return {rel_key(p): sha256_file(p) for p in list_monitored_files()}


def save_baseline(files):
    atomic_write_json(C.BASELINE_FILE, {"created_at": now_iso(), "files": files})


def load_baseline():
    try:
        with open(C.BASELINE_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh).get("files", {})
    except (OSError, ValueError):
        return {}


def create_backup():
    """Copy Demo_Files and Canary_Files into Protected_Backup, keeping structure."""
    for p in list_monitored_files():
        dest = C.BACKUP_DIR / rel_key(p)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)


def backup_has_files():
    return C.BACKUP_DIR.exists() and any(p.is_file() for p in C.BACKUP_DIR.rglob("*"))


def environment_initialized():
    # Missing individual files count as *changes* (find_changes), not "uninitialized".
    return bool(load_baseline()) and backup_has_files()


def initialize_environment(overwrite_backup=False):
    """
    Returns dict(status=..., message=...). status is one of:
      created | already_initialized | backup_exists_needs_confirmation | error
    An existing backup is never overwritten unless overwrite_backup=True
    (the UI's Reset action, after a confirm dialog, is the only caller that does).
    """
    try:
        for d in (C.DEMO_DIR, C.CANARY_DIR, C.BACKUP_DIR, C.LOGS_DIR):
            d.mkdir(parents=True, exist_ok=True)
        if load_baseline() and backup_has_files():
            return {"status": "already_initialized",
                    "message": "Existing demo environment, baseline and backup kept."}
        if backup_has_files() and not overwrite_backup:
            return {"status": "backup_exists_needs_confirmation",
                    "message": "A backup already exists but the baseline is missing. "
                               "Use Reset Demo Environment (with confirmation) to rebuild."}
        if overwrite_backup and C.BACKUP_DIR.exists():
            _wipe_dir(C.BACKUP_DIR)
            C.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        demo = generate_demo_files()
        canaries = generate_canaries()
        baseline = compute_baseline()
        if any(v is None for v in baseline.values()):
            return {"status": "error", "message": "Could not hash some freshly created files."}
        create_backup()                       # backup BEFORE any simulation
        for key, h in baseline.items():       # backup must match the baseline
            if sha256_file(C.BACKUP_DIR / key) != h:
                return {"status": "error", "message": f"Backup verification failed for {key}"}
        save_baseline(baseline)
        return {"status": "created",
                "message": f"Created {len(demo)} demo files, {len(canaries)} honeypots, "
                           f"SHA-256 baseline and protected backup."}
    except (OSError, SafetyError) as exc:
        return {"status": "error", "message": f"Initialization failed: {exc}"}


# --------------------------------------------------------------------------
# Reset (strictly scoped deletion)
# --------------------------------------------------------------------------
_WIPEABLE = {"Demo_Files", "Canary_Files", "Protected_Backup"}


def _rmtree_with_retry(path, attempts=12):
    """Remove a tree, tolerating short-lived Windows handle locks.

    Watchdog can keep a directory handle open for a moment after stop(); a
    single rmtree() then fails with WinError 5. Retry with a small backoff and
    clear read-only bits so Reset is reliable on Windows as well as Linux.
    """
    path = Path(path)
    last_exc = None
    for attempt in range(attempts):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except OSError as exc:
            last_exc = exc
            if not path.exists():
                return
            for child in [path, *path.rglob("*")]:
                try:
                    os.chmod(child, stat.S_IWRITE)
                except OSError:
                    pass
            time.sleep(min(0.2 * (attempt + 1), 1.0))
    if last_exc is not None:
        raise last_exc


def _wipe_dir(path):
    path = Path(path)
    if (path.parent.resolve() != C.BASE_DIR or path.name not in _WIPEABLE
            or path.is_symlink()):
        raise SafetyError(f"Refusing to delete {path}")
    if path.exists():
        _rmtree_with_retry(path)


def reset_environment():
    """Delete ONLY the three demo directories + CanaryGate's own state files, then rebuild."""
    try:
        for d in (C.DEMO_DIR, C.CANARY_DIR, C.BACKUP_DIR):
            _wipe_dir(d)
        for f in (C.BASELINE_FILE, C.SIM_REGISTRY_FILE, C.SIM_STATUS_FILE, C.INCIDENTS_FILE):
            try:
                f.unlink()
            except FileNotFoundError:
                pass
    except (OSError, SafetyError) as exc:
        return {"status": "error", "message": f"Reset failed: {exc}"}
    return initialize_environment(overwrite_backup=True)


# --------------------------------------------------------------------------
# Change detection + restore
# --------------------------------------------------------------------------
def find_changes(baseline=None):
    """
    Compare every monitored file against its baseline hash.
    Returns {"demo": [(key, status)], "canary": [(key, status)], "demo_total", "canary_total"}
    status: modified | missing | unreadable. A hash only proves CONTENT changed,
    never WHO changed it.
    """
    baseline = baseline if baseline is not None else load_baseline()
    demo, canary = [], []
    demo_total = canary_total = 0
    for key, expected in baseline.items():
        path = C.BASE_DIR / key
        if is_canary_key(key):
            canary_total += 1
        else:
            demo_total += 1
        if not path.exists():
            status = "missing"
        else:
            h = sha256_file(path)
            if h is None:
                status = "unreadable"
            elif h != expected:
                status = "modified"
            else:
                continue
        (canary if is_canary_key(key) else demo).append((key, status))
    return {"demo": demo, "canary": canary, "demo_total": demo_total, "canary_total": canary_total}


def _replace_with_retry(src, dst, attempts=10):
    """os.replace() can fail transiently on Windows while AV/indexers hold a handle."""
    last_exc = None
    for attempt in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError as exc:
            last_exc = exc
            time.sleep(min(0.1 * (attempt + 1), 0.5))
    if last_exc is not None:
        raise last_exc


def restore_file(key, baseline):
    """
    Restore one file from Protected_Backup and verify by SHA-256.
    Returns (ok: bool, detail: str).
    """
    dest = C.BASE_DIR / key
    src = C.BACKUP_DIR / key
    try:
        assert_restore_target(dest)
        expected = baseline.get(key)
        if expected is None:
            return False, "no baseline hash recorded"
        if not src.exists():
            return False, "backup copy missing"
        if sha256_file(src) != expected:
            return False, "backup copy failed integrity check (does not match baseline)"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if is_canary_key(key):
            # Re-arm the canary in place. os.replace() on Windows emits a
            # spurious "deleted" event for the destination, which used to
            # create a second empty incident right after recovery.
            shutil.copy2(src, dest)
        else:
            tmp = dest.with_name(dest.name + C.TEMP_SUFFIX)
            shutil.copy2(src, tmp)
            _replace_with_retry(tmp, dest)
        if sha256_file(dest) != expected:
            return False, "restored file hash does not match baseline"
        return True, "restored and hash-verified"
    except PermissionError as exc:
        return False, f"permission error: {exc}"
    except (OSError, SafetyError) as exc:
        return False, f"{type(exc).__name__}: {exc}"
