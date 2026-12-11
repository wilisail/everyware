"""Cloud preview: Modbus TCP carries device I/O; control decisions come from native C."""
from __future__ import annotations
from collections import deque
from copy import deepcopy
import json
from pathlib import Path
import select
import signal
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]

class NativeController:
    def __init__(self, binary):
        self.records = deque(maxlen=512)
        self.records_dropped = 0
        self.process = subprocess.Popen([str(binary)], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, bufsize=1)
    def step(self, now_ms, *, start=False, stop=False, reset=False, jam=False,
             link_ok=True, sensor=False, kind=0):
        values = [now_ms, int(start), int(stop), int(reset), int(jam),
                  int(link_ok), int(sensor), kind]
        csv = ",".join(map(str, values))
        self.process.stdin.write(csv + "\n")
        self.process.stdin.flush()
        if not select.select([self.process.stdout], [], [], 2)[0]:
            raise RuntimeError("Controller response timed out")
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("Controller exited")
        result = json.loads(line)
        if "error" in result:
            raise RuntimeError(result["error"])
        if len(self.records) == self.records.maxlen:
            self.records_dropped += 1
        self.records.append({"input_csv": csv, "expected": deepcopy(result)})
        return result
    def close(self):
        try:
            self.process.stdin.close()
        except (BrokenPipeError, OSError):
            pass
        if self.process.poll() is None:
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process.stdout.close()

