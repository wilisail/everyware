# QNX remote build — one setup, then Run workflow

[Workbench](../README.md) · [QNX evidence checks](qnx-build-evidence.md) · [Demo capture checklist](submission/test-and-capture.md)

Verified 11 December 2026 (WIB): the owner completed secret setup and [workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) succeeded in 2 minutes 39 seconds. The official SDK installed, qcc cross-compiled the controller for QNX 8 x86-64 and all seven evidence checks passed. [Reviewed reports](evidence/qnx-2026-12-11/README.md). QNX OS execution remains untested. The setup below is retained for reproduction; it does not need repeating for this successful run.

## What this connection does

The browser workbench stays in Codespaces. A manually triggered GitHub Actions job gets an official QNX SDK on a separate Ubuntu 24.04 runner, cross-compiles our shared C controller, and runs the existing source/target/binary evidence checks. The HMI reads the latest public workflow status and links to its result.

This is a remote build service, rather than a hosted QNX runtime API. It removes the SDK setup from the Codespaces terminal; it does not remove the licensed SDK dependency or make unavailable vendor servers reachable automatically.

QNX documents an open-source GitHub Actions build approach: [official pipeline guide](https://qnx.software/en/blog/2026/setting-up-qnx-build-pipelines-in-open-source-repositories). Our job uses a fresh private runner directory rather than publishing or caching an SDK/licence archive.

## One-time setup in GitHub

Open [repository Actions secrets](https://github.com/wilisail/everyware/settings/secrets/actions).

Choose **New repository secret** for each of these three values:

| Secret name | Value |
| --- | --- |
| QNX_USER | Your myQNX sign-in email |
| QNX_PASSWORD | Your myQNX password |
| QNX_LICENSE_KEY | Your own SDP 8 non-commercial developer licence key from myQNX |

Use GitHub's secret fields for these values. They belong outside the public repository, browser code and chat. The job authenticates to QNX using the already accepted licence and Software Center terms. It uses your own account and key; it does not supply or share a licence.

Then open [QNX controller build](https://github.com/wilisail/everyware/actions/workflows/qnx-build.yml), click **Run workflow**, select **main**, and click the green **Run workflow** button. Only the repository owner running main is allowed by this workflow. The connector does not trigger builds on pushes or pull requests.

The GitHub connection used to prepare these files cannot set repository secrets or start this manual job. The owner completes that one-time secure setup and trigger.

## What happens after Run

1. Check out the exact requested source commit with a read-only repository token.
2. Check HTTPS connectivity to www.qnx.com and support7.qnx.com. An HTTP 301/403 means the host responded; it does not prove package authorization.
3. Sign in to QNX and download the pinned official Software Center installer. Verify its vendor-published byte count and MD5 before executing it.
4. Install Software Center privately, activate the specified licence and install the SDK with separate debug-symbol packages disabled.
5. Invoke the existing genuine qcc build, selected QNX target probe and guarded C source.
6. Run qnx-evidence against the resulting source/report/binary bytes. A failed install, compiler or verification step makes the job fail.
7. Retain only our controller binary and bounded, redacted setup/build/evidence JSON reports as the job artifact. No SDK, licence directory, account cookie or vendor installation log is uploaded.

During SDK commands, a waiting message and disk-free reading appear every 15 seconds. These are liveness notices, not a percentage or a guarantee of progress. The SDK install command stops after ten minutes; the whole workflow is capped at eighteen minutes. QNX-network failure remains a visible failure instead of an indefinitely quiet terminal.

## See the status in Everyware

Stop the preview before updating the Codespace checkout:

    cd /workspaces/everyware
    git pull --ff-only
    python3 tools/workbench.py serve

Open port **8000** and scroll to **QNX: remote controller build**.

- **Run / view QNX build** opens the workflow page.
- **Refresh build status** reads the latest public manual run on main.
- **Open last build result** opens the exact run and source commit.
- **Set up build access** opens this guide.

The panel reads status once on page load and when requested. It does not add remote requests to the conveyor's state polling loop. If the live lookup is denied (for example HTTP 403), times out or fails, the panel shows **Recorded QNX build: passed (11 Dec 2026)** and links to the genuinely reviewed run #1. It also keeps the live lookup failure visible. This historical result applies to source commit 4c02bcefa5c6; it is not a claim about the latest run, a changed checkout or QNX OS execution. A successful live lookup still shows its actual latest result, including failure, cancellation or an empty run list, without replacing it with the older success. The permanent **Reviewed QNX build record** link opens the retained reports. Browser code receives no account credentials.

**Remote workflow: succeeded** describes a successful live lookup for the displayed commit. **Recorded QNX build: passed** describes the reviewed historical run. Neither label asserts that a newer local checkout has been compiled or independently certifies the reports. Review the exact source/binary hashes before using a result as current evidence.

## What a successful run proves

It proves that this job's controller source cross-compiled with a real QNX-target compiler and passed our report/hash/architecture checks. The target binary is not executed by this workflow. The HMI, Modbus and MQTT demonstration remains the Linux host simulation; QNX OS execution remains separately unvalidated.

The job summary links the recorded source commit. Open the artifact named everyware-qnx followed by its run ID to obtain:

- remote-setup.json
- build-report.json
- evidence-check.json
- conveyor-controller, when the compile actually succeeded

Artifacts are retained for 60 days. For permanent submission evidence, review a successful run and retain its non-secret reports in the repository before the deadline. A temporary workflow artifact should not be the only proof.

The GitHub Actions runner uses the public repository's standard Ubuntu runner. Public-repository standard-runner compute is free; the small artifacts count toward the account's artifact-storage allowance. This does not use a paid external build API or a private SDK image registry. [GitHub billing documentation](https://docs.github.com/en/billing/concepts/product-billing/github-actions).

## If it fails

Read the failed step and remote-setup.json stage:

| Stage | Next useful action |
| --- | --- |
| configuration | Add the three exact repository-secret names; the job stopped before network requests. |
| connectivity | This runner also cannot reach a required QNX endpoint. Keep the failure result; the Codespaces terminal does not need another install attempt. |
| software-center-download | Check sign-in/download access or the fixed installer checksum. HTML/login responses are rejected as installers. |
| licence | Review the key's assignment/activation in myQNX. The helper does not deactivate other hosts or change your licence class. |
| sdk-install | Inspect the final QNX error and elapsed timeout; use the network/offline route only if still needed. |
| compile/evidence | Return the actual build/evidence result for source or toolchain diagnosis. No host-compiler fallback is treated as QNX. |

The first owner-triggered run passed and its reviewed records are retained in the repository. Run the workflow again when controller sources change; a past successful run applies to its recorded source, not arbitrary later changes.
