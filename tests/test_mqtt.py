"""Real MQTT broker/client integration and separation from the control path."""
import json
from pathlib import Path
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.server import Conveyor
from app.mqtt_io import EVENT_TOPIC, STATUS_TOPIC, TOPIC_ROOT, client_for, watch_device

BINARY = ROOT / "build/host/conveyor-controller"


class MqttTests(unittest.TestCase):
    def setUp(self):
        self.model = Conveyor(BINARY, mqtt_port=0)
        self.await_condition(lambda: not self.data()["stale"])

    def tearDown(self):
        self.model.close()

    def data(self):
        return self.model.snapshot()["mqtt_io"]

    def await_condition(self, condition, seconds=5):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if condition():
                return
            time.sleep(0.02)
        self.fail("MQTT condition timed out")

    def sort_one(self):
        self.model.command("add_plastic")
        self.model.command("start")
        for _ in range(50):
            self.model.tick()

    def test_sorted_item_event_and_counts_arrive_via_broker(self):
        self.sort_one()
        self.await_condition(lambda: any(m["payload"].get("event") == "item_sorted" for m in self.data()["messages"]))
        event = next(m for m in self.data()["messages"] if m["payload"].get("event") == "item_sorted")
        self.assertEqual(event["topic"], EVENT_TOPIC)
        self.assertEqual(event["payload"]["route"], "plastic")
        self.assertFalse(event["retained"])
        self.await_condition(lambda: self.data()["last_status"]["payload"]["counts"]["plastic"] == 1)
        self.assertEqual(self.data()["last_status"]["topic"], STATUS_TOPIC)

    def test_broker_loss_does_not_stop_control_and_fresh_counts_recover(self):
        before = self.data()["last_status"]
        self.model.command("mqtt_disconnect")
        self.model.command("add_plastic")
        self.model.command("add_other")
        self.model.command("start")
        for _ in range(110):
            self.model.tick()
        state = self.model.snapshot()
        self.assertEqual((state["plastic"], state["other"]), (1, 1))
        self.assertEqual(state["controller"]["state"], "RUNNING")
        self.assertTrue(state["modbus_io"]["connected"])
        self.assertTrue(state["mqtt_io"]["stale"])
        self.assertEqual(state["mqtt_io"]["last_status"], before)
        self.assertGreater(state["mqtt_io"]["dropped_events"], 0)
        self.assertEqual(state["mqtt_io"]["pending_events"], 0)
        self.model.command("mqtt_reconnect")
        self.await_condition(lambda: not self.data()["stale"] and self.data()["last_status"]["payload"]["counts"] == {"plastic": 1, "other": 1})
        self.assertFalse(any(m["payload"].get("event") == "item_sorted" for m in self.data()["messages"]))

    def test_independent_late_subscriber_gets_retained_status_not_old_events(self):
        self.sort_one()
        self.await_condition(lambda: self.data()["last_status"]["payload"]["counts"]["plastic"] == 1)
        self.await_condition(lambda: self.data()["pending_events"] == 0)
        result = watch_device(self.model.telemetry.broker.port, seconds=0.4)
        self.assertTrue(result["connected"])
        retained = [m for m in result["messages"] if m["topic"] == STATUS_TOPIC and m["retained"]]
        self.assertTrue(retained)
        self.assertEqual(retained[0]["payload"]["counts"]["plastic"], 1)
        self.assertFalse(any(m["topic"] == EVENT_TOPIC for m in result["messages"]))

    def with_external_publisher(self, action):
        client = client_for(self.model.telemetry.broker.port, "everyware-test-external")
        try:
            client.connect("127.0.0.1", self.model.telemetry.broker.port, keepalive=5)
            client.loop_start()
            self.await_condition(client.is_connected)
            action(client)
        finally:
            client.disconnect()
            client.loop_stop()

    def test_command_topic_has_no_controller_handler(self):
        def publish(client):
            client.publish(TOPIC_ROOT + "/command", json.dumps({"command": "start"})).wait_for_publish(timeout=1)
            time.sleep(0.1)
            self.model.tick()
            self.assertEqual(self.model.output["state"], "STOPPED")
            self.assertNotIn(TOPIC_ROOT + "/command", self.data()["latest"])
        self.with_external_publisher(publish)

    def test_malformed_and_oversized_telemetry_is_rejected(self):
        before = self.data()["rejected_messages"]
        def publish(client):
            client.publish(EVENT_TOPIC, b"invalid JSON").wait_for_publish(timeout=1)
            client.publish(EVENT_TOPIC, b"x" * 4097).wait_for_publish(timeout=1)
            self.await_condition(lambda: self.data()["rejected_messages"] >= before + 2)
            self.assertEqual(self.model.output["state"], "STOPPED")
        self.with_external_publisher(publish)

    def test_telemetry_backpressure_is_bounded(self):
        # Hold the producer lock to deterministically fill only the application queue.
        telemetry = self.model.telemetry
        with telemetry.lock:
            for number in range(50):
                telemetry.emit("test", number=number)
            self.assertLessEqual(len(telemetry.event_queue), 24)
            self.assertGreaterEqual(telemetry.dropped_events, 26)
        self.assertLessEqual(len(self.data()["messages"]), 24)


if __name__ == "__main__":
    unittest.main()
