"""Operator observations and acknowledgement must not bypass machine control."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.server import Conveyor

BINARY = ROOT / "build/host/conveyor-controller"


class ObservedTelemetry:
    """Alarm-policy fixture, not a substitute for the real MQTT protocol tests."""
    stale = False
    def snapshot(self):
        return {"enabled": True, "connected": not self.stale, "stale": self.stale}
    def update_status(self, values):
        pass
    def emit(self, *args, **kwargs):
        pass
    def close(self):
        pass


class SupervisionTests(unittest.TestCase):
    def setUp(self):
        self.model = Conveyor(BINARY)

    def tearDown(self):
        self.model.close()

    def view(self):
        return self.model.snapshot()["supervision"]

    def jam(self):
        self.model.command("start")
        self.model.command("jam")
        return self.view()["alarms"]["active"][0]

    def test_acknowledgement_does_not_reset_start_or_write_device_outputs(self):
        alarm = self.jam()
        coils, scan = self.model.io.actuator_outputs(), self.model.output["scan"]
        self.model.command("ack_alarm", alarm_id=alarm["id"])
        view = self.view()
        self.assertTrue(view["alarms"]["active"][0]["acknowledged"])
        self.assertEqual(self.model.output["state"], "FAULT")
        self.assertEqual(self.model.output["scan"], scan)
        self.assertEqual(self.model.io.actuator_outputs(), coils)
        self.assertFalse(view["can_reset"])
        length = len(view["alarms"]["history"])
        self.model.command("ack_alarm", alarm_id=alarm["id"])
        self.assertEqual(len(self.view()["alarms"]["history"]), length)

    def test_cleared_cause_is_distinct_from_reset_and_fresh_start(self):
        alarm = self.jam()
        self.model.command("ack_alarm", alarm_id=alarm["id"])
        self.model.command("clear_jam")
        view = self.view()
        self.assertFalse(view["alarms"]["active"][0]["cause_active"])
        self.assertIn("latched", view["alarms"]["active"][0]["condition"])
        self.assertTrue(view["can_reset"])
        self.assertEqual(self.model.output["state"], "FAULT")
        self.model.command("reset")
        self.assertEqual(self.view()["alarms"]["count"], 0)
        self.assertEqual(self.model.output["state"], "STOPPED")
        self.assertTrue(self.view()["can_start"])
        self.model.command("start")
        self.assertEqual(self.model.output["state"], "RUNNING")
        self.assertEqual({row["transition"] for row in self.view()["alarms"]["history"]},
                         {"raised", "acknowledged", "cleared"})

    def test_recurrence_has_a_new_id_and_old_acknowledgement_is_rejected(self):
        first = self.jam()
        self.model.command("ack_alarm", alarm_id=first["id"])
        self.model.command("clear_jam")
        self.model.command("reset")
        second = self.jam()
        self.assertNotEqual(first["id"], second["id"])
        self.assertFalse(second["acknowledged"])
        with self.assertRaises(ValueError):
            self.model.command("ack_alarm", alarm_id=first["id"])

    def test_observed_mqtt_staleness_warns_without_faulting_control(self):
        self.model.telemetry = ObservedTelemetry()
        self.view()  # A fresh observation establishes that telemetry had connected.
        self.model.command("start")
        self.model.telemetry.stale = True
        self.model.tick()
        alarm = self.view()["alarms"]["active"][0]
        self.assertEqual(alarm["code"], "MQTT_TELEMETRY_STALE")
        self.assertEqual(alarm["severity"], "WARN")
        self.model.command("ack_alarm", alarm_id=alarm["id"])
        self.assertEqual(self.model.output["state"], "RUNNING")
        self.assertTrue(self.model.io.actuator_outputs()[0])
        self.model.telemetry.stale = False
        self.model.tick()
        self.assertEqual(self.view()["alarms"]["count"], 0)
        self.assertEqual(self.model.output["state"], "RUNNING")

    def test_signal_trail_is_driven_by_sensor_readback_and_actual_arrival(self):
        self.model.command("add_plastic")
        self.assertIsNone(self.view()["last_detection"])
        self.model.command("start")
        for _ in range(29):
            self.model.tick()
        self.assertIsNone(self.view()["last_detection"])
        self.model.tick()
        decision = self.view()["last_detection"]
        self.assertEqual(decision["kind"], 1)
        self.assertTrue(decision["gate_command"])
        self.assertTrue(decision["gate_readback"])
        for _ in range(20):
            self.model.tick()
        view = self.view()
        self.assertEqual(view["last_sorted"]["item_id"], decision["item_id"])
        self.assertEqual(view["last_sorted"]["route"], "plastic")
        self.assertTrue(view["last_sorted"]["matches_label"])
        self.assertFalse(self.model.io.actuator_outputs()[1])
        self.assertTrue(view["last_detection"]["gate_command"])  # Historical decision, not current coil.
        self.assertEqual({row["step"] for row in view["trace"]},
                         {"feed", "photoeye", "output readback", "branch capture", "bin arrival"})

    def test_alarm_and_signal_history_are_bounded_during_repeated_operation(self):
        for _ in range(24):
            self.model.command("jam")
            self.model.command("clear_jam")
            self.model.command("reset")
        self.assertEqual(len(self.view()["alarms"]["history"]), 40)
        for _ in range(8):
            self.model.command("add_plastic")
        self.model.command("start")
        for _ in range(400):
            self.model.tick()
        self.assertEqual(self.model.plastic, 8)
        self.assertEqual(len(self.view()["trace"]), 32)

    def test_held_photoeye_blocks_reset_guidance_until_released(self):
        self.model.command("start")
        self.model.command("hold_sensor")
        for _ in range(30):
            self.model.tick()
        self.assertEqual(self.model.output["fault"], "SENSOR_STUCK")
        self.assertFalse(self.view()["can_reset"])
        self.model.command("release_sensor")
        self.assertTrue(self.view()["can_reset"])
        self.assertFalse(self.view()["can_start"])


if __name__ == "__main__":
    unittest.main()
