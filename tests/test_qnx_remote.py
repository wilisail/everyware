"""Remote-build safety/contract checks; no real SDK or licence is used here."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qnx_ci_setup as setup

FAKE = {"QNX_USER": "developer@example.invalid", "QNX_PASSWORD": "private-test-password",
        "QNX_LICENSE_KEY": "AAAA-BBBB-CCCC-DDDD-EEEE"}


class SetupTests(unittest.TestCase):
    def test_missing_or_multiline_credentials_stop_before_network(self):
        with self.assertRaisesRegex(setup.SetupError, "Missing"):
            setup.credentials_from({})
        with self.assertRaisesRegex(setup.SetupError, "single line"):
            setup.credentials_from(dict(FAKE, QNX_PASSWORD="first\nsecond"))

    def test_options_are_private_and_removed_even_after_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = None
            with self.assertRaisesRegex(RuntimeError, "test interruption"):
                with setup.options_file(Path(directory), FAKE) as path:
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                    self.assertEqual(path.read_text().splitlines()[3], FAKE["QNX_PASSWORD"])
                    raise RuntimeError("test interruption")
            self.assertFalse(path.exists())

    def test_credentials_and_licence_patterns_are_redacted(self):
        raw = " ".join(FAKE.values()) + " developer_example_invalid ZZZZ-1111-2222-3333-4444"
        safe = setup.redacted(raw, FAKE)
        for value in FAKE.values():
            self.assertNotIn(value, safe)
        self.assertNotIn("developer_example_invalid", safe)
        self.assertNotIn("ZZZZ-1111-2222-3333-4444", safe)

    def test_homepage_403_is_reachability_not_download_authorization(self):
        with patch.object(setup, "build_opener") as factory:
            factory.return_value.open.side_effect = HTTPError("https://support7.qnx.com/", 403, "Forbidden", {}, None)
            result = setup.endpoint_status("support7.qnx.com")
        self.assertTrue(result["https_responded"])
        self.assertEqual(result["http_status"], 403)

    def test_connection_timeout_is_not_a_reachable_endpoint(self):
        with patch.object(setup, "build_opener") as factory:
            factory.return_value.open.side_effect = URLError("timed out")
            self.assertFalse(setup.endpoint_status("support7.qnx.com")["https_responded"])

    def test_installer_redirects_keep_tls_and_qnx_origin(self):
        handler = setup.QnxRedirects()
        request = Request(setup.INSTALLER_URL)
        for destination in ("http://support7.qnx.com/file", "https://qnx.com.evil.invalid/file"):
            with self.assertRaises(setup.SetupError):
                handler.redirect_request(request, None, 302, "Found", {}, destination)
        redirected = handler.redirect_request(request, None, 302, "Found", {},
                                               "https://support7.qnx.com/file")
        self.assertEqual(redirected.full_url, "https://support7.qnx.com/file")

    def test_invalid_installer_is_removed(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(setup, "build_opener") as factory:
            factory.return_value.open.side_effect = [io.BytesIO(b"account page"), io.BytesIO(b"not an installer")]
            with self.assertRaisesRegex(setup.SetupError, "mismatch"):
                setup.download_installer(Path(directory), FAKE)
            self.assertFalse((Path(directory) / "qnx-setup.run").exists())

    def test_network_failure_writes_honest_report_without_download(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(setup, "ROOT", Path(directory)), patch.dict(os.environ, dict(FAKE, GITHUB_ACTIONS="true"), clear=True):
                with patch.object(setup, "endpoint_status", return_value={"host": "support7.qnx.com", "https_responded": False, "error": "TimeoutError"}):
                    with patch.object(setup, "download_installer") as download, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(setup.main(), 2)
                        download.assert_not_called()
            result = json.loads((Path(directory) / "build/qnx/remote-setup.json").read_text())
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["stage"], "connectivity")
            self.assertFalse(result["qnx_build_validated"])
            self.assertFalse((Path(directory) / "build/qnx/remote-sdk-env.path").exists())
            for value in FAKE.values():
                self.assertNotIn(value, json.dumps(result))

    def test_not_a_local_installer_or_a_success_without_credentials(self):
        for environment in ({}, {"GITHUB_ACTIONS": "true"}):
            with self.subTest(environment=environment), tempfile.TemporaryDirectory() as directory:
                with patch.object(setup, "ROOT", Path(directory)), patch.dict(os.environ, environment, clear=True):
                    with patch.object(setup, "endpoint_status") as endpoint, contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(setup.main(), 2)
                        endpoint.assert_not_called()

    def test_synthetic_sdk_setup_only_marks_installation_not_a_verified_build(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calls = []
            def synthetic_command(command, **kwargs):
                calls.append(command)
                if "-installBaseline" in command:
                    sdk = Path(command[command.index("-destination") + 1])
                    sdk.mkdir(parents=True)
                    (sdk / "qnxsdp-env.sh").write_text("# synthetic test fixture; no compiler\n")
            def synthetic_download(private, credentials):
                target = private / "fixture.run"
                target.write_text("synthetic fixture; never executed")
                return target
            with patch.object(setup, "ROOT", root), patch.dict(os.environ, dict(FAKE, GITHUB_ACTIONS="true", RUNNER_TEMP=directory), clear=True):
                with patch.object(setup, "endpoint_status", return_value={"host": "test", "https_responded": True, "http_status": 403}):
                    with patch.object(setup, "download_installer", side_effect=synthetic_download):
                        with patch.object(setup, "run_command", side_effect=synthetic_command), contextlib.redirect_stdout(io.StringIO()):
                            self.assertEqual(setup.main(), 0)
            report = json.loads((root / "build/qnx/remote-setup.json").read_text())
            self.assertEqual(report["status"], "installed")
            self.assertFalse(report["qnx_build_validated"])
            self.assertFalse(report["qnx_runtime_validated"])
            self.assertTrue(Path((root / "build/qnx/remote-sdk-env.path").read_text().strip()).is_file())
            for value in FAKE.values():
                self.assertNotIn(value, json.dumps(calls))
                self.assertNotIn(value, json.dumps(report))
            self.assertEqual(list(root.rglob("*.opts")), [])

    def test_process_output_masks_secret_across_read_chunks(self):
        for password in (FAKE["QNX_PASSWORD"], "é-private-unicode-password"):
            credentials = dict(FAKE, QNX_PASSWORD=password)
            code = "import sys;sys.stdout.write('x'*4095+" + repr(password) + "+'\\n');sys.stdout.flush()"
            output = io.StringIO()
            with self.subTest(password_kind="unicode" if password.startswith("é") else "ascii"):
                with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(output):
                    setup.run_command([sys.executable, "-c", code], stage="Test fixture", credentials=credentials,
                                      timeout=5, cwd=directory)
                self.assertNotIn(password, output.getvalue())
                self.assertIn("[redacted]", output.getvalue())

    @unittest.skipUnless(sys.platform.startswith("linux"), "Process-group timeout check runs on Linux")
    def test_hung_command_and_its_child_are_stopped(self):
        for parent_exits in (False, True):
            with self.subTest(parent_exits=parent_exits), tempfile.TemporaryDirectory() as directory:
                pidfile = Path(directory) / "child.pid"
                code = ("import subprocess,sys,time,pathlib;"
                        "child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)']);"
                        "pathlib.Path(" + repr(str(pidfile)) + ").write_text(str(child.pid));"
                        "print('waiting',flush=True);" + ("sys.exit(0)" if parent_exits else "time.sleep(20)"))
                with contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaisesRegex(setup.SetupError, "exceeded"):
                        setup.run_command([sys.executable, "-c", code], stage="Hung test fixture",
                                          credentials=FAKE, timeout=0.2, cwd=directory)
                child = int(pidfile.read_text())
                state = Path("/proc") / str(child) / "stat"
                deadline = time.monotonic() + 2
                while state.exists():
                    try:
                        status = state.read_text().split()[2]
                    except FileNotFoundError:
                        break
                    if status == "Z":
                        break
                    self.assertLess(time.monotonic(), deadline, "Timed-out grandchild must not remain running")
                    time.sleep(0.02)  # Signal delivery and process teardown are asynchronous.


class RemoteInterfaceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is used only for browser-status unit checks")
    def test_browser_uses_latest_job_and_never_turns_missing_or_failed_runs_green(self):
        javascript = r"""
