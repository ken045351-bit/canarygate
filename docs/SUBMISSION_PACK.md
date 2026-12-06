# CanaryGate — Sunway × Kiro Cybersecurity Hackathon 2026

## Submission Pack: strategy, pitch, demo, deck, Q&A

**Project:** CanaryGate  
**Category:** Lightweight ransomware detection, containment and recovery  
**Prototype:** Flask + Watchdog + SHA-256 + read-only snapshots  
**Status:** Working locally at `http://127.0.0.1:5000` — **must be deployed to a public URL before submission**

> **Read this first — submission blocker:** judges must be able to open the prototype without a login. A localhost link will not work. Before 4:00 pm, expose the demo through a public tunnel or deploy the container. Use synthetic demo files only. See “Submission readiness” at the end.

---

# PART 1 — Judge-Winning Strategy

## 1. What judges care about most

They are not grading how difficult the code is. They are grading whether they can **see the product work**, **feel the risk**, **remember one distinctive idea**, and **follow the story**.

| Criterion | Weight | What the judge is really asking | What must be on screen |
|---|---:|---|---|
| Working prototype | 30% | “Can you demonstrate the core feature?” | A live attack, a live detection, a live stop, a live restore |
| Cybersecurity relevance | 25% | “Who faces the risk, and how does your tool help?” | One named victim, one concrete loss, one measurable reduction |
| Creativity | 20% | “What’s distinctive about your approach?” | Canary files + containment + recovery in one loop |
| Pitch and demo | 25% | “Can I follow the problem and see the result?” | Problem → detection → response → recovery in under 4 minutes |

## 2. What to emphasise

1. **This is not another antivirus.**  
   Antivirus asks “is this file malicious?” CanaryGate asks “why is this file being touched at all?”

2. **Detection without response is not enough.**  
   The product does not stop at an alert. It stops the process, restores the files, and proves the restore with SHA-256.

3. **Small teams are the target.**  
   A 12-person accounting firm, a freelancer, a student: they have valuable files but no security team.

4. **The canary is the hook.**  
   A file that should never change is a cheap, low-false-positive tripwire. When it changes, the attacker has made a mistake.

5. **The recovery receipt is the proof.**  
   “We restored 7 files, 0 failed, SHA-256 verified” is more convincing than “we detected ransomware.”

## 3. What to avoid

- Do **not** call CanaryGate an antivirus, EDR, or “AI-powered firewall.”
- Do **not** claim 100% ransomware detection.
- Do **not** claim real process attribution. The demo uses the simulator’s self-registered PID; production needs ETW/auditd/EDR telemetry.
- Do **not** explain Watchdog, Flask, or SHA-256 for more than one sentence each.
- Do **not** show architecture before the audience has seen the attack.
- Do **not** claim the prototype is publicly deployed until it is.
- Do **not** hide the fact that the demo uses a safe simulator. Say it early; it builds trust.

## 4. How to maximise each score

### Working Prototype — 30%

- Run the demo three times before presenting; use the same settings so the numbers are predictable.
- Have a pre-recorded backup video on the desktop.
- Reset the environment before every run.
- Put the browser at 125% zoom so judges can read file names and numbers.
- Show the result, not the code: “7 files touched → 7 restored → 0 failed → SHA-256 verified.”

### Cybersecurity Relevance — 25%

- Name one victim in the first 10 seconds: “A 12-person accounting firm. One shared folder. No security team.”
- Explain the loss in business language: invoices, payroll, client records, thesis, portfolio.
- Show the “CanaryGate OFF” comparison: files keep changing, no response.
- Then show “CanaryGate ON”: the same attack stops at the canary.

### Creativity — 20%

Say this sentence exactly:

> “We don’t try to identify the malware. We make the attacker reveal themselves by touching a file that should never change.”

Then show the complete loop: **canary → containment → restore → verification**. That combination is the creative claim, not the canary file alone.

