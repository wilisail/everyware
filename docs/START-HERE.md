# Everyware: Garbage Collector — your guided session

Prepared **10 December 2026 (WIB)**. All eight assistant preparation parts are delivered: **55/100**. Your remaining work is the guided review, private QNX setup/build and final recording/submission. **The entry is not submission-ready yet:** a licensed QNX compiler, genuine QNX build evidence, your review, public video and submission confirmation remain pending.

The working project is **one virtual conveyor line, one diverter and plastic/other bins**. No physical hardware, model download, browser AI inference or local VM is needed for the learning exercises. [Three sorting gates remain a future expansion](future-expansion.md).

## Open these in order

| Step | Page | Outcome |
| --- | --- | --- |
| 1 | [Cloud start/check/stop](cloud-startup.md) | Update your existing Codespace, start the prepared services and open port 8000 |
| 2 | [Guided learning workbook](guided-session.md) | Operate the conveyor and see the contribution of PLC-style control, Modbus, MQTT and HMI/SCADA |
| 3 | [QNX build/evidence guide](qnx-build-evidence.md) | Resolve the host/licence/SDK gate, perform a real build and review evidence |
| 4 | [Submission checklist](submission/README.md) | Match every final claim and link to an actual result |
| 5 | [Video script](submission/demo-script.md) and [Devpost draft](submission/devpost-draft.md) | Record an English demonstration under three minutes and finish the account-bound submission |

The [progress table](assistant-first-checklist.md) pairs each prepared part with your later exercise. Its percentages are delivery milestones, not assessed mastery or a measured chance of qualifying. Your user milestones assume the preceding guided exercises are complete. Checking the QNX gate early does not automatically jump the whole project to 95%.

## Could a half-day on 11 December finish it?

**Possible if the QNX host/licence/SDK route works; not guaranteed while that route is unresolved.** The remaining allowance is **160–280 active minutes**, about **2 h 40 min–4 h 40 min**, plus download/account waiting and unexpected fixes.

| Work block | Your time | What I help with during the active session |
| --- | --- | --- |
| QNX readiness, private account/licence/SDK steps, genuine compilation and evidence review | 60–120 min | Interpret diagnostics, choose the verified host route, fix actual build problems and update reproducible instructions |
| Cloud startup and guided controller/protocol/HMI/replay review | 70–100 min | Explain signals, expected results and failures while you operate the screen |
| Record, review, upload and submit | 30–60 min | Refine the script/text around real evidence and check links/claims |
| **Total active allowance** | **160–280 min** | Account processing and download delays are additional |

Start tomorrow with a **15-minute readiness review inside the first block**: confirm licence deployment, report the cloud OS/CPU, and check whether an official SDK is already installed/activated. Do this before recording a final video. If access is still blocked after roughly 60–90 minutes of troubleshooting, preserve the diagnosis and use the **12 December buffer**; do not spend the rest of the session manufacturing a success claim. The Linux learning workbook can still be completed.

Our early submission aim is **11 December**, with **12 December** retained as buffer. The public cutoff checked on 10 December is **15 December 2026 at 14:00 EST = 16 December at 02:00 WIB**. [Official schedule/rules](https://qnx.devpost.com/rules). Recheck it when submitting; our earlier target is not the competition cutoff.

## First useful output to bring back

Use **Tasks: Run Task → Everyware: QNX readiness** in your updated Codespace. It reports the OS/CPU and compiler status without downloading an SDK. Return only the non-secret output and whether your licence is accepted/deployed. Keep passwords, licence keys and tokens private. The implementation cloud currently has no qcc; your existing Codespace is a different environment and must be checked directly.

Account activation, licence deployment, compiler activation, a successful QNX build and execution of QNX OS are distinct milestones. A successful host-tool build can support the chosen category; it does not show that the Python HMI or protocol libraries run inside QNX.

## Class preparation

[Industrial class and wiring notes](industrial-class-prep.md) explain how these virtual exercises connect to the four-day course and which electrical-lab details remain unconfirmed. The class provides real hardware/vendor-tool practice; the workbench's executed controller is C with PLC-style logic, and its Structured Text file is an explanatory reading example.

After your session, stop the preview task and then **Stop codespace**. No cloud service needs to remain running between learning sessions.
