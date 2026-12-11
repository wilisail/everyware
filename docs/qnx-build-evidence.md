# Part 7 — QNX build and evidence tooling

**Verified remote build — 11 December:** [workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) installed the official QNX SDP 8 baseline on a separate Ubuntu 24.04 runner, cross-compiled the shared controller with qcc/gcc_ntox86_64 and passed all seven source/artifact checks. [Reviewed public record](evidence/qnx-2026-12-11/README.md). QNX OS execution remains untested. Earlier Codespaces SDK downloads had timed out; the remote build supersedes that blocker.

**[Remote build route](qnx-remote-build.md):** a manually triggered GitHub Actions workflow now prepares the SDK on a separate runner and runs the real build/evidence checks. The browser can show that workflow's public status. The owner completed secret setup and the first remote build succeeded. These results are separate from the historical implementation-host observations below.

Historical implementation checkpoint: **10 December 2026 (WIB)**. Assistant preparation is **51/100**. The main guided user batch remains after **55%**; see the [progress table](assistant-first-checklist.md). Part 7 completes the adapter and verification tools. At that earlier checkpoint, this implementation environment had neither a successful QNX compile nor target execution. The later remote compile above succeeded; target execution remains unperformed.

The conveyor remains one virtual line, one diverter and plastic/other bins. The [three-gate proposal](future-expansion.md) is deferred.

## What is ready

| Tool | What it actually does | Evidence boundary |
| --- | --- | --- |
| `qnx-check` | Record OS/CPU, configured SDK presence, actual `qcc --version`, available-target output and a selected-target preprocessor probe | Without qcc it returns blocked/nonzero. Successful probing permits a compile attempt; it does not establish licensing, host qualification, linking or runtime. |
| `build --target qnx` | Invoke qcc with an explicit x86-64 or AArch64 QNX variant, compile the shared controller and runner, inspect the output architecture and write a report | No Linux compiler fallback. A fresh attempt cannot reuse an old artifact as success. Compilation never executes the target binary. |
| `qnx-evidence` | Recheck source hash, binary hash, successful report, QNX target probe and matching ELF architecture | Local evidence consistency; no signature/certification claim and no target execution claim. |
| QNX build task | Source the selected, privately installed SDK environment script inside that task, then run the same build adapter | It does not download/install the SDK or ask for passwords/licence keys. The selected script is executable code and must be the user's trusted official SDK script. |

The QNX preprocessor probe requires the documented `__QNX__` target macro in the 800–899 range. The source header also enforces that guard when the QNX build flag is set. The tool records **GCC/qcc version output separately from QNX target version**; neither a GCC version nor macro 800 identifies the installed SDP patch release. Record the actual installed release separately from Software Center for the final instructions.

The default target is **`gcc_ntox86_64`**, producing an x86-64 QNX executable. An activated environment can choose **`QNX_VARIANT=gcc_ntoaarch64le`** instead. Other variants are blocked explicitly rather than silently replaced. ELF inspection checks a 64-bit little-endian executable/shared-object header and the selected CPU; ELF alone does not distinguish Linux from QNX. The compiler, macro probe and guarded build supply the additional origin evidence, assuming a trusted SDK installation.

## Historical blocked result — 10 December

The earlier implementation cloud was **Linux x86-64, Debian 13**; qcc and configured QNX_HOST/QNX_TARGET were absent. Readiness and QNX build commands returned **exit 2 / blocked**. The evidence command also returned nonzero. The public [checkpoint record](evidence/qnx-checkpoint.json) records this unsuccessful attempt; it is not a successful QNX artifact.

The repository's ordinary Codespaces image declares **Debian Bookworm / Python 3.12**. QNX SDP 8.0.6 lists **Windows 11, Ubuntu Desktop 22.04/24.04 and RHEL 9**, with x86-64 development hosts. Neither Debian environment is on that published list. The diagnostic records this distinction without changing the Codespace or claiming an Ubuntu container is fully qualified merely because its distribution name matches.

The adapter reports host compatibility separately and does not automatically block a user-chosen compile attempt on an unlisted host. Such an attempt is an experimental workaround, not a claim of vendor support. That checkpoint did not establish a cloud SDK route. The later owner-triggered GitHub runner did install the official SDK and successfully build the controller, without changing the Codespace or qualifying every Ubuntu/container configuration.

## Alternative: use an already installed SDK