### Pitch and Demo — 25%

Use a four-act structure:

1. **Problem:** one folder, one victim, one minute.
2. **Insight:** a canary file is a tripwire.
3. **Proof:** live attack, live response, live restore.
4. **Impact:** small teams can recover without a SOC.

Keep one narrator and one driver. The narrator never touches the keyboard. The driver never talks.

---

# PART 2 — 30-Second Elevator Pitch

> A 12-person accounting firm keeps payroll, invoices and client records in one shared folder. Ransomware can encrypt it in under a minute — and they have no security team.  
> **CanaryGate** plants canary files that should never change. When ransomware touches one, we stop the process, show exactly which files were affected, and restore them from read-only snapshots — with every file verified by SHA-256.  
> Detection without response is just a log. CanaryGate detects, contains and recovers.

**Delivery:** 28–30 seconds. Pause after “no security team.” Slow down on “stop, show, restore, verify.”

---

# PART 3 — 3-Minute Demo Video Script

**Format:** 16:9 screen recording + a few close-ups.  
**Tone:** calm, urgent, evidence-led. No cinematic hacker footage. No offensive instructions.  
**Disclaimer on screen at 0:20:** “Controlled simulation. Synthetic files only. No real malware.”

| Time | Visuals on screen | Narration | Camera / dashboard actions |
|---|---|---|---|
| 0:00–0:05 | Black screen. A file list appears: `invoices_2026.xlsx`, `payroll.csv`, `client_contracts/`. One by one the names turn red and get a `LOCKED` tag. | “This is what a small business sees when ransomware wins.” | Hard cut in. No logo yet. |
| 0:05–0:12 | Split screen: the file list on the left; a 12-person office calendar on the right. | “No SOC. No EDR. Just one shared folder — and everything the business needs to get paid.” | Slow push-in on the red file names. |
| 0:12–0:20 | Big text: **“Detection is too late if the files are already gone.”** | “Most tools tell you after the damage. We wanted to stop the damage.” | Cut to black. One beat of silence. |
| 0:20–0:28 | CanaryGate logo and dashboard. Small disclaimer: “Controlled simulation · synthetic files only.” | “This is CanaryGate — a lightweight detection, containment and recovery tool for teams without a security team.” | Fade in dashboard at `127.0.0.1:5000`; cursor highlights “Monitoring: Active.” |
| 0:28–0:38 | Close-up of the Overview: 40 monitored files, 3 honeypots, risk score 0. | “It watches a folder, keeps a SHA-256 baseline, and plants three canary files that no legitimate user should ever change.” | Slow pan across the tiles; highlight the canary file names in the file tree. |
| 0:38–0:50 | Controls panel. Cursor sets `Files to modify = 20`, `Touch honeypot after = 5`, `Delay = 0.4`. | “To prove it, we run a controlled simulator. It will overwrite synthetic files — never real ones.” | Click **Run Safe Simulation**. Hold on the button. |
| 0:50–1:05 | Live Attack View. First file appears: `meeting_notes_04.txt` → `ENCRYPTED (SIMULATED)`. Then more rows. Risk score climbs. | “The attack starts. Every row is a real file event. The risk score rises as files diverge from the baseline.” | Do not cut away. Let the list fill for 3–4 seconds. |
| 1:05–1:20 | The canary row appears in red: `canary_01.txt` → `HONEYPOT`. Flow step 2 turns red. | “Then the attacker touches the one file that should never change. That is the mistake we designed for.” | Point to the red row; pause one beat. |
| 1:20–1:35 | Banner turns red: **THREAT DETECTED**. Response Center begins: Stop simulator → Find changes. | “CanaryGate raises the alert and starts the response automatically — stop the process, then find every changed file.” | Follow the stage pills as they activate. |
| 1:35–1:50 | `PROCESS_TERMINATION`: “Terminated Successfully — PID confirmed stopped.” Live Attack View shows “CANARYGATE RESPONDS.” | “The simulator is stopped. But killing a process does not restore a single file.” | Cut to the Response Center numbers. |
| 1:50–2:10 | Files restored count rises: 7 restored, 0 failed. Verification: “Successful — 7 restored files match baseline SHA-256.” | “Now the recovery: every changed file comes back from the protected backup, and every restore is checked against the original SHA-256 hash.” | Highlight “7 restored,” “0 failed,” “SHA-256.” |
| 2:10–2:25 | Incident report modal. Scroll to the timeline: honeypot → alert → termination → analysis → restore → verification → incident. | “The incident report is built from what actually happened — not a template. Judges can inspect every step.” | Scroll slowly through the incident text. |
| 2:25–2:40 | Backup & Snapshots panel: read-only snapshots at 11:00, 12:00, 13:00; click **Verify**; green result. | “Recovery is only credible if the backup is credible. CanaryGate keeps hourly read-only snapshots with a SHA-256 manifest. One click verifies them.” | Click **Verify** on a snapshot; show the success toast. |
| 2:40–2:52 | Compare panel: Scenario A (OFF) 12 modified, no response; Scenario B (ON) 7 modified, 7 restored, verified. | “Same attack. Without CanaryGate, every file keeps changing. With CanaryGate, the damage stops at seven files — and all seven come back.” | Put both columns on screen at once. |
| 2:52–3:00 | End card: CanaryGate logo, public demo URL, QR code, line: **“Detection without response is just a log.”** | “CanaryGate. Detect the touch. Stop the spread. Restore the data.” | Hold end card for 3 seconds. |

