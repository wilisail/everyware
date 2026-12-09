import json
from pathlib import Path
import subprocess
import sys
import os
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.server import NativeController, Conveyor

BINARY = ROOT / "build/host/conveyor-controller"

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.c = NativeController(BINARY)
    def tearDown(self):
        self.c.close()
    def test_start_and_stop_priority(self):
        self.assertEqual(self.c.step(0)["state"], "STOPPED")
        self.assertTrue(self.c.step(100, start=True)["belt"])
        result = self.c.step(200, start=True, stop=True)
        self.assertEqual(result["state"], "STOPPED")
        self.assertFalse(result["belt"])
    def test_jam_requires_clear_reset_and_separate_start(self):
        self.c.step(0, start=True)
        self.assertEqual(self.c.step(100, jam=True)["fault"], "JAM")
        self.assertEqual(self.c.step(200, jam=True, reset=True)["state"], "FAULT")
        self.assertEqual(self.c.step(300, reset=True, start=True)["state"], "STOPPED")
        self.assertFalse(self.c.step(400, start=True)["belt"])
        self.c.step(500)  # Release a held Start before a fresh press.
        self.assertTrue(self.c.step(600, start=True)["belt"])
    def test_link_loss_is_latched(self):
        self.c.step(0, start=True)
        self.assertEqual(self.c.step(100, link_ok=False)["fault"], "INPUT_LINK_LOST")
        self.assertEqual(self.c.step(200, start=True)["state"], "FAULT")
        self.assertEqual(self.c.step(300, reset=True)["state"], "STOPPED")
    def test_plastic_gate_timer_expires(self):
        self.c.step(0, start=True)
        self.assertTrue(self.c.step(100, sensor=True, kind=1)["gate_plastic"])
        self.assertTrue(self.c.step(500)["gate_plastic"])
        self.assertFalse(self.c.step(600)["gate_plastic"])
    def test_unknown_class_and_stuck_sensor_stop_belt(self):
        self.c.step(0, start=True)
        self.assertEqual(self.c.step(100, sensor=True, kind=0)["fault"], "UNKNOWN_ITEM_CLASS")
        self.c.step(200, reset=True)
        self.c.step(300, start=True)
        self.c.step(400, sensor=True, kind=2)
        result = self.c.step(3400, sensor=True, kind=2)
        self.assertEqual(result["fault"], "SENSOR_STUCK")
        self.assertFalse(result["belt"])
    def test_clock_regression_is_rejected(self):
        self.c.step(100, start=True)
        self.assertEqual(self.c.step(50)["fault"], "CLOCK_REGRESSION")
    def test_bad_input_does_not_crash_runner(self):
        self.c.process.stdin.write("not,a,valid,input\n")
        self.c.process.stdin.flush()
        self.assertIn("error", json.loads(self.c.process.stdout.readline()))
        self.assertTrue(self.c.step(0, start=True)["belt"])
    def test_held_start_does_not_bypass_stop(self):
        self.c.step(0, start=True)
        self.c.step(100, start=True, stop=True)
        self.assertFalse(self.c.step(200, start=True)["belt"])
        self.c.step(300)
        self.assertTrue(self.c.step(400, start=True)["belt"])
    def test_sensor_hold_does_not_retrigger_gate_or_reclassify_item(self):
        self.c.step(0, start=True)
        first = self.c.step(100, sensor=True, kind=1)
        self.assertTrue(first["sensor_rising"])
        held = self.c.step(500, sensor=True, kind=2)
        self.assertFalse(held["sensor_rising"])
        self.assertTrue(held["gate_plastic"])
        self.assertEqual(held["timers"]["gate_remaining_ms"], 100)
        self.assertFalse(self.c.step(600, sensor=True, kind=2)["gate_plastic"])
    def test_reset_cannot_bypass_a_stuck_sensor(self):
        self.c.step(0, start=True)
        self.c.step(100, sensor=True, kind=2)
        self.assertEqual(self.c.step(3100, sensor=True, kind=2)["fault"], "SENSOR_STUCK")
        blocked = self.c.step(3200, sensor=True, kind=2, reset=True)
        self.assertEqual(blocked["state"], "FAULT")
        self.assertEqual(blocked["event"], "reset_blocked_sensor")
        self.assertEqual(self.c.step(3300, reset=True)["state"], "STOPPED")
        self.assertTrue(self.c.step(3400, start=True)["belt"])
    def test_reset_cannot_bypass_an_unknown_class_still_at_the_eye(self):
        self.c.step(0, start=True)
        self.c.step(100, sensor=True, kind=0)
        self.assertEqual(self.c.step(200, sensor=True, kind=0, reset=True)["state"], "FAULT")
        self.assertEqual(self.c.step(300, reset=True)["state"], "STOPPED")
    def test_stop_clears_the_gate_output_and_timer(self):
        self.c.step(0, start=True)
        self.c.step(100, sensor=True, kind=1)
        stopped = self.c.step(200, stop=True)
        self.assertFalse(stopped["gate_plastic"])
        self.assertEqual(stopped["timers"]["gate_remaining_ms"], 0)

