# CanaryGate — Visual Design System & Slide Direction

**Sunway × Kiro Cybersecurity Hackathon 2026**  
**Public demo:** https://very-blades-camel-imports.trycloudflare.com  
**Deck:** 8 slides · 16:9 · PDF  
**Design principle:** *Calm authority under pressure.*

> CanaryGate should look like a security product a small business would trust — not a hacker movie, not a red-skull warning page. The visual system is built on visibility, control, and recovery.

---

# PART 1 — Master Design System

## 1.1 Palette

| Token | Hex | Role | Usage |
|---|---|---|---|
| Background | `#0B1020` | Primary canvas | 60–65% of every slide |
| Secondary background | `#131A35` | Cards, panels, diagram surfaces | 25–30% |
| Primary accent | `#00C8FF` | Brand, monitoring, normal state, links | 10% |
| Secondary accent | `#7C3AED` | Response, containment, active workflow | 5–8% |
| Alert | `#FF8A00` | Threat, canary hit, risk, warning | 5–8% |
| Success | `#22C55E` | Recovery, verified, contained | 5% |
| White text | `#F8FAFC` | Headlines, key numbers | — |
| Muted text | `#CBD5E1` | Body, labels, captions | — |

**Supporting neutrals**

| Token | Hex | Role |
|---|---|---|
| Panel border | `#243052` | 1px card/diagram borders |
| Deep panel | `#0F1630` | Nested panels, table rows |
| Disabled / line | `#334155` | Dividers, inactive states |
| Black-blue | `#070B16` | Full-bleed background behind screenshots |

## 1.2 The 60-30-10 rule

- **60%** `#0B1020` background. Let the screen breathe.
- **30%** `#131A35` cards and panels. Structure without noise.
- **10%** accents. Cyan is the default; orange and purple are events, not decoration; green is a result.

If a slide has more than 15% accent color, it will feel like an alarm panel. Reduce.

## 1.3 When to use each color

### Blue / cyan `#00C8FF` — “normal and visible”
Use for:
- CanaryGate wordmark and primary buttons.
- Monitoring, baseline, file inventory, normal status.
- Architecture components that observe or verify.
- Links, focus rings, selected states.
- The first slide and the final slide.

Do not use cyan for a threat. Cyan means “the system is watching.”

### Orange `#FF8A00` — “something is wrong”
Use for:
- Canary hit, threat detected, risk score high/critical.
- The exact file row that triggered the alarm.
- A single callout per slide.
- The “before” side of a comparison.

Do not use orange for body text or large backgrounds. It is a spotlight, not a theme.

### Purple `#7C3AED` — “the system is acting”
Use for:
- Response workflow, containment, process termination.
- The “CanaryGate responds” stage.
- Architecture components that take action.
- A progress state between alert and recovery.

Do not use purple for passive data. Purple means agency.

### Green `#22C55E` — “the result is verified”
Use for:
- Recovery complete, SHA-256 verified, zero failed.
- Read-only snapshot status.
- The “after” side of a comparison.
- The closing line.

Do not use green before the verification actually happens. Green is earned, not decorative.

## 1.4 Contrast and accessibility

| Pair | Approx. contrast | Use |
|---|---:|---|
| `#F8FAFC` on `#0B1020` | ~17:1 | Headlines, body |
| `#CBD5E1` on `#0B1020` | ~11:1 | Body, captions |
| `#00C8FF` on `#0B1020` | ~8:1 | Large labels, icons, links |
| `#FF8A00` on `#0B1020` | ~6.5:1 | Large labels, alert numbers |
| `#22C55E` on `#0B1020` | ~7:1 | Large labels, success numbers |
| `#7C3AED` on `#0B1020` | ~4.5:1 | Large text/icons only, not small body |

