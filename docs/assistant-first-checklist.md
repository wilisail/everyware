# Everyware: Garbage Collector — assistant-first checklist

Checkpoint: **11 December 2026 (WIB)**. This supplements the [daily plan](qnx-conveyor-plan.md). It changes the order of work so account-bound actions can be grouped later; it does not mark unimplemented features complete.

## Confirmed now

- [x] The user has opened and operated the cloud browser preview; the supplied screenshot shows both bins receiving items.
- [x] The shared C controller and cloud Linux simulation have been implemented.
- [x] **Part 1 controller / PLC concepts complete, 9 December:** states, editable timers, interlocks, live scan values and an explanatory Structured Text file. [Exercise and evidence](plc-controller.md).
- [x] **Part 2 Modbus TCP complete, 9 December:** real loopback device/client, register map, coil/status readback, frame inspection and actual server disconnect/reconnect. [Exercise and evidence](modbus-tcp.md).
- [x] **Part 3 MQTT complete, 10 December:** real loopback broker/publisher/subscriber, received status/events, retained status and broker-loss independence/recovery. [Exercise and evidence](mqtt-telemetry.md).
- [x] **Part 4 HMI/SCADA complete, 10 December:** operator overview, item-specific signal trail, current alarms, independent acknowledgement, recovery guidance and bounded history. [Exercise and evidence](hmi-supervision.md).
- [x] **Part 5 replay/scenarios complete, 10 December:** five live-component lessons, browser play/pause/step/import/export, expected/observed checks and independently replayable C traces. [Exercise and evidence](replay-scenarios.md).
- [x] **Part 6 cloud startup complete, 10 December:** click-to-run setup/start/check tasks, read-only prerequisite/live-service checks, occupied-port protection and graceful shutdown. [Start/check/stop guide](cloud-startup.md).
- [x] **Part 7 QNX tooling complete, 10 December:** host/compiler diagnostics, guarded qcc build, version/variant metadata, fresh-artifact checks, source/binary evidence validation and an installed-SDK task wrapper. [QNX guide and observed blocked result](qnx-build-evidence.md).
- [x] **Part 8 learning/draft submission pack complete, 10 December:** [start page](START-HERE.md), [guided workbook](guided-session.md), [class/wiring notes](industrial-class-prep.md), [submission checklist](submission/README.md), [English draft](submission/devpost-draft.md), [timed video script](submission/demo-script.md) and [evidence record template](submission/evidence-record-template.md). QNX results and account-bound final deliverables remain pending.
- [x] **61 tests** passed at the 10 December implementation checkpoint. Earlier live HTTP/import/download and clean-workspace checks remain recorded. QNX-adapter fixtures test the tooling; they are not genuine QNX build/runtime evidence.
- [x] The user reports that the myQNX account is active.
- [x] QNX SDP 8 licence acceptance/deployment — **confirmed by the user on 11 December**; the assistant has not inspected the authenticated account.
- [x] The user supplied a Codespace readiness report: **Ubuntu 24.04 / x86-64**, qcc unavailable, QNX_HOST/QNX_TARGET unset. The OS family matches the published list; container/edition qualification remains unverified.
- [x] The user supplied a cloud disk check: **32 GB filesystem, 18 GB available**. This covers the roughly 100 MB Software Center installer; the SDK footprint is still to be checked.
- [x] The user reports uploading the Linux Software Center installer to Codespaces. Its checksum and successful installation are **not yet confirmed**.
- [ ] Genuine QNX compilation succeeds.
- [ ] A QNX OS target runs the controller.
- [x] Real Modbus TCP connection operates on cloud Linux.
- [x] MQTT broker, publisher and subscriber operate on cloud Linux.

The add-item buttons supply a known class label. The position-based photoeye and class travel through Modbus input registers to C; its commands travel back through Modbus writes. The virtual plant routes using device coils. The C subprocess interface remains local; Start/Stop/Reset are supervisory HTTP commands. Classification by a real camera, physical actuator feedback and validated conveyor dynamics are future work.

## Current hands-on setup checkpoint — 11 December