class Conveyor:
    def __init__(self, binary, modbus_port=0, mqtt_port=None):
        from app.modbus_io import ModbusIO
        self.lock = threading.RLock()
        self.io = ModbusIO(port=modbus_port)
        try:
            self.controller = NativeController(binary)
        except OSError:
            self.io.close()
            raise
        self.now = 0
        self.jam = False
        self.link_ok = True
        self.hold_sensor = False
        self.held_kind = 2
        self.queue = deque(maxlen=12)
        self.item = None
        self.next_id = 1
        self.plastic = self.other = 0
        self.events = deque(maxlen=60)
        self.last_error = ""
        self.telemetry = None
        from app.supervision import OperatorView
        self.operator = OperatorView()
        self.output = {}
        self.control()
        if mqtt_port is not None:
            try:
                from app.mqtt_io import MqttTelemetry
                self.telemetry = MqttTelemetry(port=mqtt_port)
                self.report_status()
            except Exception:
                self.close()
                raise
        self.log("Ready: real loopback Modbus TCP; Linux C controller. QNX not validated.")
    def log(self, message):
        self.events.appendleft({"time_s": round(self.now / 1000, 1), "message": message})
        if self.telemetry:
            self.telemetry.emit("log", time_ms=self.now, message=message)
    def report_status(self):
        if self.telemetry:
            self.telemetry.update_status({"time_ms": self.now, "state": self.output["state"],
                                         "fault": self.output["fault"],
                                         "belt": self.io.actuator_outputs()[0],
                                         "gate_plastic": self.io.actuator_outputs()[1],
                                         "modbus_connected": self.io.connected,
                                         "counts": {"plastic": self.plastic, "other": self.other}})
    def control(self, **flags):
        from app.modbus_io import ModbusUnavailable
        sensor = self.hold_sensor or bool(self.item and 65 <= self.item["position"] < 68)
        kind = self.held_kind if self.hold_sensor else (self.item["kind"] if sensor else 0)
        old_state = self.output.get("state")
        self.io.publish_inputs(sensor=sensor, kind=kind, jam=self.jam,
                               plastic=self.plastic, other=self.other, queued=len(self.queue))
        try:
            values = self.io.read_inputs()
            self.output = self.controller.step(self.now, sensor=bool(values[0]), kind=values[1],
                                               jam=bool(values[2]), link_ok=bool(values[3]), **flags)
            self.io.write_outputs(self.output, values, self.now)
            self.link_ok = True
            if self.output["sensor_rising"]:
                self.operator.detection(self)
        except ModbusUnavailable:
            self.link_ok = False
            self.output = self.controller.step(self.now, link_ok=False, **flags)
        event = self.output.get("event")
        if event and (event not in ("JAM", "INPUT_LINK_LOST", "SENSOR_STUCK") or old_state != "FAULT"):
            self.log(event)
        self.operator.snapshot(self, self.telemetry.snapshot() if self.telemetry else {"enabled": False})
        self.report_status()
    def command(self, command, alarm_id=None):
        with self.lock:
            if command in ("add_plastic", "add_other"):
                if len(self.queue) >= 12:
                    raise ValueError("Queue is full (12 items maximum).")
                self.queue.append(1 if command == "add_plastic" else 2)
                self.log("Queued plastic bottle" if command == "add_plastic" else "Queued other item")
            elif command in ("start", "stop", "reset"):
                self.control(**{command: True})
                if command == "reset" and self.output["state"] == "FAULT":
                    self.log("Clear the simulated fault before reset.")
            elif command in ("jam", "clear_jam", "disconnect", "reconnect"):
                if command in ("jam", "clear_jam"):
                    self.jam = command == "jam"
                else:
                    if command == "disconnect":
                        self.io.disconnect()
                    else:
                        self.io.start()
                self.log(command)
                self.control()
            elif command in ("hold_sensor", "release_sensor"):
                self.hold_sensor = command == "hold_sensor"
                if self.hold_sensor:
                    self.held_kind = self.item["kind"] if self.item else 2
                self.log("Photoeye held for exercise" if self.hold_sensor else "Photoeye released")
                self.control()
            elif command in ("mqtt_disconnect", "mqtt_reconnect"):
                if not self.telemetry:
                    raise ValueError("MQTT is not enabled for this model")
                if command == "mqtt_disconnect":
                    self.telemetry.disconnect()
                else:
                    self.telemetry.reconnect()
                self.log(command)
            elif command == "ack_alarm":
                self.snapshot()  # Reconcile current alarm conditions before acknowledging.
                self.operator.alarms.acknowledge(alarm_id, self.now)
            else:
                raise ValueError("Unknown command")
    def tick(self, delta_ms=100):
        with self.lock:
            self.now += delta_ms
            if self.io.connected and self.io.actuator_outputs()[0]:
                if self.item is None and self.queue:
                    self.item = {"id": self.next_id, "kind": self.queue.popleft(),
                                 "position": 0.0, "route": None}
                    self.next_id += 1
                    self.operator.record("feed", self.now, self.item["id"],
                                         detail=f"Preset class {self.item['kind']}; gate not commanded by queuing")
                if self.item:
                    self.item["position"] += 22 * delta_ms / 1000
            self.control()
            actuators = self.io.actuator_outputs()
            if self.item and self.io.connected and actuators[0]:
                if self.item["position"] >= 68 and self.item["route"] is None:
                    self.item["route"] = "plastic" if actuators[1] else "other"
                    self.operator.record("branch capture", self.now, self.item["id"],
                                         detail="Device gate coil selected " + self.item["route"])
                if self.item["position"] >= 100:
                    if self.item["route"] == "plastic":
                        self.plastic += 1
                    else:
                        self.other += 1
                    self.log("Item " + str(self.item["id"]) + " sorted to " + self.item["route"])
                    self.operator.arrival(self)
                    if self.telemetry:
                        self.telemetry.emit("item_sorted", time_ms=self.now,
                                            item_id=self.item["id"], item_kind=self.item["kind"],
                                            route=self.item["route"],
                                            counts={"plastic": self.plastic, "other": self.other})
                    self.item = None
            self.report_status()
    def snapshot(self):
        with self.lock:
            telemetry = self.telemetry.snapshot() if self.telemetry else {"enabled": False, "connected": False}
            return {"runtime": "Linux host simulation", "qnx": "not validated",
                    "modbus": "connected" if self.io.connected else "disconnected",
                    "mqtt": "connected" if telemetry["connected"] else "not connected",
                    "mqtt_io": telemetry,
                    "supervision": self.operator.snapshot(self, telemetry),
                    "modbus_io": self.io.snapshot(),
                    "actuators": {"belt": self.io.actuator_outputs()[0],
                                  "gate_plastic": self.io.actuator_outputs()[1]},
                    "controller": dict(self.output), "jam": self.jam,
                    "link_ok": self.link_ok, "queued": len(self.queue),
                    "photoeye_forced": self.hold_sensor,
                    "item": dict(self.item) if self.item else None,
                    "plastic": self.plastic, "other": self.other,
                    "events": list(self.events), "error": self.last_error}
    def health(self):
        """Read service health without a controller scan, alarm change or actuator write."""
        with self.lock:
            telemetry = self.telemetry.snapshot() if self.telemetry else {}
            controller = {"process_alive": self.controller.process.poll() is None,
                          "state": self.output.get("state"), "fault": self.output.get("fault"),
                          "worker_error": self.last_error}
            modbus = {"connected": self.io.connected, "server_running": self.io.server.is_run}
            mqtt = {key: telemetry.get(key, False) for key in
                    ("enabled", "broker_running", "publisher_connected", "subscriber_connected", "connected")}
            mqtt["stale"] = telemetry.get("stale", True)
            ready = (controller["process_alive"] and not controller["worker_error"]
                     and all(modbus.values()) and all(mqtt[key] for key in ("enabled", "broker_running", "connected"))
                     and not mqtt["stale"])
            return {"schema": 1, "app": "everyware", "ready": bool(ready),
                    "runtime": "Linux host simulation", "qnx_runtime_validated": False,
                    "controller": controller, "modbus": modbus, "mqtt": mqtt,
                    "scope": "Service health; controller FAULT is shown separately and is not reset by this check."}
    def close(self):
        with self.lock:
            if self.telemetry:
                self.telemetry.close()
            self.controller.close()
            self.io.close()