const assert = require("node:assert/strict");
const api = require("./web/qnx-remote.js");
const run = {id: 12, head_sha: "a".repeat(40), head_branch: "main",
  event: "workflow_dispatch", path: ".github/workflows/qnx-build.yml",
  status: "completed", conclusion: "success", html_url: "javascript:untrusted"};
assert.match(api.describeRun({workflow_runs: []}).label, /not run/);
assert.throws(() => api.describeRun({}), /Unexpected/);
assert.equal(api.describeRun({workflow_runs: [run]}).url,
  "https://github.com/wilisail/everyware/actions/runs/12");
for (const failure of ["failure", "cancelled", "timed_out", "skipped", "neutral", null]) {
  const value = api.describeRun({workflow_runs: [{...run, conclusion: failure}, run]});
  assert.doesNotMatch(value.label, /succeeded/);
}
for (const status of ["queued", "in_progress", "waiting"]) {
  assert.doesNotMatch(api.describeRun({workflow_runs: [{...run, status}]}).label, /succeeded/);
}
for (const changed of [{head_branch: "other"}, {event: "pull_request"},
  {path: "other.yml"}, {id: "unsafe"}, {head_sha: "<script>"}]) {
  assert.throws(() => api.describeRun({workflow_runs: [{...run, ...changed}]}));
}
assert.match(api.describeRun({workflow_runs: [run]}).detail, /Source commit aaaaaaaaaaaa/);
assert.match(api.describeRun({workflow_runs: [run]}).detail, /execution is not validated/);
"""
        result = subprocess.run(["node", "-e", javascript], cwd=ROOT, capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_browser_asset_is_served_without_touching_controller(self):
        from app.server import make_handler
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(object()))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen("http://127.0.0.1:" + str(server.server_port) + "/qnx-remote.js", timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("javascript", response.headers["Content-Type"])
                self.assertEqual(response.read(), (ROOT / "web/qnx-remote.js").read_bytes())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    @unittest.skipUnless(shutil.which("node"), "Node checks the actual browser error path")
    def test_live_lookup_errors_use_labelled_history_without_masking_a_known_failure(self):
        javascript = r"""
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const code = fs.readFileSync("./web/qnx-remote.js", "utf8");
const run = {id: 12, head_sha: "a".repeat(40), head_branch: "main",
  event: "workflow_dispatch", path: ".github/workflows/qnx-build.yml",
  status: "completed", conclusion: "failure"};
