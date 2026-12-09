# Assistant-first work and later user batch

Checkpoint: **9 December 2026 (WIB)**. This supplements the [daily plan](qnx-conveyor-plan.md). It changes the order of work so account-bound actions can be grouped later; it does not mark unimplemented features complete.

## Confirmed now

- [x] The user has opened and operated the cloud browser preview; the supplied screenshot shows both bins receiving items.
- [x] The shared C controller and cloud Linux simulation have been implemented.
- [x] Ten controller/simulation tests and a live HTTP exercise passed at the 7 December implementation checkpoint. No new code test is claimed by this planning update.
- [x] The user reports that the myQNX account is active.
- [ ] QNX SDP 8 licence acceptance/deployment is confirmed.
- [ ] Genuine QNX compilation succeeds.
- [ ] A QNX OS target runs the controller.
- [ ] Real Modbus TCP and MQTT connections operate.

The add-item buttons currently supply a known class label. The virtual photoeye detects position; the native C controller commands the gate; the virtual device routes by that gate output. Classification by a real camera, physical actuator feedback and validated conveyor dynamics are future work.

## Work the assistant can prepare first

Each completion requires the stated evidence. All implementation remains in the cloud and repository. These are planned tasks, not new completed features.

| Order | Assistant task | Reviewable result / completion evidence | Learning and future AI use |
| --- | --- | --- | --- |
| 1 | Finish controller edge cases and add a short Structured Text equivalent | State/transition description; documented timer/interlock behaviour; repeatable start/stop, jam/clear/reset and lost-input checks | PLC scan/state/timer concepts; a bounded control layer beneath a later AI classifier |
| 2 | Connect a real Modbus TCP client and simulated device using a maintained upstream component | Register map; genuine loopback TCP reads/writes used by the control path; HMI register inspection; disconnect/recovery test | Reading sensors and commanding an industrial device interface |
| 3 | Connect a real MQTT broker, publisher and subscriber | Observable status/event topics; a subscriber actually receives messages; broker-loss behaviour documented | Coordinating status across factory, warehouse or shop equipment |
| 4 | Complete the existing lightweight HMI | Visible sensor input, supplied class, controller decision, commanded gate, counters, connection state and bounded alarms/history | HMI and introductory SCADA monitoring; tracing decisions and exceptions |
| 5 | Add recorded-input replay and regression checks | Reproducible mixed-item/fault scenarios; expected C outputs; ordinary cloud test results; identical replay input prepared for QNX | Repeatable debugging and later regression checks when AI inputs change |
| 6 | Package cloud startup and cleanup | Dependency versions and upstream notices; one documented startup action after prerequisites; required Ports entries; app and Codespace stopping instructions | Reproducible developer workflow with small resource use |
| 7 | Prepare QNX build and evidence collection | Real qcc detection, compiler/target metadata, source hashes, actual diagnostics and honest blocked/failure output; runtime status separate from compilation | Host versus target; compiling portable C for an embedded OS |
| 8 | Prepare the submission and learning pack | Updated README; PLC/HMI/SCADA/Modbus/MQTT/QNX glossary; demo script/storyboard; draft submission text and evidence checklist | Explaining a developer tool and showing where future AI inspection fits |

Use loopback/private cloud services for the protocol demonstration. Keep item queues, logs and polling bounded. No model training, physical hardware, local VM, Windows/WSL installation or paid deployment is part of this batch.

Small Ladder/Structured Text examples provide exposure; they do not establish execution on a physical PLC. Modbus/MQTT working in Linux do not establish execution of those stacks on QNX.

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
- Preserve the 12 December submission target, subject to the remaining real QNX setup and verification gate.
