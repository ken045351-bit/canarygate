"use strict";
// All dynamic text goes through textContent (never innerHTML) so file names can't inject markup.
const $ = (id) => document.getElementById(id);
const setText = (id, v, cls) => {
  const el = $(id);
  el.textContent = (v === null || v === undefined || v === "") ? "—" : String(v);
  if (cls !== undefined) el.className = (el.className.includes("strong") ? "strong " : "") + cls;
};

let lastStatus = null, lastEventKey = "", pollFailures = 0;

async function api(path, method = "GET", body) {
  const opt = { method, headers: {} };
  if (method === "POST") { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body || {}); }
  const res = await fetch(path, opt);
  let data = {};
  try { data = await res.json(); } catch (_) { data = { ok: false, message: "Unexpected server response." }; }
  return data;
}

function toast(msg, kind) {
  const t = document.createElement("div");
  t.className = "toast " + (kind || "");
  t.textContent = msg;
  $("toasts").appendChild(t);
  setTimeout(() => t.remove(), 5000);
}

// ---------------------------------------------------------------- status
function bannerFor(s) {
  const t = s.threat_status;
  let cls = "ok", sub = "";
  if (!s.initialized) { cls = "attention"; sub = "Demo environment is not initialized."; }
  else if (t === "THREAT DETECTED" || t === "RESPONDING") {
    cls = "alert"; sub = "Potential Ransomware Activity — automated response in progress.";
  } else if (t === "INCIDENT CONTAINED") {
    cls = "contained"; sub = s.response.final_status;
  } else if (t === "ATTENTION REQUIRED") {
    cls = "attention"; sub = s.response.final_status + " — review the Response Center and event log.";
  } else {
    sub = s.monitoring.active
      ? "Monitoring Active — watching demo files and honeypots. (Detection, not prevention.)"
      : "Monitoring is stopped — file changes are not being detected or responded to.";
  }
  const b = $("banner");
  b.className = "banner " + cls;
  $("bannerStatus").textContent = s.initialized ? t : "NOT INITIALIZED";
  $("bannerSub").textContent = sub;
}

