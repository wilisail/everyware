# Part 5 — import, play, inspect and replay

[Workbench](../README.md) · [Scenario runner](../app/replay.py) · [Scenario files](../scenarios/mixed-sort.json) · [Operator guide](hmi-supervision.md)

**Assistant preparation complete, 10 December 2026 — cumulative delivery 43/100.** The browser now has a Scenario lab with Load, Play, Pause, Next step, Restart, Free play and JSON import/export. Five data-only recipes exercise the existing virtual conveyor and real cloud components. No new package, database, paid service, laptop installation or physical equipment is required.

## What you can see and play later

The components are already wired together. You do not need to import a PLC runtime or broker manually: choose a lesson and watch its effects. Importing JSON chooses a sequence of approved actions and expected observations; it does not install code or firmware.

| Lesson | What you manipulate | What proves that part contributes |
| --- | --- | --- |
| Follow two items through the full stack | Queue plastic/other items, start, advance to the eye and then to the bins | Queuing alone leaves the gate unchanged; a photoeye/class read causes a C decision and real coil readback |
| Jam: acknowledge, clear, reset, then start | The jam input, alarm acknowledgement and recovery actions | Acknowledgement leaves FAULT; removing the cause still requires Reset; Reset still requires a fresh Start |
| Modbus: losing device I/O stops sorting | Stop/restart the actual loopback TCP server | Device reads fail, readback becomes stale, the model stops and a fault remains latched after reconnection |
| MQTT: losing reports does not stop sorting | Stop/restart the actual MQTT broker | Both bins still receive items; the subscriber loses updates, then receives current counts after reconnection |
| PLC timer: an eye held for too long | Explicit held-eye override and three seconds of simulated time | C's timer trips SENSOR_STUCK and refuses recovery while the input remains held |

Each step names the relevant piece and tells you what to inspect. Links jump to the PLC, Modbus, MQTT and HMI/alarm panels. Checkpoint results show **expected → observed**, including failures; the runner does not adjust expectations to make a run pass.

## Your later browser exercise — 15–20 minutes

Stop an older preview with **Ctrl+C** first. In your existing Codespace:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Open **Ports → 8000 → Open in Browser**. Keep the preview private; only port 8000 needs forwarding.

1. In **Scenario lab**, select **Follow two items through the full stack** and click **Load lesson (new run)**. Loading creates a clean stopped controller/device/model and discards the previous virtual trial.
2. Keep **Pause at successful checkpoints** checked and click **Play / continue**. At the first pause, inspect the two queued items and unchanged gate.
3. Continue. The next pause is at the photoeye: inspect presence/class, the C decision and the verified device coil without racing a short pulse.
4. Continue to the bins. Expand **Checkpoint results**, confirm PASS and match the signal-trail item IDs.
5. Choose the Modbus-loss and MQTT-loss lessons next. Compare the very different control outcomes. Uncheck checkpoint pausing if you want a continuous run.
6. Use **Next step** for one operation at a time. An advance step animates over its specified simulated duration and then pauses; it is not a jump to a prerecorded picture.
7. Download the lesson JSON and run report if useful. Re-import the lesson JSON with the file picker to repeat the same recipe. The report is evidence/output, not an importable recipe.
8. Click **Free play (new run)** for the existing manual controls. A manual process/alarm command during a loaded lesson interrupts its automation so later scripted actions cannot silently override your intervention. Reload/Restart for a clean verified lesson.

Your hands-on work can remain deferred until the preparation batch is ready.

## What Pause means

**Pause freezes this virtual plant's clock; it does not send Stop to C.** The C state and last device-coil command may therefore still read RUNNING/ON. The screen labels that distinction. MQTT/broker threads keep operating, so receiving a fresh heartbeat is not proof that virtual time is advancing. Play resumes the clock. A normal manual Stop is a separate controller action and interrupts lesson automation.

Completed or failed lessons freeze their timeline for inspection. Restart or Free play begins a new trial. Real machinery would need an engineered control/test arrangement; this learning pause operates only the simulated plant.

## Recipe format and a small import example

Save this as a `.json` file, then select it in the browser's import control:

```json
{
  "schema": 1,
  "id": "my-stop-test",
  "title": "Try the Stop command",
  "description": "Start, advance virtual time, stop and inspect the device output.",
  "steps": [
    {"command": "start", "focus": "plc", "note": "C receives a fresh Start."},
    {"advance_ms": 1000, "focus": "modbus", "note": "Device I/O exchanges continue."},
    {"command": "stop", "focus": "plc", "note": "Send Stop through C."},
    {"check": {"controller.state": "STOPPED", "actuators.belt": false}, "focus": "hmi", "note": "Compare the state and device coil."}
  ]
}
```

