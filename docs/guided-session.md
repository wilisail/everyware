# Guided workbook — see each part change the conveyor

[Start here](START-HERE.md) · [Progress table](assistant-first-checklist.md) · [Architecture](architecture.md)

Prepared **10 December 2026 (WIB)**. Allow **70–100 minutes including startup**. Your exercises are pending; the assistant's implementation tests are separate. Use the current one-line, plastic/other workbench. The known item labels represent classification input, and the photoeye detects presence. No camera recognition or real PLC-language execution is claimed.

## 1. Start the cloud application — 5–10 minutes

Stop an older preview with Ctrl+C before updating. In the terminal **inside Codespaces**, run:

```sh
git pull --ff-only
```

Use **Ctrl+Shift+P → Tasks: Run Task → Everyware: Set up cloud workspace**, then **Everyware: Start preview**. Open **Ports → 8000 → Open in Browser**, with visibility Private. Use **Everyware: Check running preview** to inspect C/Modbus/MQTT health; wait briefly and retry if the MQTT subscriber has not received its first status.

These commands execute in cloud Linux. A setup error is a reason to inspect the output, not to install a VM or run a model on your laptop. [Full startup/stop guide](cloud-startup.md).

## 2. Learn the Scenario lab controls

Choose a lesson, click **Load lesson (new run)** and keep **Pause at successful checkpoints** checked. Click **Play / continue** to reach the next checkpoint. Expand **Checkpoint results** to compare expected and observed values. **Next step** executes one recipe operation; a timed advance animates across its stated duration.

**Load, Restart and Free play create a new virtual trial and discard the previous trial's counts.** Download the report first if you want to keep it. **Pause timeline** freezes the simulated clock; it does not issue a controller Stop. C may still show RUNNING and the last coil may still be ON. Broker/client threads continue independently.

A manual process/alarm command interrupts an automated lesson. Use the lesson's steps to review it continuously, or choose Free play for independent manual experiments. Do not expect the lesson to silently resume after a manual intervention.

## 3. Follow the exercises

| Exercise and time | What to do | What to observe and explain | Later cumulative milestone |
| --- | --- | --- | --- |
| **PLC-style control, 15–20 min** | Read the PLC panel and the `EVERYWARE_GATE_HOLD_MS` setting in `src/controller.h`. Change 500 to 700, save, stop/restart the preview to rebuild, and confirm the displayed setting. Restore 500 and rebuild before final recording. Run **PLC timer: an eye held for too long**. | Three simulated seconds of held input cause SENSOR_STUCK. Reset is blocked until the input is released, and a separate Start is required after Reset. The C core executes; the ST file is a reading comparison. | 60% |
| **Modbus, 15–20 min** | Load **Follow two items through the full stack**. Continue to its first checkpoint, then to the photoeye checkpoint. Expand **Register map and last completed readback** and **Last 16 gateway frames**. | Initially queued = 2, controller STOPPED, gate false. At the eye, input 0 = 1, input 1 = 1, and gate coil 1 = true. Continue to plastic = 1 and other = 1. The plant uses verified device coils. | 65% |
| **MQTT, 10–15 min** | Load **MQTT: losing reports does not stop sorting** and play through its checkpoints. Expand received MQTT messages. | Broker loss makes messages stale while C/Modbus continue and both bins receive an item. After restart, fresh subscriber counts recover; missing best-effort events are not replayed. | 69% |
| **HMI/SCADA, 10–15 min** | Load **Jam: acknowledge, clear, reset, then start**. Inspect current alarms, alarm transitions and the item-specific signal trail at each checkpoint. | Acknowledge changes the alarm record, not C's FAULT state. Clear cause → Reset → STOPPED → separate Start. You can identify the input, decision, readback, branch and arrival for an item ID. | 74% |
| **Replay/fault comparison, 15–20 min** | Run **Modbus: losing device I/O stops sorting**. Compare it with the MQTT lesson. Download lesson JSON, run report and controller inputs CSV. Re-import the **lesson JSON**, then step through it. | Loss of device I/O stops the belt; reconnecting alone does not restart it. The report is output evidence, not an importable recipe. Expected/observed checks can fail honestly. | 80% |
| **Cloud startup review** | Explain which task starts the stack and how to stop both the app and Codespace. | Startup has already been exercised at step 1. Mark this milestone only after the preceding reviews are complete. | 83% |

Those milestones assume assistant preparation is already at 55%. They are not additional percentages to add together. The QNX and submission milestones remain separate below.

For independent HMI practice after watching the jam lesson, choose **Free play (new run)**, add a plastic item, Start and click **Simulate jam**. Use the alarm row's acknowledgement button and confirm the controller remains FAULT. Then **Clear jam → Reset fault → Start belt**, observing the separate state changes. Free play prevents later recipe actions from interfering with this manual exercise.

For the mixed-sort eye checkpoint, the simulator deliberately pauses at the input event so you can inspect the short gate pulse. In free play, pulses and photoeye presence can clear before you finish reading the screen; use the bounded signal trail for the last decision. A photoeye forced for an exercise is labelled separately from an actual simulated item passing it.

## 4. Read the controls' data path

| Observation | Source in this implementation | Why it matters |
| --- | --- | --- |
| Presence/class values | Virtual plant → Modbus input registers 0/1 | Detection is an input to control |
| Running state and timed gate decision | Shared native C controller | Control logic owns the decision and fault latch |
| Belt/gate outputs | Modbus coils 0/1, written and read back over TCP | The plant moves using device I/O, not a decorative animation script |
| Status and sorted-item events | Publisher → actual broker → separate subscriber | Telemetry can fail independently from local control |
| Buttons, alarms and observation history | Browser HMI → HTTP; bounded SCADA-style records | Operators can diagnose and recover with context |

Start/Stop/Reset travel through the HTTP supervisory path; they are not Modbus command registers here. Coil readback is model/device-memory feedback, not proof that a physical gate actually moved. The small drawing is a control simulation, not a calibrated physics model.

## 5. Optional independent cloud replay

The browser covers the learning exercise. To inspect the developer workflow too, run these in another Codespaces terminal, one command at a time:

```sh
python3 tools/workbench.py replay --scenario mixed-sort --report build/replay/session-mixed-sort.json
python3 tools/workbench.py replay-verify build/replay/session-mixed-sort.json
```

The first command executes a new lesson with real cloud components on temporary protocol ports and writes a report plus `.inputs.csv` and `.expected.jsonl`. The second checks its captured C rows against a fresh **Linux host** process. Both should exit zero and report `passed: true`; neither is QNX execution evidence.

## 6. QNX and submission milestones

Use the [QNX guide](qnx-build-evidence.md) once the private SDK route is established. A successful current QNX build plus reviewed source/binary evidence, after the preceding exercises, reaches the **95%** milestone. Do not replace the missing SDK with a renamed Linux compiler or edit a report to manufacture success.

Use the [submission checklist](submission/README.md), [script](submission/demo-script.md) and [draft](submission/devpost-draft.md). **100% requires confirmed submission**, with working public links and claims that match actual evidence. Preparing these pages alone does not reach it.

## 7. Finish the session

Restore any timer edits to the documented defaults before final verification. Stop the preview using **Tasks: Terminate Task → Everyware: Start preview**, or Ctrl+C in its terminal. Then open [Your Codespaces](https://github.com/codespaces) and choose **Stop codespace**. Save downloaded reports before leaving; virtual counts and histories are intentionally volatile.

If a lesson fails, retain the expected/observed result and the actual error output. It is useful evidence for diagnosis. Do not repeatedly change expectations until the check turns green.