**Production notes**

- Record at 1080p or 1440p, 30 fps. Use a clean browser profile with no bookmarks or notifications.
- Hide the mouse when not clicking; use a subtle highlight ring around clicks.
- Put the three key numbers in large text during editing: **7 touched · 7 restored · 0 failed**.
- Add captions for every number; judges may watch muted.
- Keep the simulator disclaimer visible for the first 30 seconds.
- Do not show terminal windows, code, or the word “Watchdog” on screen.

---

# PART 4 — Live Demo Script (3–4 minutes)

## Pre-flight (do this before judges arrive)

1. Reset the demo environment; confirm 40 files, 3 honeypots, risk 0.
2. Monitoring **Active**.
3. Browser at 125% zoom; only the CanaryGate tab open.
4. Close notifications, Slack, email, and personal tabs.
5. Have the backup video ready in a second tab.
6. Rehearse the exact click path twice.

**Opening line before you click anything:**

> “Everything you’re about to see is a controlled simulation on synthetic files. No real ransomware, no real user data.”

## Act 1 — The victim (0:00–0:35)

**Presenter says:**

> “This is a 12-person accounting firm. Payroll, invoices, client records — one shared folder. They have no security team. Ransomware doesn’t need to be sophisticated to hurt them; it just needs to touch the wrong folder.”

**Presenter clicks:** nothing. Let the dashboard sit on Overview.

**Judges see:** 40 monitored files, 3 honeypots, risk score 0, monitoring active.

**Expected outcome:** judges understand the victim and the stakes before any technology appears.

## Act 2 — The attack (0:35–1:30)

**Presenter says:**

> “We’ll run a safe simulator. It will overwrite synthetic files, then touch a canary file. Watch the Live Attack View.”

**Presenter clicks:**

1. Set `Files to modify = 20`.
2. Set `Touch honeypot after = 5`.
3. Set `Delay = 0.4`.
4. Click **Run Safe Simulation**.

**Judges see:**

- Files appear one by one with `ENCRYPTED (SIMULATED)`.
- Risk score rises.
- After about 5 files, `canary_01.txt` appears in red as `HONEYPOT`.
- Banner turns red: **THREAT DETECTED**.

**Presenter says:**

> “There it is. The attacker touched the one file that should never change. That is the tripwire.”

