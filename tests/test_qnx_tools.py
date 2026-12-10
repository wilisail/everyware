"""Adapter tests. Synthetic compiler/ELF fixtures are NOT QNX build evidence."""
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qnx


def fixture_readiness():
    return {"compiler": "/test-fixture/qcc", "variant": "gcc_ntox86_64", "ready_for_compile_attempt": True,
            "qnx_version_macro": 800, "status": "probe passed", "reason": "Synthetic adapter test fixture"}


def elf_fixture(machine=62):
    header = bytearray(64)
    header[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<HH", header, 16, 3, machine)
    return bytes(header)


def emit_fixture(command, **_):
    Path(command[command.index("-o") + 1]).write_bytes(elf_fixture())
    return {"command": command, "exit_code": 0, "output": "Synthetic adapter fixture, not a real QNX compile"}


class QnxToolTests(unittest.TestCase):
    def test_missing_compiler_is_blocked_without_dumping_secrets(self):
        with patch.object(qnx, "find_compiler", return_value=None), patch.dict(os.environ, {"QNX_LICENSE_KEY": "private-fixture-value"}):
            report = qnx.readiness("gcc_ntox86_64")
        self.assertFalse(report["ready_for_compile_attempt"])
        self.assertFalse(report["runtime_validated"])
        self.assertNotIn("private-fixture-value", json.dumps(report))

    def test_invalid_variant_is_not_silently_replaced(self):
        with patch.object(qnx, "find_compiler", return_value="/not-used/qcc"), patch.object(qnx, "capture") as invoke:
            report = qnx.readiness("gcc_nto_unsupported")
        self.assertEqual(report["status"], "blocked")
        invoke.assert_not_called()

    def test_linux_compiler_renamed_qcc_fails_actual_target_probe(self):
        with tempfile.TemporaryDirectory() as directory:
            wrapper = Path(directory) / "qcc"
            cc = shutil.which("cc")
            wrapper.write_text(f"#!{sys.executable}\nimport os,sys\na=[v for v in sys.argv[1:] if not v.startswith('-V')]\nos.execv({cc!r}, [{cc!r}, *a])\n")
            wrapper.chmod(0o755)
            with patch.object(qnx, "find_compiler", return_value=str(wrapper)):
                report = qnx.readiness("gcc_ntox86_64")
            self.assertFalse(report["ready_for_compile_attempt"])
            self.assertNotEqual(report["target_probe"]["exit_code"], 0)
            self.assertIn("genuine QNX 8", report["target_probe"]["output"])

    def test_qnx_build_guard_rejects_actual_host_compile(self):
        with tempfile.TemporaryDirectory() as directory:
            process = subprocess.run([shutil.which("cc"), "-DEVERYWARE_QNX_BUILD=1", "-std=c11", "-I", str(ROOT / "src"),
                                      "-c", str(ROOT / "src/controller.c"), "-o", str(Path(directory) / "controller.o")],
                                     capture_output=True, text=True, timeout=10)
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("QNX 8 target compiler", process.stderr)

    def test_qnx7_or_failed_version_probe_is_rejected(self):
        for macro, version_exit in ((710, 0), (800, 1)):
            def probe(command, **_):
                return {"command": command, "exit_code": version_exit if "--version" in command else 0,
                        "output": f"EVERYWARE_QNX_VERSION {macro}\n"}
            with self.subTest(macro=macro, version_exit=version_exit), patch.object(qnx, "find_compiler", return_value="/test/qcc"), patch.object(qnx, "capture", side_effect=probe):
                self.assertFalse(qnx.readiness("gcc_ntox86_64")["ready_for_compile_attempt"])

    def test_synthetic_artifact_evidence_detects_source_and_binary_changes(self):
        # This positive branch uses explicit test doubles, exclusively inside a temporary directory.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(qnx, "readiness", return_value=fixture_readiness()), patch.object(qnx, "capture", side_effect=emit_fixture):
                report = qnx.build_qnx(root, "fixture-source")
            self.assertTrue(report["build_succeeded"])
            self.assertFalse(report["runtime_validated"])
            self.assertIn("not a real QNX", report["output"])
            self.assertTrue(qnx.evidence(root, "fixture-source")["qnx_build_current"])
            self.assertFalse(qnx.evidence(root, "changed-source")["qnx_build_current"])
            with (root / "build/qnx/conveyor-controller").open("ab") as stream:
                stream.write(b"modified")
            self.assertFalse(qnx.evidence(root, "fixture-source")["qnx_build_current"])

    def test_failed_no_output_or_wrong_architecture_cannot_reuse_old_binary(self):
        for case in ("licence-failure", "no-output", "wrong-architecture"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                out = root / "build/qnx"
                out.mkdir(parents=True)
                old = out / "conveyor-controller"
                old.write_bytes(b"old artifact must not become new success")
                def attempt(command, **_):
                    if case == "wrong-architecture":
                        Path(command[command.index("-o") + 1]).write_bytes(elf_fixture(183))
                    return {"command": command, "exit_code": 2 if case == "licence-failure" else 0,
                            "output": "Synthetic failure fixture"}
                with patch.object(qnx, "readiness", return_value=fixture_readiness()), patch.object(qnx, "capture", side_effect=attempt):
                    report = qnx.build_qnx(root, "fixture-source")
                self.assertFalse(report["build_succeeded"])
                self.assertFalse(qnx.evidence(root, "fixture-source")["qnx_build_current"])
                self.assertEqual(old.read_bytes(), b"old artifact must not become new success")

    def test_sdk_environment_path_with_spaces_and_metacharacters_is_literal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "tools"
            tools.mkdir()
            for name in ("qnx-env.sh", "workbench.py", "qnx.py", "cloud.py"):
                shutil.copy2(ROOT / "tools" / name, tools / name)
            script = root / "SDK env; literal.sh"
            script.write_text("export QNX_VARIANT='fixture-only-invalid-target'\n")
            result = subprocess.run(["bash", str(tools / "qnx-env.sh"), str(script), "qnx-check"],
                                    cwd=root, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["variant"], "fixture-only-invalid-target")
            self.assertEqual(report["status"], "blocked")

    def test_compiler_query_timeout_and_secret_echo_are_bounded(self):
        timeout = qnx.capture([sys.executable, "-c", "import time; time.sleep(1)"], timeout=0.05)
        self.assertIsNone(timeout["exit_code"])
        with patch.dict(os.environ, {"QNX_LICENSE_KEY": "private-fixture-value"}):
            output = qnx.capture([sys.executable, "-c", "print('private-fixture-value')"])
        self.assertEqual(output["output"].strip(), "[redacted]")


if __name__ == "__main__":
    unittest.main()
