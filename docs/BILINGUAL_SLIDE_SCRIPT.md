# CanaryGate — Bilingual Slide Script

**8 slides · 3–4 sentences per slide · English + 中文**  
**Pace:** calm, 20–25 seconds per slide → about 3:00–3:30 total.  
**Rule:** say the sentence, then stop. Do not add filler.

---

## Slide 1 — Title

**EN:**
This is CanaryGate — a lightweight ransomware detection, containment and recovery tool.
We built it for the teams most likely to be hit and least likely to have a security team.
The live demo is open at the URL on screen — no login, synthetic files only.
Our promise is simple: detect early, respond faster, and recover smarter.

**中文：**
这是 CanaryGate，一个轻量级的勒索软件检测、阻断与恢复工具。
我们为最容易受攻击、却最没有安全团队的群体而做。
屏幕上的网址就是实时 demo——无需登录，只使用合成文件。
我们的承诺很简单：更早检测、更快响应、更聪明地恢复。

**Cue:** Point to the wordmark, then the URL/QR. Pause before “Our promise.”

---

## Slide 2 — Problem

**EN:**
Ransomware does not need your whole network; it only needs one folder.
For a small firm, that folder holds payroll, invoices and client records.
They have no SOC, no EDR, and no on-call security engineer.
A detection alert after encryption is just a log — the damage is already done.

**中文：**
勒索软件不需要你的整个网络，它只需要一个文件夹。
对小型公司来说，那个文件夹里是工资、发票和客户资料。
他们没有 SOC、没有 EDR，也没有随叫随到的安全工程师。
加密完成后的检测告警只是一条日志，损失已经发生。

**Cue:** Point to the orange `LOCKED` rows. Pause after “one folder.”

---

## Slide 3 — Who Is At Risk

**EN:**
Our target users are not enterprises; they are a 12-person accounting firm, a freelancer, and a student.
One shared folder can stop their cash flow, their reputation, or four years of work.
Existing security tools assume a security team to operate them.
CanaryGate assumes none.

**中文：**
我们的目标用户不是大企业，而是 12 人的会计事务所、自由职业者和学生。
一个共享文件夹，就可能让他们的现金流、声誉或四年的成果停摆。
现有安全工具默认你有一个安全团队来操作。
CanaryGate 默认你没有。

**Cue:** Slow down on the three personas. Land hard on “CanaryGate assumes none.”

---

## Slide 4 — How CanaryGate Works

**EN:**
CanaryGate runs one local loop: monitor, detect, alert, contain, and recover.
We plant canary files that no legitimate user or process should ever change.
When ransomware touches one, we stop the process, restore the affected files, and verify every restore with SHA-256.
It is not an antivirus and not an EDR; it is a tripwire, a circuit breaker, and a recovery receipt.

**中文：**
CanaryGate 运行一个本地闭环：监控、检测、告警、阻断、恢复。
我们放置诱饵文件（canary files），正常用户或程序都不应该修改它们。
当勒索软件碰到其中一个，我们会终止进程、恢复受影响文件，并用 SHA-256 验证每一次恢复。
它不是杀毒软件，也不是 EDR；它是一道绊线、一个断路器，和一张恢复回执。

**Cue:** Trace the five steps with your hand. Do not read the descriptions.

---

## Slide 5 — Architecture

**EN:**
The architecture is local-first: Watchdog watches the files, and a SHA-256 engine keeps the baseline.
Canary detection raises the alarm; psutil checks the process identity; the response orchestrator stops it, restores from backup, and verifies the result.
The Flask dashboard shows the live state, the incident report, the risk score, and read-only snapshots.
In this demo, process identity is registered by the simulator; production would use OS telemetry such as ETW or auditd.

**中文：**
架构是本地优先的：Watchdog 监控文件，SHA-256 引擎维护基线。
诱饵检测触发告警；psutil 校验进程身份；响应编排器终止进程、从备份恢复并验证结果。
Flask 仪表盘展示实时状态、事件报告、风险评分和只读快照。
在这个 demo 中，进程身份由模拟器自行注册；生产环境会使用 ETW 或 auditd 等操作系统遥测。

**Cue:** Point to Observe → Act → Show. Do not read every box; the caveat is a trust signal.

---

## Slide 6 — Live Detection Demo

**EN:**
This is the live prototype — every row you see is a real file event, not hardcoded text.
The simulator changes files, the canary turns orange, and the risk score rises.
Then CanaryGate stops the process, restores the affected files, and reports zero failed SHA-256 checks.
The point is simple: detection without response is just a log; we close the loop.

**中文：**
这是实时运行的原型——你看到的每一行都是真实文件事件，不是写死的文字。
模拟器修改文件，诱饵文件变橙，风险评分上升。
然后 CanaryGate 终止进程、恢复受影响文件，并报告 0 个 SHA-256 校验失败。
重点很简单：没有响应的检测只是一条日志；我们把这个闭环走完。

**Cue:** Run the demo. Let the canary row sit for two seconds before speaking again.

---

## Slide 7 — Creativity & Differentiation

**EN:**
Anyone can plant a honeypot file; the difference is what happens next.
We combine cheap deception, a complete response loop, and transparent evidence.
Antivirus asks, “Is this file malicious?” We ask, “Why is this file being touched at all?”
That is why CanaryGate is not another scanner — it detects, contains, restores, and proves it.

**中文：**
任何人都可以放一个蜜罐文件；真正的区别在于接下来发生什么。
我们把低成本欺骗、完整响应闭环和透明证据结合在一起。
杀毒软件问的是“这个文件恶意吗？”我们问的是“为什么这个文件会被碰？”
所以 CanaryGate 不是又一个扫描器——它检测、阻断、恢复，并证明结果。

**Cue:** Pause before the antivirus contrast. Let the question land.

---

## Slide 8 — Impact & Closing

**EN:**
Ransomware is dangerous not because files change, but because users discover it too late.
CanaryGate helps users detect earlier, understand what happened, respond before damage spreads, and recover with confidence.
Our goal is simple: turn “we lost the files” into “we lost a few files — and they are back.”
Detect. Understand. Respond. Recover. Detection without response is just a log.

**中文：**
勒索软件的危险，不在于文件被修改，而在于用户发现得太晚。
CanaryGate 帮助用户更早检测、理解发生了什么、在损失扩大前响应，并有信心地恢复。
我们的目标很简单：把“文件全没了”变成“我们丢了几个文件，但它们回来了”。
检测。理解。响应。恢复。没有响应的检测，只是一条日志。

**Cue:** Slow down on the four verbs. After the last line, stop talking.

---

## One-page cue card

| Slide | Say this | Do this |
|---|---|---|
| 1 | “Lightweight detection, containment and recovery.” | Point to URL/QR |
| 2 | “It only needs one folder.” | Point to `LOCKED` rows |
| 3 | “CanaryGate assumes none.” | Pause |
| 4 | “Tripwire, circuit breaker, recovery receipt.” | Trace five steps |
| 5 | “Local-first, no cloud dependency.” | Point to Observe → Act → Show |
| 6 | “Real file events, not hardcoded text.” | Run demo; let canary sit |
| 7 | “Anyone can plant a honeypot. The difference is what happens next.” | Pause |
| 8 | “Detection without response is just a log.” | Stop talking |

---

**CanaryGate**  
*Detect early. Respond faster. Recover smarter.*
