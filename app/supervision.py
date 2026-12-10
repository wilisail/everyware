"""Bounded operator observations. Acknowledgement never changes control outputs."""
from collections import deque
from datetime import datetime, timezone
import time


CATALOG = {
    "JAM": ("STOP", "Conveyor jam", "Clear jam → Reset fault → Start belt"),
    "INPUT_LINK_LOST": ("STOP", "Device communication lost", "Reconnect Modbus → Reset fault → Start belt"),
    "SENSOR_STUCK": ("STOP", "Photoeye stayed active", "Release photoeye → Reset fault → Start belt"),
    "UNKNOWN_ITEM_CLASS": ("STOP", "Unknown item class", "Clear the eye or restore a valid class → Reset fault → Start belt"),
    "CLOCK_REGRESSION": ("STOP", "Controller clock moved backwards", "Inspect the clock input and restart the preview"),
    "CONTROLLER_EXITED": ("STOP", "Controller worker stopped", "Inspect the error and restart the preview"),
    "MQTT_TELEMETRY_STALE": ("WARN", "MQTT telemetry unavailable or stale", "Restart MQTT broker if stopped; wait for fresh subscriber status"),
}


class AlarmBook:
    def __init__(self):
        self.active = {}
        self.history = deque(maxlen=40)
        self.sequence = 0

    def _event(self, alarm, transition, now_ms):
        self.history.appendleft({"id": alarm["id"], "code": alarm["code"],
                                 "severity": alarm["severity"], "transition": transition,
                                 "acknowledged": alarm["acknowledged"],
                                 "time_s": round(now_ms / 1000, 1),
                                 "at": datetime.now(timezone.utc).isoformat()})

    def observe(self, conditions, now_ms):
        for code in list(self.active):
            if code not in conditions:
                self._event(self.active.pop(code), "cleared", now_ms)
        for code, detail in conditions.items():
            if code not in self.active:
                self.sequence += 1
                severity, title, action = CATALOG[code]
                alarm = {"id": f"A{self.sequence}", "code": code, "severity": severity,
                         "title": title, "action": action, "acknowledged": False,
                         "raised_s": round(now_ms / 1000, 1), **detail}
                self.active[code] = alarm
                self._event(alarm, "raised", now_ms)
            else:
                self.active[code].update(detail)

    def acknowledge(self, alarm_id, now_ms):
        for alarm in self.active.values():
            if alarm["id"] == alarm_id:
                if not alarm["acknowledged"]:
                    alarm["acknowledged"] = True
                    self._event(alarm, "acknowledged", now_ms)
                return
        raise ValueError("Alarm is no longer active; refresh before acknowledging")

    def snapshot(self):
        alarms = sorted(self.active.values(), key=lambda a: (a["severity"] != "STOP", a["raised_s"]))
        return {"active": [dict(a) for a in alarms], "count": len(alarms),
                "unacknowledged": sum(not a["acknowledged"] for a in alarms),
                "history": list(self.history)}


class OperatorView:
    def __init__(self):
        self.alarms = AlarmBook()
        self.trace = deque(maxlen=32)
        self.last_detection = self.last_sorted = None
        self.created = time.monotonic()
        self.mqtt_was_fresh = False

    def record(self, step, now_ms, item_id=None, **detail):
        self.trace.appendleft({"step": step, "time_s": round(now_ms / 1000, 1),
                               "item_id": item_id, **detail})

    def detection(self, model):
        output = model.output
        item_id = model.item["id"] if model.item else None
        record = {"item_id": item_id, "time_s": round(model.now / 1000, 1),
                  "kind": output["inputs"]["item_kind"], "forced": model.hold_sensor,
                  "gate_command": output["gate_plastic"],
                  "gate_readback": model.io.last_coils[1], "scan": output["scan"]}
        self.last_detection = record
        self.record("photoeye", model.now, item_id,
                    detail=f"Presence/class read over Modbus: class {record['kind']}" +
                    (" (exercise override)" if model.hold_sensor else ""))
        route = "plastic" if record["gate_readback"] else "other"
        self.record("output readback", model.now, item_id,
                    detail=f"C scan {record['scan']}: gate {route}; coil readback verified")

    def arrival(self, model):
        item = model.item
        expected = "plastic" if item["kind"] == 1 else "other"
        self.last_sorted = {"item_id": item["id"], "time_s": round(model.now / 1000, 1),
                            "kind": item["kind"], "route": item["route"],
                            "matches_label": item["route"] == expected}
        self.record("bin arrival", model.now, item["id"],
                    detail=f"Reached {item['route']} bin; preset class {item['kind']}")

    def snapshot(self, model, telemetry):
        output = model.output
        sensor = model.hold_sensor or bool(model.item and 65 <= model.item["position"] < 68)
        kind = model.held_kind if model.hold_sensor else model.item["kind"] if sensor else 0
        fault = output.get("fault", "")
        blocked_sensor = sensor and (fault == "SENSOR_STUCK" or
                                     (fault == "UNKNOWN_ITEM_CLASS" and kind not in (1, 2)))
        common_block = not model.io.connected or model.jam or blocked_sensor
        conditions = {}
        if output["state"] == "FAULT" and fault in CATALOG:
            cause_active = common_block or fault in ("CLOCK_REGRESSION", "CONTROLLER_EXITED")
            conditions[fault] = {"source": "controller", "cause_active": bool(cause_active),
                                 "condition": "Cause/interlock still active" if cause_active else
                                 "Cause appears clear; controller fault remains latched"}
        if telemetry.get("enabled"):
            if not telemetry["stale"]:
                self.mqtt_was_fresh = True
            if telemetry["stale"] and (self.mqtt_was_fresh or time.monotonic() - self.created >= 3):
                conditions["MQTT_TELEMETRY_STALE"] = {
                    "source": "telemetry", "cause_active": True,
                    "condition": "Subscriber values are stale; this warning does not stop sorting"}
        self.alarms.observe(conditions, model.now)
        alarms = self.alarms.snapshot()
        if fault in CATALOG and output["state"] == "FAULT":
            heading = CATALOG[fault][1]
            action = CATALOG[fault][2]
            tone = "stop"
            if not common_block and fault not in ("CLOCK_REGRESSION", "CONTROLLER_EXITED"):
                action = "Cause appears clear. Reset fault, then press Start belt separately."
        elif model.item and output["state"] == "RUNNING":
            heading, action, tone = "Sorting in progress", "Follow the photoeye, last decision and selected branch.", "normal"
        elif output["state"] == "RUNNING":
            heading, action, tone = "Belt ready for items", "Queue a plastic bottle or other item.", "normal"
        else:
            heading, action, tone = "Controller stopped", "Press Start belt when ready; Reset alone never starts movement.", "normal"
        if tone != "stop" and conditions.get("MQTT_TELEMETRY_STALE"):
            heading, action, tone = "Sorting controls available; MQTT stale", CATALOG["MQTT_TELEMETRY_STALE"][2], "warn"
        return {"alarms": alarms, "trace": list(self.trace),
                "last_detection": self.last_detection, "last_sorted": self.last_sorted,
                "guidance": {"heading": heading, "action": action, "tone": tone},
                "phase": "No active item" if not model.item else
                "Approaching photoeye" if model.item["position"] < 65 else
                "At photoeye" if model.item["position"] < 68 else "Branch selected",
                "can_start": output["state"] == "STOPPED" and model.io.connected and not model.jam,
                "can_reset": output["state"] == "FAULT" and not common_block and
                fault not in ("CLOCK_REGRESSION", "CONTROLLER_EXITED")}
