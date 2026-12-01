# Everyware

**Everyware explores how AI can become useful across connected equipment in factories, warehouses and shops.** The aim is to help people see what is happening, spot exceptions and coordinate useful actions across devices. We begin with a fully virtual conveyor separator to learn the control, communication and monitoring behind that vision. This workbench is a foundation for later camera-based inspection and AI-assisted operations, with defined controller behaviour, visible alarms and clear points for operator intervention.

![A worker hesitates to report a blue circular item among red triangles on a conveyor.](assets/conveyor-quality-meme.jpg)

*Make exceptions visible, and give people a clear next action.*

**Status: planning and documentation only.** No controller implementation, QNX toolchain installation, QNX build or VM execution has been verified for this repository. The percentages in the plan are future targets.

## Current project: QNX Conveyor Workbench

Target category: **Developer Tooling & Host Tools** in the [QNX Global Hackathon](https://qnx.devpost.com/).

Build a workbench that helps a developer build and test a QNX-targeted controller before physical equipment is available:

- Animated plastic/non-plastic items, one belt, a diverter and two bins.
- Start, stop and reset; item counts; one jam condition.
- Defined states, timers and interlocks; stop on lost or stale inputs.
- Actual Modbus TCP traffic between software components.
- Actual MQTT publish/subscribe for status and events.
- Browser HMI, alarms and a small event history.
- A shared C control core, host simulation and genuine QNX build/report functionality.

All items, sensors, gates and machinery are simulated. There are **no physical boards, PLCs, motors, electrical wiring or purchases** in this submission scope. Item types initially come from known simulation labels. A later camera/AI classifier could supply those labels.

[Read the 7–12 December work plan](docs/qnx-conveyor-plan.md).

## Where the work runs

| Work | Location | User interaction |
| --- | --- | --- |
| Conveyor services, Linux controller build, Modbus, MQTT and tests | GitHub Codespaces cloud Linux | Browser editor, prepared startup task and browser dashboard |
| Conveyor animation and HMI display | Laptop browser | Click controls and observe results; browser rendering still uses some local memory |
| Genuine QNX cross-compilation | Prefer a supported, licensed cloud build host within the free allowance if verified; otherwise a small build on a supported local host | Prepared build action or short command; share its report |
| QNX OS execution | Prefer an available supported, licensed cloud target within the free allowance if verified; optional local VM is a resource-checked fallback | Replay recorded sensor events and capture the resulting controller output |

**Cloud execution is the first choice for Day 4 and all other suitable work.** A terminal is only an interface: a Codespaces terminal runs commands on the remote cloud machine, while a local terminal runs them on the laptop. A Codespace provides both a cloud development environment and a place to run our ordinary Linux services.

A free, supported QNX cloud build/runtime route has not been verified. We will check host support, licence conditions, availability and quota before selecting one. QNX is not assumed to be installed in Codespaces, and a local VM is not the default. If cloud QNX validation is unavailable, prefer a small genuine local QNX build/report over a heavy local runtime.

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

**Cloud first; local execution only where needed and within checked capacity.** Protect the existing laptop work by keeping simulation services in cloud Linux. These are implementation constraints for the coming build, not controls already deployed.

- Run the conveyor controller simulation, Modbus, MQTT and ordinary tests remotely; the browser displays the HMI and a lightweight animation.
- Keep ML model loading, training and inference out of the laptop browser. This conveyor iteration uses predefined item labels, so it needs no model weights or GPU runtime.
- Check the actual host requirements, local Windows version, available RAM and free storage before any required local QNX installation or execution.
- Keep local VM execution an optional fallback. Do not start or allocate a VM automatically.
- Select VM CPU/RAM limits only after confirming both host headroom and image requirements; do not assume that a desktop image works with a smaller allocation.
- Start with a small C build and one build job. Avoid a full graphical QNX desktop or extra OS setup solely for the conveyor demonstration.
- Keep the animation, item count, polling frequency, event history and logs bounded. A cloud backend does not remove the browser's own rendering and memory use.
- If VM validation does not fit available resources or time, retain genuine QNX cross-compilation and working host build/report functionality, and label host-only tests accurately.

No workflow can guarantee zero crashes. These choices reduce local resource pressure and isolate ordinary simulation failures from the laptop's development processes.

## Reusable components

| Component | Upstream repository | Role |
| --- | --- | --- |
| Node-RED | https://github.com/node-red/node-red | Visual flow wiring; Apache-2.0 |
| FlowFuse Dashboard | https://github.com/FlowFuse/node-red-dashboard | Browser HMI; Apache-2.0 |
| node-red-contrib-modbus | https://github.com/BiancoRoyal/node-red-contrib-modbus | Modbus TCP clients/server and learning examples; BSD-3-Clause |
| Mosquitto | https://github.com/eclipse-mosquitto/mosquitto | MQTT broker; retain applicable upstream notices |

Use the included Modbus client/server examples to avoid maintaining a second simulated-device implementation. Using the open-source FlowFuse Dashboard component does not require purchasing FlowFuse's hosted service.

Our original work will be the controller, conveyor scenarios, integration, replay/testing workflow and QNX build/report functionality. An upstream contribution is not a separate requirement of the chosen Developer Tooling category.

## Repository hash choice

For a new repository, prefer **SHA-1 object format** for compatibility with existing Git repositories and integrations. Git documents SHA-1 as its default object format. Choosing this format identifies Git objects; it does not choose HTTPS encryption, firmware signing or an artifact checksum algorithm.

A recent Git version supporting SHA-256 alone does not establish compatibility across the rest of the toolchain. Do not change an initialized repository's object format by editing its configuration.

## Submission evidence

The [official rules](https://qnx.devpost.com/rules) allow host developer tools with meaningful QNX functionality. Plan for:

- A public repository with an appropriate open-source licence and retained third-party notices.
- Reproducible build/run instructions identifying the QNX version, toolchain and target.
- Genuine QNX build output for the implemented controller and evidence that the host workbench functions.
- QNX runtime/replay evidence if a supported cloud target or the optional local VM succeeds.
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

Planning checkpoint: **1 December 2026**, Asia/Jakarta.
