# Everyware: Garbage Collector

[Workbench](#open-the-working-preview-in-your-codespace) · **[Commercial](Commercial/README.md)** — article note, FY2024–FY2025 manufacturing benchmarks and [slides](Commercial/Everyware-Commercial-FY2024-FY2025.pdf).

**Everyware is a working virtual conveyor control workbench.** Queue plastic/non-plastic items, follow the photoeye input and controller decision, inspect timers and recover from faults. The immediate goal is a functional tool for learning and testing control behaviour. Later applications in factories, warehouses and shops can be shaped by the problems users recognise and the results they can verify.

![A worker hesitates to report a blue circular item among red triangles on a conveyor.](assets/conveyor-quality-meme.jpg)

*Make exceptions visible, and give people a clear next action.*

**Status: Part 1 — controller / PLC concepts complete, 9 December 2026.** The native C controller, live PLC scan panel, editable timer settings, held-photoeye exercise and [Structured Text comparison](plc/ConveyorControl.st) are available. **18 controller/simulation tests** and a live HTTP exercise passed in the development cloud environment. The ST file is explanatory; the executed runtime is C on Linux. QNX compilation and runtime remain **blocked / not validated**. Modbus and MQTT are **not connected yet**.

## Open the working preview in your Codespace

Use the terminal inside your existing Everyware Codespace:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

The startup action builds the C controller for cloud Linux and serves the preview. Open **Ports → 8000 → Open in Browser**. Keep the port private for your own learning session.

1. Click **+ Plastic bottle** and **+ Other item**.
2. Click **Start belt** and watch them reach their bins.
3. Try **Simulate jam**: movement stops.
4. Click **Clear jam**, then **Reset fault**, then **Start belt**.
5. Try **Lose input link**, restore it, reset, and start again.
6. Inspect **PLC scan: inputs → logic → outputs**. Try **Hold photoeye**, then **Release photoeye → Reset fault → Start belt**.

[Part 1 PLC exercise](docs/plc-controller.md): follow a decision, read the state transitions and change one timer in the Codespaces editor.

This starter needs Python 3.10+ and a C compiler in the cloud workspace; it has no third-party Python/JavaScript dependencies or model downloads. The default Codespaces Linux image is the intended starting environment. A new Codespace can use the included configuration; an existing one can use the commands above without rebuilding its container.

Use **Ctrl+C** to stop the preview application. At the end of a session, also use **Stop codespace** at https://github.com/codespaces to stop compute usage; closing the browser tab alone does not stop it.

See [adapter behaviour and verification](docs/adapter-guide.md).

## Current project: Everyware: Garbage Collector

Target category: **Developer Tooling & Host Tools** in the [QNX Global Hackathon](https://qnx.devpost.com/).

**Everyware: Garbage Collector** is a virtual waste-sorting conveyor and QNX-targeted developer workbench. It helps a developer build and test a controller before physical equipment is available:

- Animated plastic/non-plastic items, one belt, a diverter and two bins.
- Start, stop and reset; item counts; one jam condition.
- Defined states, timers and interlocks; stop on lost or stale inputs.
- Planned: actual Modbus TCP traffic between software components.
- Planned: actual MQTT publish/subscribe for status and events.
- Browser HMI, alarms and a small event history.
- A shared C control core, host simulation and genuine QNX build/report functionality.

All items, sensors, gates and machinery are simulated. There are **no physical boards, PLCs, motors, electrical wiring or purchases** in this submission scope. Item types initially come from known simulation labels. A later camera/AI classifier could supply those labels.

[Read the 7–12 December work plan](docs/qnx-conveyor-plan.md).

[Assistant-first checklist and the later user batch](docs/assistant-first-checklist.md): paired tasks, separate assistant/user work blocks, and cumulative delivery targets.

[Industrial learning notes](docs/industrial-learning-notes.md): what PLC, Modbus, MQTT, HMI and SCADA contribute to the conveyor, what can replace them, and how the exercises run in Codespaces.

## Where the work runs

| Work | Location | Status |
| --- | --- | --- |
| Native C controller and virtual device model | Cloud Linux / Codespaces | Implemented and tested in the development cloud environment |
| Browser HMI and SVG conveyor | Browser connected to the cloud preview | Implemented; user opened and operated the preview on 8 December |
| Genuine QNX cross-compilation | A supported, privately licensed cloud build environment when available | Adapter command prepared; compiler access blocked |
| QNX OS execution | A supported cloud QNX target when available | Not validated; no runtime claimed |
| Real Modbus TCP and MQTT connections | Cloud Linux | Planned; current badges correctly show not connected |

**Cloud execution is the current choice.** A Codespaces terminal executes on cloud Linux, not on the laptop's Windows/WSL environment. No local QNX installation or local VM is part of the active workaround.

The host simulation and QNX build adapter share the same C source. The host path builds and runs real code; it does not emulate QNX, its scheduler or its native APIs. The QNX path invokes the real qcc compiler only when it is present. If it is absent or compilation fails, the command returns a failure/blocked report instead of substituting a Linux binary or inventing success.

A free, supported and licensed QNX cloud build/runtime route is still unverified. A working simulation does not establish QNX submission eligibility.

## Cloud workspace and free usage

Use [GitHub Codespaces](https://github.com/codespaces): a cloud Linux development environment connected to this repository, accessible through a VS Code-like browser interface.

1. Open this repository and select **Code → Codespaces**.
2. Choose **New with options** if needed and select the **2-core** machine.
3. Create the codespace on the chosen branch. A repository must have an initial commit.
4. Once project startup configuration has been implemented, launch the prepared task and open the dashboard from the **Ports** panel.
5. Commit/push work to GitHub and stop the codespace when finished. A codespace checkout does not automatically receive later repository changes.

GitHub Free personal accounts currently include **120 core-hours per month** (about 60 running hours on two cores) and **15 GB-month of storage**. The planned 18 hours would use about 36 core-hours on two cores, excluding additional idle/setup time. Actual free availability depends on remaining monthly compute and storage allowances. Keep paid usage disabled and check the billing/usage page before starting.

Codespaces is a session-based development environment. The default idle timeout is 30 minutes; it is not a free continuously running production server.

The assistant can work on authorized repository changes and ordinary tests in its available cloud workspace during active sessions. This does not establish a live connection to the user's Codespaces terminal or Windows laptop. The user executes any account-bound/local actions and returns their output.

## Resource constraints

**Cloud development only for this iteration.** The starter runs the controller and device model remotely; the laptop renders a small browser page.

- No browser-based ML model loading, training or inference.
- One active item and a queue of at most 12 items.
- A maximum of 60 in-memory log entries.
- Simulation ticks at 10 Hz; visible browser polling is about 5 Hz, reduced when the page is hidden.
- No per-poll terminal logging, external font downloads or graphics frameworks.
- One small C compile per explicit startup/build action.
- No QNX SDK download, account login, VM boot or paid cloud provisioning is performed by the starter.

These limits reduce resource pressure; they do not guarantee that every browser/environment is crash-free. Stop the Codespace between sessions.

## Reusable components

| Component | Upstream repository | Role |
| --- | --- | --- |
| Node-RED | https://github.com/node-red/node-red | Visual flow wiring; Apache-2.0 |
| FlowFuse Dashboard | https://github.com/FlowFuse/node-red-dashboard | Browser HMI; Apache-2.0 |
| node-red-contrib-modbus | https://github.com/BiancoRoyal/node-red-contrib-modbus | Modbus TCP clients/server and learning examples; BSD-3-Clause |
| Mosquitto | https://github.com/eclipse-mosquitto/mosquitto | MQTT broker; retain applicable upstream notices |

These are planned integration components. The current Day 1 preview uses a small Python HTTP server and SVG while the C controller and adapter interface are established. It does not yet use Node-RED or connect the protocol packages. For the next integration stage, use the included Modbus client/server examples to avoid maintaining a second network-device implementation. Using the open-source FlowFuse Dashboard component does not require purchasing FlowFuse's hosted service.

Our original work will be the controller, conveyor scenarios, integration, replay/testing workflow and QNX build/report functionality. An upstream contribution is not a separate requirement of the chosen Developer Tooling category.

## Repository hash choice

For a new repository, prefer **SHA-1 object format** for compatibility with existing Git repositories and integrations. Git documents SHA-1 as its default object format. Choosing this format identifies Git objects; it does not choose HTTPS encryption, firmware signing or an artifact checksum algorithm.

A recent Git version supporting SHA-256 alone does not establish compatibility across the rest of the toolchain. Do not change an initialized repository's object format by editing its configuration.

## Submission evidence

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

Latest implementation checkpoint: **9 December 2026** — the first controller/PLC-concepts preparation milestone is complete; see the [PLC guide](docs/plc-controller.md). User checkpoint: **8 December** — the cloud preview is open and working, and the myQNX account is active. Remaining assistant preparation and later user actions are listed in the [batch checklist](docs/assistant-first-checklist.md). QNX licence deployment, genuine compilation and runtime remain unconfirmed.


