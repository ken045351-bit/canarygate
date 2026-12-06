"""Transparent 0-100 current-risk score for the dashboard."""
import config as C


def _level(score):
    if score >= 75:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 25:
        return "MEDIUM"
    if score > 0:
        return "LOW"
    return "NONE"


def compute_risk(counts, monitoring_active, threat_status, response, snapshot_age_seconds):
    score = 0
    factors = []

    modified = int(counts.get("modified_now", 0) or 0)
    total = max(1, int(counts.get("monitored_files", 0) or 0))
    if modified:
        points = min(45, round(45 * modified / total))
        score += points
        factors.append({"label": f"{modified} of {total} demo files differ from baseline", "points": points})

    honeypots = int(counts.get("honeypots_changed", 0) or 0)
    if honeypots:
        score += 30
        factors.append({"label": f"{honeypots} honeypot file(s) changed", "points": 30})

    if not monitoring_active:
        score += 15
        factors.append({"label": "Monitoring is stopped", "points": 15})

    failed = int((response or {}).get("failed", 0) or 0)
    if failed:
        score += 20
        factors.append({"label": f"{failed} file(s) could not be restored", "points": 20})

    if threat_status == C.THREAT_ATTENTION:
        score += 15
        factors.append({"label": "Previous response needs attention", "points": 15})

    if snapshot_age_seconds is None:
        score += 10
        factors.append({"label": "No read-only snapshot available", "points": 10})
    elif snapshot_age_seconds > 7200:
        score += 5
        factors.append({"label": "Latest snapshot is older than 2 hours", "points": 5})

    score = max(0, min(100, score))
    return {
        "score": score,
        "level": _level(score),
        "factors": factors,
        "snapshot_age_seconds": snapshot_age_seconds,
        "explanation": "Current exposure, not a prediction. Historical incidents stay in the Incident Report.",
    }