Rules:
- Body text must be at least 4.5:1; large text (24px+ bold) at least 3:1.
- Never use color alone. Pair with an icon, label, or shape.
- Purple on dark is borderline for small text. Use white text on a purple fill, or purple only for large labels/icons.
- Add a visible focus ring: 2px `#00C8FF` with 2px offset.
- Support reduced motion: replace pulsing with a static ring; keep transitions under 200ms.
- Do not rely on red/green differences. Use `✓ VERIFIED` and `! ALERT` labels.

## 1.5 Color journey

```text
NORMAL              THREAT              RESPONSE             RECOVERY
#00C8FF       →     #FF8A00       →     #7C3AED       →     #22C55E
calm                tension             action                relief
```

Every presentation should visibly move through these four states. If the deck is all cyan, the story has no stakes. If it is all orange, the audience is exhausted.

---

# PART 2 — Typography

## 2.1 Recommended fonts for PowerPoint

**Primary (safe on Windows / Office):**
- Titles: **Segoe UI Variable Display** or **Segoe UI Semibold**
- Body: **Segoe UI**
- Numbers: **Bahnschrift SemiBold** or **Segoe UI Semibold** with tabular figures
- File names / hashes: **Cascadia Mono** or **Consolas**

**If Segoe UI Variable is unavailable:**
- Titles: **Aptos Display** (Microsoft 365 default) or **Calibri Light**
- Body: **Aptos** or **Calibri**

**Free alternatives (if you need to install):**
- **Inter** — closest to modern SaaS; excellent at small sizes.
- **Manrope** — slightly more geometric, good for headlines.
- **IBM Plex Sans** — trustworthy, technical, less generic.
- **JetBrains Mono** — file names, hashes, terminal-like labels.

Do not mix more than **two families plus one mono**. For PowerPoint compatibility, use Segoe UI + Cascadia Mono.

## 2.2 Type scale

| Role | Size | Weight | Line height | Notes |
|---|---:|---:|---:|---|
| Hero title | 72–96 pt | 800 | 0.92–1.0 | One per deck; title slide only |
| Slide title | 40–54 pt | 700–800 | 1.02–1.1 | Max 2 lines |
| Section kicker | 11–12 pt | 700 | 1.2 | All caps, 2.2px tracking, cyan |
| Subtitle | 22–26 pt | 500–600 | 1.2 | One sentence |
| Body | 16–18 pt | 400 | 1.35–1.45 | Max 3 lines per block |
| Small body | 13–14 pt | 400 | 1.4 | Supporting detail |
| Caption / label | 10–12 pt | 600 | 1.3 | All caps, muted |
| Big number | 64–96 pt | 800 | 0.9 | One per slide |
| File name / hash | 12–14 pt | 400 | 1.3 | Mono, never body text |

## 2.3 Hierarchy rules

1. **One headline per slide.** It should make a claim, not label a topic.
   - Weak: “Architecture”
   - Strong: “One local loop. No cloud dependency.”
2. **One subhead.** A single sentence that explains why the headline matters.
3. **Three support points maximum.** If you need more, split the slide.
4. **Numbers are hierarchy.** A 72pt number is read before a 18pt paragraph. Use that deliberately.
5. **Left-align almost everything.** Centered body text is harder to scan. Center only the title slide and the closing statement.
6. **Use generous line spacing.** Titles 1.0–1.1; body 1.35–1.45.
7. **Avoid all-caps paragraphs.** All caps only for kickers, labels, and the four closing verbs.

## 2.4 PowerPoint-ready text styles

Create these styles in the master:

| Style name | Font | Size | Weight | Color |
|---|---|---:|---:|---|
| `CG / Kicker` | Segoe UI | 11 | Bold | `#00C8FF` |
| `CG / H1` | Segoe UI Semibold | 54 | Bold | `#F8FAFC` |
| `CG / H2` | Segoe UI Semibold | 40 | Bold | `#F8FAFC` |
| `CG / Sub` | Segoe UI | 22 | Semibold | `#CBD5E1` |
| `CG / Body` | Segoe UI | 17 | Regular | `#DCE5F2` |
| `CG / Small` | Segoe UI | 13 | Regular | `#CBD5E1` |
| `CG / Number` | Bahnschrift | 72 | Bold | `#F8FAFC` |
| `CG / Mono` | Cascadia Mono | 12 | Regular | `#CBD5E1` |

