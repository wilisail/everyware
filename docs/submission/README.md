# Submission pack — QNX cross-compile verified, demo and submission pending

[Entry fields / YouTube copy](entry-fields.md) · [Start here](../START-HERE.md) · [Progress](../assistant-first-checklist.md) · [Devpost draft](devpost-draft.md) · [Video script](demo-script.md) · [Evidence record](evidence-record-template.md)

Updated **11 December 2026 (WIB)**. The Linux host workbench and a genuine QNX 8 x86-64 cross-compile are verified. [Workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) and [reviewed evidence](../evidence/qnx-2026-12-11/README.md) passed. **Not submitted:** user lesson review and public-video/submission links remain pending. QNX OS execution was not performed; it is separate from the host-tools cross-compilation result. The historical assistant-preparation checkpoint was 55/100.

## Dates and category

Our early aim is **11 December**, with **12 December** as buffer. The competition cutoff checked on 10 December is **15 December 2026, 14:00 EST = 16 December, 02:00 WIB**. [Official rules](https://qnx.devpost.com/rules) and [event page](https://qnx.devpost.com/). The conversion is for December's UTC−5 Eastern time and UTC+7 WIB.

Choose **Developer Tooling & Host Tools**. The proposed deliverable is a host workbench that simulates and tests a controller and supports its genuine QNX 8 build. A new upstream contribution is not part of this category's required work.

## Current state

| Requirement/result | Current evidence | Final action |
| --- | --- | --- |
| Working virtual conveyor and protocol/HMI functions | 76 local implementation/integration tests; actual Linux C/Modbus/MQTT and five scenario lessons | User follows the [guided workbook](../guided-session.md) and confirms results |
| Public source and open-source rights | [Repository](https://github.com/wilisail/everyware), [MIT licence](../../LICENSE), [third-party notices](../../NOTICE) | Verify public access, assets and retained notices at the final commit |
| QNX support | Real qcc QNX 8 x86-64 build and seven passing checks; [reviewed reports](../evidence/qnx-2026-12-11/README.md) | Capture the successful workflow/report for the video; rerun if controller sources change |
| Reproduction instructions | Manual remote workflow and observed Ubuntu 24.04/qcc target details recorded; exact SDP patch release not separately captured | Use the [remote-build guide](../qnx-remote-build.md) and preserve the exact baseline/variant in the final description |
| English explanation and video | [Draft text](devpost-draft.md) and [timed script](demo-script.md) prepared | Remove unresolved placeholders, record actual results and upload a public YouTube video under three minutes |
| Submitted entry | None confirmed | Complete Devpost fields, submit and verify the confirmation/entry link |

The event accepts host tools, but the repository must demonstrate genuine QNX build/use rather than only name QNX. Our chosen proof path is an actual qcc build of the shared controller with reviewed metadata/hashes, alongside the host workbench demo. This is our evidence strategy, not a guarantee of organizer eligibility. Running the controller on QNX OS is an additional, separately labelled result if achieved. The Python gateway and MQTT/Modbus libraries currently execute on Linux.

## QNX gate — passed for controller cross-compilation

The owner-triggered remote workflow completed the SDK installation, real qcc build and evidence check. The following remains a reproduction checklist for a changed controller or another host; it does not require another Codespaces installation.

1. Confirm accepted/deployed licence and the SDK host route privately. Account login alone is insufficient. Follow the [QNX guide](../qnx-build-evidence.md); the current Debian environments are not on the published SDP 8.0.6 host list.
2. With the official SDK installed/activated, run the prepared QNX build task. Preserve the actual command, compiler output, selected target, source hash and binary hash. All generated files remain under ignored `build/` until reviewed.
3. Run `python3 tools/workbench.py qnx-evidence`. Require `qnx_build_current: true`, with source/artifact checks passing. This consistency check does not authenticate a tampered SDK or independently prove runtime.
4. Review and publish only appropriate project evidence. Never commit licence files, credentials, SDK libraries/headers, vendor installation packages or QNX system images. Compiler output needs private review before publication.
5. Fill the evidence record and replace the draft's pending QNX section. A fixture result from the adapter tests is never a substitute for a real build.

This cross-compilation gate passed on 11 December. Continue with user scenario review and the real video capture, retaining the distinction between Linux operation, QNX compilation and QNX OS execution.

## Final account-bound checklist

- [ ] Guided review completed; timer settings restored to documented defaults.
- [ ] Current source passes the implementation checks; any new failure is investigated.
- [x] Genuine QNX cross-compilation evidence reviewed and linked for the recorded source/host/baseline/CPU; exact SDP patch release remains separately unrecorded.
- [ ] Linux build, QNX compilation and QNX OS execution are separately labelled in text and footage.
- [ ] Source/assets are public, with MIT and reused-component notices intact.
- [ ] Description has no unresolved evidence placeholders or unsupported claims.
- [ ] English video is **less than 3:00**, public on YouTube, and shows real functioning components; music/images are owned or permitted.
- [ ] Video and repository links open in a signed-out browser.
- [ ] Correct category selected; personal/team declarations reviewed by the entrant.
- [ ] Devpost reports the entry submitted; confirmation and public entry URL saved.

**Only the confirmed final submission reaches 100%.** A local checklist tick or saved Devpost draft does not verify submission. Keep this document's status accurate when evidence or links change.

## Part 8 preparation verification

The unchanged implementation passed **61 tests** again on 10 December. The workbook's mixed-sort CLI and independent host replay both passed, with **102 controller rows** and no output mismatches. Document links, referenced scenario/control names and the deadline conversion were checked. These checks establish the prepared learning path; they do not complete the user's exercises, QNX build gate, video or submission.