**Expected outcome:** the room sees the attack and the exact moment of detection.

## Act 3 — The response (1:30–2:20)

**Presenter says:**

> “Now CanaryGate does the part most tools skip. It stops the process, finds every changed file, restores them, and verifies the restore.”

**Presenter clicks:** nothing during the automated response. Point at the Response Center stages.

**Judges see:**

- Stop simulator → Find changes → Restore → Verify → Done.
- Process termination: “Terminated Successfully.”
- Files restored: 7 (or the actual number).
- Verification: “Successful — 7 restored files match baseline SHA-256.”

**Presenter says:**

> “Seven files were touched. Seven were restored. Zero failed. Every file is checked against the SHA-256 baseline — this is a recovery receipt, not a claim.”

**Expected outcome:** judges see detection turn into containment and verified recovery.

## Act 4 — The proof (2:20–3:10)

**Presenter clicks:**

1. Click **View Incident Report**; scroll the timeline once.
2. Close the report.
3. Open **Backup & Snapshots**; click **Verify** on the latest snapshot.
4. Scroll to Scenario Comparison.

**Judges see:**

- Incident timeline with real timestamps.
- Read-only snapshot verification success.
- Scenario A (OFF): 12 modified, no response, blank recovery fields.
- Scenario B (ON): 7 modified, 7 restored, verification successful.

**Presenter says:**

> “Same attack. Without CanaryGate, the files keep changing and nobody responds. With CanaryGate, the damage stops at seven files — and all seven come back. That is the difference between an alert and a recovery.”

**Expected outcome:** judges can compare the two scenarios without needing to understand the code.

## Closing (3:10–3:30)

> “CanaryGate is not an antivirus and not an EDR. It is a tripwire, a circuit breaker and a recovery receipt for teams that cannot afford a security team. Detect the touch. Stop the spread. Restore the data.”

**Then stop talking.** Let the dashboard sit on the contained incident. Ask: “What would you like to inspect?”

## Fallback plan

- If the simulator does not start: click **Reset Demo Environment**, confirm, then run again with defaults.
- If the browser freezes: switch to the pre-recorded 3-minute video and narrate over it.
- If a judge asks a deep technical question mid-demo: “I’ll show you that in the incident report after the run.” Do not debug live.

---

# PART 5 — 8-Slide Pitch Deck

**Design system:** dark navy background, canary yellow accent, alert red, recovery green, white text. One idea per slide. Big numbers. No walls of text. 16:9. Footer: `CanaryGate · Sunway × Kiro 2026`.

## Slide 1 — Title

**Objective:** establish name, category and confidence in 5 seconds.

**Key message:** CanaryGate stops ransomware before it finishes the job.

**Content:**

- CanaryGate
- Stop ransomware before it finishes the job.
- Lightweight detection, containment and recovery for teams without a security team.
- Working prototype · [public URL] · QR code

**Visual:** black background; a single canary-yellow horizontal line; a small red file icon turning green; the wordmark large. QR code bottom right.

**Speaker notes (20s):** “CanaryGate is a lightweight ransomware detection and recovery tool for the teams most likely to be hit and least likely to have a security team. In the next three minutes, I’ll show you a live attack, a live stop, and a verified recovery.”

## Slide 2 — Problem

**Objective:** make the risk concrete and urgent.

**Key message:** Ransomware doesn’t need your network; it needs one folder.

**Content:**

- A shared folder: invoices, payroll, client records.
- In our demo, files start changing in seconds.
- Detection after encryption is just a log.
- Small teams have no SOC, no EDR, no on-call security engineer.

**Visual:** a file list with names turning red; one line in large type: “Detection is too late if the files are already gone.”

**Speaker notes (30s):** “This is not a nation-state attack. It’s a shared folder, a clicked link, and a small business with no security team. The files that run the business are the same files that get encrypted first. Most tools tell you after the damage. We wanted to stop the damage.”