---

# PART 3 — Icon Style

## 3.1 One family only

Use **Fluent UI System Icons** (Microsoft) in **Regular** or **Rounded** style. They match the Microsoft Security / Defender / Sentinel aesthetic and are available in PowerPoint via the Fluent icon font or SVG.

- Stroke: 2px at 24px; 2.5px at 32px.
- Corners: rounded.
- Fill: mostly outline; 8–12% tinted fill behind the icon, never a full gradient.
- Size: 24px in cards, 32px in section headers, 48px in the hero diagram.
- Color: one accent per icon, matching its stage.
- No 3D, no shadows, no glossy effects, no “hacker” glyphs.

## 3.2 Icon map

| Concept | Fluent icon | Color | Use |
|---|---|---|---|
| Monitoring | `Eye` / `DesktopPulse` | Cyan | “We are watching.” |
| Detection | `Radar` / `Alert` | Orange | A signal appeared. |
| Canary file | `FileWarning` / `ShieldKeyhole` | Orange | The tripwire file. |
| Hash verification | `Fingerprint` / `CheckmarkCircle` | Green | Identity of the bytes. |
| Alert | `Warning` | Orange | The moment of truth. |
| Containment | `ShieldLock` / `Prohibited` | Purple | The system acts. |
| Recovery | `ArrowCounterclockwise` / `History` | Green | The data returns. |
| Dashboard | `Grid` / `DataBarVertical` | Cyan | Visibility. |
| Backup / snapshot | `History` / `CloudArrowUp` | Green | A point in time. |
| Process | `WindowConsole` / `Chip` | Purple | The actor. |

## 3.3 Icon composition

- Put the icon inside a **32×32 or 40×40 rounded square** with a 10% tint of its accent.
- Keep a **12px gap** between icon and label.
- Align icon tops with the cap height of the adjacent heading.
- In diagrams, use the icon at the left of the box label; do not center it above a paragraph.

---

# PART 4 — Slide-by-Slide Design

**Canvas:** 16:9, 13.333 × 7.5 in (1280 × 720 px).  
**Margins:** 0.55–0.65 in left/right; 0.5 in top; 0.45 in bottom.  
**Grid:** 12 columns, 0.2 in gutter.  
**Footer:** `CANARYGATE · SUNWAY × KIRO 2026` left; slide number right; 9–10pt, muted, 60% opacity.

## Slide 1 — Title

**Purpose:** establish the brand, the category, and the promise in five seconds.

**Exact copy (use verbatim):**

```text
CANARYGATE
Lightweight Ransomware Detection & Response
Detect Early. Respond Faster. Recover Smarter.
Sunway × Kiro Cybersecurity Hackathon 2026
```

**Layout:**
- Top left: event line `SUNWAY × KIRO CYBERSECURITY HACKATHON 2026` in cyan kicker.
- Top right: pill `● WORKING PROTOTYPE · LIVE DEMO`.
- Center-left: `CANARYGATE` at 96–112pt; `GATE` can be cyan, `CANARY` white.
- Under the wordmark: subtitle at 26–28pt; tagline at 26–28pt in cyan.
- Under the tagline: event name at 12–13pt muted.
- Bottom left: public URL in 14–15pt mono cyan; bottom right: QR code 96–110px inside a white rounded card.

**Color:** background `#0B1020`; only cyan as accent; no orange or green yet. This is the “normal” state.

**Hierarchy:** wordmark → tagline → subtitle → event → URL/QR.

**Graphics:** a thin cyan rule (48px) above the wordmark; a subtle radial cyan glow behind the top-right; no shield clipart.

**Animation:** 0.3s fade-up for the wordmark; no typing effect; no glitch.