function renderStatus(s) {
  lastStatus = s;
  bannerFor(s);

  const pill = $("monPill");
  pill.textContent = "Monitoring: " + (s.monitoring.active ? "Active" : "Stopped");
  pill.className = "pill " + (s.monitoring.active ? "on" : "off");

  const iw = $("initWarning");
  if (!s.initialized) { iw.textContent = s.init_message || "Demo environment is not initialized."; iw.classList.remove("hidden"); }
  else iw.classList.add("hidden");

  setText("tMon", s.monitoring.label, s.monitoring.active ? "good" : "warn");
  setText("tFiles", s.counts.monitored_files);
  setText("tCanary", s.counts.honeypots);
  setText("tModified", s.counts.modified_now, s.counts.modified_now ? "warn" : "");
  setText("tLast", s.last_event_time);
  renderRisk(s.risk);

  // Threat detection
  const a = s.latest_alert;
  if (a) {
    setText("aMsg", "Honeypot " + a.change + " — " + a.classification, "bad");
    setText("aFile", a.honeypot);
    setText("aTime", a.detected_at);
    setText("aClass", a.classification);
    $("aWhy").textContent = a.explanation;
  } else {
    setText("aMsg", "None", ""); setText("aFile", ""); setText("aTime", ""); setText("aClass", "");
    $("aWhy").textContent = "A honeypot hit is an indicator, not proof of ransomware.";
  }
  setText("aPid", a && a.registered_simulator_pid ? a.registered_simulator_pid : (a ? "none registered" : ""));

  // Response center
  const r = s.response;
  const active = r.stage;
  const order = ["terminating", "analyzing", "restoring", "verifying", "complete"];
  document.querySelectorAll("#stages li").forEach((li) => {
    const idx = order.indexOf(li.dataset.s), cur = order.indexOf(active);
    li.className = cur < 0 ? "" : (idx < cur || active === "complete" ? "done" : (idx === cur ? "active" : ""));
  });
  const procOk = /Terminated|Already/.test(r.process_status);
  setText("rProc", r.process_detail ? r.process_status + " — " + r.process_detail : r.process_status,
          procOk ? "good" : (/Failed|Not Terminated/.test(r.process_status) ? "bad" : ""));
  setText("rMod", r.stage === "idle" ? "" : r.modified);
  setText("rRes", r.stage === "idle" ? "" : r.restored, r.restored ? "good" : "");
  setText("rFail", r.stage === "idle" ? "" : r.failed, r.failed ? "bad" : "");
  setText("rVer", r.verification, /^Successful/.test(r.verification) ? "good" : (/^Failed/.test(r.verification) ? "bad" : ""));
  const fin = r.final_status || "—";
  setText("rFinal", fin, /^(Incident Contained|Manual Restore Complete)/.test(fin) ? "good"
                          : (/NOT CONTAINED|INCOMPLETE|ERROR/.test(fin) ? "bad" : ""));

  // Simulator
  const sim = s.simulator;
  setText("sState", sim.running ? "Running (controlled simulation)" : sim.state);
  setText("sPid", sim.pid);
  setText("sCount", sim.reported_modified === null || sim.reported_modified === undefined ? "" :
          sim.reported_modified + (sim.planned ? " / " + sim.planned : ""));

  // Buttons
  const f = s.flags;
  $("bStart").disabled = !f.can_start_monitoring;
  $("bStop").disabled = !f.can_stop_monitoring;
  $("bSim").disabled = !f.can_simulate;
  $("bSim").title = f.simulate_blocked_reason || "";
  $("bRestore").disabled = !f.can_restore;
  $("bReport").disabled = !f.can_view_report;
  $("bReset").disabled = !f.can_reset;
  $("simWhy").textContent = f.simulate_blocked_reason ? "Run Safe Simulation unavailable: " + f.simulate_blocked_reason : "";

  renderComparison(s.runs);
}

function renderRisk(r) {
  if (!r) {
    setText("tRisk", "—");
    $("tRiskLevel").textContent = "—";
    $("tRiskLevel").className = "";
    $("riskFill").style.width = "0%";
    $("riskFill").className = "risk-fill";
    $("riskFactors").replaceChildren(emptyLi("Risk score unavailable."));
    return;
  }
  const level = String(r.level || "NONE").toLowerCase();
  setText("tRisk", r.score);
  $("tRisk").className = level;
  $("tRiskLevel").textContent = r.level || "NONE";
  $("tRiskLevel").className = level;
  $("riskFill").style.width = Math.max(0, Math.min(100, Number(r.score) || 0)) + "%";
  $("riskFill").className = "risk-fill " + level;

  const ul = $("riskFactors");
  ul.replaceChildren();
  if (!r.factors || !r.factors.length) {
    const li = document.createElement("li");
    li.textContent = "No active risk factors.";
    ul.appendChild(li);
    return;
  }
  r.factors.forEach((f) => {
    const li = document.createElement("li");
    li.textContent = f.label + " (+" + f.points + ")";
    ul.appendChild(li);
  });
}

function fmtBytes(n) {
  n = Number(n) || 0;
  if (n < 1024) return n + " B";
  if (n < 1024 * 1024) return (n / 1024).toFixed(1) + " KB";
  return (n / (1024 * 1024)).toFixed(1) + " MB";
}

function fmtStamp(value) {
  if (!value) return "—";
  return String(value).replace("T", " ").slice(0, 19);
}