## Slide 3 — Who Is At Risk

**Objective:** make the audience see themselves or someone they know.

**Key message:** The people who need protection most are the least likely to have a security team.

**Content:**

- **12-person accounting firm:** payroll, invoices, client records; one shared drive.
- **Freelancer:** contracts, portfolio, unpaid invoices; laptop + cloud drive.
- **Student:** thesis, photos, four years of work; one backup drive.
- Existing tools assume a security team. CanaryGate assumes none.

**Visual:** three portrait cards with a single object each: a folder, a laptop, a graduation cap. Use real file names under each.

**Speaker notes (30s):** “These are not enterprises. They don’t have a SOC. They may not even know what EDR means. But they have files they cannot afford to lose. That is the gap CanaryGate fills.”

## Slide 4 — How CanaryGate Works

**Objective:** explain the product in one diagram.

**Key message:** A tripwire, a circuit breaker, and a receipt.

**Content:**

1. **Plant canaries** — files that should never change.
2. **Detect the touch** — a canary change is a high-signal event.
3. **Contain the process** — stop the registered simulator; in production, OS telemetry.
4. **Restore + verify** — protected backup, SHA-256, read-only snapshots.

**Visual:** four-step horizontal flow with icons. A red canary file in step 2; a green check in step 4. Callout: “Not antivirus. Not EDR.”

**Speaker notes (35s):** “We don’t try to identify the malware. We make the attacker reveal themselves by touching a file that should never change. Then we do the part most tools skip: stop the process, restore the files, and prove the restore.”

## Slide 5 — Live Detection Workflow

**Objective:** prove the core feature with a real screenshot and real numbers.

**Key message:** Every row is a real file event; nothing is hardcoded.

**Content:**

- Screenshot of Live Attack View: files with `ENCRYPTED (SIMULATED)`, red `HONEYPOT` row, response sequence.
- Three numbers: **7 files touched · 1 canary · 0 files lost after recovery**.
- Risk score rises from 0 to HIGH during the attack.

**Visual:** browser mock with the actual UI screenshot; annotate the canary row and the risk score. Use red arrows, not paragraphs.

**Speaker notes (35s):** “This is the live view. Each row is a file event from the run. The canary turns red, the risk score rises, and the response sequence starts automatically. The numbers are generated from the files, not typed into the slide.”

## Slide 6 — Response & Recovery

**Objective:** show that CanaryGate does not stop at detection.

**Key message:** Killing the process is not recovery; we verify every byte.

**Content:**

- Pipeline: Stop → Analyse → Restore → Verify.
- SHA-256 baseline; every restored file must match.
- Hourly read-only snapshots with manifests; one-click verify.
- Result: 7 restored, 0 failed, incident contained.

**Visual:** pipeline with a large SHA-256 badge; a small snapshot table: 11:00, 12:00, 13:00 → `READ-ONLY`. Green check marks.

**Speaker notes (35s):** “A killed process is not a recovered file. We restore from a protected backup and check every file against its original hash. We also keep hourly read-only snapshots, so recovery has a trustworthy source. This is the receipt.”

## Slide 7 — Creativity & Differentiation

**Objective:** make the approach memorable and defensible.

**Key message:** Cheap deception + complete response + transparent evidence.

**Content:**

- **Cheap deception:** canary files are near-zero false positives; no signature updates.
- **Complete loop:** detect, contain, restore, verify — not just alert.
- **Transparent:** risk score, event log, read-only snapshots, no black box.
- Compare: “Antivirus: signature → alert” vs “CanaryGate: touch → stop → restore.”

**Visual:** three columns with one icon each; a red vs green comparison strip at the bottom.

**Speaker notes (35s):** “Anyone can plant a honeypot file. The difference is what happens next. We combine the tripwire with containment and a verified restore, and we show our work. That is why this is not another scanner.”

## Slide 8 — Impact & Closing