**Speaker focus:** “CanaryGate is a lightweight detection, containment and recovery tool for teams without a security team.”

**If you also want the closing phrase on this slide:** do not. The closing phrase belongs on Slide 8. Putting both on Slide 1 makes the title slide read like a poster, not a pitch.

## Slide 2 — Problem

**Purpose:** make the risk concrete in 15 seconds.

**Headline:** “Ransomware doesn’t need your network. It needs one folder.”

**Layout:**
- Left 55%: a file-list card showing `invoices_2026.xlsx`, `payroll_march.csv`, `client_contracts/`, each with an orange `LOCKED` tag. One canary row in cyan `TRIPWIRE`.
- Right 45%: three stacked KPI cards:
  - `SECONDS` — “to lose the files that run the business.”
  - `NO SOC` — “small teams, freelancers and students.”
  - `TOO LATE` — “a detection alert after encryption is just a log.”

**Color:** background + panel; orange only on `LOCKED` tags and one KPI; cyan on the canary row.

**Hierarchy:** headline → file list → `SECONDS` KPI → supporting lines.

**Graphics:** file rows should look like a real file browser, not a red skull. Use mono font for names.

**Animation:** file rows turn orange one by one (0.2s each) on first build; no shaking, no glitch.

**Speaker focus:** “The files that run the business are the files that get encrypted first.”

## Slide 3 — Who Is At Risk

**Purpose:** make the audience see a person, not a market segment.

**Headline:** “The people who need it most have the least security.”

**Layout:** three equal cards, each with:
- a small role tag (`12-PERSON FIRM`, `SOLO OPERATOR`, `ONE PERSON`),
- a role title (`Accounting firm`, `Freelancer`, `Student`),
- one sentence of risk,
- one line of impact (`cash flow stops`, `reputation + income`, `work that cannot be recreated`).

**Color:** cyan tags; no orange; one thin cyan rule at the bottom with the line “Existing tools assume a security team. CanaryGate assumes none.”

**Hierarchy:** role title → risk sentence → impact line.

**Graphics:** no stock photos of hooded hackers. Use a simple object per card: a folder, a laptop, a graduation cap — outline icons only.

**Animation:** cards appear left-to-right, 0.15s stagger. No zoom.

**Speaker focus:** “These are not enterprises. They may not know what EDR means. But they have files they cannot afford to lose.”

## Slide 4 — How CanaryGate Works

**Purpose:** explain the product in one horizontal read.

**Headline:** “One local loop. Monitor → Detect → Alert → Contain → Recover.”

**Layout:** five equal steps across the slide:
1. **Monitor** — cyan — “Watch the folder and keep a SHA-256 baseline.”
2. **Detect** — orange — “A canary file changes — a high-signal event.”
3. **Alert** — orange — “Show the file, the time, and the risk.”
4. **Contain** — purple — “Stop the registered process and find every change.”
5. **Recover** — green — “Restore and verify every byte by SHA-256.”

**Color:** the five steps form the visual journey. Keep the arrows/connectors neutral.

**Hierarchy:** step numbers → verbs → one-line description.

**Graphics:** each step is a rounded card with a 24px number circle and a 24px icon. A thin connector line runs behind the cards. Add a small “NOT ANTIVIRUS / NOT EDR” pill row below.

**Animation:** build the flow left-to-right; each step fades in with its color. Do not animate all five at once.

**Speaker focus:** “We don’t identify the malware. We make it reveal itself by touching a file that should never change.”

## Slide 5 — Architecture

**Purpose:** prove the product is real, not a mockup — without turning the slide into a wiring diagram.

**Headline:** “Local-first. No cloud dependency. Every component has one job.”

**Layout:** three horizontal bands inside a 1px panel:
- **Band 1 — Observe:** File system → Watchdog → SHA-256 engine → Canary detection.
- **Band 2 — Act:** psutil identity check → Response orchestrator → Backup & recovery.
- **Band 3 — Show:** Flask dashboard + API.