The supported step types are `command`, `advance_ms`, `check`, `wait_for` and `acknowledge`. Focus is `plc`, `modbus`, `mqtt` or `hmi`. The built-in [JSON files](../scenarios/mixed-sort.json) provide examples of the other operations.

Imports are restricted to 24 KiB, 40 steps, approved commands/observation paths and a bounded scan budget. Virtual advances use 100 ms increments. At most two network waits are allowed, each with a maximum eight-second timeout. The validator rejects unknown fields/actions, code/shell commands, arbitrary network targets and oversized work before discarding the current trial. A mismatching but otherwise valid expectation is accepted as a test and produces a visible FAIL.

As a small debugging exercise, export a built-in lesson and deliberately change a final bin-count expectation. Import it and inspect the failed comparison. Change the expectation back before using it as a successful baseline.

## Two different kinds of replay evidence

| Evidence | What actually runs | What it establishes |
| --- | --- | --- |
| Scenario execution | Virtual plant, native C, real Modbus client/server and MQTT where the lesson uses it | Integration checkpoints passed or failed in this run |
| Controller trace replay | A new host C process receives the recorded CSV inputs and its JSON outputs are compared with captured outputs | The captured C sequence reproduces on the current host build/source |

Every successful C exchange can be recorded, with at most 512 rows. Reports include the recipe, checkpoints, actual values, source hash, complete/clipped trace flag and runtime labels. Finished reports are frozen snapshots: later manual actions are excluded, and `current_mode` records the mode at download time. A report downloaded before completion is not a completed scenario result.

Network reconnection/heartbeat timing is asynchronous. Scenario assertions are repeatable, but wall time, MQTT messages and the exact sequence of wait scans can vary between runs. Once a C input sequence has been captured, controller verification compares that specific sequence exactly. If the source/timer configuration changes, capture a new baseline; a source mismatch is reported rather than ignored.

Reports are debugging evidence, not signed attestations. A host replay does not re-run every protocol checkpoint, establish physical behaviour, compile with qcc or demonstrate QNX execution.

## Optional cloud commands

These run without opening the graphical preview and use isolated ephemeral loopback ports:

```sh
python3 tools/workbench.py replay --scenario mixed-sort
python3 tools/workbench.py replay --scenario modbus-loss
python3 tools/workbench.py replay --scenario mqtt-loss
python3 tools/workbench.py replay-verify build/replay/mixed-sort.json
```

`replay` exits nonzero on a failed lesson. It writes a JSON report, a headerless `.inputs.csv` and a corresponding `.expected.jsonl` under `build/replay/` unless another report path is explicitly supplied. `--recipe path/to/file.json` runs an imported recipe. `replay-verify` checks captured C rows and returns nonzero on mismatched outputs, source hash or an incomplete/invalid trace. Its result separately reports the original scenario's outcome.

The CSV columns are `time_ms,start,stop,reset,jam,input_link_ok,item_present,item_kind`. The native runner already accepts that format. It can support a later genuine target-runtime comparison, but these current commands build/run on Linux. No QNX binary, VM or target result is substituted or claimed.

## Resource and scope limits

There is one active conveyor/trial. Loading another lesson closes the old C process and protocol services before creating the next. The browser receives compact progress/checkpoint data; full controller traces are sent only when requested for download. Existing bounded queues/histories still apply. CLI runs also have a bounded execution window. No cloud service continues merely because the assistant described it; stop the app/Codespace after your own session.

The current sorter remains **plastic / other**. We can evaluate a plastic/glass/metal extension after this lab is tried. That would need coordinated changes to class codes, diverter commands/registers, bin displays, events and tests; changing only the drawing would not implement three-way control. The current lessons already let you isolate each stack contribution without expanding that scope.

## Verification

The development cloud passed **47 tests**, including eight new replay tests. All five built-in lessons passed against running components, and their captured controller rows replayed successfully. Additional checks cover import validation before reset, stepping/pause, manual interruption, honest failed expectations, changed outputs/source hashes, and refusal to verify clipped/invalid traces.

A live HTTP exercise checks lesson loading, checkpoint pauses, recipe/report/CSV download, import and failure reporting. Browser-script checks cover controls, checkpoint display and import requests; they do not establish a new rendered-browser visual review.

```sh
python3 tools/workbench.py test
```

**Delivery: 43/100.** Your guided exercise remains pending. QNX compiler/runtime verification remains a separate gate.
