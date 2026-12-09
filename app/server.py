"""Cloud preview: Modbus TCP carries device I/O; control decisions come from native C."""
from __future__ import annotations
from collections import deque
import json
from pathlib import Path
import select
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]

class NativeController:
    def __init__(self, binary):
        self.process = subprocess.Popen([str(binary)], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, bufsize=1)
    def step(self, now_ms, *, start=False, stop=False, reset=False, jam=False,
             link_ok=True, sensor=False, kind=0):
        values = [now_ms, int(start), int(stop), int(reset), int(jam),
                  int(link_ok), int(sensor), kind]
        self.process.stdin.write(",".join(map(str, values)) + "\n")
        self.process.stdin.flush()
        if not select.select([self.process.stdout], [], [], 2)[0]:
            raise RuntimeError("Controller response timed out")
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("Controller exited")
        result = json.loads(line)
        if "error" in result:
            raise RuntimeError(result["error"])
        return result
    def close(self):
        if self.process.poll() is None:
            self.process.stdin.close()
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process.stdout.close()

class Conveyor:
    def __init__(self, binary, modbus_port=0):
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
        self.output = {}
        self.control()
        self.log("Ready: real loopback Modbus TCP; Linux C controller. QNX not validated.")
    def log(self, message):
        self.events.appendleft({"time_s": round(self.now / 1000, 1), "message": message})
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
        except ModbusUnavailable:
            self.link_ok = False
            self.output = self.controller.step(self.now, link_ok=False, **flags)
        event = self.output.get("event")
        if event and (event not in ("JAM", "INPUT_LINK_LOST", "SENSOR_STUCK") or old_state != "FAULT"):
            self.log(event)
    def command(self, command):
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
                if self.item:
                    self.item["position"] += 22 * delta_ms / 1000
            self.control()
            actuators = self.io.actuator_outputs()
            if self.item and self.io.connected and actuators[0]:
                if self.item["position"] >= 68 and self.item["route"] is None:
                    self.item["route"] = "plastic" if actuators[1] else "other"
                if self.item["position"] >= 100:
                    if self.item["route"] == "plastic":
                        self.plastic += 1
                    else:
                        self.other += 1
                    self.log("Item " + str(self.item["id"]) + " sorted to " + self.item["route"])
                    self.item = None
    def snapshot(self):
        with self.lock:
            return {"runtime": "Linux host simulation", "qnx": "not validated",
                    "modbus": "connected" if self.io.connected else "disconnected", "mqtt": "not connected",
                    "modbus_io": self.io.snapshot(),
                    "actuators": {"belt": self.io.actuator_outputs()[0],
                                  "gate_plastic": self.io.actuator_outputs()[1]},
                    "controller": dict(self.output), "jam": self.jam,
                    "link_ok": self.link_ok, "queued": len(self.queue),
                    "photoeye_forced": self.hold_sensor,
                    "item": dict(self.item) if self.item else None,
                    "plastic": self.plastic, "other": self.other,
                    "events": list(self.events), "error": self.last_error}
    def close(self):
        with self.lock:
            self.controller.close()
            self.io.close()

def make_handler(model):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # Bounded in-memory events replace per-poll console logging.
        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self.reply(200, (ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/state":
                self.reply(200, json.dumps(model.snapshot()).encode(), "application/json")
            else:
                self.reply(404, b"Not found", "text/plain")
        def do_POST(self):
            if self.path != "/api/command":
                self.reply(404, b"Not found", "text/plain")
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    raise ValueError("Invalid request size")
                if self.headers.get_content_type() != "application/json":
                    raise ValueError("Use application/json")
                body = json.loads(self.rfile.read(length))
                model.command(body["command"])
                self.reply(200, json.dumps(model.snapshot()).encode(), "application/json")
            except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
                self.reply(400, json.dumps({"error": str(exc)}).encode(), "application/json")
            except (OSError, RuntimeError) as exc:
                self.reply(503, json.dumps({"error": str(exc)}).encode(), "application/json")
        def reply(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass
    return Handler

def serve(binary, port, modbus_port=1502):
    model = Conveyor(binary, modbus_port=modbus_port)
    stop = threading.Event()
    def loop():
        while not stop.wait(0.1):
            try:
                model.tick()
            except (OSError, RuntimeError, ValueError) as exc:
                with model.lock:
                    model.last_error = str(exc)
                    model.output.update(state="FAULT", belt=False, gate_plastic=False,
                                        fault="CONTROLLER_EXITED")
                    model.io.safe_stop()
                    model.io.connected = False
                    model.io.error = "Controller worker stopped: " + str(exc)
                    model.log("Controller stopped: " + str(exc))
                stop.set()
    worker = threading.Thread(target=loop, daemon=True)
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(model))
    except OSError:
        model.close()
        raise
    worker.start()
    print("Everyware: http://localhost:" + str(port), flush=True)
    print("Modbus TCP: " + model.io.snapshot()["endpoint"] + " (loopback only).", flush=True)
    print("Runtime: Linux C controller; QNX not validated; MQTT not connected.", flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nStopping Everyware.", flush=True)
    finally:
        stop.set()
        worker.join(timeout=3)
        server.server_close()
        model.close()


