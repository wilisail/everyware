# Host-simulation and QNX build adapters

## Purpose

Keep the conveyor learning work moving while a genuine QNX SDK build remains unverified. The user reports an active myQNX account; that alone does not establish an installed/licensed compiler. Both build paths use src/controller.c and src/runner.c.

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

The server builds the host C executable before starting. It then keeps one C process alive. Python advances the virtual device model and exchanges line-delimited inputs/outputs with that process. The browser renders the state using a small SVG; there are no ML weights, WebGL engines or external frontend packages.

Stop the app with Ctrl+C; separately stop the Codespace when finished.

## Commands

```sh
python3 tools/workbench.py status
python3 tools/workbench.py build --target host
python3 -m unittest discover -s tests -v
python3 tools/workbench.py build --target qnx
```

The last command requires an already configured, supported and licensed QNX development environment. It does not acquire, activate or download the proprietary SDK.

Without qcc, its report contains:

```json
{
  "target": "QNX 8.0 x86_64",
  "build_succeeded": false,
  "runtime_validated": false,
  "status": "blocked",
  "reason": "Licensed QNX SDP qcc is unavailable. No QNX build or runtime is claimed."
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

No QNX compilation or runtime has succeeded. No actual Modbus/MQTT connection exists yet. The preview explicitly displays these states.

## Part 1 verification — 9 December 2026

- Native C compilation with warnings treated as errors and **18 controller/simulation tests** passed.
- The tests cover fresh Start after stop/reset, unresolved sensor faults, queue/photoeye independence and actual route changes after shortening the gate pulse.
- Live HTTP startup, both bins, PLC values, held-eye timeout and clear/reset/separate-start recovery passed; an unknown command returned HTTP 400.
- Browser JavaScript syntax passed. A new rendered-browser visual review and execution of the explanatory ST file are not claimed.
- QNX compilation/runtime and Modbus/MQTT connectivity retain their separate unvalidated/unconnected statuses.

## Submission scope

The mock path is useful for learning and developing interfaces. It does not by itself satisfy QNX hackathon evidence requirements. The Developer Tooling category allows host tools, but a meaningful, verifiable QNX connection is still needed.

References:
- [Official QNX hackathon rules](https://qnx.devpost.com/rules)
- [QNX qcc documentation](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html)