**Objective:** land the outcome and the ask.

**Key message:** From “we lost the files” to “we lost seven files — and they’re back.”

**Content:**

- Who: individuals, students, freelancers, small businesses.
- Where: laptop, NAS, private cloud.
- Next: ETW/auditd process attribution, immutable off-site snapshots, central console for MSPs.
- Closing line: **Detection without response is just a log.**
- Demo URL + QR code.

**Visual:** a single big quote, then three small roadmap chips. End with the QR code and the canary-yellow line.

**Speaker notes (30s):** “We are not claiming to replace an EDR. We are giving the teams without one a realistic first line of defense: a tripwire, a circuit breaker, and a recovery receipt. Detect the touch. Stop the spread. Restore the data.”

---

# PART 6 — 10 Memorable One-Liners

Use these sparingly. One per section, not all at once.

1. **“Detection without response is just a very detailed obituary.”**  
   *Why it works:* frames the competitor category as passive.

2. **“Ransomware doesn’t need your whole network. It just needs one folder.”**  
   *Why it works:* makes the risk concrete and small-business relevant.

3. **“We don’t wait for the virus signature. We wait for the first wrong file.”**  
   *Why it works:* explains the canary insight in one sentence.

4. **“A canary file is a one-dollar alarm system for your data.”**  
   *Why it works:* makes the mechanism feel cheap and accessible.

5. **“We turn a file change into a stop signal, and a stop signal into recovery.”**  
   *Why it works:* captures the full loop.

6. **“Small teams don’t need a SOC. They need a circuit breaker.”**  
   *Why it works:* positions the product for the target user.

7. **“We don’t promise zero damage. We promise the damage stops here.”**  
   *Why it works:* honest, credible, and defensible under questioning.

8. **“If it touches the canary, it doesn’t get to finish the job.”**  
   *Why it works:* memorable, slightly aggressive, demo-friendly.

9. **“Backups are not a strategy until they are isolated, verified, and one click away.”**  
   *Why it works:* connects recovery to the snapshot feature.

10. **“CanaryGate: detect the touch, stop the spread, restore the data.”**  
    *Why it works:* the clean closing line; use it on the final slide.

---

# PART 7 — Top 20 Judge Questions & Recommended Answers

