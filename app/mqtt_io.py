"""Real loopback MQTT telemetry. No MQTT message is a conveyor control command."""
from __future__ import annotations

import asyncio
from collections import deque
from datetime import datetime, timezone
import json
import logging
import threading
import time
import uuid

from amqtt.broker import Broker
import paho.mqtt.client as mqtt

from app.modbus_io import HOST, free_loopback_port

DEFAULT_PORT = 1883
TOPIC_ROOT = "everyware/demo/line1"
STATUS_TOPIC = TOPIC_ROOT + "/status"
EVENT_TOPIC = TOPIC_ROOT + "/events"
AVAILABILITY_TOPIC = TOPIC_ROOT + "/availability"
TOPICS = {STATUS_TOPIC: "status", EVENT_TOPIC: "event", AVAILABILITY_TOPIC: "availability"}
STALE_SECONDS = 3.0


def envelope(kind, run_id, **values):
    return {"schema": 1, "type": kind, "run_id": run_id,
            "sent_at": datetime.now(timezone.utc).isoformat(), **values}


class LocalBroker:
    """Own one explicit loopback listener and its isolated asyncio thread."""
    def __init__(self, port):
        self.port = port or free_loopback_port()
        self.thread = None
        self.loop = self.stop_event = None
        self.ready = threading.Event()
        self.error = ""
        self.running = False

    async def _serve(self):
        self.loop = asyncio.get_running_loop()
        self.stop_event = asyncio.Event()
        # Anonymous/plain TCP is deliberate for this isolated, single-user demo.
        # No websockets, public listeners, persistence or default logging plugins.
        broker = Broker({
            "listeners": {"default": {"type": "tcp", "bind": f"{HOST}:{self.port}",
                                      "max_connections": 8}},
            "session_expiry_interval": 10,
            "plugins": {"amqtt.plugins.authentication.AnonymousAuthPlugin":
                        {"allow_anonymous": True}},
        })
        started = False
        try:
            await broker.start()
            started = self.running = True
            self.ready.set()
            await self.stop_event.wait()
        finally:
            self.running = False
            if started:
                await broker.shutdown()

    def _run(self):
        try:
            asyncio.run(self._serve())
        except Exception as exc:
            self.error = str(exc)
        finally:
            self.running = False
            self.ready.set()

    def start(self):
        if self.running:
            return
        if self.thread and self.thread.is_alive():
            raise RuntimeError("Previous MQTT broker has not stopped")
        logging.getLogger("amqtt").setLevel(logging.ERROR)
        self.ready.clear()
        self.error = ""
        self.thread = threading.Thread(target=self._run, name="everyware-broker", daemon=True)
        self.thread.start()
        if not self.ready.wait(4) or not self.running:
            raise RuntimeError(f"Cannot start MQTT {HOST}:{self.port}: {self.error or 'startup timed out'}")

    def stop(self):
        if self.thread and self.thread.is_alive():
            if self.loop and self.stop_event:
                self.loop.call_soon_threadsafe(self.stop_event.set)
            self.thread.join(timeout=4)
            if self.thread.is_alive():
                raise RuntimeError("MQTT broker shutdown timed out")
        self.running = False


def client_for(port, client_id):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id,
                         clean_session=True, protocol=mqtt.MQTTv311)
    client.max_queued_messages_set(16)
    client.max_inflight_messages_set(8)
    client.reconnect_delay_set(1, 2)
    client.connect_timeout = 0.5
    return client