async function refreshSnapshots() {
  try {
    const data = await api("/api/snapshots");
    if (!data.ok) return;
    const snaps = data.snapshots || [];
    const backup = data.backup || {};
    $("snapSub").textContent = `${snaps.length} snapshot(s) · auto every ${Math.round((data.interval_seconds || 3600) / 60)} min`;
    $("backupSummary").textContent =
      `Protected_Backup: ${backup.files || 0} files · ${fmtBytes(backup.total_bytes)}` +
      (backup.latest_mtime ? ` · latest ${fmtStamp(backup.latest_mtime)}` : "");

    const body = $("snapBody");
    body.replaceChildren();
    if (!snaps.length) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 6; td.className = "none"; td.textContent = "No snapshots yet — the startup snapshot is being created.";
      tr.appendChild(td); body.appendChild(tr);
      return;
    }
    snaps.forEach((s) => {
      const tr = document.createElement("tr");
      const time = document.createElement("td"); time.className = "mono"; time.textContent = fmtStamp(s.created_at);
      const reason = document.createElement("td"); reason.textContent = s.reason || "auto";
      const files = document.createElement("td"); files.textContent = s.file_count;
      const size = document.createElement("td"); size.textContent = fmtBytes(s.total_bytes);
      const status = document.createElement("td"); status.className = "ro"; status.textContent = s.read_only ? "READ-ONLY" : "writable";
      const action = document.createElement("td");
      const verify = document.createElement("button");
      verify.className = "btn tiny"; verify.textContent = "Verify";
      verify.onclick = async () => {
        verify.disabled = true;
        const res = await api("/api/snapshots/" + encodeURIComponent(s.id) + "/verify");
        verify.disabled = false;
        toast(res.message || (res.ok ? "Snapshot verified." : "Verification failed."), res.ok ? "ok" : "err");
      };
      action.appendChild(verify);
      tr.append(time, reason, files, size, status, action);
      body.appendChild(tr);
    });
  } catch (_) {
    // Keep the last rendered snapshot table on a transient poll failure.
  }
}

let backupLoaded = false;
async function loadBackupFiles() {
  const body = $("backupBody");
  body.replaceChildren();
  const loading = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 4; td.className = "none"; td.textContent = "Loading Protected_Backup inventory…";
  loading.appendChild(td); body.appendChild(loading);

  const data = await api("/api/backup");
  body.replaceChildren();
  const files = (data && data.files) || [];
  if (!files.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 4; td.className = "none"; td.textContent = "Protected_Backup is empty.";
    tr.appendChild(td); body.appendChild(tr);
    return;
  }
  files.forEach((f) => {
    const tr = document.createElement("tr");
    const path = document.createElement("td"); path.className = "mono"; path.textContent = f.path;
    const size = document.createElement("td"); size.textContent = fmtBytes(f.size);
    const mtime = document.createElement("td"); mtime.className = "mono"; mtime.textContent = fmtStamp(f.mtime);
    const ro = document.createElement("td"); ro.className = f.read_only ? "ro" : ""; ro.textContent = f.read_only ? "READ-ONLY" : "writable";
    tr.append(path, size, mtime, ro);
    body.appendChild(tr);
  });
  backupLoaded = true;
}

function renderComparison(runs) {
  const off = [...runs].reverse().find((r) => r.monitoring === false);
  const on = [...runs].reverse().find((r) => r.monitoring === true);
  const rows = [
    ["Simulator outcome", (r) => r.outcome],
    ["Files modified (hash ≠ baseline)", (r) => r.modified_vs_baseline],
    ["Automated response triggered", (r) => r.incident_id ? "Yes (" + r.incident_id + ")" : "No"],
    ["Stopped by CanaryGate", (r) => r.stopped_by_canarygate ? "Yes" : "No"],
    ["Files restored", (r) => r.restored],
    ["Recovery verification", (r) => r.verification],
  ];
  const body = $("cmpBody");
  body.replaceChildren();
  rows.forEach(([label, fn]) => {
    const tr = document.createElement("tr");
    const th = document.createElement("td"); th.textContent = label; tr.appendChild(th);
    [off, on].forEach((run) => {
      const td = document.createElement("td");
      const v = run ? fn(run) : undefined;
      if (v === undefined || v === null || v === "") { td.textContent = run ? "—" : "No run yet"; td.className = "none"; }
      else td.textContent = String(v);
      tr.appendChild(td);
    });
    body.appendChild(tr);
  });
}

