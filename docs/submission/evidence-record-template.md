# Final evidence record — fill after the real session

**Template, updated 11 December 2026 (WIB).** Keep unresolved final-session fields pending. The genuine QNX cross-compile succeeded; use the [filled build record](../evidence/qnx-2026-12-11/README.md) and its reviewed JSON reports for QNX fields. The older blocked checkpoint is history. User review, video and submission still require actual results.

| Field | Observed value / public project-evidence link |
| --- | --- |
| Source commit tested | 4c02bcefa5c6fba5c970a63db71294c32507a1a8 |
| Date/time and timezone | 11 December 2026, 17:18:59 WIB (UTC+7), successful compiler result |
| Host OS/release/CPU | GitHub-hosted Ubuntu 24.04, Linux x86-64 |
| Vendor host-support status; any experimental workaround | Ubuntu family recorded; formal host/container qualification not asserted |
| Exact installed QNX SDP release from Software Center | SDP 8 baseline IU com.qnx.qnx800 8.0.0.00141T202311271501L; exact patch release not separately captured |
| Selected qcc variant and target CPU | gcc_ntox86_64; QNX 8 x86-64 |
| Compiler/version output | qcc: Toolchain gcc, Version 12.2.0; QNX target macro 800 |
| Actual build command and exit code | qcc -Vgcc_ntox86_64 guarded C11 build; full command in reviewed build-report.json; exit 0 |
| `build_succeeded` and report status | true / built |
| Controller source SHA-256 | 95341e7a1a7db854c90db940fd9e2fb8e46221156e80b0eb4081fac9f1174c44 |
| Target binary SHA-256 / architecture inspection | 767cfe65607b242eea03589b6b8328643187278e8cad5514ce0fa3067b0e2bdd / ELF64 little-endian x86-64 |
| `qnx-evidence` result for that source/artifact | qnx_build_current: true; all seven checks passed |
| Reviewed public compiler/project-evidence link | [Reviewed reports](../evidence/qnx-2026-12-11/README.md) |
| QNX OS target execution | Not demonstrated at preparation checkpoint; update only after observed execution |
| QNX target identity/runtime test and output, if performed | PENDING / not performed |
| Current implementation-test result | 76 local tests passed before publishing build-source commit; final user-session run pending |
| Host scenario report and native replay result | PENDING for final user-session run |
| User review of sorting, jam/reset and differing outage behaviour | PENDING |
| Public video URL and duration | PENDING |
| Public Devpost entry URL | PENDING |
| Submission confirmation | PENDING |

## Review before publishing

- [ ] Results came from the current real environment, not a test fixture or edited mock report.
- [ ] Compiler/GCC version is not being mistaken for the installed SDP release.
- [ ] The source and binary hashes match the reviewed commit/artifact.
- [ ] Host simulation, cross-compilation and QNX OS execution are distinguished.
- [ ] Project evidence is reproducible without distributing the SDK, licence material or secrets.
- [ ] Final links work for another viewer; the entry is actually submitted.

Record only non-secret metadata. Do not put a licence key, email/password, activation file, token or vendor SDK package in this table or repository. A public evidence file is a reviewed record of project output, not an SDK redistribution.
