# Verified QNX controller cross-compile — 11 December 2026

[Successful workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) · [Remote-build instructions](../../qnx-remote-build.md) · [Video script](../../submission/demo-script.md)

The repository owner triggered this real build on main. Reviewed outputs establish QNX cross-compilation; the controller was not executed on QNX OS.

| Observation | Result |
| --- | --- |
| Source commit | 4c02bcefa5c6fba5c970a63db71294c32507a1a8 |
| Run start / compile result | 11 December 2026, 17:16:26 / 17:18:59 WIB (UTC+7) |
| Workflow duration | 2 minutes 39 seconds |
| Build host | GitHub-hosted Ubuntu 24.04, Linux x86-64; no claim of formal vendor host qualification |
| Software Center | Pinned official 2.0.4 installer, vendor size/checksum verified |
| Installed baseline IU | com.qnx.qnx800 8.0.0.00141T202311271501L, observed in installation log |
| SDK/target | QNX SDP 8 baseline; QNX target macro 800 |
| Exact SDP patch release | Not separately captured; not inferred from GCC or target macro |
| Compiler output | qcc: Toolchain gcc, Version 12.2.0 |
| Selected variant | gcc_ntox86_64 |
| Controller compile/link | Exit 0; build_succeeded true; report status built |
| Target artifact | 13,728-byte, 64-bit little-endian x86-64 ELF; QNX loader string /usr/lib/ldqnx-64.so.2 present |
| Source SHA-256 | 95341e7a1a7db854c90db940fd9e2fb8e46221156e80b0eb4081fac9f1174c44 |
| Binary SHA-256 | 767cfe65607b242eea03589b6b8328643187278e8cad5514ce0fa3067b0e2bdd |
| Evidence check | qnx_build_current true; all seven consistency checks passed |
| QNX OS execution | Not performed; qnx_runtime_validated remains false |

## Reviewed records

- [remote-setup.json](remote-setup.json): installation-stage result only; its build-validation flag remains false because compilation is a separate later step.
- [build-report.json](build-report.json): genuine qcc commands, target probe, successful compile/link and output hashes.
- [evidence-check.json](evidence-check.json): successful source/report/artifact/CPU consistency checks.

The downloaded ZIP matched GitHub's artifact SHA-256, 6f2165d9e2ed91f00a0921c5eb9d50be20378a44328c42aef668c9e02fe68b12. Its exact contents were the three JSON records above and our controller executable. The binary hash and ELF architecture were checked against the report. The source fingerprint was independently recalculated from the repository's controller.h, controller.c and runner.c in the build tool's documented order, and matched the recorded result.

The retained JSON reports were screened for email/licence-key patterns and contain project/build metadata. No SDK, credentials, account cookies, licence files or vendor packages are copied here. The executable remains in the workflow artifact, retained for 60 days; these reviewed reports and the workflow link preserve the public build record.

ELF/loader inspection alone is not proof of trusted origin or execution. The official installer checks, real qcc log, guarded QNX-target probe and matching source/artifact reports support the cross-compile result. These are reviewed project records, not independent certification.

The previous [10 December blocked attempt](../qnx-checkpoint.json) is retained as history and is superseded for QNX build status by this successful run. The local implementation suite passed 76 tests before this workflow was published. User lesson review, final video and Devpost submission remain pending.

## Recording this result

Show the successful workflow and its compile/evidence steps, followed by the readable evidence-check.json result. Narrate QNX 8 x86-64 cross-compilation and the separately running Linux simulation. Keep account settings and secret fields out of the recording.