A bottom data strip: `baseline.json · events.json · incidents.json · Snapshots (read-only)`.

A dashed trust boundary around the whole diagram with label `localhost · synthetic demo data only`.

**Color:**
- Watchdog / SHA-256 / dashboard: cyan.
- Canary detection: orange.
- psutil / response: purple.
- Backup / recovery: green.
- Data stores: neutral `#131A35` with `#CBD5E1` labels.
- Connectors: `#3B4A6B`, 1.5pt, arrowheads.

**Hierarchy:** band labels → component names → 2–4 word sublabels. No paragraphs inside boxes.

**Graphics:** rounded rectangles (12px radius), 1.5pt borders, no shadows; one icon per box; no crossing lines. If a line must cross, use a 2px gap/bridge.

**Animation:** reveal Observe → Act → Show, one band at a time. Keep the trust boundary static.

**Speaker focus:** “The dashboard is the visible part. The important part is the local loop: watch, verify, act, restore.”

## Slide 6 — Live Detection Demo

**Purpose:** show the working product at the exact moment of detection.

**Headline:** “The canary moment. Files change. The tripwire fires. The loop closes.”

**Layout:**
- Left 62%: a browser frame containing a cropped screenshot of the real dashboard (Live Attack View).
- Right 38%: three small cards:
  - `WHAT JUDGES SEE` — “Each row is a real file event. The canary turns orange; the response sequence fills in automatically.”
  - `RISK SCORE` — `HIGH` + a 72% orange gauge + “current exposure.”
  - `THE PROOF` — “0 failed SHA-256 checks after recovery.”
- Add two thin annotation lines on the screenshot: one pointing at the canary row, one at `Terminated Successfully`.

**Color:** screenshot is dark; annotation lines cyan; the canary callout orange; the verification callout green. Do not add a red overlay.

**Hierarchy:** screenshot → canary row → risk gauge → proof.

**Graphics:** browser frame with a 1px cyan border; no fake browser chrome beyond three dots and a URL. Keep the screenshot at native aspect ratio; never stretch.

**Animation:** none on the screenshot. Fade in the three right cards after the screenshot. If you animate the canary row, use a 1.2s orange pulse, once.

**Speaker focus:** “This is not a mockup. Every row is a file event from the run.”

## Slide 7 — Creativity & Differentiation

**Purpose:** make the approach memorable and defensible.

**Headline:** “Cheap deception. Complete loop. Transparent evidence.”

**Layout:** three equal columns:
1. **Cheap deception** — cyan — “Canary files cost almost nothing and produce near-zero false positives. No signature feed. No model training.”
2. **Complete loop** — orange — “Detect, contain, restore, verify. Most tools stop at the alert; we finish the job.”
3. **Transparent** — green — “Risk score with visible factors, event log, read-only snapshots. No black box.”

Below: a two-card contrast strip:
- `ANTIVIRUS` — “signature → alert”
- `CANARYGATE` — “touch → stop → restore”

**Color:** one accent per column; the contrast strip uses orange for the old model and green for CanaryGate.

**Hierarchy:** three claims → one contrast line → closing sentence “We don’t sell a black box. We show the evidence.”

**Graphics:** one icon per column; no screenshots here. Use a thin vertical divider between columns, not heavy boxes.

**Animation:** columns fade in left-to-right; the contrast strip slides in last. No more than 0.2s per element.

**Speaker focus:** “Anyone can plant a honeypot file. The difference is what happens next.”

## Slide 8 — Impact & Closing

**Purpose:** land the emotional and practical outcome.

**Exact copy (use verbatim):**

```text
Ransomware is dangerous not because files change.
It’s dangerous because users often discover it too late.

CanaryGate helps users detect threats earlier, understand what happened,
respond before damage spreads, and recover with confidence.

Detect.
Understand.
Respond.
Recover.

CanaryGate
Lightweight Ransomware Detection & Response Tool
```