// ---------------------------------------------------------------- timeline
function renderEvents(events) {
  const last = events.length ? events[events.length - 1].id : 0;
  const key = events.length + ":" + last;
  if (key === lastEventKey) return;
  lastEventKey = key;
  const ul = $("timeline");
  const atBottom = ul.scrollTop + ul.clientHeight >= ul.scrollHeight - 30;
  ul.replaceChildren();
  if (!events.length) {
    const li = document.createElement("li"); li.className = "empty"; li.textContent = "No events yet.";
    ul.appendChild(li);
  }
  events.forEach((e) => {
    const li = document.createElement("li"); li.className = e.severity;
    const t = document.createElement("span"); t.className = "t"; t.textContent = e.time;
    const m = document.createElement("span"); m.className = "m"; m.textContent = e.message;
    li.append(t, m); ul.appendChild(li);
  });
  $("evCount").textContent = events.length + " events";
  if (atBottom) ul.scrollTop = ul.scrollHeight;
}

// ---------------------------------------------------------------- live attack view
function emptyLi(text) {
  const li = document.createElement("li");
  li.className = "empty";
  li.textContent = text;
  return li;
}

function basename(path) {
  const parts = String(path || "").split("/");
  return parts[parts.length - 1] || String(path || "");
}

function renderLiveAttack(events, s) {
  const startIdx = events.map((e) => e.type).lastIndexOf("SIMULATOR_STARTED");
  const stateEl = $("liveState");
  const flowFiles = $("flowFiles"), flowHoneypot = $("flowHoneypot"), flowResponse = $("flowResponse");
  [flowFiles, flowHoneypot, flowResponse].forEach((el) => { el.className = "flow-step"; });

  const liveRows = Array.isArray(s.modified_files) ? s.modified_files : [];
  const simulatorRunning = !!(s.simulator && s.simulator.running);
  if (startIdx < 0 && !liveRows.length && !simulatorRunning) {
    stateEl.textContent = s.threat_status === "ATTENTION REQUIRED" ? "ATTENTION" : "IDLE";
    stateEl.className = "sub " + (s.threat_status === "ATTENTION REQUIRED" ? "responding" : "idle");
    $("flowFilesText").textContent = "0 files";
    $("flowHoneypotText").textContent = "Waiting…";
    $("flowResponseText").textContent = "Standby";
    $("liveFileCount").textContent = "";
    $("liveFiles").replaceChildren(emptyLi("Run a safe simulation to see files being overwritten."));
    $("liveSequence").replaceChildren(emptyLi("No response yet."));
    return;
  }

  const runEvents = startIdx >= 0 ? events.slice(startIdx) : [];
  const files = new Map();
  const seq = [];
  let honeypot = null, responseStarted = false, contained = false;

  for (const e of runEvents) {
    const d = e.details || {};
    const file = String(d.file || "");
    if (e.type === "FILE_MODIFIED" && file.startsWith("Demo_Files/") && d.hash_differs !== false) {
      files.set(file, { time: e.time, file, kind: "enc" });
    } else if (e.type === "FILE_DELETED" && file.startsWith("Demo_Files/")) {
      files.set(file, { time: e.time, file, kind: "del" });
    } else if (e.type === "FILE_MOVED" && file.startsWith("Demo_Files/")) {
      files.set(file, { time: e.time, file, kind: "move" });
    } else if (e.type === "HONEYPOT_TRIGGERED") {
      honeypot = {
        time: e.time,
        file: d.path || ("Canary_Files/" + (d.honeypot || "canary")),
        name: d.honeypot || "canary",
        change: d.change || "modified",
      };
      seq.push({ time: e.time, msg: "Honeypot " + honeypot.change + ": " + honeypot.name, kind: "alert" });
    } else if (e.type === "SECURITY_ALERT") {
      responseStarted = true;
      seq.push({ time: e.time, msg: "CanaryGate alert raised — response started", kind: "alert" });
    } else if (e.type === "PROCESS_TERMINATION") {
      seq.push({ time: e.time, msg: e.message, kind: /success/i.test(e.severity) ? "done" : "info" });
    } else if (e.type === "ANALYSIS" || e.type === "RESTORE" || e.type === "VERIFICATION") {
      seq.push({
        time: e.time,
        msg: e.message,
        kind: /error|failed/i.test(e.severity) ? "alert" : (e.type === "ANALYSIS" ? "info" : "done"),
      });
    } else if (e.type === "INCIDENT") {
      contained = /CONTAINED|RESTORED|HANDLED/i.test(e.message);
      seq.push({ time: e.time, msg: e.message, kind: contained ? "done" : "alert" });
    }
  }

  // When monitoring is OFF there are no Watchdog events; the status endpoint
  // still returns a hash-compared modified_files list, so keep the live view moving.
  for (const row of liveRows) {
    if (row && row.file && !files.has(row.file)) {
      files.set(row.file, { time: row.time || "", file: row.file, kind: "enc" });
    }
  }

  const fileCount = files.size;
  const monitoring = !!(s.monitoring && s.monitoring.active);
  if (honeypot) flowFiles.classList.add("done");
  else if (fileCount > 0 || simulatorRunning) flowFiles.classList.add("active");

  if (responseStarted) {
    flowHoneypot.classList.add("done");
    flowResponse.classList.add(contained ? "done" : "active");
  } else if (honeypot) {
    flowHoneypot.classList.add("alert");
    flowResponse.classList.add("active");
  } else if (!monitoring && fileCount > 0) {
    flowHoneypot.classList.add("off");
    flowResponse.classList.add("off");
  }

  let state = "STOPPED", cls = "responding";
  if (simulatorRunning) {
    state = monitoring ? "ATTACK IN PROGRESS" : "ATTACK IN PROGRESS — NO MONITORING";
    cls = "live";
  } else if (responseStarted && !contained) { state = "RESPONSE ACTIVE"; cls = "responding"; }
  else if (contained) { state = "CONTAINED"; cls = "contained"; }
  stateEl.textContent = state;
  stateEl.className = "sub " + cls;

  $("flowFilesText").textContent = fileCount + (fileCount === 1 ? " file" : " files");
  $("flowHoneypotText").textContent = honeypot
    ? honeypot.name + " " + honeypot.change
    : (!monitoring ? "Monitoring OFF — not watched" : (fileCount ? "Waiting for a honeypot hit…" : "Waiting…"));
  $("flowResponseText").textContent = contained
    ? "Incident contained"
    : (responseStarted ? "Stopping simulator / recovering…"
      : (honeypot ? "Response starting…" : (!monitoring ? "Not triggered — monitoring OFF" : "Standby")));
  $("liveFileCount").textContent = fileCount ? fileCount + " file(s)" : "";

  const rows = [...files.values()].sort((a, b) => (a.time < b.time ? 1 : -1));
  if (honeypot) rows.unshift({ time: honeypot.time, file: honeypot.file, kind: "hp", name: honeypot.name });
  const fileList = $("liveFiles");
  fileList.replaceChildren();
  if (!rows.length) {
    fileList.appendChild(emptyLi("Simulation started — waiting for the first file write…"));
  } else {
    rows.slice(0, 30).forEach((r) => {
      const li = document.createElement("li");
      if (r.kind === "hp") li.className = "hp";
      const t = document.createElement("span"); t.className = "time"; t.textContent = r.time || "";
      const wrap = document.createElement("span");
      const name = document.createElement("span"); name.className = "name"; name.textContent = basename(r.file);
      const path = document.createElement("span"); path.className = "path"; path.textContent = r.file;
      wrap.append(name, path);
      const badge = document.createElement("span");
      badge.className = "badge " + (r.kind === "hp" ? "hp" : r.kind === "enc" ? "enc" : "info");
      badge.textContent = r.kind === "hp" ? "HONEYPOT"
        : r.kind === "enc" ? "ENCRYPTED (SIMULATED)"
        : r.kind === "del" ? "DELETED" : "MOVED";
      li.append(t, wrap, badge);
      fileList.appendChild(li);
    });
  }

  const seqList = $("liveSequence");
  seqList.replaceChildren();
  if (!seq.length) {
    seqList.appendChild(emptyLi(monitoring
      ? "Files are changing; no honeypot hit yet."
      : "Monitoring is OFF — file changes are visible from the hash scan, but no honeypot event will fire."));
  } else {
    seq.slice(-12).forEach((r) => {
      const li = document.createElement("li");
      li.className = r.kind;
      const t = document.createElement("span"); t.className = "time"; t.textContent = r.time || "";
      const m = document.createElement("span"); m.className = "msg"; m.textContent = r.msg;
      li.append(t, m);
      seqList.appendChild(li);
    });
  }
}