| # | Question | Recommended answer |
|---:|---|---|
| 1 | Is this just an antivirus? | No. Antivirus tries to identify malicious files. CanaryGate watches files that should never change, then contains the process and restores the data. It is complementary to antivirus, not a replacement. |
| 2 | Is this an EDR? | No. It is a lightweight tripwire + response + recovery tool for teams without an EDR. The demo’s process identification is deliberately limited; production would use ETW/auditd/EDR telemetry. |
| 3 | What if ransomware never touches a canary file? | Then this layer does not catch it. No single control catches everything. CanaryGate is defense-in-depth: it adds a high-signal tripwire, keeps a baseline, and provides verified recovery. We say this openly. |
| 4 | Why would ransomware touch a canary file? | Real ransomware often enumerates and encrypts many files quickly. A canary placed among ordinary files is likely to be touched. In production, canary names should blend in, not be called `canary_01.txt`. |
| 5 | How do you know which process changed the file? | In the demo, the simulator registers its own PID, and we verify the PID’s creation time and command line before terminating it. Real attribution needs OS-level telemetry. We do not claim Watchdog gives us attribution. |
| 6 | Can it stop real ransomware? | The demo stops a registered simulator. A production build would need OS-level process control, allowlisting and a signed agent. We are showing the detection-to-recovery workflow, not claiming a production EDR. |
| 7 | What if the attacker kills CanaryGate first? | That is a real limitation. A production agent needs tamper protection, a watchdog service, and centralized monitoring. For the hackathon, we focus on the detection/response loop. |
| 8 | Why not just restore from backup? | Backups restore after the damage. CanaryGate shortens the damage window, stops the process, and verifies the restore. Backups are necessary but not sufficient. |
| 9 | What if the backup is encrypted too? | In the demo, `Protected_Backup` is a local folder and the README says it is not immutable. The snapshots are read-only copies with SHA-256 manifests. A real deployment needs offline/immutable storage. |
| 10 | How do you verify recovery? | Every restored file is hashed and compared with the baseline SHA-256. The incident is only “contained” when all restored files match and a full re-scan is clean. |
| 11 | What is the risk score? | A transparent 0–100 current-exposure score: modified-file ratio, honeypot hit, monitoring off, restore failures, attention state, and snapshot age. It is not a prediction and not a certified risk model. |
| 12 | Is the risk score scientific? | No. It is an explainable heuristic for the demo. We show every factor and its points, so judges can challenge the weighting. A production model would be calibrated with real incident data. |
| 13 | How do you avoid false positives? | Canary files should never be modified by legitimate users or software. Ordinary edits are logged as `FILE_MODIFIED`, not incidents. A canary hit is a high-signal event, not a generic file-change alert. |
| 14 | What if a legitimate process touches a canary? | That is a deployment/configuration issue: canaries should be placed where normal workflows do not write. In production, you would tune placement and require approval for canary changes. |
| 15 | Why are the canary files so obvious? | On purpose, for the demo. In production, names and locations should blend into the file population. We say this in the README and the demo. |
| 16 | Is the dashboard secure? | The demo binds to localhost and has no login because judges must open it without credentials. It only touches synthetic files. A public deployment needs rate limiting, isolation, and no real user data. |
| 17 | How would you deploy this for a small business? | A signed agent on the file server or NAS, a local dashboard, hourly read-only snapshots, and optional alert forwarding. Start with one shared folder; expand after tuning. |
| 18 | What is the business model? | Free local core for individuals/students; paid SMB tier for central management, snapshot retention, and support; MSP licensing for multiple clients. |
| 19 | What did you actually build? | The Flask dashboard, Watchdog monitor, canary logic, SHA-256 baseline, response workflow, restore engine, read-only snapshot manager, risk score, and the 48-check test suite. We used Flask, Watchdog and psutil as libraries. |
| 20 | What is next? | ETW/auditd process attribution, tamper protection, immutable off-site snapshots, alert integrations (email/Slack), and a central console for MSPs. |

**Answering hard questions — three rules**

1. **Concede the limitation in one sentence.** Do not argue.
2. **Pivot to the design choice.** “That is why we built X.”
3. **End with what you would need.** “In production, we would add Y.”

---

# PART 8 — Grand Final Version (Top 3 push)

Use this only if you reach the final. The preliminary demo is evidence; the final is a story.

## The 4-minute finalist structure

| Time | Beat | What happens |
|---|---|---|
| 0:00–0:25 | Cold open | A named victim, one folder, one minute. No logo yet. |
| 0:25–0:50 | Insight | “Don’t identify the malware. Make it reveal itself.” |
| 0:50–2:20 | Live proof | Attack → canary → stop → restore → verify. Same demo, tighter narration. |
| 2:20–3:10 | Evidence | Three numbers, incident report, snapshot verification, comparison. |
| 3:10–3:40 | Why it matters | Small teams, no SOC, recovery receipt. |
| 3:40–4:00 | Close | “Detection without response is just a log.” |

## Higher-impact opening

> “At 9:14 AM, a 12-person accounting firm opened a shared folder. By 9:15, every invoice in it was encrypted. There was no security team to call. This is the gap CanaryGate is built for.”

Do not say “ransomware is a growing threat.” Start with the victim.

## The three numbers

Put these on a single slide, huge:

```text
7 files touched
7 files restored
0 failed SHA-256 checks
```

Then say:

> “We don’t claim zero damage. We claim the damage stops here — and we can prove every restored byte.”

## The “canary moment”

Before clicking Run, say:

