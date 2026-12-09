# Everyware: Garbage Collector — assistant-first checklist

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

## Assistant preparation first, then your guided batch

**These are delivery targets, not measured current completion or learning/mastery percentages.** They use one shared 0–100 scale: finish the assistant column from top to bottom to reach **55%**, then read your column from top to bottom to move **55% → 100%**. Your column assumes the entire assistant preparation column has already been completed. The weights reflect delivery milestones, including real verification and submission; they are not shares of working time.

This replaces the original daily plan's percentage targets. Items remain open until their stated evidence exists. The table pairs related activities; it does not require doing your activity immediately after each assistant activity.

| Part | What you will receive from the assistant | What you will do later | Assistant cumulative target | Your later cumulative target | Assistant work block | Your work block |
| --- | --- | --- | --- | --- | --- | --- |
| Controller / PLC concepts | States, timers, interlocks; short Structured Text equivalent | Change one timer; exercise stop, jam, clear/reset/start | 15% | 60% | 30–45 min | 15–20 min |
| Modbus TCP | Real client/server traffic; register map; visible I/O values | Read presence/class registers and trace the gate output | 23% | 65% | 90–120 min | 15–20 min |
| MQTT | Broker, publisher, subscriber; status and event topics | Subscribe; see a sorted-item event; observe broker loss | 29% | 69% | 45–75 min | 10–15 min |
| HMI / SCADA concepts | Sensor-to-decision display, counts, connection state, bounded alarms/history | Operate from the screen; diagnose one jam from its alarm | 36% | 74% | 45–60 min | 10–15 min |
| Replay / fault tests | Recorded inputs, expected decisions and repeatable cloud tests | Replay a mixed-item/fault case and compare outputs | 43% | 80% | 60–90 min | 15–20 min |
| Cloud startup | Packaged dependencies, start/stop actions and Ports instructions | Pull the repo, start the prepared stack and stop the Codespace | 47% | 83% | 30–45 min | 5–10 min |
| QNX tools and evidence | Real qcc adapter, version/target metadata and build reports | Confirm licence; activate SDK in the chosen cloud host; run the genuine build | 51% | 95%* | 30–60 min | 60–120 min* |
| Learning / submission pack | Learning notes, README, reproducible guide, demo script and draft submission | Review claims, record narration, upload and submit | 55% | 100%* | 45–60 min | 30–60 min |

*The QNX 95% milestone requires a genuine successful QNX build plus evidence review. Account activation and prepared scripts alone do not reach it. QNX OS execution is a separate status and remains optional only where the final host-tool submission's claims and requirements allow it. The 100% milestone requires all applicable evidence, final review and confirmed submission.*

### Remaining active time

- Assistant preparation: **375–555 minutes = 6 h 15 min–9 h 15 min**.
- Your guided work: **160–280 minutes = 2 h 40 min–4 h 40 min**.
- Combined remaining active work: **8 h 55 min–13 h 55 min**.
- These estimates exclude account processing, download waiting, an optional QNX cloud runtime investigation and extra troubleshooting. The QNX row is a planning allowance, not an installation-time guarantee.
- At roughly three hours per session, allow **3–4 assistant preparation sessions**, then **1–2 user sessions**, with small overlap/support time as needed. Preserve the submission target when setup permits; carry unresolved setup into the buffer rather than claiming success.
- The QNX licence/status check can be done early in a short visit even if the rest of your hands-on work is deferred.

Use loopback/private cloud services for the protocol demonstration. Keep item queues, logs and polling bounded. No model training, physical hardware, local VM, Windows/WSL installation or paid deployment is part of this batch.

[Learning notes: what PLC, Modbus, MQTT, HMI and SCADA do, and what changes without them](industrial-learning-notes.md).

The PLC activity currently uses a C control core and a planned explanatory Structured Text example. A real PLC-language execution exercise would additionally require a PLC compiler/runtime; it is not established by importing a Python package. Modbus/MQTT working in Linux do not establish execution of those stacks on QNX.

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
