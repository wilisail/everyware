# Host-simulation and QNX build adapters

## Purpose

Keep the conveyor learning work moving while myQNX account/licence access is blocked. Both build paths use src/controller.c and src/runner.c.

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

The control core includes STOPPED/RUNNING/FAULT states, a 500 ms gate timer, a 3 s stuck-sensor timer, stop precedence, latched jam/link faults and separate reset/start actions. This is PLC-style learning logic, not a commissioned or safety-certified industrial PLC.

## Current verification

Verified on 7 December 2026 in the development cloud environment:

- C compilation with warnings treated as errors.
- Ten unit/integration tests, including both classes reaching their bins, stop priority, gate timeout, jam/reset, connection loss, stuck/unknown inputs, clock regression and bounded queues/logs.
- Live HTTP startup and controls; one plastic and one other item sorted; jam/reset checked; unknown command rejected.
- Browser JavaScript and devcontainer JSON parsing.

An automated browser-rendering check could not run because this execution environment has no installed browser binary. Manual layout/interaction review in the user's Codespace remains pending.

No QNX compilation or runtime has succeeded. No actual Modbus/MQTT connection exists yet. The preview explicitly displays these states.

## Submission scope

The mock path is useful for learning and developing interfaces. It does not by itself satisfy QNX hackathon evidence requirements. The Developer Tooling category allows host tools, but a meaningful, verifiable QNX connection is still needed.

References:
- [Official QNX hackathon rules](https://qnx.devpost.com/rules)
- [QNX qcc documentation](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html)