> “Watch the file list. The attacker is about to make one mistake.”

When the canary turns red, stop talking for two seconds. Let the room see it. Then:

> “That is the tripwire. It is not a signature. It is a file that should never change.”

## The “receipt” moment

After verification, say:

> “Any tool can say ‘contained.’ This is the receipt: seven files, zero failures, every hash matches the original.”

## Finalist differentiation

Use three contrast lines:

- **Antivirus:** “Is this file malicious?” → **CanaryGate:** “Why is this file being touched?”
- **Alert-only tools:** “Here is what happened.” → **CanaryGate:** “Here is what we stopped and restored.”
- **Black-box security:** “Trust our score.” → **CanaryGate:** “Here are the factors, the files, and the hashes.”

## Stagecraft

- Two people only: narrator and driver. The narrator stands; the driver sits.
- Use a clicker; do not read from the screen.
- Put the live dashboard on the main screen and the incident report on a second monitor if available.
- Ask one judge to watch the file counter while you narrate. It creates participation.
- Have the backup video open in a second tab. If the demo fails, switch without apologizing.
- End on the contained incident, not on a slide. The product is the proof.

## Finalist Q&A strategy

- If asked “Is this production-ready?”: “No — and we are precise about what is demo-level. The workflow is real; the process attribution and immutability need production hardening.”
- If asked “Why won’t Microsoft build this?”: “They might. But the teams we target do not have Microsoft’s enterprise stack or a security team. A lightweight, local-first tool can reach them.”
- If asked “What is the moat?”: “The workflow and the evidence: canary placement, verified restore, and a transparent risk model tuned for small teams. The canary file is easy; the recovery receipt is not.”
- If asked “What would you do with funding?”: “Harden the agent, add ETW/auditd, and build a central console for MSPs.”

---

# Submission Readiness Checklist

## 1. Public prototype — required

Current build is local:

```text
http://127.0.0.1:5000
```

Judges cannot open this. Before 4:00 pm:

- **Fastest:** run a tunnel from the demo laptop:
  - `cloudflared tunnel --url http://127.0.0.1:5000`, or
  - `ngrok http 5000`
  - Keep the laptop awake and the terminal open.
- **More reliable:** deploy the container to Render/Railway/Fly with synthetic demo data; bind to `0.0.0.0`; use Waitress or Gunicorn, not the Flask dev server.
- **Do not expose real files.** The public instance must contain only the synthetic `Demo_Files`, `Canary_Files`, `Protected_Backup`, and `Snapshots`.
- Test the URL in an incognito window with no login, on a phone, and on a different network.
- Put the URL and a QR code on the final slide and the video end card.

## 2. Demo video — max 3 minutes

- 1080p, captions on, no personal notifications.
- Show the full loop: attack → canary → stop → restore → verify.
- End with the public URL and QR code.
- Upload to YouTube as unlisted or public; test the link in incognito.

## 3. Pitch deck — PDF, max 8 slides

- 16:9, dark theme, one idea per slide.
- Slide 5 must contain a real screenshot of the working UI.
- Slide 8 must contain the public URL and QR code.
- Export to PDF; check that fonts and screenshots are embedded.
- File name: `CanaryGate_SunwayKiro2026.pdf`.

## 4. Demo-day kit

- Laptop charged; charger; HDMI/USB-C adapter.
- Browser at 125% zoom; only CanaryGate tabs open.
- Backup video on the desktop.
- Reset the demo environment 2 minutes before presenting.
- One-page cue card with the four acts and the three numbers.
- Water. Breathe. Slow down.

## 5. Final 10-minute rehearsal

1. Reset.
2. Say the 30-second pitch.
3. Run the live demo with a timer.
4. Read the three numbers out loud.
5. Show the incident report and snapshot verify.
6. Close with the one-liner.
7. Repeat once without looking at notes.

---

**CanaryGate**  
*Detect the touch. Stop the spread. Restore the data.*
