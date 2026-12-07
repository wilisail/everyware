#!/usr/bin/env python3
"""Cloud Linux starter. QNX compiler use is explicit and never simulated as success."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [ROOT / "src/controller.c", ROOT / "src/runner.c"]
SOURCE_FILES = [ROOT / "src/controller.h", *SOURCES]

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
        "modbus": "not connected — later integration",
        "mqtt": "not connected — later integration",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    compile_parser = sub.add_parser("build")
    compile_parser.add_argument("--target", choices=["host", "qnx"], default="host")
    sub.add_parser("status")
    serve_parser = sub.add_parser("serve")
    serve_parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.action == "status":
        print(json.dumps(target_status(), indent=2))
        return 0
    report = build(args.target if args.action == "build" else "host")
    if args.action == "build":
        print(json.dumps(report, indent=2))
        return 0 if report["build_succeeded"] else 2
    if not report["build_succeeded"]:
        print(json.dumps(report, indent=2))
        return 2
    sys.path.insert(0, str(ROOT))
    from app.server import serve
    serve(Path(report["binary"]), args.port)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

