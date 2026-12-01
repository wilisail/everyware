# QNX Conveyor Workbench: 7–12 December 2026

## Budget and scope

Five three-hour build sessions on **7–11 December**, followed by up to three hours for final checks and submission on **12 December**: **18 hours planned maximum**. Dates use Asia/Jakarta (WIB).

QNX licence/toolchain actions are included in this budget. Cloud execution is the first choice throughout the week. A supported, licensed and free QNX cloud route remains unverified; local compilation is the fallback, and local VM execution is optional after checking capacity. Downloads, licence processing or installation problems can still delay the schedule. This is an estimate, not a guarantee.

This reduces the previous 28-hour plan by using existing HMI/protocol tools, one simulated-device implementation, a small shared C controller and recorded-event replay. New upstream porting work, model training, hardware assembly and a full industrial PLC runtime are outside this iteration.

## Daily milestones

These percentages describe planned completion of the delivery, not current verified progress.

| Day | Assistant work | User work | Running result / target | Learning and later AI relevance |
| --- | --- | --- | --- | --- |
| Day 1 — 7 Dec, 3h | 90 min: repository/workspace configuration, starter C controller, QNX build/report scripts | 90 min: licence activation, check availability of a supported/licensed free cloud build route, otherwise use a supported local toolchain; first build/report | Browser workbench opens; genuine first QNX build. 15% | Host vs target, compiler vs runtime, and how an embedded executable is produced |
| Day 2 — 8 Dec, 3h | 135 min: controller states, timers/interlocks, conveyor animation and a short equivalent Structured Text example | 45 min: operate both item types, start/stop and change one timing value | Items reach correct bins; implemented controller builds for QNX. 35% | PLC-style sequencing separates AI classification from gate timing and actuation |
| Day 3 — 9 Dec, 3h | 135 min: real Modbus TCP reads/writes and browser HMI integration | 45 min: inspect registers and trace sensor → controller → gate → bin count | Integrated HMI, controller and simulated device. 60% | Reading instruments/PLC values and connecting an AI application to industrial equipment |
| Day 4 — 10 Dec, 3h | 120 min: cloud MQTT status/events and identical recorded-event replay for host/QNX | 60 min: observe pub/sub; use a verified free cloud QNX target if available, otherwise consider a capacity-checked local VM; run available validation and capture output | MQTT works; QNX runtime evidence if a supported target is available, otherwise verified QNX build-tool evidence. 80% | Distributed equipment reporting and repeatable native-controller validation |
| Day 5 — 11 Dec, 3h | 135 min: jam/reset and connection-loss checks, alarm history, reproduction instructions, evidence and video preparation | 45 min: reproduce demo, review explanation and record narration | Tested workbench and submission material ready. 95% | SCADA-style visibility, fault diagnosis and reproducible deployment |
| Day 6 — 12 Dec, up to 3h | 60 min: final repository/video checks, submission text and corrections | 120 min: review, account-bound uploads and Devpost submission | Public evidence and submission confirmation. 100% | Packaging a tool another developer or user can evaluate |

The allocations are within each shared session budget; they do not imply unattended assistant work between sessions. Every session ends with the running result, checks performed, remaining blocker and a next action.

## Technical boundaries

- The live simulation, Modbus gateway/server, MQTT and ordinary tests run in cloud Linux; the browser displays the HMI and lightweight animation.
- Cloud is the first choice for every suitable step. A browser terminal connected to Codespaces executes remotely; it is not a local Windows/WSL process.
- QNX cloud support, licensing, access and free quota must be verified before relying on it. No free QNX cloud runtime is confirmed yet.
- No ML model is loaded or inferred in the browser for this iteration. Keep animation, item count, polling and logs bounded to protect local browser memory.
- The same small C control core is used by the host runner and the QNX-targeted replay runner.
- The planned QNX runner processes recorded sensor events and produces controller decisions on an available QNX target, without requiring live cloud-to-local-VM networking.
- Modbus/MQTT working in cloud Linux does not establish that those protocol stacks execute inside QNX.
- The initial item classification is supplied by the simulator. A future vision model can replace that input after appropriate validation.
- A Structured Text/Ladder explanation provides familiarity with PLC concepts. This iteration does not claim to commission a physical PLC or certify industrial safety.

## Two checkpoints

**Day 1: genuine QNX compilation.** First check for an already available, supported/licensed cloud build route within the free allowance. If none is verified promptly, use the small local compiler route rather than turn this learning week into a cloud provisioning project. Confirm the selected SDP supports the actual host OS. The published SDP 8.0.6 host list includes Windows 11, Ubuntu Desktop 22.04/24.04 and RHEL 9; WSL Ubuntu 26.04 should not be assumed supported. Produce an actual QNX executable/build log, then repeat for the implemented controller on Day 2.

**Day 4: cloud-first validation; optional local runtime, time-boxed.** Run ordinary simulation/replay tests in cloud Linux. Use a cloud QNX target only if support, licensing, access and the free allowance have been verified. If a local VM remains useful as a fallback, check available RAM, storage, image requirements and existing workloads before starting. Allow at most 45 minutes of additional runtime troubleshooting within the day's allocation. Skip heavy execution rather than risk the existing laptop/browser work. Choose a documented host/VM combination: the mkqnximage support table lists Windows with VirtualBox/VMware, and Ubuntu with QEMU. Do not assume Windows/QEMU support from that table.

A working QNX target should execute the controller replay and show actual output. A local VM is not required by this plan. If runtime remains blocked, prioritize a functioning host developer tool that genuinely builds QNX software and generates useful evidence. Describe its capabilities precisely. If genuine QNX functionality cannot be established, keep the learning result but do not label it submission-ready.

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