class MqttTelemetry:
    def __init__(self, port=DEFAULT_PORT):
        self.lock = threading.RLock()
        self.run_id = uuid.uuid4().hex[:12]
        self.broker = LocalBroker(port)
        self.publisher_up = self.subscriber_up = self.subscribed = False
        self.last_status = None
        self.status_received_at = None
        self.latest = {}
        self.messages = deque(maxlen=24)
        self.event_queue = deque(maxlen=24)
        self.received = self.published = self.dropped_events = self.rejected = 0
        self.event_sequence = 0
        self.error = "Waiting for broker and MQTT clients"
        self.pending_status = None
        self.worker_stop = threading.Event()
        self.publisher = client_for(self.broker.port, "everyware-pub-" + self.run_id)
        self.subscriber = client_for(self.broker.port, "everyware-sub-" + self.run_id)
        self.publisher.will_set(AVAILABILITY_TOPIC,
                                json.dumps(envelope("availability", self.run_id, online=False)),
                                qos=0, retain=True)
        self.publisher.on_connect = self._publisher_connected
        self.publisher.on_disconnect = self._publisher_disconnected
        self.subscriber.on_connect = self._subscriber_connected
        self.subscriber.on_disconnect = self._subscriber_disconnected
        self.subscriber.on_subscribe = self._subscribed
        self.subscriber.on_message = self._message
        self.broker.start()
        for client in (self.subscriber, self.publisher):
            client.connect_async(HOST, self.broker.port, keepalive=5)
            client.loop_start()
        self.worker = threading.Thread(target=self._publish_loop, name="everyware-telemetry", daemon=True)
        self.worker.start()

    def _publisher_connected(self, client, userdata, flags, reason_code, properties):
        with self.lock:
            self.publisher_up = not reason_code.is_failure
        if self.publisher_up:
            client.publish(AVAILABILITY_TOPIC,
                           json.dumps(envelope("availability", self.run_id, online=True)),
                           qos=0, retain=True)

    def _publisher_disconnected(self, client, userdata, flags, reason_code, properties):
        with self.lock:
            self.publisher_up = False
            self.dropped_events += len(self.event_queue)
            self.event_queue.clear()

    def _subscriber_connected(self, client, userdata, flags, reason_code, properties):
        with self.lock:
            self.subscriber_up = not reason_code.is_failure
            self.subscribed = False
        if self.subscriber_up:
            client.subscribe(TOPIC_ROOT + "/#", qos=0)

    def _subscriber_disconnected(self, client, userdata, flags, reason_code, properties):
        with self.lock:
            self.subscriber_up = self.subscribed = False

    def _subscribed(self, client, userdata, mid, reason_codes, properties):
        with self.lock:
            self.subscribed = bool(reason_codes) and all(not code.is_failure for code in reason_codes)

    def _message(self, client, userdata, message):
        if message.topic not in TOPICS:
            return  # There is no inbound command handler.
        try:
            if len(message.payload) > 4096:
                raise ValueError("Oversized telemetry")
            payload = json.loads(message.payload)
            if not isinstance(payload, dict) or payload.get("schema") != 1 or payload.get("type") != TOPICS[message.topic]:
                raise ValueError("Unsupported telemetry envelope")
        except (ValueError, UnicodeDecodeError):
            with self.lock:
                self.rejected += 1
            return
        now = time.monotonic()
        entry = {"topic": message.topic, "payload": payload, "qos": message.qos,
                 "retained": message.retain, "received_at": datetime.now(timezone.utc).isoformat()}
        with self.lock:
            self.received += 1
            self.latest[message.topic] = entry
            self.messages.appendleft(entry)
            if message.topic == STATUS_TOPIC:
                self.last_status, self.status_received_at = entry, now

    def update_status(self, values):
        with self.lock:
            self.pending_status = dict(values)

    def _send(self, topic, payload, retain=False):
        with self.lock:
            if not self.broker.running or not self.publisher_up:
                return False
        result = self.publisher.publish(topic, json.dumps(payload, separators=(",", ":")), qos=0, retain=retain)
        with self.lock:
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                self.published += 1  # Accepted by the client, not proof of delivery.
                return True
            self.error = "MQTT publish was not accepted: " + mqtt.error_string(result.rc)
            return False

    def emit(self, event, **values):
        with self.lock:
            self.event_sequence += 1
            sequence = self.event_sequence
            if not self.broker.running or not self.publisher_up or len(self.event_queue) >= 24:
                self.dropped_events += 1
                return
            self.event_queue.append(envelope("event", self.run_id, event=event,
                                             event_id=f"{self.run_id}:{sequence}", **values))

    def _publish_loop(self):
        last_sent = -1.0
        while not self.worker_stop.wait(0.1):
            now = time.monotonic()
            with self.lock:
                ready = self.publisher_up and self.subscribed and self.broker.running
                values = self.pending_status
            if not ready or self.publisher.want_write():
                continue  # Do not grow Paho's QoS-0 socket queue under backpressure.
            if values is not None and now - last_sent >= 1.0:
                if self._send(STATUS_TOPIC, envelope("status", self.run_id, **values), retain=True):
                    last_sent = now
            else:
                with self.lock:
                    event = self.event_queue.popleft() if self.event_queue else None
                if event is not None and not self._send(EVENT_TOPIC, event):
                    with self.lock:
                        self.dropped_events += 1

    def disconnect(self):
        self.broker.stop()  # Stop a real listener and its actual client connections.
        with self.lock:
            self.publisher_up = self.subscriber_up = self.subscribed = False
            self.dropped_events += len(self.event_queue)
            self.event_queue.clear()
            self.error = "MQTT broker stopped for exercise; control loop continues"

    def reconnect(self):
        self.broker.start()  # Paho's network threads reconnect and re-subscribe.

    def snapshot(self):
        with self.lock:
            age = None if self.status_received_at is None else time.monotonic() - self.status_received_at
            linked = self.broker.running and self.publisher_up and self.subscriber_up and self.subscribed
            stale = not linked or age is None or age > STALE_SECONDS
            return {"enabled": True, "endpoint": f"{HOST}:{self.broker.port}",
                    "broker": "aMQTT 0.12.2", "broker_running": self.broker.running,
                    "publisher_connected": self.publisher_up, "subscriber_connected": self.subscriber_up,
                    "subscribed": self.subscribed, "connected": linked,
                    "stale": stale, "status_age_s": None if age is None else round(age, 2),
                    "error": "" if not stale else self.error or "Waiting for fresh subscriber status",
                    "topic_root": TOPIC_ROOT, "qos": 0, "received": self.received,
                    "publish_accepted": self.published, "dropped_events": self.dropped_events,
                    "pending_events": len(self.event_queue),
                    "rejected_messages": self.rejected, "last_status": self.last_status,
                    "latest": dict(self.latest), "messages": list(self.messages)}

    def close(self):
        self.worker_stop.set()
        self.worker.join(timeout=2)
        if self.publisher_up:
            self.publisher.publish(AVAILABILITY_TOPIC,
                                   json.dumps(envelope("availability", self.run_id, online=False)),
                                   qos=0, retain=True).wait_for_publish(timeout=0.3)
        for client in (self.publisher, self.subscriber):
            client.disconnect()
            client.loop_stop()
        self.broker.stop()