**Layout:**
- Top 45%: the two-line quote at 30–34pt; the second line in orange.
- Middle: the paragraph at 16–17pt, max 3 lines.
- Below: four verbs in a row — `Detect.` cyan, `Understand.` orange, `Respond.` purple, `Recover.` green. Each with a 3px top rule.
- Bottom left: `CanaryGate` 24pt + descriptor 12pt muted.
- Bottom right: public URL + QR code.

**Color:** the four verbs carry the entire journey; everything else is white/muted. No extra decoration.

**Hierarchy:** quote → paragraph → verbs → wordmark/URL.

**Graphics:** no icons; the four verbs are the graphic. A very subtle radial glow behind the quote, max 8% opacity.

**Animation:** quote fades in; verbs appear one by one with a 0.15s stagger; QR is static. End with 2 seconds of silence.

**Speaker focus:** “Detection without response is just a log. CanaryGate detects, contains and recovers.”

---

# PART 5 — Architecture Diagram Style

## 5.1 Canvas and grouping

- Use a 16:9 area with a 0.4 in inner padding.
- Draw a **dashed trust boundary** around the local system: `localhost · synthetic demo data only`. Color `#31506B`, 1pt dashed.
- Group components into three horizontal bands with 10–12px band labels:
  - `OBSERVE`
  - `ACT`
  - `SHOW`
- Keep a **data strip** at the bottom for stores. Data is passive; do not color it like an actor.

## 5.2 Shapes

| Element | Shape | Style |
|---|---|---|
| Component | Rounded rectangle, 12px radius | 1.5pt border, `#131A35` fill |
| Data store | Rounded rectangle, 10px radius | 1pt border `#334155`, `#0C1428` fill |
| Trust boundary | Dashed rectangle | 1pt `#31506B`, no fill |
| Connector | Straight line | 1.5pt `#3B4A6B`, arrowhead |
| Label | Text only | 10–12pt, `#CBD5E1` |

Do not use cylinders, clouds, or 3D boxes. Do not use more than one shape family.

## 5.3 Component color map

| Component | Color | Icon | Sublabel |
|---|---|---|---|
| File system | Neutral | `Folder` | `Demo_Files · Canary_Files` |
| Watchdog | Cyan | `Eye` | `filesystem events` |
| SHA-256 engine | Cyan | `Fingerprint` | `baseline + change detection` |
| Canary detection | Orange | `FileWarning` | `high-signal tripwire` |
| Psutil | Purple | `WindowConsole` | `PID identity check` |
| Response orchestrator | Purple | `ShieldLock` | `stop → analyse → restore → verify` |
| Backup & recovery | Green | `ArrowCounterclockwise` | `Protected_Backup + snapshots` |
| Flask dashboard | Cyan | `Grid` | `status · report · verify` |
| Baseline / events / incidents | Neutral | `Database` | `local JSON/SQLite` |
| Snapshots | Green | `History` | `read-only · SHA-256 manifest` |

## 5.4 Flow

```text
File system → Watchdog → SHA-256 → Canary detection
                                      ↓
                                 Response orchestrator
                                      ↓
                         Backup & recovery → Flask dashboard
```

- Put `psutil` below the orchestrator, connected with a short vertical line.
- Put the data strip below all bands, connected with thin dotted lines, not arrows.
- Keep the dashboard at the far right: it observes, it does not drive the flow.

## 5.5 Labels

- Box title: 12.5–13pt, semibold, white.
- Box sublabel: 9.5–10pt, muted, max 2 lines.
- Band label: 10pt, all caps, 1.4px tracking, muted.
- Trust boundary label: 9pt mono, `#7E8BA3`, bottom-left.

## 5.6 Common mistakes

- Too many arrows. Use one direction.
- Coloring every box. Only color the actors; data is neutral.
- Writing sentences inside boxes. Use 2–4 word sublabels.
- Mixing icons from different families.
- Forgetting the trust boundary; without it, the diagram looks like a cloud product.

---

# PART 6 — Demo Screen Design

## 6.1 The demo screen is the product

