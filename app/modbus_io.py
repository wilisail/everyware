"""Loopback Modbus device and gateway, using pyModbusTCP rather than a custom codec."""
from __future__ import annotations

from collections import deque
import socket
import time

try:
    from pyModbusTCP.client import ModbusClient
    from pyModbusTCP.server import DataBank, ModbusServer
except ImportError as exc:
    raise ImportError("Use python3 tools/workbench.py serve or test to prepare the cloud runtime.") from exc


HOST = "127.0.0.1"
DEFAULT_PORT = 1502
UNIT_ID = 1
INPUT_COUNT = 9
HOLDING_COUNT = 6
COIL_COUNT = 2
FAULT_CODES = {"": 0, "JAM": 1, "INPUT_LINK_LOST": 2,
               "UNKNOWN_ITEM_CLASS": 3, "SENSOR_STUCK": 4, "CLOCK_REGRESSION": 5}
REGISTER_MAP = [
    ("input", 0, "photoeye", "0 clear / 1 present"),
    ("input", 1, "item_kind", "0 unknown / 1 plastic / 2 other"),
    ("input", 2, "jam", "0 clear / 1 jam"),
    ("input", 3, "device_ready", "0 unavailable / 1 ready"),
    ("input", 4, "plastic_count_high", "High word of unsigned 32-bit count"),
    ("input", 5, "plastic_count_low", "Low word of unsigned 32-bit count"),
    ("input", 6, "other_count_high", "High word of unsigned 32-bit count"),
    ("input", 7, "other_count_low", "Low word of unsigned 32-bit count"),
    ("input", 8, "queued", "Waiting items, 0 to 12"),
    ("holding", 0, "controller_state", "0 STOPPED / 1 RUNNING / 2 FAULT"),
    ("holding", 1, "fault_code", "0 none / 1 jam / 2 link / 3 class / 4 eye / 5 clock"),
    ("holding", 2, "gate_hold_ms", "Configured gate pulse, milliseconds"),
    ("holding", 3, "gate_remaining_ms", "Remaining gate pulse, milliseconds"),
    ("holding", 4, "sensor_timeout_ms", "Configured eye timeout, milliseconds"),
    ("holding", 5, "sensor_elapsed_ms", "Active-eye elapsed time, milliseconds"),
    ("coil", 0, "belt_run", "0 stop / 1 run"),
    ("coil", 1, "gate_plastic", "0 other / 1 plastic"),
]


class ModbusUnavailable(RuntimeError):
    pass


class TracedClient(ModbusClient):
    """Observe the library's actual sent/received frames; keep only a small tail."""
    def __init__(self, port):
        self.frames = deque(maxlen=16)
        self.tx_frames = self.rx_frames = 0
        super().__init__(host=HOST, port=port, unit_id=UNIT_ID, timeout=0.2,
                         auto_open=True, auto_close=False)

    def on_tx_rx(self, frame, is_tx):
        if is_tx:
            self.tx_frames += 1
        else:
            self.rx_frames += 1
        self.frames.append({"direction": "TX" if is_tx else "RX",
                            "transaction_id": int.from_bytes(frame[:2], "big"),
                            "function": frame[7] if len(frame) > 7 else None,
                            "bytes": len(frame), "hex": frame.hex(" ")})


def free_loopback_port():
    """Tests request an ephemeral port; the preview uses the explicit 1502 default."""
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


def register_rows(inputs, holding, coils):
    spaces = {"input": inputs, "holding": holding, "coil": coils}
    rows = []
    for space, address, name, meaning in REGISTER_MAP:
        values = spaces[space]
        rows.append({"space": space, "address": address, "name": name,
                     "meaning": meaning, "value": values[address] if values is not None else None})
    return rows