[User-supplied Codespace status](evidence/codespace-setup-2026-12-11.json) records the latest setup evidence separately from the [10 December implementation-host attempt](evidence/qnx-checkpoint.json). The user's Codespace is Ubuntu 24.04; the earlier assistant implementation host was Debian 13. These are different environments, not contradictory checks.

The reported **Open Anyway / large-file** prompt concerns previewing the approximately 99.85 MB installer in the editor. If it is that preview warning, cancel or close the preview and continue from the cloud terminal. An upload or an editor preview does not install Software Center or the SDK. Next: verify the uploaded installer checksum, run the headless Software Center installer, then complete private SDK/licence activation and the genuine compiler build. No installer, credentials or licence files belong in the public repository.

The delivered milestone remains **55/100**; this setup progress does not substitute for the guided exercises, successful QNX build or final submission.

## Assistant preparation first, then your guided batch

**These are delivery targets, not measured current completion or learning/mastery percentages.** They use one shared 0–100 scale: finish the assistant column from top to bottom to reach **55%**, then read your column from top to bottom to move **55% → 100%**. Your column assumes the entire assistant preparation column has already been completed. The weights reflect delivery milestones, including real verification and submission; they are not shares of working time.

This replaces the original daily plan's percentage targets. Items remain open until their stated evidence exists. The table pairs related activities; it does not require doing your activity immediately after each assistant activity.

**Current delivered milestone: 55/100.** All eight assistant preparation rows are complete, and your guided batch can begin using [Start here](START-HERE.md). This is preparation completion, not submission readiness: genuine QNX compilation/runtime, your review, final video and submission confirmation remain pending. The implemented sorter is still **one virtual belt, one diverter and two bins: plastic and other**; [three sorting gates remain a future note](future-expansion.md). The later user targets below assume preceding exercises are complete. [Current/future architecture](architecture.md) and [security/IT–OT notes](security-boundaries.md) are also available.

| Part | What you will receive from the assistant | What you will do later | Assistant cumulative target | Your later cumulative target | Assistant work block | Your work block |
| --- | --- | --- | --- | --- | --- | --- |
| Controller / PLC concepts | **Complete:** states, timers, interlocks, live scan values; Structured Text reading comparison | Change one timer; exercise stop, jam, clear/reset/start | 15% | 60% | 30–45 min — delivered | 15–20 min |
| Modbus TCP | **Complete:** real client/server traffic, register map, visible I/O/readback, frame tail and disconnect recovery | Read presence/class registers and trace the gate output | 23% | 65% | 90–120 min — delivered | 15–20 min |
| MQTT | **Complete:** broker, publisher, subscriber, received status/events, stale-data display and real broker-loss exercise | Subscribe; see a sorted-item event; observe broker loss | 29% | 69% | 45–75 min — delivered | 10–15 min |
| HMI / SCADA concepts | **Complete:** item-specific signal trail, three connection states, current alarms, acknowledgement, recovery guidance and bounded history | Operate from the screen; diagnose and acknowledge one jam, then recover | 36% | 74% | 45–60 min — delivered | 10–15 min |
| Replay / fault tests | **Complete:** five browser lessons, JSON import/export, recorded inputs/outputs, checkpoints and native replay verification | Play/step a mixed-item and fault lesson; compare results; optionally import/export | 43% | 80% | 60–90 min — delivered | 15–20 min |
| Cloud startup | **Complete:** packaged dependencies, click-to-run tasks, prerequisite/live checks, graceful stop and Ports instructions | Pull the repo, start the prepared stack and stop the Codespace | 47% | 83% | 30–45 min — delivered | 5–10 min |
| QNX tools and evidence | **Complete tooling:** guarded qcc adapter, host/version/target metadata, fresh-artifact and report/hash checks; genuine QNX build still pending | Confirm licence and host route; activate SDK in the chosen cloud host; run and review the genuine build | 51% | 95%* | 30–60 min — delivered | 60–120 min* |
| Learning / draft submission pack | **Complete preparation:** start page, guided exercises, notes, reproducible workflow, English draft, timed script and evidence/checklist templates; final QNX section pending | Review actual claims/evidence, record narration, upload and submit | 55% | 100%* | 45–60 min — delivered | 30–60 min |