Judges will remember the live screen more than any slide. Design it as a **control room**, not a terminal.

### Screen zones (top to bottom)

| Zone | Content | Visual importance |
|---|---|---|
| 1. Top bar | Wordmark, `Monitoring: Active` pill, `CONTROLLED SIMULATION` pill | Low |
| 2. Status banner | `NO THREAT DETECTED` → `THREAT DETECTED` → `INCIDENT CONTAINED` | **Highest** |
| 3. Overview tiles | Monitoring, files, honeypots, files differing, **risk score**, last event | High |
| 4. Threat / Response / Controls | Alert details, response stages, simulator controls | High |
| 5. Live Attack View | Flow steps, file list, response sequence | **Highest during attack** |
| 6. Backup & Snapshots | Snapshot table, verify, backup inventory | Medium |
| 7. Activity Timeline | Chronological evidence | Medium |
| 8. Scenario Comparison | OFF vs ON | High at closing |

### Placement rules

- Put the **status banner** directly under the top bar. It is the first thing the eye lands on.
- Put the **risk score** in the overview row, not in a corner. It is a headline metric, not a footnote.
- Put the **canary row** first in the file list when it appears, with an orange background and a `HONEYPOT` tag.
- Put the **response sequence** to the right of the file list, so the eye reads “what happened → what we did.”
- Put **Backup & Snapshots** below the live view. It answers “can we trust the recovery?”
- Put **Scenario Comparison** last. It is the closing argument, not the opening.

### Color usage on the demo screen

| State | Banner | Buttons | File tags | Risk |
|---|---|---|---|---|
| Normal | Cyan/green border, dark panel | Cyan primary | Neutral | Green / 0 |
| Threat | Orange border/background tint | Orange is not a button color | Orange `ENCRYPTED` | Orange high |
| Response | Purple stage pills | Purple/cyan | Orange canary | Orange/red? Use orange |
| Recovered | Green border/background tint | Green secondary | Green `RESTORED` | Green / 0 |

Do not flood the screen with red. The palette’s alert is orange. One orange banner is stronger than ten red boxes.

### Screen recording setup

- 1440p or 1080p, 30 fps, browser at 125% zoom.
- Hide bookmarks, extensions, OS notifications, personal tabs.
- Use a clean Chrome profile; no dark-mode extension that changes the product.
- Use a subtle click highlight (12px ring, cyan, 60% opacity).
- Move the cursor deliberately; do not circle.
- Record the full loop in one take if possible; cut only between acts.

### What to show in 3 minutes

1. Overview + risk 0 (5s).
2. Controls + Run (5s).
3. Live file list + canary (25s).
4. Response stages + numbers (20s).
5. Incident report (10s).
6. Snapshot verify (10s).
7. Comparison (10s).

Do not show code, terminal output, or settings pages.

---

# PART 7 — Visual Storytelling

## 7.1 The emotional arc

```text
CALM          TENSION          CLARITY          RELIEF          CONFIDENCE
blue     →    orange      →    purple      →    green      →     blue/white
“we watch”    “it happened”    “we act”         “it’s back”      “we can do this”
```

The audience should feel the color change before they understand the architecture.

## 7.2 Storyboard by minute

| Time | Color | What the audience feels | What is on screen |
|---|---|---|---|
| 0:00–0:20 | Blue | Calm, curious | A normal folder; a small team |
| 0:20–0:50 | Blue → cyan | Interested | CanaryGate wordmark, dashboard, canaries |
| 0:50–1:20 | Blue → orange | Tension | Files turning orange; risk rising |
| 1:20–1:50 | Orange | Alarm | Canary row; `THREAT DETECTED` |
| 1:50–2:20 | Purple | Control | Response stages; process terminated |
| 2:20–2:40 | Green | Relief | Files restored; SHA-256 verified |
| 2:40–3:00 | Blue/white | Confidence | Comparison; closing line; URL/QR |

## 7.3 Visual transitions