class ConveyorTests(unittest.TestCase):
    def setUp(self):
        self.model = Conveyor(BINARY)
    def tearDown(self):
        self.model.close()
    def test_both_item_classes_reach_correct_bins(self):
        self.model.command("add_plastic")
        self.model.command("add_other")
        self.model.command("start")
        for _ in range(110):
            self.model.tick()
        result = self.model.snapshot()
        self.assertEqual((result["plastic"], result["other"]), (1, 1))
        self.assertEqual(result["qnx"], "not validated")
        self.assertEqual(result["modbus"], "not connected")
        self.assertEqual(result["mqtt"], "not connected")
    def test_fault_freezes_item_and_reset_does_not_restart(self):
        self.model.command("add_plastic")
        self.model.command("start")
        for _ in range(20):
            self.model.tick()
        self.model.command("jam")
        position = self.model.snapshot()["item"]["position"]
        for _ in range(10):
            self.model.tick()
        self.assertEqual(self.model.snapshot()["item"]["position"], position)
        self.model.command("clear_jam")
        self.model.command("reset")
        self.assertEqual(self.model.snapshot()["controller"]["state"], "STOPPED")
    def test_queue_and_events_are_bounded(self):
        for _ in range(12):
            self.model.command("add_plastic")
        with self.assertRaises(ValueError):
            self.model.command("add_other")
        self.assertEqual(self.model.snapshot()["queued"], 12)
        for _ in range(100):
            self.model.log("bounded")
        self.assertEqual(len(self.model.snapshot()["events"]), 60)
    def test_queuing_an_item_does_not_command_the_gate(self):
        self.model.command("add_plastic")
        self.assertFalse(self.model.snapshot()["controller"]["gate_plastic"])
        self.model.command("start")
        for _ in range(29):
            self.model.tick()
        self.assertFalse(self.model.snapshot()["controller"]["inputs"]["photoeye"])
        self.assertFalse(self.model.snapshot()["controller"]["gate_plastic"])
        self.model.tick()
        result = self.model.snapshot()["controller"]
        self.assertTrue(result["inputs"]["photoeye"])
        self.assertTrue(result["gate_plastic"])
    def test_photoeye_exercise_requires_release_reset_and_start(self):
        self.model.command("start")
        self.model.command("hold_sensor")
        for _ in range(30):
            self.model.tick()
        self.assertEqual(self.model.snapshot()["controller"]["fault"], "SENSOR_STUCK")
        self.model.command("reset")
        self.assertEqual(self.model.snapshot()["controller"]["state"], "FAULT")
        self.model.command("release_sensor")
        self.model.command("reset")
        self.assertEqual(self.model.snapshot()["controller"]["state"], "STOPPED")
        self.model.command("start")
        self.assertTrue(self.model.snapshot()["controller"]["belt"])
    def test_a_shorter_gate_timer_changes_the_actual_simulated_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            custom = Path(tmp) / "short-gate-controller"
            subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra", "-Werror",
                            "-DEVERYWARE_GATE_HOLD_MS=50", "-I", str(ROOT / "src"),
                            str(ROOT / "src/controller.c"), str(ROOT / "src/runner.c"),
                            "-o", str(custom)], check=True, capture_output=True, text=True)
            model = Conveyor(custom)
            try:
                model.command("add_plastic")
                model.command("start")
                for _ in range(50):
                    model.tick()
                result = model.snapshot()
                self.assertEqual(result["controller"]["timers"]["gate_hold_ms"], 50)
                self.assertEqual((result["plastic"], result["other"]), (0, 1))
            finally:
                model.close()

if __name__ == "__main__":
    unittest.main()


