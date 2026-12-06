"""
Read-only point-in-time snapshots and backup inventory.

A snapshot copies the current Demo_Files, Canary_Files and Protected_Backup into
Snapshots/<timestamp>/, writes a SHA-256 manifest, then marks the copy read-only.
This is a demo-level immutability guard, not an OS/cloud immutable backup.
"""
import hashlib
import json
import os
import shutil
import stat
import threading
import time
from datetime import datetime
from pathlib import Path

import config as C

_LOCK = threading.Lock()
_SCHEDULER = None
_CACHE_AT = 0.0
_CACHE = []


def _now_iso():
    return datetime.now().isoformat(timespec="seconds")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _next_id():
    base = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    candidate = base
    n = 2
    while (C.SNAPSHOT_DIR / candidate).exists():
        candidate = f"{base}_{n}"
        n += 1
    return candidate


def _force_rmtree(path):
    for p in sorted(path.rglob("*"), reverse=True):
        try:
            os.chmod(p, stat.S_IWRITE)
        except OSError:
            pass
    try:
        shutil.rmtree(path)
    except OSError:
        pass


def _read_info(directory):
    try:
        with open(directory / C.SNAPSHOT_INFO, "r", encoding="utf-8") as fh:
            info = json.load(fh)
        if isinstance(info, dict):
            return info
    except (OSError, ValueError):
        pass
    return None


def _invalidate():
    global _CACHE_AT, _CACHE
    _CACHE_AT = 0.0
    _CACHE = []


def list_snapshots(limit=None, refresh=False):
    """Return newest-first snapshot metadata, cached briefly for 1 s status polls."""
    global _CACHE_AT, _CACHE
    now = time.time()
    if not refresh and _CACHE and now - _CACHE_AT < 2.0:
        items = list(_CACHE)
    else:
        items = []
        if C.SNAPSHOT_DIR.is_dir():
            for directory in sorted(C.SNAPSHOT_DIR.iterdir(), reverse=True):
                if not directory.is_dir() or directory.name.startswith("."):
                    continue
                info = _read_info(directory)
                if info:
                    info["id"] = info.get("id") or directory.name
                    info["path"] = f"Snapshots/{directory.name}"
                    items.append(info)
        _CACHE_AT = now
        _CACHE = list(items)
    return items[:limit] if limit else items


def create_snapshot(reason="manual"):
    """Copy the demo state, write a manifest, and make the copy read-only."""
    with _LOCK:
        try:
            C.SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
            sid = _next_id()
            dest = C.SNAPSHOT_DIR / sid
            dest.mkdir()

            copied = 0
            total = 0
            for name in ("Demo_Files", "Canary_Files", "Protected_Backup"):
                src = C.BASE_DIR / name
                if not src.is_dir():
                    continue
                target = dest / name
                shutil.copytree(src, target)
                for p in target.rglob("*"):
                    if p.is_file():
                        copied += 1
                        total += p.stat().st_size

            files = []
            for p in sorted(dest.rglob("*")):
                if not p.is_file() or p.name in (C.SNAPSHOT_MANIFEST, C.SNAPSHOT_INFO):
                    continue
                files.append({
                    "path": p.relative_to(dest).as_posix(),
                    "size": p.stat().st_size,
                    "sha256": _sha256(p),
                })

            info = {
                "id": sid,
                "created_at": _now_iso(),
                "reason": reason,
                "file_count": copied,
                "total_bytes": total,
                "read_only": True,
                "manifest_entries": len(files),
                "note": "Demo snapshot: files are read-only, not an immutable OS/cloud backup.",
            }
            manifest = {"id": sid, "created_at": info["created_at"], "files": files}
            (dest / C.SNAPSHOT_MANIFEST).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            (dest / C.SNAPSHOT_INFO).write_text(json.dumps(info, indent=2), encoding="utf-8")

            # Mark files and directories read-only after the manifest is complete.
            for p in sorted(dest.rglob("*"), reverse=True):
                try:
                    os.chmod(p, stat.S_IREAD)
                except OSError:
                    pass
            try:
                os.chmod(dest, stat.S_IREAD)
            except OSError:
                pass

            _enforce_retention()
            _invalidate()
            return {"ok": True, "snapshot": info}
        except OSError as exc:
            return {"ok": False, "error": f"Snapshot failed: {exc}"}


