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
    if target == "qnx":
        from qnx import build_qnx
        return build_qnx(ROOT, source_hash())
    out = ROOT / "build" / target
    out.mkdir(parents=True, exist_ok=True)
    compiler = shutil.which(os.environ.get("CC", "cc"))
    report = {
        "target": "Linux host simulation",
        "build_succeeded": False, "runtime_validated": False,
        "source_sha256": source_hash(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "compiler": compiler,
    }
    result_path = out / "build-report.json"
    if compiler is None:
        report.update(status="blocked", reason="A host C compiler is required in the cloud workspace.")
        result_path.write_text(json.dumps(report, indent=2) + "\n")
        return report
    binary = out / "conveyor-controller"
    command = [compiler]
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
    sub.add_parser("qnx-check", help="Inspect host/compiler/selected QNX target; no installation or target boot")
    sub.add_parser("qnx-evidence", help="Recheck current QNX report, source and artifact hashes without running it")
    sub.add_parser("setup", help="Prepare the isolated cloud libraries and build the host controller")
    sub.add_parser("doctor", help="Inspect existing cloud prerequisites without installing or starting anything")
    check_parser = sub.add_parser("check", help="Read the running preview's service health without sending commands")
    check_parser.add_argument("--port", type=cloud_port, default=8000)
    sub.add_parser("test", help="Build and run the cloud controller/protocol tests")
    replay_parser = sub.add_parser("replay", help="Run a bounded scenario using real cloud C/Modbus/MQTT")
    selection = replay_parser.add_mutually_exclusive_group()
    selection.add_argument("--scenario", choices=sorted(p.stem for p in (ROOT / "scenarios").glob("*.json")))
    selection.add_argument("--recipe", type=Path, help="Import a data-only recipe JSON file")
    replay_parser.add_argument("--report", type=Path, help="Report output; defaults to build/replay/<id>.json")
    verify_parser = sub.add_parser("replay-verify", help="Run captured input rows through the host C controller")
    verify_parser.add_argument("report", type=Path)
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
    from cloud import check_ports, check_preview, doctor
    if args.action == "qnx-check":
        from qnx import readiness
        result = readiness()
        out = ROOT / "build/qnx/readiness.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return 0 if result["ready_for_compile_attempt"] else 2
    if args.action == "qnx-evidence":
        from qnx import evidence
        result = evidence(ROOT, source_hash())
        print(json.dumps(result, indent=2))
        return 0 if result["qnx_build_current"] else 2
    if args.action == "doctor":
        report = doctor(ROOT, source_hash())
        print(json.dumps(report, indent=2))
        return 0 if report["ready"] else 2
    if args.action == "check":
        report = check_preview(args.port)
        print(json.dumps(report, indent=2))
        return 0 if report["ready"] else 2
    if args.action == "serve":
        try:
            check_ports(args.port, args.modbus_port, args.mqtt_port)
        except ValueError as exc:
            print("Preview startup blocked: " + str(exc), file=sys.stderr)
            return 2
    if args.action in ("setup", "serve", "test", "inspect", "watch", "replay", "replay-verify"):
        try:
            prepare_runtime()
        except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            print("Cloud runtime setup failed: " + str(exc), file=sys.stderr)
            print("Keep the error output and retry the setup task in the Codespace.", file=sys.stderr)
            return 2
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
    if args.action == "setup":
        result = doctor(ROOT, source_hash())
        print(json.dumps(result, indent=2))
        return 0 if result["ready"] else 2
    if args.action == "test":
        return subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                              cwd=ROOT).returncode
    if args.action in ("replay", "replay-verify"):
        sys.path.insert(0, str(ROOT))
        from app.replay import catalogue, run_recipe, validate_recipe, verify_core_report
        try:
            if args.action == "replay-verify":
                if args.report.stat().st_size > 1048576:
                    raise ValueError("Run report is too large")
                result = verify_core_report(Path(report["binary"]), json.loads(args.report.read_text()))
                print(json.dumps(result, indent=2))
                return 0 if result["passed"] else 2
            if args.recipe:
                if args.recipe.stat().st_size > 24576:
                    raise ValueError("Recipe file is too large")
                recipe = validate_recipe(json.loads(args.recipe.read_text()))
            else:
                recipe = catalogue()[args.scenario or "mixed-sort"]
            result = run_recipe(Path(report["binary"]), recipe)
            target = args.report or ROOT / "build/replay" / (recipe["id"] + ".json")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(result, indent=2) + "\n")
            csv_path = target.with_suffix(".inputs.csv")
            expected_path = target.with_suffix(".expected.jsonl")
            csv_path.write_text("\n".join(row["input_csv"] for row in result["core_trace"]) + "\n")
            expected_path.write_text("\n".join(json.dumps(row["expected"]) for row in result["core_trace"]) + "\n")
            print(json.dumps({"passed": result["passed"], "status": result["status"],
                              "checks": len(result["checks"]), "controller_rows": len(result["core_trace"]),
                              "report": str(target), "inputs_csv": str(csv_path), "expected_jsonl": str(expected_path),
                              "runtime": result["runtime"], "qnx_runtime_validated": False}, indent=2))
            return 0 if result["passed"] else 2
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, RecursionError) as exc:
            print("Replay failed: " + str(exc), file=sys.stderr)
            return 2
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


