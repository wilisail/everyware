# Part 4 — operator HMI and SCADA-style supervision

[Workbench](../README.md) · [Observation/alarm code](../app/supervision.py) · [Browser HMI](../web/index.html) · [Architecture](architecture.md)

**Assistant preparation complete, 10 December 2026 — cumulative delivery 36/100.** The browser now provides an operator overview, an item-specific signal trail, current alarms with acknowledgement, recovery guidance and bounded alarm history. It also distinguishes loss of the HMI connection from loss of Modbus or MQTT. Everything still runs in cloud Linux; there is no new package, database or laptop installation for this part.

This is the Part 4 checkpoint. The subsequent [Part 5 Scenario lab](replay-scenarios.md) adds browser lessons, import/export and recorded-C replay; see the [checklist](assistant-first-checklist.md) for current delivery progress.

## Read the operator overview

| Display | Source | Meaning |
| --- | --- | --- |
| Current item and phase | Actual virtual plant position/ID | Approaching the photoeye, at the eye or beyond branch capture; the class is a preset label |
| Last photoeye decision | C rising-edge detection after real Modbus input reads and successful output readback | Historical decision with item ID, class, scan number and simulated time; it may remain visible after the gate pulse ends |
| Current device coils | Virtual device output memory | Current belt/gate state; separate from the historical decision and not physical position feedback |
| Last bin arrival | Model's actual destination and count update | Which bin the item reached and whether it matches its preset class |
| Guidance | Current controller fault, interlocks and telemetry state | What to inspect or do next; it does not issue recovery commands automatically |

The signal trail records **feed → photoeye input → C decision/coil readback → branch capture → bin arrival** for identifiable items. These are observations of the running model, not a prewritten animation sequence. Forced-photoeye observations are labelled as exercise overrides. A trail of at most 32 rows survives short input/gate pulses that a browser poll can miss.

If you deliberately shorten the gate pulse enough for the model to take a different branch, the arrival check can show **CHECK: differs from preset label**. It compares preset category with actual simulated destination; it is not a vision-quality measurement or a new controller interlock.

## Three separate connections

| Connection lost | What the screen shows | Effect on the conveyor |
| --- | --- | --- |
| HMI / HTTP | All displayed process data is marked stale, protocol badges become unverified and command buttons are unavailable | A browser failure does not itself stop the cloud controller; restored contact refreshes current state |
| Modbus device I/O | Last register readback stays stale; STOP alarm and controller fault appear | The model stops and latches its input-link fault; reconnect, clear the cause, reset and press Start separately |
| MQTT telemetry | WARN alarm, stale subscriber values and broker recovery guidance | Healthy C/Modbus sorting continues; restarting MQTT restores fresh telemetry without a controller Reset |

The HMI polls about five times per second while visible, less often when hidden. Poll requests have a bounded timeout; successful snapshots carry the display's last-update time. Replies from older browser requests are not allowed to overwrite an already applied newer response. A command timeout does not prove the command failed: the screen does not retry commands automatically, and asks you to inspect current state before retrying.

The Start button is available only when the observed controller is STOPPED with a healthy device link and no active jam. Reset is available only when a resettable fault's observed interlocks/cause are clear. The C controller still enforces its own rules on direct API commands; the screen's disabled button is an affordance, not an access-control or machine-safety boundary. Stop remains available whenever the HMI connection is usable.

## Alarm acknowledgement, cause removal, reset and start

These actions are deliberately separate:

| Action | What changes | What does not change merely because of this action |
| --- | --- | --- |
| Acknowledge | Records “seen” on this alarm occurrence | The cause, C fault latch, device outputs and belt movement |
| Clear jam / release eye / restore Modbus | Removes the exercise cause or restores communication | A latched controller fault still requires Reset |
| Reset fault | C moves a cleared, resettable fault to STOPPED | It does not restart the belt |
| Start belt | A fresh Start requests RUNNING through C | It does not bypass unresolved interlocks |

