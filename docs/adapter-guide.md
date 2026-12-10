# Host-simulation and QNX build adapters

## Purpose

Keep the conveyor learning work moving while a genuine QNX SDK build remains unverified. The user reports an active myQNX account; that alone does not establish an installed/licensed compiler. Both build paths use src/controller.c and src/runner.c.

**Current Part 7 guide:** [QNX build, metadata, host compatibility and evidence](qnx-build-evidence.md). The strengthened QNX path uses a selected-target macro probe, a source compile guard, a fresh build attempt, ELF architecture inspection and report/hash verification. QNX compilation/runtime remain unvalidated; the observed qcc-missing attempt is recorded separately from adapter test fixtures.

| Path | Actual behaviour | Evidence boundary |
| --- | --- | --- |
| Host simulation | Compile with cc; run the native C process on cloud Linux; feed virtual sensor events and display its decisions | Working Linux simulation; not QNX emulation |
| QNX build | Look for qcc and compile for QNX 8.0 x86_64 using the selected compiler variant | Without qcc, return blocked/nonzero; genuine QNX compilation and target execution remain unvalidated |

The word "mock" refers to simulated hardware/target availability. It does not mean fake compiler output, fake network messages or a forged QNX result.

## Start in an existing Codespace

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Open **Ports → 8000 → Open in Browser**. No local machine setup is required.

Startup prepares the pinned Modbus/MQTT dependencies in a cloud `.venv`, builds C and keeps one C process alive. Python publishes virtual plant inputs to a loopback Modbus device; the gateway reads them over TCP and passes samples to C through its line interface. C decisions return through TCP coil/status writes and verified readback. The plant moves/routes using device coils. A separate telemetry path publishes to a real aMQTT broker and receives through another Paho client. The browser uses a small SVG; there are no ML weights, WebGL engines or external frontend packages.

Forward only HMI port **8000**. Modbus stays on **127.0.0.1:1502** and MQTT on **127.0.0.1:1883**. See the [Part 2 map/frame guide](modbus-tcp.md), [Part 3 MQTT guide](mqtt-telemetry.md) and [architecture](architecture.md).

Stop the app with Ctrl+C; separately stop the Codespace when finished.

## Commands

```sh
python3 tools/workbench.py status
python3 tools/workbench.py build --target host
python3 tools/workbench.py test
python3 tools/workbench.py inspect
python3 tools/workbench.py watch --seconds 5
python3 tools/workbench.py replay --scenario mixed-sort
python3 tools/workbench.py replay-verify build/replay/mixed-sort.json
python3 tools/workbench.py build --target qnx
python3 tools/workbench.py qnx-check
python3 tools/workbench.py qnx-evidence
```

`inspect` reads the running Modbus device with an independent read-only client. `watch` independently subscribes to MQTT; start the preview first. The QNX build requires an already configured and licensed QNX development environment; host support is reported separately. It does not acquire, activate or download the proprietary SDK. `qnx-check` diagnoses missing prerequisites and saves its report; `qnx-evidence` only reads existing report/artifact consistency.

Without qcc, its report contains:

```json
{
  "target": "QNX 8.0 x86_64",
  "build_succeeded": false,
  "runtime_validated": false,
  "status": "blocked",
  "reason": "QNX qcc is unavailable. Activate the privately installed SDK environment first."
}
```

Reports are written to build/host/build-report.json or build/qnx/build-report.json. They include the actual command, source hash and output when a compiler was invoked. A build report never certifies runtime behaviour. Build artifacts/reports are ignored by Git by default.

## Controller interface

One CSV input line:

```text
time_ms,start,stop,reset,jam,input_link_ok,item_present,item_kind
```

Booleans are 0 or 1. Item kind is 1 for plastic, 2 for other, 0 for unknown. The runner emits one JSON decision per input line.

The control core includes STOPPED/RUNNING/FAULT states, a configurable 500 ms gate timer, a configurable 3 s stuck-sensor timer, stop precedence, latched faults and cause-aware reset. Start is rising-edge triggered: a held Start cannot bypass stop/reset. Timer settings are in `src/controller.h`; restarting `serve` rebuilds them.

Each JSON response also includes `scan`, `start_rising`, `sensor_rising`, `inputs` and `timers`. These values feed the PLC scan panel. [Part 1 exercise and ST comparison](plc-controller.md).

This is PLC-style learning logic, not a commissioned or safety-certified industrial PLC.

## Initial verification — historical

Verified on 7 December 2026 in the development cloud environment:

- C compilation with warnings treated as errors.
- Ten unit/integration tests, including both classes reaching their bins, stop priority, gate timeout, jam/reset, connection loss, stuck/unknown inputs, clock regression and bounded queues/logs.
- Live HTTP startup and controls; one plastic and one other item sorted; jam/reset checked; unknown command rejected.
- Browser JavaScript and devcontainer JSON parsing.

An automated browser-rendering check could not run because this execution environment has no installed browser binary. Manual layout/interaction review in the user's Codespace remains pending.

