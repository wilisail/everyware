"""Cloud startup checks use real processes/listeners and never kill an unrelated service."""
import hashlib
import json
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from cloud import check_ports, check_preview, doctor


class CloudStartupTests(unittest.TestCase):
    def test_missing_workspace_check_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = doctor(root, "missing")
            self.assertFalse(report["ready"])
            self.assertEqual(list(root.iterdir()), [])
            self.assertIn("Set up", report["next"])

    def test_stale_source_or_tampered_binary_is_not_a_current_build(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".venv").symlink_to(ROOT / ".venv", target_is_directory=True)
            (root / "requirements.txt").write_bytes((ROOT / "requirements.txt").read_bytes())
            out = root / "build/host"
            out.mkdir(parents=True)
            binary = out / "conveyor-controller"
            binary.write_bytes((ROOT / "build/host/conveyor-controller").read_bytes())
            report = {"target": "Linux host simulation", "build_succeeded": True,
                      "source_sha256": "current", "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest()}
            (out / "build-report.json").write_text(json.dumps(report))
            self.assertTrue(doctor(root, "current")["ready"])
            self.assertFalse(doctor(root, "changed")["ready"])
            binary.write_bytes(binary.read_bytes() + b"changed")
            self.assertFalse(doctor(root, "current")["ready"])

    def test_port_collision_leaves_existing_listener_untouched(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            port = listener.getsockname()[1]
            others = [n for n in (8000, 1502, 1883) if n != port]
            with self.assertRaisesRegex(ValueError, "No process was stopped"):
                check_ports(port, *others[:2])
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                pass

    def test_duplicate_service_ports_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "three different ports"):
            check_ports(8000, 8000, 1883)

    def test_preview_check_duplicate_start_and_graceful_stop(self):
        # Reserve three distinct ports together, then release for the owned child.
        sockets = [socket.socket() for _ in range(3)]
        try:
            for sock in sockets:
                sock.bind(("127.0.0.1", 0))
            ports = [sock.getsockname()[1] for sock in sockets]
        finally:
            for sock in sockets:
                sock.close()
        command = [sys.executable, str(ROOT / "tools/workbench.py"), "serve",
                   "--port", str(ports[0]), "--modbus-port", str(ports[1]), "--mqtt-port", str(ports[2])]
        with tempfile.TemporaryFile(mode="w+") as log:
            process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=log)
            child_pids = []
            try:
                deadline = time.monotonic() + 12
                while time.monotonic() < deadline and process.poll() is None:
                    health = check_preview(ports[0])
                    if health["ready"]:
                        break
                    time.sleep(0.1)
                else:
                    log.seek(0)
                    self.fail("Preview did not become ready: " + log.read())
                children = Path(f"/proc/{process.pid}/task/{process.pid}/children")
                # Some cloud executors do not expose their process namespace in /proc.
                if children.exists():
                    child_pids = [int(pid) for pid in children.read_text().split()]
                    self.assertTrue(child_pids, "Native C child should be running")
                self.assertEqual(health["controller"]["state"], "STOPPED")
                self.assertFalse(health["qnx_runtime_validated"])

                check = subprocess.run([sys.executable, str(ROOT / "tools/workbench.py"), "check",
                                        "--port", str(ports[0])], capture_output=True, text=True, timeout=6)
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                duplicate = subprocess.run(command, capture_output=True, text=True, timeout=6)
                self.assertEqual(duplicate.returncode, 2)
                self.assertIn("No process was stopped", duplicate.stderr)
                self.assertTrue(check_preview(ports[0])["ready"])

                request = Request(f"http://127.0.0.1:{ports[0]}/api/command", method="POST",
                                  data=b'{"command":"jam"}', headers={"Content-Type": "application/json"})
                with urlopen(request, timeout=3) as response:
                    self.assertEqual(response.status, 200)
                health = check_preview(ports[0])
                self.assertTrue(health["ready"], health)
                self.assertEqual(health["controller"]["fault"], "JAM")
                self.assertEqual(health["controller"]["state"], "FAULT")
                # The check must not clear a machine fault or send Reset/Start.
                self.assertEqual(check_preview(ports[0])["controller"]["state"], "FAULT")

                process.send_signal(signal.SIGTERM)
                self.assertEqual(process.wait(timeout=8), 0)
                self.assertTrue(all(not Path(f"/proc/{pid}").exists() for pid in child_pids))
                check_ports(*ports)  # All three listeners were released by cleanup.
                self.assertFalse(check_preview(ports[0])["ready"])
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=8)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=3)


if __name__ == "__main__":
    unittest.main()