STOP alarms follow the C controller's fault latch. The table therefore explains when a cause appears clear but the fault remains latched. MQTT stale-data warnings clear when fresh subscriber telemetry returns. Acknowledgement does not clear either type. There is a short startup grace period before a never-connected MQTT path becomes a warning.

Each recurrence receives a new alarm ID and starts unacknowledged. A repeated acknowledgement of the same active ID is idempotent. An acknowledgement for an alarm that has already cleared is rejected, rather than accidentally acknowledging a newer occurrence of the same code.

The current table holds active alarm conditions. Cleared occurrences move to the bounded transition history whether they had been acknowledged or not; history records the acknowledgement flag. This is a small teaching policy, not a full commercial alarm-management implementation. It has no shelving, authenticated operator identity, escalation service or durable alarm journal.

## Your later exercise — 10–15 minutes

If an older preview is running, press **Ctrl+C** first. Then in Codespaces:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Open **Ports → 8000 → Open in Browser** and keep the preview private.

1. Queue a plastic bottle and another item, then Start. Compare the current item, last decision, current coil and last arrival. Expand the signal trail and match rows by item ID.
2. Click **Simulate jam**. Find the STOP alarm and its cause/recovery guidance. The Start/Reset buttons should be unavailable while the jam remains active; Stop stays available.
3. Click the alarm's **Acknowledge** button. Its seen state changes, but FAULT and stopped movement remain. Open the transition history and identify `raised` and `acknowledged` for that alarm ID.
4. Click **Clear jam**. The cause is now described as clear, but the fault is still latched. Reset becomes available.
5. Click **Reset fault**. Confirm STOPPED and a `cleared` transition. Then press **Start belt** separately. Repeat the jam once if useful: the new alarm must have a new ID and require its own acknowledgement.
6. Click **Stop MQTT broker** while sorting. Find the WARN alarm and stale subscriber display; the control loop should remain RUNNING. Acknowledge the warning, then **Restart MQTT broker** and wait for fresh status.
7. For contrast, **Disconnect Modbus** and follow its different reconnect/reset/start guidance.

Your exercise can wait until the assistant's preparation batch is finished. No QNX installation is required for these HMI activities.

## Bounded memory and current limits

- Up to **40 alarm transitions**, **32 signal observations**, **60 existing process-log entries**, **24 received MQTT messages**, and **16 captured Modbus frames**. Older rows are evicted.
- History is in memory and disappears when the application restarts. No database or extra persistence layer has been added.
- Alarm acknowledgement is shared demo state; it is not attributable to a verified person. Keep the HMI preview private.
- Acknowledgement only modifies the observer's alarm record. It does not call C, publish a command or write a Modbus coil.
- The control core, C settings, Modbus map and MQTT telemetry-only policy are unchanged.
- This is introductory HMI/SCADA-style supervision. No real equipment, production historian, commissioning or safety certification is claimed.

## Verification

The development cloud passed **39 controller/protocol/supervision tests**. Seven new supervision tests cover acknowledgement independence/idempotence, cause-clear versus reset/start, new IDs on recurrence, telemetry warnings without control faults, an actual sensor-to-arrival trail, bounded histories during repeated operation, and held-eye reset guidance.

A live HTTP exercise additionally verifies acknowledgement requests/rejection and operational recovery. A browser-script DOM harness checks dynamic alarm controls, stale HMI indication, command availability and recovery from a failed poll. JavaScript syntax is checked separately; these checks do not claim a new rendered-browser visual review.

```sh
python3 tools/workbench.py test
```

QNX compilation and target OS execution remain unvalidated. [Part 5](replay-scenarios.md) now supplies separate scenario/replay tooling; this short display history itself is not a replay facility. The combined test command includes that subsequent milestone's tests.

## Primary reference

[Inductive Automation: alarm conditions and states](https://docs.inductiveautomation.com/docs/8.3/platform/alarming) explains active/cleared and acknowledged/unacknowledged as separate dimensions. Our implementation uses that general distinction with the limited policy described above; it does not run or require Ignition, WinCC or another paid SCADA product.
