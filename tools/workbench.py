#!/usr/bin/env python3
"""Cloud Linux starter. QNX compiler use is explicit and never simulated as success."""
from __future__ import annotations
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [ROOT / "src/controller.c", ROOT / "src/runner.c"]
SOURCE_FILES = [ROOT / "src/controller.h", *SOURCES]

def prepare_runtime():
    """Keep the pinned protocol dependencies isolated in the cloud checkout."""
    specs = [line.strip().split("==", 1) for line in (ROOT / "requirements.txt").read_text().splitlines()
             if line.strip() and not line.startswith("#")]
    env = ROOT / ".venv"
    runtime = env / "bin/python"
    if Path(sys.prefix).resolve() == env.resolve():
        try:
            if all(importlib.metadata.version(name) == version for name, version in specs):
                return
        except importlib.metadata.PackageNotFoundError:
            pass
    if not runtime.is_file():
        print("Preparing the isolated cloud Python runtime…", flush=True)
        venv.EnvBuilder(with_pip=True).create(env)
    check_code = ("import json,sys; from importlib.metadata import version; "
                  "sys.exit(not all(version(name)==wanted for name,wanted in json.loads(sys.argv[1])))")
    check = subprocess.run([str(runtime), "-c", check_code, json.dumps(specs)],
                           capture_output=True, text=True, timeout=10)
    if check.returncode:
        print("Installing the pinned Modbus/MQTT libraries in cloud .venv…", flush=True)
        subprocess.run([str(runtime), "-m", "pip", "install", "--disable-pip-version-check",
                        "-r", str(ROOT / "requirements.txt")], check=True, timeout=120)
    os.execv(str(runtime), [str(runtime), str(Path(__file__).resolve()), *sys.argv[1:]])

def cloud_port(value):
    port = int(value)
    if not 1024 <= port <= 65535:
        raise argparse.ArgumentTypeError("Choose an unprivileged port from 1024 to 65535")
    return port

def source_hash():
    digest = hashlib.sha256()
    for path in SOURCE_FILES:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()

def build(target="host"):
    out = ROOT / "build" / target
    out.mkdir(parents=True, exist_ok=True)
    compiler = shutil.which("qcc" if target == "qnx" else os.environ.get("CC", "cc"))
    report = {
        "target": "QNX 8.0 x86_64" if target == "qnx" else "Linux host simulation",
        "build_succeeded": False, "runtime_validated": False,
        "source_sha256": source_hash(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "compiler": compiler,
    }
    result_path = out / "build-report.json"
    if compiler is None:
        report.update(status="blocked", reason=(
            "Licensed QNX SDP qcc is unavailable. No QNX build or runtime is claimed."
            if target == "qnx" else "A host C compiler is required in the cloud workspace."))
        result_path.write_text(json.dumps(report, indent=2) + "\n")
        return report
    binary = out / "conveyor-controller"
    command = [compiler]
    if target == "qnx":
        command.append("-V" + os.environ.get("QNX_VARIANT", "gcc_ntox86_64"))
    command += ["-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                "-I", str(ROOT / "src"), *map(str, SOURCES), "-o", str(binary)]
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=60)
        report.update(command=command, exit_code=result.returncode,
                      output=(result.stdout + result.stderr)[-12000:])
        report["build_succeeded"] = result.returncode == 0 and binary.is_file()
        report["status"] = "built" if report["build_succeeded"] else "failed"
        if report["build_succeeded"]:
            report.update(binary=str(binary), binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
    except (OSError, subprocess.TimeoutExpired) as exc:
        report.update(status="failed", reason=str(exc))
    result_path.write_text(json.dumps(report, indent=2) + "\n")
    return report

def target_status():
    return {
        "active_target": "Linux host simulation",
        "qnx": {"compiler_available": bool(shutil.which("qcc")), "runtime_validated": False,
                "status": "not validated"},
        "modbus": {"implementation": "loopback client/server available",
                   "endpoint": "127.0.0.1:1502", "connection": "not probed; use inspect"},
        "mqtt": {"implementation": "loopback broker/publisher/subscriber available",
                 "endpoint": "127.0.0.1:1883", "connection": "not probed; use watch"},
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    compile_parser = sub.add_parser("build")
    compile_parser.add_argument("--target", choices=["host", "qnx"], default="host")
    sub.add_parser("status")
    sub.add_parser("test", help="Build and run the cloud controller/protocol tests")
    inspect_parser = sub.add_parser("inspect", help="Read the running Modbus device without writing")
    inspect_parser.add_argument("--modbus-port", type=cloud_port, default=1502)
    watch_parser = sub.add_parser("watch", help="Subscribe to the running MQTT broker without writing")
    watch_parser.add_argument("--mqtt-port", type=cloud_port, default=1883)
    watch_parser.add_argument("--seconds", type=int, choices=range(1, 31), default=3, metavar="1..30")
    serve_parser = sub.add_parser("serve")
    serve_parser.add_argument("--port", type=cloud_port, default=8000)
    serve_parser.add_argument("--modbus-port", type=cloud_port, default=1502)
    serve_parser.add_argument("--mqtt-port", type=cloud_port, default=1883)
    args = parser.parse_args()
    if args.action in ("serve", "test", "inspect", "watch"):
        prepare_runtime()
    if args.action == "status":
        print(json.dumps(target_status(), indent=2))
        return 0
    if args.action == "inspect":
        sys.path.insert(0, str(ROOT))
        from app.modbus_io import inspect_device
        result = inspect_device(args.modbus_port)
        print(json.dumps(result, indent=2))
        return 0 if result["connected"] else 2
    if args.action == "watch":
        sys.path.insert(0, str(ROOT))
        from app.mqtt_io import watch_device
        result = watch_device(args.mqtt_port, args.seconds)
        print(json.dumps(result, indent=2))
        return 0 if result["connected"] else 2
    report = build(args.target if args.action == "build" else "host")
    if args.action == "build":
        print(json.dumps(report, indent=2))
        return 0 if report["build_succeeded"] else 2
    if not report["build_succeeded"]:
        print(json.dumps(report, indent=2))
        return 2
    if args.action == "test":
        return subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                              cwd=ROOT).returncode
    sys.path.insert(0, str(ROOT))
    from app.server import serve
    try:
        serve(Path(report["binary"]), args.port, args.modbus_port, args.mqtt_port)
    except (OSError, RuntimeError) as exc:
        print("Preview startup failed: " + str(exc), file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())


