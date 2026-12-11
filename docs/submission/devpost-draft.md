## Inspiration

Embedded control is easier to learn when a developer can follow a sensor signal through a decision, a device output and an observable result. Everyware uses a small virtual waste-sorting conveyor to make that path visible before physical equipment is available.

## What it does

Everyware is a host workbench with a virtual photoeye, a diverter, plastic/other bins, operator controls and five guided lessons.

A shared C controller manages STOPPED, RUNNING and FAULT states, a timed gate pulse, sensor timeout and deliberate clear/reset/start recovery. A Python gateway reads simulated sensor/class values over real loopback Modbus TCP, passes them to C, writes the output coils and verifies readback. Those device outputs drive the virtual plant.

MQTT publishes status and events through a real broker to an independent subscriber. The HMI shows received JSON, transaction frames, register values, alarms and an item-level signal trail. The failure lessons distinguish lost telemetry from lost device I/O: MQTT loss makes reports stale while sorting continues; Modbus loss stops the model and latches a fault.

Try the public interactive workbench: https://everyware-production.up.railway.app/

## How we built it

The implementation combines C, Python, HTML/SVG and JavaScript with pyModbusTCP, Eclipse Paho and aMQTT. Data-only JSON recipes provide play/pause/step exercises, expected/observed checkpoints and exported controller traces. A Structured Text file explains corresponding PLC-style logic; the workbench executes C.

QNX support is implemented as a genuine target-build workflow. On 11 December 2026, a GitHub-hosted Ubuntu 24.04 runner installed the official QNX SDP 8 baseline and compiled the shared controller with qcc, selecting gcc_ntox86_64. Compilation/linking succeeded and all seven source/report/binary/architecture consistency checks passed.

Build result: https://github.com/wilisail/everyware/actions/runs/48762054325
Reviewed records: https://github.com/wilisail/everyware/tree/main/docs/evidence/qnx-2026-12-11

The host demonstration runs on Linux. QNX OS execution has not been demonstrated. The QNX target macro and compiler version are recorded separately; an exact SDP patch release is not inferred from them.

## Challenges we ran into

QNX downloads repeatedly timed out in Codespaces. A separate, owner-triggered build runner resolved that observed blocker. We also separated alarm acknowledgement from cause removal and controller reset, preserved stable HMI controls during live polling, and kept device readback distinct from the command and eventual bin arrival.

## Accomplishments that we're proud of

The project connects a running native C controller to real network protocols, exposes the actual exchanges, provides repeatable failure lessons and produces a reviewed QNX 8 target artifact from the same controller source. The build workflow retains project evidence without publishing the licensed SDK or credentials.

The public Docker deployment on Railway passed normal sorting, MQTT loss/recovery and Modbus loss/recovery through HTTPS: all 11 observed checkpoints passed. Recorded host checks: https://github.com/wilisail/everyware/tree/main/docs/evidence/railway-2026-12-11

## What we learned

Controller logic, device I/O, telemetry and operator supervision have different responsibilities. Simulated equipment can still support meaningful protocol experiments. A successful cross-compile and execution on the target operating system are different results and should be documented separately.

## What's next

The next steps are deeper public testing, a future class/confidence input from an ML model, additional material routes and target execution on QNX. Current item classes are preset simulation inputs; no camera classifier, physical PLC or industrial safety validation is claimed. AI-assisted development supported implementation and debugging; runtime AI inference is a future extension.
