"""Small, read-only cloud checks; no package installation or process management."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener


def check_ports(http_port, modbus_port, mqtt_port):
    """Reject collisions before startup. Never terminate an existing listener."""
    ports = [("preview", "0.0.0.0", http_port),
             ("Modbus", "127.0.0.1", modbus_port),
             ("MQTT", "127.0.0.1", mqtt_port)]
    if len({p for _, _, p in ports}) != len(ports):
        raise ValueError("Preview, Modbus and MQTT need three different ports.")
    for name, host, port in ports:
        with socket.socket() as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind((host, port))
            except OSError as exc:
                raise ValueError(f"{name} port {port} is unavailable. If Everyware is already running, "
                                 "open its preview or stop that task first. No process was stopped.") from exc


def doctor(root: Path, source_sha256: str):
    """Inspect existing prerequisites and evidence without modifying the checkout."""
    checks = []
    def record(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    record("cloud_linux", platform.system() == "Linux", platform.system())
    record("python", sys.version_info >= (3, 10), platform.python_version())
    compiler = shutil.which(os.environ.get("CC", "cc"))
    record("host_c_compiler", compiler is not None, compiler or "C compiler missing")
    runtime = root / ".venv/bin/python"
    dependency_ok = False
    detail = "Cloud .venv is missing; run the setup task."
    if runtime.is_file():
        try:
            specs = [line.strip().split("==", 1) for line in (root / "requirements.txt").read_text().splitlines()
                     if line.strip() and not line.startswith("#")]
            code = ("import json,sys; from importlib.metadata import version; "
                    "import pyModbusTCP.client,paho.mqtt.client,amqtt.broker; "
                    "sys.exit(not all(version(n)==v for n,v in json.loads(sys.argv[1])))")
            result = subprocess.run([str(runtime), "-B", "-c", code, json.dumps(specs)],
                                    capture_output=True, text=True, timeout=10)
            dependency_ok = result.returncode == 0
            detail = "Pinned libraries import successfully" if dependency_ok else "Pinned libraries missing or unusable; run setup."
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            detail = "Runtime check failed: " + str(exc)
    record("isolated_protocol_libraries", dependency_ok, detail)

    binary = root / "build/host/conveyor-controller"
    current = False
    detail = "Current host build is missing; run setup."
    try:
        report = json.loads((root / "build/host/build-report.json").read_text())
        current = (report.get("build_succeeded") is True
                   and report.get("target") == "Linux host simulation"
                   and report.get("source_sha256") == source_sha256
                   and report.get("binary_sha256") == hashlib.sha256(binary.read_bytes()).hexdigest())
        detail = "Source and binary hashes match the successful host build" if current else "Host build is stale or does not match its report; run setup."
    except (OSError, ValueError, AttributeError):
        pass
    record("current_host_build", current, detail)
    return {"app": "everyware", "ready": all(c["ok"] for c in checks), "checks": checks,
            "workspace_free_mb": round(shutil.disk_usage(root).free / 1048576),
            "scope": "Host prerequisites only; services are not probed and QNX is not validated.",
            "next": "Run Everyware: Start preview" if all(c["ok"] for c in checks) else "Run Everyware: Set up cloud workspace"}


def check_preview(port=8000):
    """Read this app's health summary over loopback; never send control commands."""
    try:
        request = Request(f"http://127.0.0.1:{port}/api/health", headers={"Accept": "application/json"})
        # Local service checks must not be sent through a configured web proxy.
        with build_opener(ProxyHandler({})).open(request, timeout=3) as response:
            data = response.read(16385)
        if len(data) > 16384:
            raise ValueError("Health response is too large")
        result = json.loads(data)
        if not isinstance(result, dict) or result.get("app") != "everyware" or type(result.get("ready")) is not bool:
            raise ValueError("The port did not return an Everyware health summary")
        return result
    except (OSError, URLError, ValueError) as exc:
        return {"app": "everyware", "ready": False, "error": str(exc),
                "next": "Run Everyware: Start preview, then check again after MQTT connects."}