At that historical checkpoint no QNX compilation/runtime or Modbus/MQTT connection had succeeded. The current Modbus status is established below.

## Part 1 verification — 9 December 2026

- Native C compilation with warnings treated as errors and **18 controller/simulation tests** passed.
- The tests cover fresh Start after stop/reset, unresolved sensor faults, queue/photoeye independence and actual route changes after shortening the gate pulse.
- Live HTTP startup, both bins, PLC values, held-eye timeout and clear/reset/separate-start recovery passed; an unknown command returned HTTP 400.
- Browser JavaScript syntax passed. A new rendered-browser visual review and execution of the explanatory ST file are not claimed.
- QNX compilation/runtime and Modbus/MQTT connectivity retain their separate unvalidated/unconnected statuses.

## Part 2 verification — 9 December 2026

- **26 controller/protocol tests passed**, including real loopback TCP, independent reads, actual frame bytes/function codes, failed-write fail-stop, illegal addresses and disconnect/reconnect recovery.
- A live HTTP/protocol exercise verified both bins, readable map values, real server loss, stale readback, blocked reset and reconnect/reset/separate-start behaviour.
- Browser JavaScript syntax and a DOM harness checked live register/trace rendering. A newly rendered-browser visual review is not claimed.
- Disconnect stops the actual server. The model clears its coils locally as an explicit simulation fail-stop; it does not claim a successful network write during an outage.
- QNX compilation/runtime remain unvalidated and MQTT remains unconnected. The Modbus library/gateway have been exercised on Linux only.

## Part 3 verification — 10 December 2026

- **32 controller/protocol tests passed.** New MQTT tests cover actual received events/counts, broker loss while sorting continues, fresh-count recovery, retained status to a late independent subscriber, ignored command topics, rejected malformed/oversized envelopes and bounded application queuing.
- A live HTTP/independent MQTT subscription exercise verified the same operator path. Browser-script syntax and DOM rendering logic were checked; a newly rendered-browser visual review is not claimed.
- The actual broker/publisher/subscriber run on loopback in cloud Linux. Only application-owned message history/queues are bounded by the stated limits; this is not a fully hardened public broker.
- QNX compilation/runtime remain unvalidated. No QNX port of the Python gateway or protocol libraries is claimed.

## Part 4 verification — 10 December 2026

- **39 controller/protocol/supervision tests passed.** Seven new tests verify that acknowledgement leaves C/device outputs unchanged, cause removal still requires reset/start, recurrences have new IDs, telemetry warnings do not fault control, sensor-to-arrival observations follow the real model, histories stay bounded and a held eye blocks reset guidance.
- A live HTTP exercise verified acknowledgement, rejection of a cleared alarm ID, cause-clear/reset/start sequencing and a telemetry warning while sorting continues.
- Browser-script checks cover dynamic alarm controls, command availability, stale HMI values and recovery. A new rendered-browser visual review is not claimed.
- No dependency or database was added. QNX build/runtime remain unvalidated; deterministic replay remains a separate milestone. [HMI guide](hmi-supervision.md).

## Part 5 verification — 10 December 2026

- **47 tests passed**, including all five live-component scenarios and independent replay of their captured C inputs/expected outputs. Additional replay checks cover bounded/typed recipe validation, pause/step, manual interruption, honest failures, source/output mismatches and clipped/invalid trace rejection.
- The live HTTP path verifies Load/Play/Next step/checkpoint pauses, JSON import/export, report/CSV downloads, invalid-import preservation and expected/observed failure reporting.
- Browser-script logic checks cover lesson controls and checkpoint rendering. A newly rendered-browser visual review is not claimed.
- Scenario execution exercises actual Modbus/MQTT where used. Recorded-C verification runs the host C core only. Both keep QNX compilation/runtime unvalidated. [Part 5 guide](replay-scenarios.md).

## Part 7 verification — 10 December 2026

- **61 tests passed**, including nine adapter tests for missing/wrong compilers, selected-target/version checks, guarded compilation, fresh artifacts, source/binary changes, SDK environment activation, timeout and diagnostic redaction.
- Positive report/artifact paths use labelled synthetic fixtures in temporary directories. They are tooling tests, not QNX compilation/runtime evidence.
- The actual implementation cloud reported Debian 13 / x86-64, missing qcc and a blocked/nonzero QNX build. Debian is outside the published SDP 8.0.6 host list; no supported SDK environment is claimed.
- [QNX guide](qnx-build-evidence.md) and [public blocked checkpoint](evidence/qnx-checkpoint.json). Target runtime remains unvalidated.

## Submission scope

The mock path is useful for learning and developing interfaces. It does not by itself satisfy QNX hackathon evidence requirements. The Developer Tooling category allows host tools, but a meaningful, verifiable QNX connection is still needed.

References:
- [Official QNX hackathon rules](https://qnx.devpost.com/rules)
- [QNX qcc documentation](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html)