// ---------------------------------------------------------------- polling
async function refresh() {
  try {
    const [s, ev] = await Promise.all([api("/api/status"), api("/api/events?limit=300")]);
    if (pollFailures) { toast("Reconnected to CanaryGate backend.", "ok"); pollFailures = 0; }
    renderStatus(s);
    renderEvents(ev);
    renderLiveAttack(ev, s);
  } catch (err) {
    pollFailures++;
    if (pollFailures === 2) toast("Lost connection to the CanaryGate backend — retrying…", "err");
  }
}

// ---------------------------------------------------------------- actions
async function act(path, body, btn) {
  if (btn) btn.disabled = true;
  const res = await api(path, "POST", body);
  toast(res.message || (res.ok ? "Done." : "Request failed."), res.ok ? "ok" : "err");
  await refresh();
  await refreshSnapshots();
}

$("bStart").onclick = (e) => act("/api/monitoring/start", {}, e.target);
$("bStop").onclick = (e) => act("/api/monitoring/stop", {}, e.target);
$("bSim").onclick = (e) => act("/api/simulate", {
  files: Number($("pFiles").value), honeypot_after: Number($("pAfter").value),
  delay: Number($("pDelay").value), touch_honeypot: $("pHoney").checked,
}, e.target);
$("bRestore").onclick = (e) => act("/api/restore", {}, e.target);
$("bSnapshot").onclick = (e) => act("/api/snapshots/create", {}, e.target);
$("backupDetails").addEventListener("toggle", () => {
  if ($("backupDetails").open && !backupLoaded) loadBackupFiles();
});
$("bReset").onclick = (e) => {
  if (!confirm("Reset the demo environment?\n\nThis deletes and regenerates ONLY the CanaryGate demo folders " +
               "(Demo_Files, Canary_Files, Protected_Backup), including the backup. Your other files are not touched.")) return;
  act("/api/reset", { confirm: true }, e.target);
};
$("bReport").onclick = async () => {
  const id = lastStatus && lastStatus.last_incident_id;
  const res = await api(id ? "/api/incident/" + encodeURIComponent(id) : "/api/incident/latest");
  if (!res.ok) { toast(res.message || "No report available.", "err"); return; }
  $("reportText").textContent = res.text;
  $("reportDownload").href = "/api/incident/" + encodeURIComponent(res.incident.incident_id) + "/download";
  $("reportDialog").showModal();
};
$("dlgClose").onclick = () => $("reportDialog").close();

refresh();
refreshSnapshots();
loadBackupFiles();
setInterval(refresh, 1000);
setInterval(refreshSnapshots, 15000);
