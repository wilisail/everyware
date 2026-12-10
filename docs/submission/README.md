# Submission pack — prepared, final QNX evidence pending

[Start here](../START-HERE.md) · [Progress](../assistant-first-checklist.md) · [Devpost draft](devpost-draft.md) · [Video script](demo-script.md) · [Evidence record](evidence-record-template.md)

Prepared **10 December 2026 (WIB)**. Assistant preparation is **55/100**. **Not submitted; not yet submission-ready.** Current verified implementation is Linux host simulation. Genuine QNX compilation/runtime, user review and public-video/submission links remain pending.

## Dates and category

Our early aim is **11 December**, with **12 December** as buffer. The competition cutoff checked on 10 December is **15 December 2026, 14:00 EST = 16 December, 02:00 WIB**. [Official rules](https://qnx.devpost.com/rules) and [event page](https://qnx.devpost.com/). The conversion is for December's UTC−5 Eastern time and UTC+7 WIB.

Choose **Developer Tooling & Host Tools**. The proposed deliverable is a host workbench that simulates and tests a controller and supports its genuine QNX 8 build. A new upstream contribution is not part of this category's required work.

## Current state

| Requirement/result | Current evidence | Final action |
| --- | --- | --- |
| Working virtual conveyor and protocol/HMI functions | 61 implementation tests; actual Linux C/Modbus/MQTT and five scenario lessons | User follows the [guided workbook](../guided-session.md) and confirms results |
| Public source and open-source rights | [Repository](https://github.com/wilisail/everyware), [MIT licence](../../LICENSE), [third-party notices](../../NOTICE) | Verify public access, assets and retained notices at the final commit |
| QNX support | Guarded adapter and a real [blocked attempt](../evidence/qnx-checkpoint.json); no qcc available in implementation cloud | Establish the supported/licensed SDK route, compile and preserve actual evidence |
| Reproduction instructions | Host workflow is prepared; exact successful SDK host/release/target details are pending | Complete the [evidence record](evidence-record-template.md) from observed results and update instructions |
| English explanation and video | [Draft text](devpost-draft.md) and [timed script](demo-script.md) prepared | Remove unresolved placeholders, record actual results and upload a public YouTube video under three minutes |
| Submitted entry | None confirmed | Complete Devpost fields, submit and verify the confirmation/entry link |

The event accepts host tools, but the repository must demonstrate genuine QNX build/use rather than only name QNX. Our chosen proof path is an actual qcc build of the shared controller with reviewed metadata/hashes, alongside the host workbench demo. This is our evidence strategy, not a guarantee of organizer eligibility. Running the controller on QNX OS is an additional, separately labelled result if achieved. The Python gateway and MQTT/Modbus libraries currently execute on Linux.

## QNX gate before final recording

1. Confirm accepted/deployed licence and the SDK host route privately. Account login alone is insufficient. Follow the [QNX guide](../qnx-build-evidence.md); the current Debian environments are not on the published SDP 8.0.6 host list.
2. With the official SDK installed/activated, run the prepared QNX build task. Preserve the actual command, compiler output, selected target, source hash and binary hash. All generated files remain under ignored `build/` until reviewed.
3. Run `python3 tools/workbench.py qnx-evidence`. Require `qnx_build_current: true`, with source/artifact checks passing. This consistency check does not authenticate a tampered SDK or independently prove runtime.
4. Review and publish only appropriate project evidence. Never commit licence files, credentials, SDK libraries/headers, vendor installation packages or QNX system images. Compiler output needs private review before publication.
5. Fill the evidence record and replace the draft's pending QNX section. A fixture result from the adapter tests is never a substitute for a real build.

If this gate stays blocked, keep the learning demo usable and the entry as a draft. Use the 12 December buffer or seek organizer clarification on an honestly described alternative; do not claim success merely to meet our internal date.

## Final account-bound checklist

- [ ] Guided review completed; timer settings restored to documented defaults.
- [ ] Current source passes the implementation checks; any new failure is investigated.
- [ ] Genuine QNX evidence reviewed, linked and reproducible for the stated host/SDK/CPU.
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
