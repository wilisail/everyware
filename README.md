# Everyware: Garbage Collector

**[Start here: guided learning and draft submission pack](docs/START-HERE.md)** · [Workbench](#open-the-working-preview-in-your-codespace) · [Progress table](docs/assistant-first-checklist.md) · **[Commercial](Commercial/README.md)** — article note, FY2024–FY2025 manufacturing benchmarks and [slides](Commercial/Everyware-Commercial-FY2024-FY2025.pdf).

**[Open the public interactive workbench](https://everyware-production.up.railway.app/)** · **[Reviewer page source](docs/index.html)** · **[Public hosting guide](docs/public-hosting.md)** · **[Devpost fields and YouTube copy](docs/submission/entry-fields.md)**. The public Docker path builds and runs the C/Python workbench, with Modbus/MQTT kept on loopback. [Container validation passed](https://github.com/wilisail/everyware/actions/runs/48782830224): normal sorting and both protocol-loss/recovery lessons passed their observed checkpoints. The Railway public URL responds over HTTPS with the C worker, Modbus and MQTT healthy. Railway selects the internal HTTP port through PORT; port 8080 is valid.

**[QNX remote build](docs/qnx-remote-build.md)** — a manually triggered GitHub Actions job installs the official SDK on a separate runner, builds the controller and checks its evidence. The workbench shows the latest run status. **Verified 11 December: [workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) installed the official SDK, compiled the shared controller for QNX 8 x86-64 and passed all source/artifact checks. [Reviewed evidence](docs/evidence/qnx-2026-12-11/README.md). QNX OS execution remains untested.**

**Everyware is a working virtual conveyor control workbench.** Queue plastic/non-plastic items, follow the photoeye input and controller decision, inspect timers and recover from faults. The immediate goal is a functional tool for learning and testing control behaviour. Later applications in factories, warehouses and shops can be shaped by the problems users recognise and the results they can verify.

![A worker hesitates to report a blue circular item among red triangles on a conveyor.](assets/conveyor-quality-meme.jpg)

*Make exceptions visible, and give people a clear next action.*

**Status, 11 December 2026: genuine QNX controller cross-compilation and public-host container checks verified; public Railway deployment is live; final video and submission confirmation remain pending.** All eight preparation parts were delivered at the historical 55/100 checkpoint on 10 December. Continue with [Start here](docs/START-HERE.md) and the [test/capture checklist](docs/submission/test-and-capture.md). **79 local tests passed**, followed by successful Docker build/HTTP scenario checks; synthetic QNX test fixtures remain separate from the genuine successful QNX workflow. A [captioned screenshot walkthrough](docs/assets/everyware-protocol-lab-draft.mp4) now includes the recorded QNX result. QNX OS execution has not been performed. The working sorter remains one virtual belt, one diverter and plastic/other bins; [three gates are deferred](docs/future-expansion.md).

## How the working stack fits together

[Languages, protocols and future ML](docs/languages-and-ai.md): Arduino C++, PLC Structured Text, this project's executed C logic, and how a later Python classifier can provide inputs without blocking control timing.

```mermaid
flowchart TD
    H["Browser HMI"] <-->|"HTTP controls and state"| G["Gateway and virtual plant"]
    G <-->|"Modbus TCP: sensors and coils"| D["Virtual device I/O"]
    G <-->|"Samples and decisions"| C["C controller: PLC-style logic"]
    G <-->|"Lesson actions and observed checks"| L["Optional scenario runner"]
    G -->|"MQTT status and events"| B["aMQTT broker"]
    B -->|"Subscription"| S["Separate Paho subscriber"]
    S -->|"Received messages via HTTP"| H
    C -.->|"Verified qcc cross-compile"| Q["QNX 8 x86-64 target"]
```

**[Architecture diagrams](docs/architecture.md):** the current stack, a future plastic → glass → metal sorting sequence, and factories in two cities linked to inbound trucks, stock, buyers and dispatch. **[Security map](docs/security-boundaries.md):** endpoint/network weak points and our own IT/IoT/OT learning comparison. The larger system is explanatory; the implemented demo remains one virtual conveyor.

## Open the working preview in your Codespace

Later, update your existing Everyware Codespace with `git pull --ff-only` after stopping any old preview. Then use **Ctrl+Shift+P → Tasks: Run Task** and select:

1. **Everyware: Set up cloud workspace** — prepare libraries and build the controller.
2. **Everyware: Start preview** — run the stack in its own cloud task terminal.
3. **Everyware: Check running preview** — read C/Modbus/MQTT service health without controlling the conveyor.

Open **Ports → 8000 → Open in Browser**. The [cloud startup guide](docs/cloud-startup.md) covers workspace checks, updating, stopping and troubleshooting. The existing cloud terminal path also works:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Startup prepares the pinned Modbus/MQTT packages in a cloud `.venv`, builds C and starts the preview and broker. Keep the preview private. Modbus binds to **127.0.0.1:1502** and MQTT to **127.0.0.1:1883**; do not forward those protocol ports.

1. Click **+ Plastic bottle** and **+ Other item**.
2. Click **Start belt** and watch them reach their bins.
3. Try **Simulate jam**: movement stops.
4. Click **Clear jam**, then **Reset fault**, then **Start belt**.
5. Try **Disconnect Modbus → Reconnect Modbus → Reset fault → Start belt**. Reconnection alone must not restart it.
6. Inspect **PLC scan: inputs → logic → outputs**. Try **Hold photoeye**, then **Release photoeye → Reset fault → Start belt**.
7. Inspect **MQTT: publish → broker → subscriber**. Try **Stop MQTT broker** while sorting: only MQTT becomes stale. **Restart MQTT broker** restores fresh status without a controller reset.
8. Inspect **Current alarms and recovery**. Acknowledge a jam, then clear its cause, reset and press Start separately. Acknowledgement must not remove the fault or move the belt.
9. In **Scenario lab**, load **Follow two items through the full stack** and Play. Pause at checkpoints or use Next step, then try the Modbus-loss/MQTT-loss lessons to compare their effects. Import/export uses data-only lesson JSON; no terminal is needed for those controls.

[Part 1 PLC exercise](docs/plc-controller.md): follow a decision, read the state transitions and change one timer in the Codespaces editor.

[Part 2 Modbus exercise](docs/modbus-tcp.md): read presence/class registers and gate coils, inspect actual frames and recover from a real TCP outage.

[Part 3 MQTT exercise](docs/mqtt-telemetry.md): inspect received events, late-subscriber retained status, message age and broker-loss recovery.

[Part 4 HMI / SCADA exercise](docs/hmi-supervision.md): follow an item by ID, acknowledge an alarm without resetting it, inspect recovery guidance and distinguish three connection states.

[Part 5 scenario and replay exercise](docs/replay-scenarios.md): load/play/step lessons, import/export JSON, compare observations and download a controller trace. The sorter remains plastic/other; a future three-way extension would change class/gate logic as well as the drawing.

[Part 6 cloud startup guide](docs/cloud-startup.md): prepare once, start/check through the task menu, diagnose stale setup or occupied ports, and stop both the application and cloud compute.

[Part 7 QNX build/evidence guide](docs/qnx-build-evidence.md): inspect the actual host, activate an already installed official SDK inside a task, build with the selected QNX variant and verify current report/source/binary hashes. The [reviewed remote-build record](docs/evidence/qnx-2026-12-11/README.md) records the successful QNX 8 x86-64 cross-compile; the older blocked attempt is preserved as history.

[Part 8 start page](docs/START-HERE.md): the [guided workbook](docs/guided-session.md), [industrial class notes](docs/industrial-class-prep.md) and [draft submission pack](docs/submission/README.md) collect the remaining user steps. Allow 2 h 40 min–4 h 40 min active work, plus access/download delays; a half-day on 11 December is conditional on the QNX setup gate succeeding. Final recording/submission cannot be marked complete from prepared text alone.

This starter needs Python 3.10+ with venv/pip and a C compiler in the cloud workspace. It reuses **pyModbusTCP 0.3.1, Paho MQTT 2.2.0 and aMQTT 0.12.2**, with their transitive Python dependencies, installed automatically by `setup`, `serve`, `test`, `inspect`, `watch` or replay commands. There are no frontend packages, model downloads, paid APIs or administrator package-install steps. New containers declare the Python 3.12 Bookworm development image; an existing Codespace can use the tasks above without rebuilding its container. If setup fails, retain the error output for diagnosis in the cloud.

Use **Tasks: Terminate Task → Everyware: Start preview**, or **Ctrl+C** in its terminal, to stop the preview application. At the end of a session, also use **Stop codespace** at https://github.com/codespaces to stop compute usage; closing the browser tab alone does not stop it.

See [adapter behaviour and verification](docs/adapter-guide.md).

## Current project: Everyware: Garbage Collector

Target category: **Developer Tooling & Host Tools** in the [QNX Global Hackathon](https://qnx.devpost.com/).

**Everyware: Garbage Collector** is a virtual waste-sorting conveyor and QNX-targeted developer workbench. It helps a developer build and test a controller before physical equipment is available:

- Animated plastic/non-plastic items, one belt, a diverter and two bins.
- Start, stop and reset; item counts; one jam condition.
- Defined states, timers and interlocks; stop on lost or stale inputs.
- Actual Modbus TCP sensor reads, coil/status writes, verified readback and bounded frame capture.
- Actual MQTT publish/subscribe for status, availability and sorted-item/log events; retained status and stale-data display.
- Browser HMI, alarms and a small event history.
- Item-specific sensor/decision/readback/branch/arrival observations; acknowledgement separate from cause removal and reset.
- Five repeatable data-only lessons with browser controls, actual checkpoints, downloadable reports and independent recorded-C replay.
- A shared C control core, host simulation and genuine QNX build/report functionality.

All items, sensors, gates and machinery are simulated. There are **no physical boards, PLCs, motors, electrical wiring or purchases** in this submission scope. Item types initially come from known simulation labels. A later camera/AI classifier could supply those labels.

[Read the 7–12 December work plan](docs/qnx-conveyor-plan.md).

[Assistant-first checklist and the later user batch](docs/assistant-first-checklist.md): paired tasks, separate assistant/user work blocks, and cumulative delivery targets.

[Industrial learning notes](docs/industrial-learning-notes.md): what PLC, Modbus, MQTT, HMI and SCADA contribute to the conveyor, what can replace them, and how the exercises run in Codespaces.

## Where the work runs

| Work | Location | Status |
| --- | --- | --- |
| Native C controller and virtual device model | Cloud Linux / Codespaces | Implemented and tested in the development cloud environment |
| Browser HMI, alarms and SVG conveyor | Browser connected to the cloud preview | Part 4 implementation/logic verified; user review of the new overview remains pending |
| Genuine QNX cross-compilation | Separate GitHub-hosted Ubuntu 24.04 runner with privately installed official SDK | Verified 11 December: qcc gcc_ntox86_64 build and all evidence checks passed |
| QNX OS execution | A supported cloud QNX target when available | Not validated; no runtime claimed |
| Real Modbus TCP device and gateway | Cloud Linux loopback | Implemented and tested; the screen reports actual connection/stale-readback state |
| MQTT broker and clients | Cloud Linux loopback | Implemented and tested; browser shows actual subscriber messages and freshness |
| Scenario lessons and recorded C replay | Cloud Linux; browser or optional CLI | Implemented and tested; virtual-time pause is distinct from controller Stop |
| Cloud startup tasks and checks | Codespaces task menu / cloud Linux | Commands and lifecycle tested; user menu clicks and container-image build remain to be observed |

**Cloud execution is the current choice.** A Codespaces terminal executes on cloud Linux, not on the laptop's Windows/WSL environment. No local QNX installation or local VM is part of the active workaround.

The host simulation and QNX build adapter share the same C source. The host path builds and runs real code; it does not emulate QNX, its scheduler or its native APIs. The QNX path invokes the real qcc compiler only when it is present. If it is absent or compilation fails, the command returns a failure/blocked report instead of substituting a Linux binary or inventing success.

The declared Codespaces image is Debian Bookworm; the implementation cloud currently reports Debian 13. Neither appears in QNX SDP 8.0.6's published host list. The diagnostic makes that visible; preparing an adapter does not establish a supported, licensed SDK installation in either environment. See the [host and evidence boundaries](docs/qnx-build-evidence.md).

The separate remote build route succeeded with the official SDK and the owner's credentials. It verifies cross-compilation, without qualifying every host configuration or demonstrating QNX OS execution. The Linux preview remains independent of that build.

## Cloud workspace and free usage

Use [GitHub Codespaces](https://github.com/codespaces): a cloud Linux development environment connected to this repository, accessible through a VS Code-like browser interface.

1. Open this repository and select **Code → Codespaces**.
2. Choose **New with options** if needed and select the **2-core** machine.
3. Create the codespace on the chosen branch. A repository must have an initial commit.
4. Run **Everyware: Start preview** from the task menu (or `python3 tools/workbench.py serve`) and open port **8000** from the **Ports** panel.
5. Commit/push work to GitHub and stop the codespace when finished. A codespace checkout does not automatically receive later repository changes.

GitHub Free personal accounts currently include **120 core-hours per month** (about 60 running hours on two cores) and **15 GB-month of storage**. The planned 18 hours would use about 36 core-hours on two cores, excluding additional idle/setup time. Actual free availability depends on remaining monthly compute and storage allowances. Keep paid usage disabled and check the billing/usage page before starting.

Codespaces is a session-based development environment. The default idle timeout is 30 minutes; it is not a free continuously running production server.

The assistant can work on authorized repository changes and ordinary tests in its available cloud workspace during active sessions. This does not establish a live connection to the user's Codespaces terminal or Windows laptop. The user executes any account-bound/local actions and returns their output.

## Resource constraints

**Cloud development only for this iteration.** The starter runs the controller and device model remotely; the laptop renders a small browser page.

- No browser-based ML model loading, training or inference.
- One active item and a queue of at most 12 items.
- A maximum of 60 in-memory log entries.
- At most 40 alarm transitions and 32 signal observations; histories are volatile, with no new database or persistence service.
- One active lesson; imports limited to 24 KiB/40 approved steps and a work budget. Controller traces retain at most 512 rows; full traces are downloaded separately from the live state poll.
- At most 16 captured Modbus gateway frames; the register/trace tables render only when expanded.
- At most 24 queued MQTT events and 24 received messages; status is coalesced and published at most once per second. Offline/overflow events are counted as skipped.
- Simulation ticks at 10 Hz; visible browser polling is about 5 Hz, reduced when the page is hidden.
- No per-poll terminal logging, external font downloads or graphics frameworks.
- One small C compile per explicit startup/build action.
- No QNX SDK download, account login, VM boot or paid cloud provisioning is performed by the starter.

These limits reduce resource pressure; they do not guarantee that every browser/environment is crash-free. Stop the Codespace between sessions.

## Reusable components

| Component | Upstream repository | Role |
| --- | --- | --- |
| pyModbusTCP 0.3.1 | https://github.com/sourceperl/pyModbusTCP/tree/v0.3.1 | **In use:** pure-Python Modbus client/server; MIT; [retained notice](third_party/pyModbusTCP-LICENSE.txt) |
| aMQTT 0.12.2 | https://github.com/Yakifo/amqtt | **In use:** MQTT 3.1.1 broker; MIT; installed in the cloud Python environment |
| Eclipse Paho MQTT 2.2.0 | https://github.com/eclipse-paho/paho.mqtt.python | **In use:** independent publisher/subscriber clients; upstream dual licence retained |
| Node-RED / FlowFuse Dashboard | https://github.com/FlowFuse/node-red-dashboard | Optional later flow/HMI tools; not needed for the current lightweight preview |

The working preview keeps the small Python HTTP server and SVG. Reused libraries supply the actual protocols without a custom codec or extra visual-flow platform. aMQTT replaces the earlier candidate Mosquitto for this teaching build so startup needs no system broker installation; MQTT itself is not tied to a broker brand. Device/gateway integration, maps and failure tests are in this repository. See [NOTICE](NOTICE) for third-party rights.

Our original work will be the controller, conveyor scenarios, integration, replay/testing workflow and QNX build/report functionality. An upstream contribution is not a separate requirement of the chosen Developer Tooling category.

## Repository hash choice

For a new repository, prefer **SHA-1 object format** for compatibility with existing Git repositories and integrations. Git documents SHA-1 as its default object format. Choosing this format identifies Git objects; it does not choose HTTPS encryption, firmware signing or an artifact checksum algorithm.

A recent Git version supporting SHA-256 alone does not establish compatibility across the rest of the toolchain. Do not change an initialized repository's object format by editing its configuration.

## Submission evidence

Use the [submission checklist](docs/submission/README.md), [English draft](docs/submission/devpost-draft.md), [2:45 recording script](docs/submission/demo-script.md) and [evidence record template](docs/submission/evidence-record-template.md). The verified QNX build is linked in the pack; user-session results, the public video and final submission still need completion. Our early aim is 11 December, with 12 December as buffer. The published cutoff checked on 10 December is **15 December 2026 at 14:00 EST = 16 December at 02:00 WIB**.

The [official rules](https://qnx.devpost.com/rules) allow host developer tools with meaningful QNX functionality. Plan for:

- A public repository with an appropriate open-source licence and retained third-party notices.
- Reproducible build/run instructions identifying the QNX version, toolchain and target.
- Genuine QNX build output for the implemented controller and evidence that the host workbench functions.
- QNX runtime/replay evidence if a supported cloud target becomes available.
- An English description and a publicly visible YouTube demonstration under three minutes.
- Clear labels separating cloud Linux simulation, QNX cross-compilation and actual QNX execution.

A Linux-only simulation with QNX mentioned in its documentation is not sufficient evidence. If the compiler route is blocked and meaningful QNX functionality cannot be demonstrated, the learning demo is not submission-ready. Eligibility and judging remain the organizers' decision.

## References

- [What are Codespaces?](https://docs.github.com/en/codespaces/about-codespaces/what-are-codespaces)
- [Create a codespace from a repository](https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository)
- [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)
- [Codespaces included usage and idle timeout](https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage)
- [QNX non-commercial access](https://www.qnx.com/products/everywhere/)
- [QNX host and licence prerequisites](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/install_host.html)
- [QNX virtual-image support](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html)
- [Git repository object formats](https://git-scm.com/docs/git-init)

Latest verification checkpoint: **11 December 2026** — the genuine QNX 8 x86-64 compile/link and seven evidence checks passed; 79 local tests and the public-host Docker scenario check also passed. The user supplied operating workbench captures, now assembled with the reviewed QNX build into the [screenshot draft](docs/assets/everyware-protocol-lab-draft.mp4). The [public Railway workbench](https://everyware-production.up.railway.app/) is live with healthy C/Modbus/MQTT services. Final functioning footage/YouTube upload and Devpost confirmation remain pending. QNX OS execution is untested.



