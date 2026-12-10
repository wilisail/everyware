"""Recipes exercise real components; recorded C rows also replay independently."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.replay import ScenarioWorkbench, catalogue, run_recipe, validate_recipe, verify_core_report

BINARY = ROOT / "build/host/conveyor-controller"


def small_recipe():
    return {"schema": 1, "id": "small-check", "title": "Check initial state",
            "description": "One small data-only scenario", "steps": [
                {"check": {"controller.state": "STOPPED"}, "focus": "plc", "note": "Controller starts stopped"}]}


class ReplayTests(unittest.TestCase):
    def test_all_five_builtin_scenarios_pass_live_integration_and_core_replay(self):
        cases = catalogue()
        self.assertEqual(set(cases), {"mixed-sort", "jam-recovery", "modbus-loss", "mqtt-loss", "stuck-eye"})
        for name, recipe in cases.items():
            with self.subTest(scenario=name):
                report = run_recipe(BINARY, recipe)
                self.assertTrue(report["passed"], report["checks"])
                self.assertEqual(report["status"], "completed")
                self.assertTrue(report["core_trace_complete"])
                self.assertLessEqual(len(report["core_trace"]), 512)
                self.assertTrue(verify_core_report(BINARY, report)["passed"])
                self.assertFalse(report["qnx_runtime_validated"])

    def test_invalid_recipe_is_rejected_before_discarding_current_model(self):
        workbench = ScenarioWorkbench(BINARY)
        try:
            workbench.command("add_other")
            pid = workbench.model.controller.process.pid
            invalid = small_recipe()
            invalid["steps"][0] = {"command": "run_shell", "focus": "plc", "note": "Not allowed"}
            with self.assertRaises(ValueError):
                workbench.replay_action("import", recipe=invalid)
            self.assertEqual(workbench.model.controller.process.pid, pid)
            self.assertEqual(workbench.snapshot()["queued"], 1)
            workbench.replay_action("import", recipe=small_recipe())
            self.assertNotEqual(workbench.model.controller.process.pid, pid)
            self.assertEqual(workbench.snapshot()["queued"], 0)
            self.assertEqual(workbench.export_recipe(), small_recipe())
        finally:
            workbench.close()

    def test_recipe_schema_rejects_unsafe_unknown_or_unbounded_actions(self):
        invalid_steps = [
            {"command": "exec", "focus": "plc", "note": "Unsupported"},
            {"check": {"__class__": "anything"}, "focus": "hmi", "note": "Unsupported field"},
            {"advance_ms": 31000, "focus": "plc", "note": "Too long"},
            {"check": {"plastic": True}, "focus": "hmi", "note": "Boolean is not an integer count"},
            {"check": {"plastic": 0}, "focus": [], "note": "Wrong focus type"},
            {"wait_for": {"mqtt.connected": True}, "timeout_s": 60, "focus": "mqtt", "note": "Too long"},
        ]
        for step in invalid_steps:
            recipe = small_recipe()
            recipe["steps"][0] = step
            with self.subTest(step=step), self.assertRaises(ValueError):
                validate_recipe(recipe)
        recipe = small_recipe()
        recipe["steps"] += [{"advance_ms": 30000, "focus": "plc", "note": "Budget"}] * 2
        with self.assertRaises(ValueError):
            validate_recipe(recipe)
        recipe = small_recipe()
        recipe["description"] = "x" * 25000
        with self.assertRaises(ValueError):
            validate_recipe(recipe)

    def test_next_step_advances_only_one_operation_and_pause_freezes_virtual_time(self):
        recipe = small_recipe()
        recipe["steps"] = [
            {"command": "add_plastic", "focus": "hmi", "note": "Queue"},
            {"command": "start", "focus": "plc", "note": "Start"},
            {"advance_ms": 1000, "focus": "plc", "note": "Move"},
            {"check": {"item.present": True}, "focus": "hmi", "note": "Inspect"}]
        workbench = ScenarioWorkbench(BINARY, recipe=recipe)
        try:
            for expected_index in (1, 2):
                workbench.replay_action("step")
                workbench.tick()
                self.assertEqual(workbench.run.index, expected_index)
                self.assertEqual(workbench.run.mode, "paused")
            self.assertEqual(workbench.model.now, 0)
            self.assertEqual(workbench.model.output["state"], "RUNNING")
            workbench.replay_action("play", review_checks=False)
            workbench.tick()
            workbench.replay_action("pause")
            position = workbench.model.item["position"]
            for _ in range(5):
                workbench.tick()
            self.assertEqual(workbench.model.now, 100)
            self.assertEqual(workbench.model.item["position"], position)
            self.assertEqual(workbench.model.output["state"], "RUNNING")
            workbench.replay_action("step")
            for _ in range(9):
                workbench.tick()
            self.assertEqual(workbench.run.index, 3)
            self.assertEqual(workbench.run.mode, "paused")
            self.assertEqual(workbench.model.now, 1000)
        finally:
            workbench.close()

    def test_manual_stop_interrupts_automation_and_is_not_overridden_by_later_steps(self):
        workbench = ScenarioWorkbench(BINARY, recipe=catalogue()["mixed-sort"])
        try:
            workbench.replay_action("play", review_checks=False)
            workbench.tick()  # First item queued, later Start not yet executed.
            workbench.command("stop")
            for _ in range(15):
                workbench.tick()
            self.assertEqual(workbench.run.mode, "interrupted")
            self.assertEqual(workbench.model.output["state"], "STOPPED")
            self.assertEqual(workbench.model.snapshot()["queued"], 1)
            self.assertFalse(workbench.report()["passed"])
        finally:
            workbench.close()

    def test_failed_expectation_records_actual_values_without_inventing_a_pass(self):
        recipe = small_recipe()
        recipe["steps"][0]["check"] = {"plastic": 1}
        workbench = ScenarioWorkbench(BINARY, recipe=recipe)
        try:
            workbench.replay_action("play", review_checks=False)
            workbench.tick()
            report = workbench.report()
            self.assertFalse(report["passed"])
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["checks"][0]["fields"][0]["actual"], 0)
            self.assertEqual(workbench.model.output["state"], "STOPPED")
        finally:
            workbench.close()

    def test_changed_expected_decision_and_source_hash_are_detected(self):
        workbench = ScenarioWorkbench(BINARY, recipe=small_recipe())
        try:
            workbench.replay_action("play", review_checks=False)
            workbench.tick()
            original = workbench.report()
            self.assertTrue(verify_core_report(BINARY, original)["passed"])
            modified = deepcopy(original)
            modified["core_trace"][0]["expected"]["state"] = "RUNNING"
            result = verify_core_report(BINARY, modified)
            self.assertFalse(result["passed"])
            self.assertEqual(result["mismatches"][0]["row"], 1)
            modified = deepcopy(original)
            modified["controller_source_sha256"] = "wrong"
            self.assertFalse(verify_core_report(BINARY, modified)["passed"])
        finally:
            workbench.close()

    def test_incomplete_or_invalid_controller_trace_cannot_verify(self):
        workbench = ScenarioWorkbench(BINARY, recipe=small_recipe())
        try:
            workbench.replay_action("play", review_checks=False)
            workbench.tick()
            original = workbench.report()
            clipped = deepcopy(original)
            clipped["core_trace_complete"] = False
            with self.assertRaises(ValueError):
                verify_core_report(BINARY, clipped)
            invalid = deepcopy(original)
            invalid["core_trace"][0]["input_csv"] = "0,0,0,0,0,1,0,0\nextra"
            with self.assertRaises(ValueError):
                verify_core_report(BINARY, invalid)
            too_many = deepcopy(original)
            too_many["core_trace"] *= 513
            with self.assertRaises(ValueError):
                verify_core_report(BINARY, too_many)
        finally:
            workbench.close()


if __name__ == "__main__":
    unittest.main()
