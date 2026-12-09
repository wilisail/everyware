"""Real loopback TCP integration; no physical device or paid service is required."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.server import Conveyor
from app.modbus_io import COIL_COUNT, HOLDING_COUNT, INPUT_COUNT, TracedClient, inspect_device

BINARY = ROOT / "build/host/conveyor-controller"


class ModbusTests(unittest.TestCase):
    def setUp(self):
        self.model = Conveyor(BINARY)
        self.observer = TracedClient(self.model.io.port)

    def tearDown(self):
        self.observer.close()
        self.model.close()

    def test_independent_client_reads_the_sensor_that_drives_the_gate(self):
        self.model.command("add_plastic")
        self.model.command("start")
        for _ in range(30):
            self.model.tick()
        inputs = self.observer.read_input_registers(0, INPUT_COUNT)
        coils = self.observer.read_coils(0, COIL_COUNT)
        holding = self.observer.read_holding_registers(0, HOLDING_COUNT)
        self.assertEqual(inputs[:4], [1, 1, 0, 1])
        self.assertEqual(coils, [True, True])
        self.assertEqual(holding[:3], [1, 0, 500])
        self.assertEqual(self.model.snapshot()["controller"]["inputs"]["item_kind"], inputs[1])

    def test_readback_and_frames_are_actual_protocol_exchanges(self):
        self.model.command("start")
        data = self.model.snapshot()["modbus_io"]
        self.assertGreater(data["successful_exchanges"], 0)
        self.assertEqual(data["tx_frames"], data["rx_frames"])
        self.assertTrue({1, 3, 4, 15, 16}.issubset({frame["function"] for frame in data["frames"]}))
        tx = {f["transaction_id"]: f for f in data["frames"] if f["direction"] == "TX"}
        for frame in data["frames"]:
            raw = bytes.fromhex(frame["hex"])
            self.assertEqual(int.from_bytes(raw[2:4], "big"), 0)  # MBAP protocol ID
            self.assertEqual(int.from_bytes(raw[4:6], "big"), len(raw) - 6)
            self.assertEqual(raw[6], 1)
            if frame["direction"] == "RX" and frame["transaction_id"] in tx:
                self.assertEqual(frame["function"], tx[frame["transaction_id"]]["function"])
        self.assertLessEqual(len(data["frames"]), 16)

    def test_real_disconnect_freezes_and_requires_reset_then_fresh_start(self):
        self.model.command("add_plastic")
        self.model.command("start")
        for _ in range(10):
            self.model.tick()
        position = self.model.item["position"]
        self.model.command("disconnect")
        self.assertFalse(inspect_device(self.model.io.port)["connected"])
        for _ in range(5):
            self.model.tick()
        result = self.model.snapshot()
        self.assertEqual(result["item"]["position"], position)
        self.assertEqual(result["controller"]["fault"], "INPUT_LINK_LOST")
        self.assertTrue(result["modbus_io"]["stale"])
        self.assertFalse(result["actuators"]["belt"])
        self.model.command("reset")
        self.assertEqual(self.model.output["state"], "FAULT")
        self.model.command("reconnect")
        self.assertTrue(self.model.io.connected)
        self.assertEqual(self.model.output["state"], "FAULT")
        self.model.command("reset")
        self.assertEqual(self.model.output["state"], "STOPPED")
        self.model.command("start")
        for _ in range(45):
            self.model.tick()
        self.assertEqual(self.model.plastic, 1)

    def test_failed_coil_write_does_not_fall_back_to_direct_controller_outputs(self):
        with patch.object(self.model.io.client, "write_multiple_coils", return_value=False):
            self.model.command("start")
        data = self.model.snapshot()
        self.assertEqual(data["controller"]["state"], "FAULT")
        self.assertEqual(data["controller"]["fault"], "INPUT_LINK_LOST")
        self.assertFalse(data["actuators"]["belt"])
        self.assertTrue(data["modbus_io"]["model_fail_stop"])
        self.model.tick()
        self.assertTrue(self.model.io.connected)
        self.assertEqual(self.model.output["state"], "FAULT")

    def test_counts_use_two_words_and_do_not_wrap_at_65535(self):
        self.model.plastic, self.model.other = 65537, 131074
        self.model.control()
        registers = self.observer.read_input_registers(4, 4)
        self.assertEqual(registers, [1, 1, 2, 2])

    def test_out_of_map_address_returns_modbus_exception_and_server_recovers(self):
        self.assertIsNone(self.observer.read_input_registers(INPUT_COUNT, 1))
        self.assertEqual(self.observer.last_except, 2)  # Illegal data address
        self.assertEqual(self.observer.read_input_registers(0, 1), [0])
        self.assertIsNone(self.observer.read_coils(COIL_COUNT, 1))

    def test_input_registers_are_not_holding_registers(self):
        self.model.command("hold_sensor")
        self.assertEqual(self.observer.read_input_registers(0, 1), [1])
        self.assertEqual(self.observer.read_holding_registers(0, 1), [0])

    def test_read_only_inspector_does_not_change_outputs(self):
        self.model.command("start")
        before = self.model.io.actuator_outputs()
        result = inspect_device(self.model.io.port)
        self.assertTrue(result["connected"])
        self.assertEqual(before, self.model.io.actuator_outputs())
        self.assertEqual({f["function"] for f in result["frames"]}, {1, 3, 4})


if __name__ == "__main__":
    unittest.main()