def watch_device(port=DEFAULT_PORT, seconds=3):
    """Independent read-only MQTT observer; bounded time and message storage."""
    messages = deque(maxlen=24)
    subscribed = threading.Event()
    client = client_for(port, "everyware-watch-" + uuid.uuid4().hex[:12])
    def connected(client, userdata, flags, reason_code, properties):
        if not reason_code.is_failure:
            client.subscribe(TOPIC_ROOT + "/#", qos=0)
    def acknowledged(client, userdata, mid, reason_codes, properties):
        if reason_codes and all(not code.is_failure for code in reason_codes):
            subscribed.set()
    def received(client, userdata, message):
        if len(message.payload) <= 4096:
            try:
                messages.append({"topic": message.topic, "payload": json.loads(message.payload),
                                 "retained": message.retain, "qos": message.qos})
            except (ValueError, UnicodeDecodeError):
                pass
    client.on_connect, client.on_subscribe, client.on_message = connected, acknowledged, received
    try:
        client.connect_async(HOST, port, keepalive=5)
        client.loop_start()
        time.sleep(seconds)
        return {"connected": client.is_connected() and subscribed.is_set(),
                "endpoint": f"{HOST}:{port}", "topic_filter": TOPIC_ROOT + "/#",
                "messages": list(messages)}
    finally:
        client.disconnect()
        client.loop_stop()
