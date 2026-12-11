# Everyware — test and capture checklist

[Submission checklist](README.md) · [Narration outline](demo-script.md) · [Full learning workbook](../guided-session.md)

Prepared 11 December 2026 (WIB). Planning allowance: 30–45 minutes for the focused tests and captures below, excluding QNX installation troubleshooting and retakes.

## Confirmed at this pause

The user's screenshots show the browser workbench live, Modbus device I/O connected and MQTT subscriber status fresh. They show a stopped controller and empty bins. These are startup/connectivity observations; the five lesson results below have not yet been supplied or marked passed.

The earlier Codespaces SDK install timed out. On 11 December, the owner's [remote workflow](https://github.com/wilisail/everyware/actions/runs/48762054325) installed the official SDK, successfully cross-compiled the controller for QNX 8 x86-64 and passed all evidence checks. [Reviewed reports](../evidence/qnx-2026-12-11/README.md) are saved. QNX OS execution remains untested. No further Codespaces SDK installation is needed for this demo path.

## Pause now and resume later

1. In the QNX installer terminal, press **Ctrl+C** to cancel the outstanding attempt if it is still running. Allow any cleanup to finish.
2. In the preview terminal, press **Ctrl+C** to stop the workbench.
3. At [Your Codespaces](https://github.com/codespaces), choose **… → Stop codespace** for the existing Everyware workspace. Keep the Codespace and its saved files.
4. Saved files persist; in-memory conveyor counts, alarms and lesson progress reset. Download any run reports you want before stopping.

Later, restart the same Codespace. In its cloud terminal:

```sh
cd /workspaces/everyware
git pull --ff-only
python3 tools/workbench.py serve
```

Open **Ports → 8000 → Open in Browser**, with visibility **Private**. Port 1502 is Modbus, and port 1883 is MQTT; use 8000 for the webpage. Opening the workbench does not require restarting the QNX installer. If Git refuses the update because of local edits, preserve them and inspect the output.

## The buttons to use for every lesson

At the top, find **Scenario lab: see what each part contributes**.

1. Select the exact lesson title from the dropdown.
2. Click **Load lesson (new run)**.
3. Keep **Pause at successful checkpoints so I can inspect the values** checked.
4. Click **Play / continue**. It pauses when the next check passes. Scroll to the named section, capture the requested evidence, then return to **Play / continue**.
5. Expand **Checkpoint results** to inspect the actual expected/observed checks.
6. At the end, click **Download run report** before loading another lesson.

The lesson itself presses the process controls in the documented sequence. During these automated trials, use the Scenario lab controls; a manual process button interrupts the lesson. **Pause timeline** freezes virtual time and is different from **Stop belt**. A controller may correctly remain RUNNING while the timeline is paused.

Loading, restarting, importing or choosing Free play begins a fresh virtual trial. If a check fails, preserve its report and screenshot the failure for diagnosis.

## Test 1 — normal sorting, PLC decision and Modbus

Select **Follow two items through the full stack**.

- **Checkpoint 1:** two waiting items, controller STOPPED, plastic gate false. This verifies that queuing alone does not start the belt or select plastic.
- **Checkpoint 2:** photoeye ON, class 1 / plastic, plastic gate selected. The deliberate pause holds the short event for inspection.
- **Checkpoint 3:** plastic bin **1**, other bin **1**, last arrival routed to other and matching its preset label.

Capture these three views:

| Capture | Section and exact expansion | Evidence to keep readable |
| --- | --- | --- |
| **01 — sorting decision** | **PLC: decisions and interlocks** link → **PLC scan: inputs → logic → outputs**, at checkpoint 2 | Photoeye ON, class 1 / plastic, gate output plastic, 500 ms gate-hold setting |
| **02 — device exchange** | **Modbus: device I/O** link → expand **Register map and last completed readback** and **Last 16 gateway frames**, at checkpoint 2 | Presence/class inputs, gate coil/readback and actual TX/RX frame rows. Use two screenshots if the expanded tables do not fit legibly. |
| **03 — two correct bins** | Conveyor drawing and controller/bin count cards, at checkpoint 3 | Plastic 1, Other 1, route/arrival context and a completed trial |

Download **Download run report**, **Download lesson JSON** and **Controller inputs CSV** for this lesson. Keep the original filenames, or add the test number without changing their extensions.

Recommended motion clip: 15–25 seconds showing real item movement and arrival, with short checkpoint pauses. The class labels are preset simulation inputs; this scene is not camera/AI classification.

## Test 2 — jam acknowledgement and controlled restart

Select **Jam: acknowledge, clear, reset, then start**. This lesson has five checkpoints.

1. Jam raises **JAM**, controller FAULT, belt OFF.
2. Acknowledgement changes the alarm to acknowledged; controller remains FAULT and Reset is still blocked while the jam cause exists.
3. Clearing the jam makes Reset available, while FAULT stays latched.
4. Reset produces **STOPPED**, with belt OFF.
5. A separate Start resumes the original item; plastic bin becomes **1** and controller RUNNING.

| Capture | Where and when | Evidence |
| --- | --- | --- |
| **04 — seen but still faulted** | At checkpoint 2, **HMI/SCADA: observation and alarms** → **Current alarms and recovery**, plus controller overview if it fits | JAM acknowledged, cause/fault still active, recovery guidance. Take an extra overview image if FAULT is outside the frame. |
| **05 — reset stays stopped** | At checkpoint 4, controller overview/count cards; optionally expand **Alarm transitions — last 40** | STOPPED, belt OFF, with the recovery sequence visible in history |

Finish checkpoint 5 and download the run report. Recommended second motion clip: 20–30 seconds covering FAULT → acknowledgement → cause clear → Reset/STOPPED → separate Start. The automated lesson performs each operation as you continue.

## Test 3 — MQTT failure affects reports while sorting continues

Select **MQTT: losing reports does not stop sorting**.

- The first checkpoint is after the broker has stopped and both items have sorted: controller RUNNING, Modbus connected, MQTT disconnected/stale, bins **1 and 1**.
- After **Play / continue**, the lesson restarts the broker and waits for real subscriber status/counts. The final checkpoint should show fresh received counts and a connected broker/client path.

| Capture | Where | Evidence |
| --- | --- | --- |
| **06 — telemetry lost** | At the first checkpoint: status badges, controller/bin cards, and/or **MQTT: publish → broker → subscriber** | MQTT stale/disconnected while control remains RUNNING and both bins are 1. Take two images if these areas are far apart. |
| **07 — reports recovered** | At the final checkpoint: MQTT section; expand **Last 24 received MQTT messages** | Telemetry fresh, publisher/subscriber connected, subscriber counts 1 plastic / 1 other, received message rows |

Download the run report. MQTT recovery is asynchronous and can take a few seconds; the lesson waits for actual subscriber values. Lost best-effort events are not promised to replay.

## Test 4 — Modbus failure stops device control

Select **Modbus: losing device I/O stops sorting**. It has four checkpoints.

1. Device communication is disconnected, fault **INPUT_LINK_LOST**, belt OFF.
2. The item remains on the stopped belt; other-bin count is 0.
3. Communication reconnects, but the controller remains FAULT.
4. After Reset and a separate Start, the original item reaches the other bin: **1**.

| Capture | Where and when | Evidence |
| --- | --- | --- |
| **08 — I/O lost** | At checkpoint 1 or 2: **Modbus TCP: device values and actual frames**, controller overview and/or alarm section | Disconnected/stale device readback, INPUT_LINK_LOST, stopped belt/item |
| **09 — connection restored, fault latched** | At checkpoint 3: top status badges and controller overview | Modbus connected while controller still FAULT, before Reset and Start |

Finish checkpoint 4, inspect Checkpoint results and download the run report.

## Test 5 — PLC sensor timeout

Select **PLC timer: an eye held for too long**.

- The first checkpoint is after **3,000 simulated milliseconds** with the photoeye held: **SENSOR_STUCK**, belt OFF and Reset unavailable.
- Continuing releases the forced input, permits Reset, reaches STOPPED, then separately starts the controller.

**Capture 10 — timed interlock:** at checkpoint 1, capture **PLC scan: inputs → logic → outputs**, keeping **Eye timeout 3000 ms** and the held input/timing visible. Also capture the fault overview or alarm row if it does not fit. Finish the lesson and download its run report.

This is a forced sensor-input exercise; the timer is simulated controller timing, not a measured physical machinery guarantee.

## Test 6 — export, re-import and host replay

1. Under Scenario lab, find **Import lesson JSON → Choose File**.
2. Select the **lesson JSON** downloaded from Test 1, rather than the run report.
3. Click **Play / continue** through its checkpoints again.
4. Expand **Checkpoint results** and confirm the repeated mixed-sort checks pass and bins again finish at 1/1.

**Capture 11 — repeatable lesson:** the loaded lesson title plus expanded Checkpoint results. Keep any failure visible if it did not pass.

For the separate developer replay check, open another Codespaces terminal while the preview remains running:

```sh
cd /workspaces/everyware
python3 tools/workbench.py replay --scenario mixed-sort --report build/replay/session-mixed-sort.json
python3 tools/workbench.py replay-verify build/replay/session-mixed-sort.json
```

Run one command at a time. **Capture 12 — host replay:** terminal result showing successful replay/verification and `passed: true`, if actually obtained. Keep the generated report and its companion input/output files. This replay runs on Linux; it is distinct from running a QNX binary.

## What to send for the edit

- Existing clean title/overview image; no need to repeat every zero-state screenshot.
- Captures **01–12**, plus QNX captures **13–14** below, with extra frames where relevant sections do not fit.
- The five original completed lesson run reports; the re-import report is useful too.
- The mixed-sort lesson JSON and Controller inputs CSV.
- Ideally the two short real screen recordings: sorting and jam/recovery. Screenshots support explanation, while clips make the functioning behaviour clear.

Use landscape capture and readable text. Prefer the app area over unrelated browser/editor UI. A sequence of genuine screenshots can support a narrated walkthrough, but do not represent animated stills as a live recording or use them to imply tests that have not run.

## QNX scene and final submission

The official SDK/compiler path, genuine target build and evidence check passed on 11 December. For our host-tool category, the intended QNX proof is the verified controller cross-compile alongside the working host tool; QNX OS execution is separately labelled untested.

**Capture 13 — real QNX build:** open [workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325), show its green success and the completed SDK, qcc compile and evidence steps. A short clip can open the compile/evidence log sections; keep secret settings and private account details outside the frame.

**Capture 14 — verified result:** open [reviewed evidence-check.json](../evidence/qnx-2026-12-11/evidence-check.json), keeping qnx_build_current: true and the seven passing checks readable. Briefly show the target/variant and hashes in [build-report.json](../evidence/qnx-2026-12-11/build-report.json). The reports are actual reviewed outputs, not fixtures.

The official rules require a meaningful QNX connection and a repository demonstrating genuine QNX build/run support. The video should show the functioning project, remain under three minutes, be publicly available on YouTube and use English or an English translation. Submission changes are restricted after the cutoff: **15 December 2026, 14:00 EST = 16 December, 02:00 WIB**. [Official rules](https://qnx.devpost.com/rules).

The current [2:45 narration outline](demo-script.md) is the editing scaffold. Use verified results and actual footage for sorting, fault recovery, protocol comparison and replay; use the now-verified QNX scene alongside the host demonstration. Passing these Linux lessons alone does not establish final QNX submission readiness.