- Use a **single** color transition per act. Do not animate every element.
- The canary row should be the only orange pulse; everything else is static.
- The response stages can illuminate in sequence (purple), then the verification line turns green.
- The final slide should return to blue/white, not stay green. Confidence is calm, not celebratory.

## 7.4 What not to do

- Do not use red skulls, hooded figures, binary rain, or “ACCESS DENIED” screens.
- Do not use a green terminal theme. It reads as a CTF, not a product.
- Do not use a red alert on every slide. It desensitizes the audience.
- Do not use stock “hacker in a dark room” photos. They undermine trust.
- Do not show a fake “99.9% detection” number. One real run is stronger.

---

# PART 8 — Final Polish

## 8.1 Top 20 presentation design mistakes

1. Too much text per slide.
2. Fonts below 14pt in the body.
3. Low-contrast gray on dark.
4. Five accent colors competing.
5. Orange/red on every slide.
6. Hacker-movie clichés.
7. Stock photos of hooded people.
8. Spaghetti architecture diagrams.
9. Reading the slide to the judges.
10. No live demo, or a demo that is not reset.
11. No backup video.
12. Unreadable screenshots.
13. Mixed icon families.
14. Three or more fonts.
15. Centered body text.
16. No visual hierarchy.
17. Decorative animations.
18. No clear ask or next step.
19. Overclaiming “100% detection.”
20. Ending with “Thank you” instead of a claim.

## 8.2 Top 20 design tricks that look professional

1. One idea per slide.
2. The 3-second rule: the headline must be readable in 3 seconds.
3. Big numbers, small labels.
4. A 12-column grid with consistent margins.
5. Generous white space.
6. Color = state, not decoration.
7. Real UI screenshots, cropped and annotated.
8. One icon family, one stroke weight.
9. Two fonts maximum, plus mono.
10. Subtle gradients, not rainbow gradients.
11. Soft shadows only on screenshots.
12. 1px borders on dark panels.
13. An 8pt spacing scale (8/16/24/32/48).
14. Align every edge to the grid.
15. Limit the palette to five colors.
16. Use white space to separate sections, not lines.
17. Animate state changes, not entrances.
18. Progressive disclosure: one layer per slide.
19. End with a single sentence, not a paragraph.
20. Repeat one visual motif (the canary line) across the deck.

## 8.3 Top 10 techniques used by winning hackathon teams

1. **Demo before architecture.** Show the product work, then explain it.
2. **One named persona.** “A 12-person accounting firm” beats “SMBs.”
3. **Before/after.** Show the same attack with CanaryGate OFF and ON.
4. **One number.** “7 restored, 0 failed” is stronger than ten metrics.
5. **A failure plan.** A backup video and a reset button signal maturity.
6. **A 3-minute story.** Problem → insight → proof → impact.
7. **Rehearsed handoffs.** One narrator, one driver; no dead air.
8. **Judge language.** Use “working prototype,” “who faces the risk,” “what’s distinctive,” “can the judges follow.”
9. **Honest limitations.** Conceding the canary limitation makes the rest credible.
10. **A memorable closing line.** “Detection without response is just a log.”

## 8.4 Final checklist

- [ ] 16:9, 8 slides, PDF exported.
- [ ] Slide 1 uses the exact opening copy.
- [ ] Slide 8 uses the exact closing copy.
- [ ] Public URL and QR on slides 1 and 8.
- [ ] Real screenshot on slide 6, not a mock.
- [ ] One icon family, one stroke weight.
- [ ] No red-skull/hacker imagery.
- [ ] Body text ≥ 14pt.
- [ ] Color journey blue → orange → purple → green.
- [ ] Live demo reset and rehearsed twice.
- [ ] Backup video on the desktop.
- [ ] 30-second pitch memorized.
- [ ] 20 Q&A answers reviewed.
- [ ] Public URL tested in incognito and on a phone.

---

**CanaryGate**  
*Detect early. Respond faster. Recover smarter.*