const live = value => ({ok: true, json: async () => ({workflow_runs: value})});
const denied = {ok: false, status: 403, json: async () => ({message: "API rate limit exceeded"})};

async function open(responses) {
  const controls = Object.fromEntries(["qnxRemoteRefresh", "qnxRemoteStatus",
    "qnxRemoteDetail", "qnxRemoteResult"].map(id => [id,
      {disabled: false, hidden: true, textContent: "", handlers: {},
       addEventListener(event, fn) {this.handlers[event] = fn;}}]));
  let calls = 0;
  const context = {document: {getElementById: id => controls[id]},
    AbortController, setTimeout, clearTimeout,
    fetch: async () => {
      calls++;
      const value = responses.shift();
      if (value instanceof Error) throw value;
      return value;
    }};
  vm.runInNewContext(code, context);
  for (let n = 0; n < 20 && controls.qnxRemoteRefresh.disabled; n++) {
    await new Promise(resolve => setImmediate(resolve));
  }
  assert.equal(controls.qnxRemoteRefresh.disabled, false);
  return {controls, calls: () => calls};
}

(async () => {
  const aborted = new Error("cancelled lookup"); aborted.name = "AbortError";
  const nonJson = {ok: false, status: 403, json: async () => {throw new SyntaxError("HTML denial");}};
  for (const failure of [denied, nonJson, new TypeError("Failed to fetch"), aborted]) {
    const state = await open([failure]);
    assert.match(state.controls.qnxRemoteStatus.textContent, /^Recorded QNX build: passed/);
    assert.match(state.controls.qnxRemoteDetail.textContent, /Live lookup unavailable/);
    assert.match(state.controls.qnxRemoteDetail.textContent, /4c02bcefa5c6/);
    assert.match(state.controls.qnxRemoteDetail.textContent, /latest workflow status.*not established/);
    assert.equal(state.controls.qnxRemoteResult.href,
      "https://github.com/wilisail/everyware/actions/runs/48762054325");
    assert.equal(state.calls(), 1);  // No automatic retry loop after a denied request.
  }
  const retry = await open([denied, live([run])]);
  assert.match(retry.controls.qnxRemoteDetail.textContent, /API rate limit exceeded/);
  await retry.controls.qnxRemoteRefresh.handlers.click();
  assert.equal(retry.controls.qnxRemoteStatus.textContent, "Remote workflow: failure");
  assert.doesNotMatch(retry.controls.qnxRemoteStatus.textContent, /Recorded|passed|succeeded/);
  assert.equal(retry.controls.qnxRemoteResult.href,
    "https://github.com/wilisail/everyware/actions/runs/12");
  assert.equal(retry.calls(), 2);
  const empty = await open([live([])]);
  assert.equal(empty.controls.qnxRemoteStatus.textContent, "Remote build: not run");
  const success = await open([live([{...run, conclusion: "success"}])]);
  assert.equal(success.controls.qnxRemoteStatus.textContent, "Remote workflow: succeeded");
})().catch(error => {console.error(error); process.exitCode = 1;});
"""
        result = subprocess.run(["node", "-e", javascript], cwd=ROOT,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)


    def test_workflow_is_manual_owner_only_and_exports_only_project_outputs(self):
        import yaml
        value = yaml.load((ROOT / ".github/workflows/qnx-build.yml").read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(set(value["on"]), {"workflow_dispatch"})
        self.assertEqual(value["permissions"], {"contents": "read"})
        job = value["jobs"]["qnx"]
        self.assertIn("github.actor == github.repository_owner", job["if"])
        self.assertIn("refs/heads/main", job["if"])
        self.assertEqual(job["runs-on"], "ubuntu-24.04")
        self.assertLessEqual(int(job["timeout-minutes"]), 20)
        steps = job["steps"]
        evidence = next(step for step in steps if step["name"].startswith("Verify"))
        self.assertIn("qnx-evidence", evidence["run"])
        self.assertNotIn("|| true", evidence["run"])
        upload = next(step for step in steps if "upload-artifact@" in step.get("uses", ""))
        exported = upload["with"]["path"].splitlines()
        self.assertEqual(set(exported), {"build/qnx/remote-setup.json", "build/qnx/build-report.json",
                                        "build/qnx/evidence-check.json", "build/qnx/conveyor-controller"})
        self.assertFalse(any("cache@" in step.get("uses", "") for step in steps))


if __name__ == "__main__":
    unittest.main()
