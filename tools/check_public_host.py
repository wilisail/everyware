#!/usr/bin/env python3
"""Exercise an owned workbench's HTTP interface, real C worker and local protocols."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--report", type=Path, default=ROOT / "build/public-host-check.json")
    args = parser.parse_args()
    parsed = urlsplit(args.base)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
        parser.error("Use an HTTP(S) workbench URL without credentials")
    base = args.base.rstrip("/")
    report = {"schema": 1, "checked_at": datetime.now(timezone.utc).isoformat(),
              "base": base, "passed": False, "scenarios": [],
              "scope": "HTTP/C/Modbus/MQTT host exercise; not QNX execution."}
    def call(path, body=None):
        data = None if body is None else json.dumps(body).encode()
        headers = {} if body is None else {"Content-Type": "application/json"}
        with urlopen(Request(base + path, data=data, headers=headers), timeout=5) as response:
            return json.load(response)
    try:
        deadline = time.monotonic() + 80
        while True:
            try:
                if call("/api/health").get("ready"):
                    break
            except (OSError, ValueError, URLError):
                pass
            if time.monotonic() >= deadline:
                raise RuntimeError("Host did not become ready within 80 seconds")
            time.sleep(0.5)
        print("Host services ready; exercising the real HTTP lesson interface.", flush=True)
        catalogue = call("/api/scenarios")["scenarios"]
        names = {item["id"] for item in catalogue}
        for name in ("mixed-sort", "mqtt-loss", "modbus-loss"):
            if name not in names:
                raise RuntimeError("Missing scenario: " + name)
            call("/api/replay", {"action": "load", "scenario_id": name})
            call("/api/replay", {"action": "play", "review_checks": False})
            deadline = time.monotonic() + 65
            notice = time.monotonic() + 10
            while True:
                state = call("/api/state")
                trial = state["replay"]
                if trial["mode"] in ("completed", "failed", "interrupted"):
                    break
                if time.monotonic() >= deadline:
                    raise RuntimeError(name + " did not finish within 65 seconds")
                if time.monotonic() >= notice:
                    print(name + ": waiting for observed checkpoints", flush=True)
                    notice = time.monotonic() + 10
                time.sleep(0.2)
            checks = trial.get("checks", [])
            passed = trial["mode"] == "completed" and bool(checks) and all(c["passed"] for c in checks)
            report["scenarios"].append({"id": name, "mode": trial["mode"],
                                         "passed": passed, "checks": checks})
            if not passed:
                raise RuntimeError(name + " failed: " + json.dumps(trial))
            print(name + ": all observed checkpoints passed", flush=True)
        report["passed"] = True
        return 0
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        report["error"] = str(exc)
        print("Public-host check failed: " + str(exc), flush=True)
        return 2
    finally:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n")

if __name__ == "__main__":
    raise SystemExit(main())
