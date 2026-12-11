# Demonstration script — target 2 minutes 45 seconds

[Submission checklist](README.md) · [Draft description](devpost-draft.md) · [Workbook](../guided-session.md) · [Test and capture checklist](test-and-capture.md)

Prepared **10 December 2026 (WIB)**. This is a recording plan; no final video has been created or uploaded. Keep the final cut below **3:00**. Use original HMI footage and your own English narration. Exclude unrelated memes or unlicensed music/images. Close unrelated tabs and keep private account/licence details outside the recording.

**QNX scene is pending.** Record it only after an actual SDK build/evidence review. A Linux-only practice recording can be useful, but it is not our final QNX submission video. Show Linux simulation and QNX build footage with distinct captions. Do not present a cross-compiled artifact as executed on QNX OS.

## Shot and narration plan

| Time | Show | Suggested narration |
| --- | --- | --- |
| 0:00–0:15 | Project title and the one-line HMI | “Everyware: Garbage Collector is a virtual conveyor workbench for learning connected control systems and preparing a shared controller for QNX. All equipment here is simulated.” |
| 0:15–0:50 | Mixed-sort lesson: queue checkpoint, photoeye checkpoint, verified output and both bins | “Queuing a plastic item does not move the gate. At the photoeye, presence and a preset class travel through real Modbus TCP. The C controller decides, and the gateway writes and reads back the device coils. Those outputs determine the item's route.” |
| 0:50–1:15 | Jam lesson: FAULT, acknowledge, clear/reset, STOPPED, separate Start | “The controller latches a jam fault. Acknowledgement records that the operator saw it; it does not reset control. We clear the cause, reset, then start separately.” |
| 1:15–1:40 | MQTT-loss lesson with stale messages and continued bin counts; briefly show recovery | “MQTT carries reports through a broker to a separate subscriber. Losing it makes telemetry stale while local C and Modbus sorting continue. Losing device I/O instead stops the belt. The lessons compare expected and actual behaviour.” |
| 1:40–2:15 | **PENDING:** actual QNX compiler/build report, selected CPU, source/binary hashes and evidence check | After verification, describe the exact successful result in plain language: shared source, actual SDK release/variant, compiler output and current artifact checks. If no QNX OS target ran, state that explicitly. Do not narrate a pending or fixture result as success. |
| 2:15–2:35 | Scenario checkpoints, downloaded controller inputs and verified host replay | “The workbench exports controller input and output evidence for repeatable checks. Our host replay is Linux evidence. The interface exposes signals and failures so developers can inspect each layer before attaching hardware.” |
| 2:35–2:45 | Public repository and concise closing screen | “Everyware keeps the first example small: one conveyor and two bins. The source, exercises and build instructions are available in the repository.” |

This leaves approximately 15 seconds below the event's three-minute ceiling. Edit long waits out of actual footage and label cuts if needed; do not replace real compiler output with invented text. Avoid claiming real-time timing guarantees from a Linux simulation.

## Preparation for an efficient recording

1. Complete the workbook and QNX gate first. Restore the gate timer to 500 ms if it was edited.
2. Open the HMI and expand only the panel needed for each scene. Use the same scenario IDs as the workbook.
3. For the mixed-sort and jam scenes, keep checkpoint pausing enabled. For the MQTT-loss scene, uncheck it to show the outage and recovery continuously.
4. Capture the verified QNX scene from the actual selected cloud build host. Privately review the report and screen for sensitive details before recording or publishing it.
5. Record a practice voice read, then make one or two takes. Keep the on-screen text readable. Check audio and total duration before upload.
6. Upload the final video to YouTube with public visibility. Open its link signed out and check playback before entering it in Devpost.

The QNX narration cannot be finalized until the [evidence record](evidence-record-template.md) has actual results. The current blocked state is documented in the repository and must stay honest until replaced by later verified evidence.
