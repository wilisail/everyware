"""Bounded data-only lessons and native C input/output replay. No target OS is faked."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import threading
import time
import uuid

from app.server import Conveyor, NativeController
from app.supervision import CATALOG

ROOT = Path(__file__).resolve().parents[1]
MAX_RECIPE_BYTES = 24576
COMMANDS = {"add_plastic", "add_other", "start", "stop", "reset", "jam", "clear_jam",
            "disconnect", "reconnect", "hold_sensor", "release_sensor", "mqtt_disconnect", "mqtt_reconnect"}
KINDS = {"command", "advance_ms", "check", "wait_for", "acknowledge"}
FOCUS = {"plc", "modbus", "mqtt", "hmi"}
FIELDS = {
    "controller.state": str, "controller.fault": str,
    "controller.inputs.photoeye": bool, "controller.inputs.item_kind": int,
    "controller.belt": bool, "controller.gate_plastic": bool,
    "actuators.belt": bool, "actuators.gate_plastic": bool,
    "plastic": int, "other": int, "queued": int, "item.present": bool,
    "modbus.connected": bool, "mqtt.connected": bool, "mqtt.stale": bool,
    "mqtt.plastic": (int, type(None)), "mqtt.other": (int, type(None)),
    "last_arrival.route": (str, type(None)), "last_arrival.matches_label": (bool, type(None)),
    "can_start": bool, "can_reset": bool,
}
for code in CATALOG:
    FIELDS[f"alarm.{code}.active"] = bool
    FIELDS[f"alarm.{code}.acknowledged"] = bool


def core_hash():
    digest = hashlib.sha256()
    for name in ("controller.h", "controller.c", "runner.c"):
        digest.update(name.encode())
        digest.update((ROOT / "src" / name).read_bytes())
    return digest.hexdigest()


def validate_recipe(recipe):
    try:
        size = len(json.dumps(recipe, ensure_ascii=False, allow_nan=False).encode())
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError("Recipe must be ordinary finite JSON data") from exc
    if size > MAX_RECIPE_BYTES or not isinstance(recipe, dict):
        raise ValueError("Recipe must be an object of at most 24 KiB")
    if set(recipe) != {"schema", "id", "title", "description", "steps"} or type(recipe["schema"]) is not int or recipe["schema"] != 1:
        raise ValueError("Use schema 1 with id, title, description and steps")
    if not isinstance(recipe["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", recipe["id"]):
        raise ValueError("Recipe id must be a short lowercase name, without paths")
    for name, maximum in (("title", 100), ("description", 400)):
        if not isinstance(recipe[name], str) or not 1 <= len(recipe[name]) <= maximum:
            raise ValueError(f"Invalid {name} length")
    steps = recipe["steps"]
    if not isinstance(steps, list) or not 1 <= len(steps) <= 40:
        raise ValueError("Use 1 to 40 steps")
    budget, assertions, waits = 2, 0, 0
    for step in steps:
        if not isinstance(step, dict) or len(set(step) & KINDS) != 1:
            raise ValueError("Each step needs exactly one supported action")
        kind = next(iter(set(step) & KINDS))
        if set(step) - {kind, "focus", "note", "timeout_s"} or not isinstance(step.get("focus"), str) or step["focus"] not in FOCUS:
            raise ValueError("Unknown step key or focus; use plc/modbus/mqtt/hmi")
        if not isinstance(step.get("note"), str) or not 1 <= len(step["note"]) <= 400:
            raise ValueError("Give each step a short learning note")
        if "timeout_s" in step and kind != "wait_for":
            raise ValueError("timeout_s belongs only to wait_for")
        value = step[kind]
        if kind == "command":
            if not isinstance(value, str) or value not in COMMANDS:
                raise ValueError("Unsupported command; recipes cannot execute code or shell commands")
            budget += 2
        elif kind == "acknowledge":
            if not isinstance(value, str) or value not in CATALOG:
                raise ValueError("Unknown alarm code")
        elif kind == "advance_ms":
            if type(value) is not int or not 100 <= value <= 30000 or value % 100:
                raise ValueError("advance_ms must be 100..30000 in 100 ms increments")
            budget += value // 100
        else:
            assertions += 1
            if not isinstance(value, dict) or not 1 <= len(value) <= 8:
                raise ValueError("Use 1..8 approved observations in a check/wait")
            for path, expected in value.items():
                allowed = FIELDS.get(path)
                types = allowed if isinstance(allowed, tuple) else (allowed,)
                if allowed is None or type(expected) not in types:
                    raise ValueError("Unknown observation or wrong value type: " + str(path))
                if isinstance(expected, str) and len(expected) > 80:
                    raise ValueError("Observation text is too long")
                if type(expected) is int and not 0 <= expected <= 1000000:
                    raise ValueError("Observation integer is out of range")
            if kind == "wait_for":
                timeout = step.get("timeout_s", 5)
                if type(timeout) is not int or not 1 <= timeout <= 8:
                    raise ValueError("wait_for timeout_s must be 1..8")
                waits += 1
                budget += timeout * 10
    if not assertions or waits > 2 or budget > 450:
        raise ValueError("Recipe needs a check and must fit the bounded replay budget (450 scans, at most two waits)")
    return deepcopy(recipe)


def catalogue():
    return {p.stem: validate_recipe(json.loads(p.read_text())) for p in sorted((ROOT / "scenarios").glob("*.json"))}


def observations(model):
    data = model.snapshot()
    view, mqtt_data = data["supervision"], data["mqtt_io"]
    status = (mqtt_data.get("last_status") or {}).get("payload", {})
    values = {"controller.state": data["controller"]["state"], "controller.fault": data["controller"]["fault"],
              "controller.inputs.photoeye": data["controller"]["inputs"]["photoeye"],
              "controller.inputs.item_kind": data["controller"]["inputs"]["item_kind"],
              "controller.belt": data["controller"]["belt"], "controller.gate_plastic": data["controller"]["gate_plastic"],
              "actuators.belt": data["actuators"]["belt"], "actuators.gate_plastic": data["actuators"]["gate_plastic"],
              "plastic": data["plastic"], "other": data["other"], "queued": data["queued"], "item.present": data["item"] is not None,
              "modbus.connected": data["modbus_io"]["connected"], "mqtt.connected": mqtt_data["connected"],
              "mqtt.stale": mqtt_data.get("stale", True), "mqtt.plastic": status.get("counts", {}).get("plastic"),
              "mqtt.other": status.get("counts", {}).get("other"), "last_arrival.route": (view["last_sorted"] or {}).get("route"),
              "last_arrival.matches_label": (view["last_sorted"] or {}).get("matches_label"),
              "can_start": view["can_start"], "can_reset": view["can_reset"]}
    for code in CATALOG:
        alarm = next((a for a in view["alarms"]["active"] if a["code"] == code), None)
        values[f"alarm.{code}.active"] = alarm is not None
        values[f"alarm.{code}.acknowledged"] = bool(alarm and alarm["acknowledged"])
    return values


class ScenarioRun:
    def __init__(self, recipe):
        self.recipe = validate_recipe(recipe)
        self.run_id = uuid.uuid4().hex[:12]
        self.mode = "ready"
        self.index = self.remaining = 0
        self.review_checks = True
        self.wait_started = None
        self.wait_poll_at = 0
        self.checks = []
        self.note = "Loaded a fresh virtual run. Play or Next step to begin."
        self.final_report = None

    def start(self, stepping=False, review_checks=True):
        if self.mode not in ("ready", "paused"):
            raise ValueError("Load/restart a lesson before playing it")
        self.mode = "stepping" if stepping else "running"
        self.review_checks = review_checks
        self.wait_started = None  # Time spent paused must not consume a network wait.
        self.wait_poll_at = 0

    def pause(self):
        if self.mode in ("running", "stepping"):
            self.mode = "paused"
            self.note = "Timeline paused; C retains its state. Protocol threads stay active."

    def _finish_step(self, model, checked=False):
        stepping = self.mode == "stepping"
        self.note = self.recipe["steps"][self.index]["note"]
        self.index += 1
        self.remaining = 0
        self.wait_started = None
        if self.index == len(self.recipe["steps"]):
            self.mode = "completed"
            self.final_report = self.report(model)
        elif stepping or (checked and self.review_checks):
            self.mode = "paused"

    def _compare(self, model, expected):
        actual = observations(model)
        return [{"path": path, "expected": wanted, "actual": actual[path],
                 "passed": type(actual[path]) is type(wanted) and actual[path] == wanted}
                for path, wanted in expected.items()]

    def tick(self, model):
        if self.mode not in ("running", "stepping"):
            return
        step = self.recipe["steps"][self.index]
        kind = next(iter(set(step) & KINDS))
        self.note = step["note"]
        try:
            if kind == "advance_ms":
                if not self.remaining:
                    self.remaining = step[kind]
                model.tick(100)
                self.remaining -= 100
                if not self.remaining:
                    self._finish_step(model)
            elif kind == "command":
                model.command(step[kind])
                self._finish_step(model)
            elif kind == "acknowledge":
                alarm = next((a for a in model.snapshot()["supervision"]["alarms"]["active"]
                              if a["code"] == step[kind]), None)
                if not alarm:
                    raise ValueError("No active alarm to acknowledge: " + step[kind])
                model.command("ack_alarm", alarm_id=alarm["id"])
                self._finish_step(model)
            else:
                if kind == "wait_for":
                    now = time.monotonic()
                    if now < self.wait_poll_at:
                        return
                    self.wait_poll_at = now + 0.1
                    if self.wait_started is None:
                        self.wait_started = now
                    model.tick(100)
                fields = self._compare(model, step[kind])
                passed = all(f["passed"] for f in fields)
                if kind == "wait_for" and not passed and time.monotonic() - self.wait_started < step.get("timeout_s", 5):
                    return
                self.checks.append({"step": self.index + 1, "focus": step["focus"], "note": step["note"],
                                    "time_ms": model.now, "passed": passed, "fields": fields})
                if not passed:
                    self.mode = "failed"
                    self.final_report = self.report(model)
                else:
                    self._finish_step(model, checked=True)
        except ValueError as exc:
            self.fail(model, str(exc))

    def fail(self, model, message):
        self.mode, self.note = "failed", message
        self.final_report = self.report(model)

    def interrupt(self, model):
        if self.mode != "interrupted":
            self.mode, self.note = "interrupted", "Manual command used. Lesson automation stopped; reload to verify a clean run."
            if self.final_report is None:
                self.final_report = self.report(model)

    def snapshot(self):
        step = self.recipe["steps"][min(self.index, len(self.recipe["steps"]) - 1)]
        return {"loaded": True, "id": self.recipe["id"], "title": self.recipe["title"], "mode": self.mode,
                "completed_steps": self.index, "total_steps": len(self.recipe["steps"]),
                "remaining_ms": self.remaining, "focus": step["focus"], "note": self.note,
                "passed": self.mode == "completed" and bool(self.checks) and all(c["passed"] for c in self.checks),
                "next_note": self.recipe["steps"][self.index]["note"] if self.index < len(self.recipe["steps"]) else "Lesson complete",
                "timeline_paused": self.mode not in ("running", "stepping", "interrupted"),
                "checks": deepcopy(self.checks), "report_available": True}

    def report(self, model):
        if self.final_report is not None:
            return deepcopy(self.final_report)
        return {"schema": 1, "run_id": self.run_id, "recipe": deepcopy(self.recipe), "status": self.mode,
                "passed": self.mode == "completed" and bool(self.checks) and all(c["passed"] for c in self.checks),
                "note": self.note, "checks": deepcopy(self.checks), "final_observations": observations(model),
                "runtime": "Linux host simulation", "qnx_runtime_validated": False,
                "controller_source_sha256": core_hash(),
                "core_trace_complete": model.controller.records_dropped == 0,
                "core_trace_dropped": model.controller.records_dropped,
                "core_trace": deepcopy(list(model.controller.records))}


class ScenarioWorkbench:
    def __init__(self, binary, modbus_port=0, mqtt_port=None, recipe=None):
        self.lock = threading.RLock()
        self.binary, self.modbus_port, self.mqtt_port = binary, modbus_port, mqtt_port
        self.recipes = catalogue()
        validated = validate_recipe(recipe) if recipe is not None else None
        self.model = Conveyor(binary, modbus_port=modbus_port, mqtt_port=mqtt_port)
        self.run = ScenarioRun(validated) if validated else None

    def catalogue(self):
        return [{"id": r["id"], "title": r["title"], "description": r["description"]} for r in self.recipes.values()]

    def _new_run(self, recipe=None):
        self.model.close()
        self.model = Conveyor(self.binary, modbus_port=self.modbus_port, mqtt_port=self.mqtt_port)
        self.run = ScenarioRun(recipe) if recipe else None

    def replay_action(self, action, *, scenario_id=None, recipe=None, review_checks=True):
        with self.lock:
            if action == "load":
                if not isinstance(scenario_id, str) or scenario_id not in self.recipes:
                    raise ValueError("Choose a listed scenario")
                self._new_run(self.recipes[scenario_id])
            elif action == "import":
                validated = validate_recipe(recipe)  # Validate before discarding an existing trial.
                self._new_run(validated)
            elif action == "freeplay":
                self._new_run()
            elif not self.run:
                raise ValueError("Load a scenario first")
            elif action == "restart":
                self._new_run(self.run.recipe)
            elif action in ("play", "step"):
                if type(review_checks) is not bool:
                    raise ValueError("review_checks must be true or false")
                self.run.start(stepping=action == "step", review_checks=review_checks)
            elif action == "pause":
                self.run.pause()
            else:
                raise ValueError("Unknown replay action")

    def command(self, command, alarm_id=None):
        with self.lock:
            if not isinstance(command, str) or command not in COMMANDS | {"ack_alarm"}:
                raise ValueError("Unknown command")
            if self.run:
                self.run.interrupt(self.model)
            self.model.command(command, alarm_id=alarm_id)

    def tick(self):
        with self.lock:
            if self.run and self.run.mode != "interrupted":
                self.run.tick(self.model)
            else:
                self.model.tick()

    def snapshot(self):
        with self.lock:
            state = self.model.snapshot()
            state["replay"] = self.run.snapshot() if self.run else {"loaded": False, "mode": "manual", "checks": []}
            return state

    def health(self):
        with self.lock:
            return self.model.health()

    def export_recipe(self):
        with self.lock:
            if not self.run:
                raise ValueError("Load a scenario first")
            return deepcopy(self.run.recipe)

    def report(self):
        with self.lock:
            if not self.run:
                raise ValueError("Load a scenario first")
            report = self.run.report(self.model)
            report["current_mode"] = self.run.mode
            report["capture_scope"] = "Finished reports are frozen; later manual commands are excluded"
            return report

    def worker_failed(self, exc):
        with self.lock:
            m = self.model
            m.last_error = str(exc)
            m.output.update(state="FAULT", belt=False, gate_plastic=False, fault="CONTROLLER_EXITED")
            m.io.safe_stop()
            m.io.connected, m.io.error = False, "Controller worker stopped: " + str(exc)
            m.log("Controller stopped: " + str(exc))
            m.report_status()
            if self.run:
                self.run.fail(m, str(exc))

    def close(self):
        with self.lock:
            self.model.close()


def run_recipe(binary, recipe):
    workbench = ScenarioWorkbench(binary, mqtt_port=0, recipe=recipe)
    try:
        workbench.replay_action("play", review_checks=False)
        deadline = time.monotonic() + 35
        while workbench.run.mode in ("running", "stepping") and time.monotonic() < deadline:
            try:
                workbench.tick()
            except (OSError, RuntimeError) as exc:
                workbench.worker_failed(exc)
            time.sleep(0.002)  # Fast virtual advances; network waits are polled at 10 Hz.
        if workbench.run.mode in ("running", "stepping"):
            workbench.run.fail(workbench.model, "Bounded replay wall-time limit reached")
        return workbench.report()
    finally:
        workbench.close()


def verify_core_report(binary, report):
    rows = report.get("core_trace") if isinstance(report, dict) else None
    if not isinstance(rows, list) or not 1 <= len(rows) <= 512 or report.get("core_trace_complete") is not True:
        raise ValueError("Need a complete captured controller trace of 1..512 rows")
    mismatches = []
    controller = NativeController(binary)
    try:
        for index, row in enumerate(rows):
            csv = row.get("input_csv") if isinstance(row, dict) else None
            if not isinstance(csv, str) or len(csv) > 180 or not re.fullmatch(r"\d+(?:,\d+){7}", csv):
                raise ValueError("Invalid controller input row")
            values = list(map(int, csv.split(",")))
            if values[0] > 2**64 - 1 or any(v not in (0, 1) for v in values[1:7]) or values[7] not in (0, 1, 2):
                raise ValueError("Controller input value out of range")
            actual = controller.step(values[0], **dict(zip(
                ("start", "stop", "reset", "jam", "link_ok", "sensor", "kind"), values[1:])))
            if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(row.get("expected"), sort_keys=True, allow_nan=False):
                mismatches.append({"row": index + 1, "expected": row.get("expected"), "actual": actual})
    finally:
        controller.close()
    source_matches = report.get("controller_source_sha256") == core_hash()
    return {"passed": not mismatches and source_matches, "rows": len(rows),
            "source_sha256_match": source_matches, "mismatches": mismatches[:8],
            "scenario_status": report.get("status"), "scenario_passed": report.get("passed"),
            "runtime": "Linux host C replay", "qnx_runtime_validated": False,
            "scope": "Recorded C input/output rows only; does not rerun Modbus/MQTT integration"}