def make_handler(model):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # Bounded in-memory events replace per-poll console logging.
        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self.reply(200, (ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/qnx-remote.js":
                self.reply(200, (ROOT / "web/qnx-remote.js").read_bytes(), "text/javascript; charset=utf-8")
            elif self.path == "/api/state":
                self.reply(200, json.dumps(model.snapshot()).encode(), "application/json")
            elif self.path == "/api/health":
                self.reply(200, json.dumps(model.health()).encode(), "application/json")
            elif self.path == "/api/scenarios" and hasattr(model, "catalogue"):
                self.reply(200, json.dumps({"schema": 1, "scenarios": model.catalogue()}).encode(), "application/json")
            elif self.path in ("/api/replay/recipe", "/api/replay/report", "/api/replay/core-inputs.csv") and hasattr(model, "report"):
                try:
                    if self.path.endswith("core-inputs.csv"):
                        text = "\n".join(row["input_csv"] for row in model.report()["core_trace"]) + "\n"
                        self.reply(200, text.encode(), "text/csv; charset=utf-8", "everyware-controller-inputs.csv")
                    else:
                        value = model.export_recipe() if self.path.endswith("recipe") else model.report()
                        filename = "everyware-scenario.json" if self.path.endswith("recipe") else "everyware-run-report.json"
                        encoded = json.dumps(value, indent=2, ensure_ascii=False)
                        if self.path.endswith("recipe") and len(encoded.encode()) + 1 > 24576:
                            encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
                        self.reply(200, (encoded + "\n").encode(), "application/json", filename)
                except ValueError as exc:
                    self.reply(400, json.dumps({"error": str(exc)}).encode(), "application/json")
            else:
                self.reply(404, b"Not found", "text/plain")
        def do_POST(self):
            replay = self.path == "/api/replay" and hasattr(model, "replay_action")
            if self.path != "/api/command" and not replay:
                self.reply(404, b"Not found", "text/plain")
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= (25600 if replay else 4096):
                    raise ValueError("Invalid request size")
                if self.headers.get_content_type() != "application/json":
                    raise ValueError("Use application/json")
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError("Use a JSON object")
                if replay:
                    if set(body) - {"action", "scenario_id", "recipe", "review_checks"}:
                        raise ValueError("Unknown replay request field")
                    model.replay_action(body["action"], scenario_id=body.get("scenario_id"), recipe=body.get("recipe"),
                                        review_checks=body.get("review_checks", True))
                else:
                    model.command(body["command"], alarm_id=body.get("alarm_id"))
                self.reply(200, json.dumps(model.snapshot()).encode(), "application/json")
            except (ValueError, KeyError, TypeError, RecursionError, json.JSONDecodeError) as exc:
                self.reply(400, json.dumps({"error": str(exc)}).encode(), "application/json")
            except (OSError, RuntimeError) as exc:
                self.reply(503, json.dumps({"error": str(exc)}).encode(), "application/json")
        def reply(self, status, body, content_type, filename=None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if filename:
                self.send_header("Content-Disposition", 'attachment; filename="' + filename + '"')
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass
    return Handler

def serve(binary, port, modbus_port=1502, mqtt_port=1883):
    from app.replay import ScenarioWorkbench
    model = ScenarioWorkbench(binary, modbus_port=modbus_port, mqtt_port=mqtt_port)
    stop = threading.Event()
    def loop():
        while not stop.wait(0.1):
            try:
                model.tick()
            except (OSError, RuntimeError, ValueError) as exc:
                model.worker_failed(exc)
                stop.set()
    worker = threading.Thread(target=loop, daemon=True)
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(model))
    except OSError:
        model.close()
        raise
    worker.start()
    print("Everyware: http://localhost:" + str(port), flush=True)
    state = model.snapshot()
    print("Modbus TCP: " + state["modbus_io"]["endpoint"] + " (loopback only).", flush=True)
    print("MQTT: " + state["mqtt_io"]["endpoint"] + " (loopback only; awaiting subscriber status).", flush=True)
    print("Runtime: Linux C controller; QNX not validated.", flush=True)
    # VS Code's Terminate Task sends SIGTERM. Route it through the same cleanup as Ctrl+C.
    previous_sigterm = None
    if threading.current_thread() is threading.main_thread():
        previous_sigterm = signal.getsignal(signal.SIGTERM)
        def terminate(*_):
            raise KeyboardInterrupt
        signal.signal(signal.SIGTERM, terminate)
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nStopping Everyware.", flush=True)
    finally:
        stop.set()
        worker.join(timeout=3)
        server.server_close()
        model.close()
        if previous_sigterm is not None:
            signal.signal(signal.SIGTERM, previous_sigterm)