class ModbusIO:
    def __init__(self, port=DEFAULT_PORT):
        self.port = port or free_loopback_port()
        self.bank = DataBank(coils_size=COIL_COUNT, d_inputs_size=0,
                             h_regs_size=HOLDING_COUNT, i_regs_size=INPUT_COUNT)
        self.server = ModbusServer(host=HOST, port=self.port, no_block=True, data_bank=self.bank)
        self.client = TracedClient(self.port)
        self.connected = False
        self.error = "No completed exchange yet"
        self.last_inputs = self.last_holding = self.last_coils = None
        self.sample_time_ms = None
        self.exchanges = self.failures = 0
        self.model_fail_stop = False
        self.start()

    def start(self):
        try:
            self.server.start()
        except ModbusServer.NetworkError as exc:
            raise RuntimeError(f"Cannot bind Modbus {HOST}:{self.port}; choose --modbus-port: {exc}") from exc
        deadline = time.monotonic() + 1
        while not self.server.is_run and time.monotonic() < deadline:
            time.sleep(0.002)
        if not self.server.is_run:
            raise RuntimeError("Loopback Modbus server did not start")

    def publish_inputs(self, *, sensor, kind, jam, plastic, other, queued):
        # Local device-owned memory represents the plant. Gateway reads use TCP below.
        values = [int(sensor), kind, int(jam), 1,
                  (plastic >> 16) & 0xffff, plastic & 0xffff,
                  (other >> 16) & 0xffff, other & 0xffff, queued]
        self.bank.set_input_registers(0, values)

    def _failed(self, operation):
        self.connected = False
        self.failures += 1
        self.error = operation + ": " + self.client.last_error_as_txt
        self.client.close()
        self.safe_stop()
        raise ModbusUnavailable(self.error)

    def read_inputs(self):
        values = self.client.read_input_registers(0, INPUT_COUNT)
        if values is None:
            self._failed("Read inputs")
        return values

    def write_outputs(self, output, inputs, now_ms):
        coils = [output["belt"], output["gate_plastic"]]
        timers = output["timers"]
        holding = [{"STOPPED": 0, "RUNNING": 1, "FAULT": 2}[output["state"]],
                   FAULT_CODES.get(output["fault"], 65535),
                   *[min(65535, timers[k]) for k in
                     ("gate_hold_ms", "gate_remaining_ms", "sensor_timeout_ms", "sensor_elapsed_ms")]]
        if not self.client.write_multiple_coils(0, coils):
            self._failed("Write actuator coils")
        if not self.client.write_multiple_registers(0, holding):
            self._failed("Write controller status")
        read_coils = self.client.read_coils(0, COIL_COUNT)
        read_holding = self.client.read_holding_registers(0, HOLDING_COUNT)
        if read_coils is None or read_holding is None:
            self._failed("Read back outputs")
        if read_coils != coils or read_holding != holding:
            self.connected = False
            self.error = "Output readback differs from the controller command"
            self.failures += 1
            self.safe_stop()
            raise ModbusUnavailable(self.error)
        self.last_inputs, self.last_holding, self.last_coils = list(inputs), read_holding, read_coils
        self.sample_time_ms = now_ms
        self.connected, self.error, self.model_fail_stop = True, "", False
        self.exchanges += 1

    def safe_stop(self):
        # Explicit simulator-local fail-stop, not a pretend successful Modbus write.
        # A real device needs its own engineered communications-loss response.
        self.bank.set_coils(0, [False, False])
        self.model_fail_stop = True

    def actuator_outputs(self):
        return self.bank.get_coils(0, COIL_COUNT)

    def disconnect(self):
        self.client.close()
        self.safe_stop()
        self.server.stop()
        deadline = time.monotonic() + 1
        while self.server.is_run and time.monotonic() < deadline:
            time.sleep(0.002)
        self.connected = False
        self.error = "Modbus server stopped for exercise"

    def snapshot(self):
        return {"endpoint": f"{HOST}:{self.port}", "unit_id": UNIT_ID,
                "connected": self.connected, "server_running": self.server.is_run,
                "error": self.error, "stale": not self.connected,
                "sample_time_ms": self.sample_time_ms,
                "successful_exchanges": self.exchanges, "failed_exchanges": self.failures,
                "tx_frames": self.client.tx_frames, "rx_frames": self.client.rx_frames,
                "frames": list(self.client.frames),
                "input_registers": self.last_inputs, "holding_registers": self.last_holding,
                "coils": self.last_coils,
                "registers": register_rows(self.last_inputs, self.last_holding, self.last_coils),
                "model_fail_stop": self.model_fail_stop}

    def close(self):
        self.client.close()
        self.safe_stop()
        self.server.stop()


def inspect_device(port=DEFAULT_PORT):
    """Independent observer: real register/coil reads, without changing outputs."""
    client = TracedClient(port)
    try:
        inputs = client.read_input_registers(0, INPUT_COUNT)
        holding = client.read_holding_registers(0, HOLDING_COUNT)
        coils = client.read_coils(0, COIL_COUNT)
        ok = inputs is not None and holding is not None and coils is not None
        return {"connected": ok, "endpoint": f"{HOST}:{port}", "unit_id": UNIT_ID,
                "error": "" if ok else client.last_error_as_txt,
                "registers": register_rows(inputs, holding, coils), "frames": list(client.frames)}
    finally:
        client.close()
