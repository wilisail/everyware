# Everyware: Garbage Collector — QNX work plan, 7–12 December 2026

**Current handoff, 10 December:** all eight assistant preparation parts are delivered (**55/100**). Use [Start here](START-HERE.md) and the [guided workbook](guided-session.md) for the remaining user batch. Aim for 11 December if QNX access/setup succeeds, retain 12 December as buffer, and keep final submission pending until evidence and account-bound steps are complete. The dated build milestones below remain historical planning references; they do not override the current [progress table](assistant-first-checklist.md).

## Budget and scope

Original budget: five three-hour build sessions on **7–11 December**, followed by up to three hours for final checks and submission on **12 December**: **18 hours planned maximum**. Dates use Asia/Jakarta (WIB).

QNX licence/toolchain actions are included in this budget. Cloud execution is the active choice throughout the week. A supported, licensed and free QNX cloud route remains unverified. The host-simulation adapter allows learning and interface work to continue while the QNX gate is blocked; local installation and VM work are not selected. Downloads, licence processing or installation problems can still delay the schedule. This is an estimate, not a guarantee.

This reduces the previous 28-hour plan by using existing HMI/protocol tools, one simulated-device implementation, a small shared C controller and recorded-event replay. New upstream porting work, model training, hardware assembly and a full industrial PLC runtime are outside this iteration.

## Revised assistant-first work order — 9 December

The [assistant-first checklist](assistant-first-checklist.md) now contains the active sequence, paired user exercises, cumulative targets and remaining time ranges: 6 h 15 min–9 h 15 min assistant preparation plus 2 h 40 min–4 h 40 min user work, excluding account/download waiting and extra troubleshooting. Use approximately three-hour sessions. This estimate can use the remaining buffer and is not a new 18-hour cap.

The assistant's prepared deliverables reach a planned 55%; the later user review, real QNX verification and submission move the same delivery scale from 55% to 100%. These are milestone weights, not measured completion. The dated milestones below are the original reference schedule; their percentages are superseded by the assistant-first checklist.

## Original daily milestones (reference)

These original percentages described planned delivery checkpoints, not verified progress.

| Day | Assistant work | User work | Running result / target | Learning and later AI relevance |
| --- | --- | --- | --- | --- |
| Day 1 — 7 Dec, 3h | 90 min: repository/workspace configuration, starter C controller, QNX build/report scripts | 90 min: licence activation and a supported/licensed free cloud build route if available; open the host preview and record the separate QNX build gate | Browser workbench opens; genuine first QNX build. 15% | Host vs target, compiler vs runtime, and how an embedded executable is produced |
| Day 2 — 8 Dec, 3h | 135 min: controller states, timers/interlocks, conveyor animation and a short equivalent Structured Text example | 45 min: operate both item types, start/stop and change one timing value | Items reach correct bins; implemented controller builds for QNX. 35% | PLC-style sequencing separates AI classification from gate timing and actuation |
| Day 3 — 9 Dec, 3h | 135 min: real Modbus TCP reads/writes and browser HMI integration | 45 min: inspect registers and trace sensor → controller → gate → bin count | Integrated HMI, controller and simulated device. 60% | Reading instruments/PLC values and connecting an AI application to industrial equipment |
| Day 4 — 10 Dec, 3h | 120 min: cloud MQTT status/events and identical recorded-event replay for host/QNX | 60 min: observe pub/sub; use a verified free cloud QNX target if available, otherwise retain blocked QNX status and run the host replay; capture genuine output | MQTT works; QNX runtime evidence if a supported target is available, otherwise verified QNX build-tool evidence. 80% | Distributed equipment reporting and repeatable native-controller validation |
| Day 5 — 11 Dec, 3h | 135 min: jam/reset and connection-loss checks, alarm history, reproduction instructions, evidence and video preparation | 45 min: reproduce demo, review explanation and record narration | Tested workbench and submission material ready. 95% | SCADA-style visibility, fault diagnosis and reproducible deployment |
| Day 6 — 12 Dec, up to 3h | 60 min: final repository/video checks, submission text and corrections | 120 min: review, account-bound uploads and Devpost submission | Public evidence and submission confirmation. 100% | Packaging a tool another developer or user can evaluate |