def verify_snapshot(sid):
    directory = C.SNAPSHOT_DIR / sid
    manifest_path = directory / C.SNAPSHOT_MANIFEST
    if not manifest_path.is_file():
        return {"ok": False, "error": "Snapshot manifest not found."}
    try:
        with open(manifest_path, "r", encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        return {"ok": False, "error": f"Could not read manifest: {exc}"}

    missing, mismatched = [], []
    for item in manifest.get("files", []):
        target = directory / item["path"]
        if not target.is_file():
            missing.append(item["path"])
            continue
        try:
            if _sha256(target) != item["sha256"]:
                mismatched.append(item["path"])
        except OSError:
            missing.append(item["path"])
    ok = not missing and not mismatched
    return {
        "ok": ok,
        "snapshot_id": sid,
        "checked": len(manifest.get("files", [])),
        "missing": missing,
        "mismatched": mismatched,
        "message": "Snapshot verified: every file matches its manifest." if ok
                   else f"Snapshot failed verification: {len(missing)} missing, {len(mismatched)} mismatched.",
    }


def _enforce_retention():
    if C.SNAPSHOT_KEEP <= 0:
        return
    directories = [d for d in C.SNAPSHOT_DIR.iterdir() if d.is_dir()] if C.SNAPSHOT_DIR.is_dir() else []
    directories.sort(key=lambda p: p.name, reverse=True)
    for old in directories[C.SNAPSHOT_KEEP:]:
        _force_rmtree(old)


def latest_snapshot_age_seconds():
    items = list_snapshots(limit=1)
    if not items:
        return None
    try:
        created = datetime.fromisoformat(items[0]["created_at"])
        return max(0.0, (datetime.now() - created).total_seconds())
    except (KeyError, ValueError):
        return None


def backup_summary():
    files = [p for p in C.BACKUP_DIR.rglob("*") if p.is_file()] if C.BACKUP_DIR.is_dir() else []
    total = 0
    latest = None
    for p in files:
        try:
            st = p.stat()
            total += st.st_size
            latest = max(latest or 0, st.st_mtime)
        except OSError:
            pass
    return {
        "files": len(files),
        "total_bytes": total,
        "latest_mtime": datetime.fromtimestamp(latest).isoformat(timespec="seconds") if latest else None,
        "path": "Protected_Backup",
        "read_only": False,
    }


def backup_inventory(limit=200):
    items = []
    if C.BACKUP_DIR.is_dir():
        for p in sorted(C.BACKUP_DIR.rglob("*")):
            if not p.is_file():
                continue
            try:
                st = p.stat()
                items.append({
                    "path": p.relative_to(C.BASE_DIR).as_posix(),
                    "size": st.st_size,
                    "mtime": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                    "sha256": _sha256(p),
                    "read_only": not bool(st.st_mode & stat.S_IWRITE),
                })
            except OSError:
                continue
            if len(items) >= limit:
                break
    return items


def _scheduler_loop():
    # First snapshot at startup, then one per interval.
    if not list_snapshots(limit=1):
        create_snapshot("startup")
    while True:
        time.sleep(60)
        age = latest_snapshot_age_seconds()
        if age is None or age >= C.SNAPSHOT_INTERVAL_SEC:
            create_snapshot("hourly")


def start_scheduler():
    global _SCHEDULER
    with _LOCK:
        if _SCHEDULER is not None and _SCHEDULER.is_alive():
            return
        _SCHEDULER = threading.Thread(target=_scheduler_loop, name="snapshot-scheduler", daemon=True)
        _SCHEDULER.start()
