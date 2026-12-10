# Part 6 — start, check and stop the cloud workbench

Checkpoint: **10 December 2026 (WIB)**. Assistant preparation is **47/100**; your main guided batch still starts after the full assistant column reaches **55%** in the [progress table](assistant-first-checklist.md). These instructions are ready for that later batch; there is no need to keep your Codespace open while the remaining preparation is done.

The implemented sorter is **one virtual conveyor line, one diverter and two bins: plastic and other**. All motion, sensors and actuators are simulated. The C controller, Modbus TCP exchanges, MQTT connections and HTTP service execute real code on cloud Linux. This package does not install QNX, start a VM or validate a QNX build/runtime.

## Your later click path

Use the browser editor in your **existing Everyware Codespace**. The terminal panel inside it belongs to cloud Linux, not your Windows laptop.

| Step | What to click or run | Result and purpose |
| --- | --- | --- |
| Update once | Stop an old preview with **Ctrl+C** if it is running. In the Codespaces terminal, run `git pull --ff-only` | Receive the committed files; an open Codespace does not automatically pull repository changes. Preserve any local edits if Git refuses the update. |
| Prepare | **Ctrl+Shift+P → Tasks: Run Task → Everyware: Set up cloud workspace** | Prepare the pinned Python libraries in `.venv`, compile the Linux C controller and show a prerequisite report. Expect `"ready": true`. This does not start the preview. |
| Start | **Ctrl+Shift+P → Tasks: Run Task → Everyware: Start preview** | Start the controller, virtual device, MQTT broker/clients and browser service together in one task terminal. Leave this task running while using the simulator. |
| Open | **Ports → 8000 → Open in Browser** | See and operate the conveyor. If 8000 is absent, choose **Add port**, enter `8000`, then open it. Check **Port Visibility → Private**. |
| Check | **Ctrl+Shift+P → Tasks: Run Task → Everyware: Check running preview** | Read the live service summary. MQTT may need a moment to connect and receive its first status; then run the check again. It does not send Start, Reset or an actuator write. |
| Stop application | **Ctrl+Shift+P → Tasks: Terminate Task → Everyware: Start preview**; alternatively focus that task terminal and press **Ctrl+C** | Close the HTTP listener, native C child, Modbus listener and MQTT broker/clients. Virtual counts, alarms and queues are in memory and start fresh next time. |
| Stop cloud compute | Open [Your Codespaces](https://github.com/codespaces) → **…** beside this Codespace → **Stop codespace** | Stop the cloud machine's running compute usage. Stopping only the app or closing the browser tab does not do this. Stored Codespace files still count toward the account's storage allowance. |

Tasks appear after the updated `.vscode/tasks.json` is in the checkout. If the editor asks whether to trust your own repository, review the folder and choose **Trust Folder & Continue** to run its tasks. The preparation task is normally needed once and after dependency/controller changes; Start can also prepare missing dependencies and rebuild the controller automatically.

**Do not rebuild your existing container just to get the task menu.** The current cloud image can use these tasks if it already has Python 3.10+, venv/pip and a C compiler. Newly created containers use the declared Python 3.12 / Debian Bookworm development image and run setup after creation. A full container-image build has not been observed in this implementation environment; the setup command was separately checked in a clean workspace.

## What the checks establish

| Task | Reads or does | What a successful result means |
| --- | --- | --- |
| **Set up cloud workspace** | Creates/repairs the isolated Python environment; installs the three pinned direct libraries and their dependencies; compiles C | The host prerequisites and current build are ready. Internet is needed for uncached downloads. No paid API or account key is required. |
| **Check workspace** | Reads Linux/Python/compiler availability, library versions/imports, source hash and binary hash | Existing prerequisites match the current controller source and its build report. It installs nothing, starts nothing and does not probe running services. |
| **Check running preview** | HTTP GET to loopback `/api/health` | The C process is alive, the worker has no recorded error, Modbus is connected, and MQTT has connected clients and fresh received status. |
| **Run checks** | Builds the controller and runs the automated tests using temporary protocol ports | The tested normal/fault/replay/startup behaviours pass on this host. It does not establish QNX execution or real machinery safety. |

Service readiness and machine state are separate. A healthy workbench can correctly show **controller `FAULT`, fault `JAM`** while all services remain ready. The health check preserves the fault: the operator must clear its cause, Reset and Start separately. MQTT loss makes the health summary incomplete while C/Modbus control can continue; Modbus loss faults the controller.

The short health response contains service booleans, controller state/fault and the runtime label. It excludes environment variables, credentials and full replay traces. A failed/stale host build report is not accepted as current evidence.

## One-command fallback

The task menu runs the same commands below. Use them **inside Codespaces** if a task menu is inconvenient:

```sh
python3 tools/workbench.py setup
python3 tools/workbench.py serve
```

Leave `serve` running. In another cloud terminal, optional read-only checks are:

```sh
python3 tools/workbench.py doctor
python3 tools/workbench.py check
```

Use **Ctrl+C** in the serving terminal to stop it. Then also stop the Codespace.

Only browser port **8000** is intended to be forwarded. Modbus stays on **127.0.0.1:1502**, MQTT on **127.0.0.1:1883**. The development-container configuration ignores automatic forwarding of other ports; check the Ports panel in an existing Codespace and remove old manual protocol forwards. This single-user demo relies on the private Codespaces boundary rather than application login or production protocol hardening.

## If startup is blocked

- **Port unavailable:** an old preview or another app may already be listening. Open the existing preview or stop its known task first. The starter does not kill other processes. The three service ports must be different.
- **Libraries or build missing/stale:** run **Set up cloud workspace**, then **Check workspace**. A failed download/compile remains a failure; keep its error output for diagnosis.
- **Services ready but no conveyor movement:** inspect the separately reported controller state/fault, then use the HMI's Start or guided recovery. A connection check does not start the belt.
- **Browser does not open:** keep the Start task running and open port 8000 from **Ports**. Do not open a laptop `localhost:8000` URL for a remote Codespace.
- **MQTT incomplete immediately after launch:** wait for the subscriber's first status, then check again. Use the HMI's connection panel if it remains stale.

One active Start task is allowed by the task definition. The CLI also checks for occupied ports before installing/building, including a second check after switching to the isolated runtime. A bind race can still fail at actual startup and is reported; no other process is terminated.

## Implementation evidence

At this checkpoint, **52 automated tests passed**. Five startup tests cover read-only checks on an empty workspace; stale-source/tampered-binary rejection; occupied/duplicate ports; a real preview plus CLI health check; duplicate-start refusal; jam-state preservation; and SIGTERM shutdown with all three listeners released. Native-child absence is additionally checked where the host exposes its process namespace. A separate clean-workspace run created a fresh `.venv`, installed dependencies, built C and passed the read-only prerequisite check. Task/configuration JSON was parsed and checked; clicking the VS Code menu and building the declared container image were not exercised here.

This is preparation for your later hands-on review, not evidence that you already completed it. It brings assistant delivery from **43% to 47%**. Next are the genuine QNX build/evidence tooling and the learning/submission pack, ending at 55% preparation.

## Primary references

- [VS Code tasks](https://code.visualstudio.com/docs/debugtest/tasks): process tasks and simultaneous-instance limits.
- [Python development image](https://github.com/devcontainers/images/tree/main/src/python): the Python 3.12 Bookworm variant.
- [Development-container properties](https://containers.dev/implementors/json_reference/): creation hooks and port-forwarding attributes.
- [Codespaces port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace): open a browser preview and control port visibility.
- [Stop/start a Codespace](https://docs.github.com/en/codespaces/developing-in-a-codespace/stopping-and-starting-a-codespace): stop compute explicitly; closing a tab leaves it running until timeout.