The allocations are within each shared session budget; they do not imply unattended assistant work between sessions. Every session ends with the running result, checks performed, remaining blocker and a next action.

## Technical boundaries

- The live simulation, Modbus gateway/server, MQTT and ordinary tests run in cloud Linux; the browser displays the HMI and lightweight animation.
- Cloud is the first choice for every suitable step. A browser terminal connected to Codespaces executes remotely; it is not a local Windows/WSL process.
- QNX cloud support, licensing, access and free quota must be verified before relying on it. No free QNX cloud runtime is confirmed yet.
- No ML model is loaded or inferred in the browser for this iteration. Keep animation, item count, polling and logs bounded to protect local browser memory.
- The same small C control core is used by the host runner and the QNX-targeted replay runner.
- The prepared controller runner reads recorded events and emits decisions. Host execution is tested; its QNX build/runtime still need real toolchain/target validation.
- Modbus/MQTT working in cloud Linux does not establish that those protocol stacks execute inside QNX.
- The initial item classification is supplied by the simulator. A future vision model can replace that input after appropriate validation.
- A Structured Text/Ladder explanation provides familiarity with PLC concepts. This iteration does not claim to commission a physical PLC or certify industrial safety.

## Two checkpoints

**Day 1: host preview plus separate QNX compilation gate.** The host C controller and browser preview are implemented. The account was activated on 8 December; SDP licence acceptance/deployment and compiler access remain unconfirmed. The QNX adapter reports this as blocked and exits nonzero. It does not generate a substitute success report. The original 15% milestone requires a genuine QNX build and therefore is not fully achieved by the host preview.

**Day 4: cloud target validation if available.** Continue ordinary simulation and replay tests in cloud Linux. Use a QNX cloud compiler/runtime only after support, licensing and the free allowance are verified. Local installation and local VM execution are not part of the selected workaround.

A functioning host tool with meaningful QNX support may fit Developer Tooling, but a mock adapter or Linux-only conveyor is not sufficient evidence by itself. Genuine QNX build/integration evidence remains unresolved. Keep the learning demo useful and label the submission status accurately.

## 7 December implementation checkpoint

- Native C controller and a real Linux build/run adapter added.
- Visible browser conveyor, counters, queue and fault controls added.
- Ten control/simulation tests passed.
- A live HTTP exercise sorted one plastic and one other item, verified jam/reset, and rejected an unknown command.
- Browser JavaScript and workspace JSON parse successfully; full browser rendering/interaction review is pending in the user's Codespace.
- Real Modbus/MQTT integration remains pending and is labelled as such in the UI.
- QNX build attempt returns blocked because qcc is unavailable; no QNX runtime is claimed.

See [adapter guide](adapter-guide.md) for commands and the evidence boundary.

## 9 December batching update

The user has opened and operated the cloud preview, and the myQNX account is active. Prepare the independent cloud implementation first and group account-bound setup, QNX build and operator review later. See the [assistant-first checklist](assistant-first-checklist.md) for current checked items and the exact work split. Modbus, MQTT and genuine QNX build/runtime remain pending; this planning update does not mark them implemented.

## Final review

- [ ] Both item classes reach the intended bins.
- [ ] Stop, jam and lost-input conditions prevent continued movement.
- [ ] Reset requires the relevant fault to be cleared; no unexplained automatic restart.
- [ ] Modbus register values and actual MQTT messages can be inspected.
- [ ] HMI shows state, counters, connection status and alarms.
- [ ] QNX compiler/toolchain version and genuine controller build output are recorded.
- [ ] Runtime claims match actual evidence.
- [ ] Repository instructions reproduce the supported workflow.
- [ ] Repository is public and has an appropriate open-source licence and third-party notices.
- [ ] English submission text and public YouTube demonstration under three minutes are ready.
- [ ] Devpost submission is confirmed.

Our target is **12 December 2026**. The published competition deadline, checked on 1 December, is **15 December at 14:00 EST = 16 December at 02:00 WIB**. Recheck the [official rules](https://qnx.devpost.com/rules) before submitting.