*The QNX 95% milestone requires a genuine successful QNX build plus evidence review. Account activation and prepared scripts alone do not reach it. QNX OS execution is a separate status and remains optional only where the final host-tool submission's claims and requirements allow it. The 100% milestone requires all applicable evidence, final review and confirmed submission.*

### Remaining active time

- Assistant preparation after Part 8: **complete**. Active support for your review, setup, actual compiler failures and final evidence updates remains available during the guided session.
- Your guided work: **160–280 minutes = 2 h 40 min–4 h 40 min**.
- Planned user-batch active allowance: **160–280 minutes = 2 h 40 min–4 h 40 min**, with assistant support. Extra troubleshooting can extend this.
- These estimates exclude account processing, download waiting, an optional QNX cloud runtime investigation and extra troubleshooting. The QNX row is a planning allowance, not an installation-time guarantee.
- At roughly three hours per session, allow **1–2 user sessions**. A half-day on **11 December** could finish the batch if the QNX host/licence/SDK route succeeds. Start with the readiness gate before final recording; retain **12 December** as buffer. [Session plan](START-HERE.md).
- The QNX licence/status check can be done early in a short visit even if the rest of your hands-on work is deferred.

Use loopback/private cloud services for the protocol demonstration. Keep item queues, logs and polling bounded. No model training, physical hardware, local VM, Windows/WSL installation or paid deployment is part of this batch.

[Learning notes: what PLC, Modbus, MQTT, HMI and SCADA do, and what changes without them](industrial-learning-notes.md).

The PLC activity uses a tested C control core and an available [Structured Text reading comparison](../plc/ConveyorControl.st). A real PLC-language execution exercise would additionally require a PLC compiler/runtime; it is not established by this example or by importing a Python package. Modbus/MQTT working in Linux do not establish execution of those stacks on QNX.

## The user's later guided batch

| Order | User action | Assistant support | Dependency |
| --- | --- | --- | --- |
| A | Confirm the QNX SDP 8 non-commercial licence is accepted and deployed to the user's own account | Browser steps and current official setup instructions; no request to post passwords or licence keys | Required for the real SDK build |
| B | Open the existing Codespace and return its OS/architecture/status output | A short, copyable diagnostic block; then installer selection and prerequisite checks | Needed before a reliable cloud SDK installation recipe |
| C | Perform the private QNX download/sign-in/licence activation steps in the selected cloud environment | Prepare the supported command sequence and diagnose returned non-secret output | Account/download processing can extend elapsed time; completion is not guaranteed within a fixed time |
| D | Update the Codespace checkout, start the prepared stack and follow the operator checklist | Short commands and a review checklist for sorting, stop, jam/reset, registers and received MQTT messages | Assistant implementation complete |
| E | Run the actual QNX build; optionally run target replay if a supported, licensed free cloud target is available | Interpret real compiler output, correct source/configuration, compare replay outputs when available | SDK compiler activation; target access needed only for runtime |
| F | Review the final explanation, record narration and complete account-bound video/Devpost uploads | Prepare the script, source evidence, public links and submission text | Final evidence must support all claims |

Ordinary guided review/demo actions can be grouped together. Licence processing, SDK download/installation and any cloud QNX target access remain variable and may need an earlier short session.

## Completion rules

- Tick implementation items only after their results exist and relevant checks pass.
- Keep Linux simulation, QNX compilation and QNX OS execution as separate statuses.
- Account activation alone does not demonstrate an installed SDK or a successful QNX build.
- A complete Linux learning workbench can be prepared first. Submission readiness still requires meaningful, genuine QNX functionality and the organizer's eligibility decision.
- Repository preparation does not require keeping the user's Codespace open. The assistant works during active sessions; it does not keep working unattended after a reply.
- Aim early for 11 December when setup permits; retain 12 December as buffer. The published cutoff checked on 10 December is 15 December at 14:00 EST = 16 December at 02:00 WIB. [Official rules](https://qnx.devpost.com/rules).