Use the [remote-build workflow](qnx-remote-build.md) for the current proven route. If an official SDK is already installed on another selected cloud host, update that checkout using the [cloud guide](cloud-startup.md), then use **Ctrl+Shift+P → Tasks: Run Task**:

1. **Everyware: QNX readiness** inspects the current task environment. A blocked result is useful diagnosis, not a request to install on your laptop.
2. After the SDK host/licence route is established and the official SDK is privately installed, use **Everyware: QNX build with installed SDK**. Enter the absolute path to that installation's `qnxsdp-env.sh`. This sources its environment for the build task; sourcing it only in a different terminal would not configure this task.
3. Use **Everyware: QNX evidence check** to verify the resulting report and bytes. Review `build/qnx/build-report.json`, including any failure, before deciding what can be shown publicly.

The SDK path is not a password, token or licence key. No personal credential needs to be posted in the repository or chat. This task helper is for the agreed Linux cloud workflow; a Windows SDK environment uses QNX's batch-file procedure and would require a separate host-specific route if chosen later.

The optional terminal equivalents, in the selected cloud host, are:

```sh
python3 tools/workbench.py qnx-check
```

After an official SDK installation exists, replace the example path with its actual location:

```sh
bash tools/qnx-env.sh /absolute/path/to/qnx800/qnxsdp-env.sh build --target qnx
python3 tools/workbench.py qnx-evidence
```

The helper passes the selected path as a quoted argument; it does not evaluate it as a command string. No SDK installer, VM image or licence file is committed. The build runs one controller compile; it does not start the HMI, broker or a QNX VM.

## Reports and next evidence gate

- `build/qnx/readiness.json`: host metadata and compiler query/probe results from `qnx-check`.
- `build/qnx/build-report.json`: actual compiler command, exit/output, source hash, selected variant and artifact/hash when successful.
- `build/qnx/conveyor-controller`: promoted only after a successful fresh compile and architecture check. An older file can remain after a later failure; the latest report and evidence check must also pass.
- All these paths are ignored by Git. Known secret environment values are redacted from captured compiler text, and the environment itself is not dumped. Review output privately before publishing; generic redaction is not a guarantee that every possible sensitive diagnostic is removed.

A genuine successful build plus reviewed evidence is still the user's later **95%** milestone. These tools do not grant it. A compiler build is also distinct from running QNX OS: target execution requires a supported QNX target and separate observations. The existing controller-input CSV and expected-output exports can later be fed to the QNX binary on that target; host replay alone remains Linux evidence.

The hackathon permits host-based tools supporting QNX 8, but requires a meaningful, verifiable connection to QNX and a functional project. A Linux demonstration and blocked compiler report do not by themselves establish submission readiness. Organizer eligibility and judging remain separate from our preparation percentages.

## Verification at this checkpoint

**61 tests passed**: the prior 52 controller/protocol/HMI/replay/startup tests plus nine QNX-adapter tests. New checks cover missing compilers, rejected variants/QNX 7, a real Linux compiler renamed qcc, the source guard, failed/no-output/wrong-CPU artifacts, stale/tampered evidence, bounded compiler query timeout, secret-value redaction and an SDK-script path containing spaces/metacharacters.

Positive adapter-path tests use explicitly labelled **synthetic compiler/ELF fixtures in temporary directories**. They verify our reporting code and are not QNX compiler, licence or OS evidence. The actual environment's blocked result is kept separate. Task/config JSON and Bash syntax are checked; no QNX task-menu click or real SDK activation is claimed.

## Official references

- [QNX qcc](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html): compiler version, variant selection and preprocessing.
- [QNX target macros](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/manifests.html): `__QNX__` and its version value.
- [Choosing the OS build environment](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/devel_OS_version.html): source the installation's environment script for each shell/task.
- [SDP 8.0.6 release notes](https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.6_prod_release_notes/8.0.6_rn.html): supported development hosts and installation prerequisites.
- [QNX installation/licensing prerequisites](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/install_host.html): account activation and accepted/deployed licence are distinct steps.
- [Non-commercial licence information](https://www.qnx.com/legal/licensing/non_commercial.html): personal experimentation and the applicable licence documents. This overview does not establish permission for a particular shared cloud/CI arrangement; the accepted agreement and deployment model still need review before SDK placement.
- [Official hackathon rules](https://qnx.devpost.com/rules): host-tool scope and genuine QNX evidence requirements.
