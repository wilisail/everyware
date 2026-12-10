# Part 3 — MQTT status, events and broker-loss exercise

[Workbench](../README.md) · [Architecture](architecture.md) · [Security notes](security-boundaries.md) · [MQTT implementation](../app/mqtt_io.py)

**Assistant preparation complete, 10 December 2026 — cumulative delivery 29/100.** A real aMQTT 0.12.2 broker and two Paho 2.2.0 clients run on cloud Linux. One publishes; the other subscribes. The browser's MQTT panel shows messages received by the subscriber through the HTTP API. It does not manufacture received messages from the controller state.

That is the Part 3 checkpoint. Subsequent guides add [HMI/SCADA supervision](hmi-supervision.md) and the [browser Scenario lab](replay-scenarios.md) without changing MQTT's telemetry-only policy. See the [checklist](assistant-first-checklist.md) for current progress.

## Roles and topics

The existing C/Modbus path still operates the belt. MQTT reports selected status/events. There is **no MQTT control-command handler**. Losing MQTT does not clear, stop, reset or start the controller. Losing Modbus still invokes its separate latched-fault response.

| Topic | Contents | Delivery choice | What it means |
| --- | --- | --- | --- |
| `everyware/demo/line1/status` | State, fault, device belt/gate, Modbus connection and bin counts | QoS 0; retained; at most once per second | A new subscriber can receive the last stored status; it must still assess freshness |
| `everyware/demo/line1/events` | Operational log events and structured `item_sorted` events | QoS 0; not retained | Best-effort live events; a late/offline subscriber does not receive event history |
| `everyware/demo/line1/availability` | Publisher online/offline indication | QoS 0; retained; offline Last Will | Publisher presence signal; not proof that process values are fresh or the line is safe |

Messages include a schema/type, producer run ID and UTC send time. Events also have IDs; sorted-item events identify the item, chosen route and counts. A sample event is:

```json
{
  "schema": 1,
  "type": "event",
  "run_id": "example-run",
  "sent_at": "2026-12-10T00:00:00+00:00",
  "event": "item_sorted",
  "event_id": "example-run:7",
  "time_ms": 4600,
  "item_id": 1,
  "item_kind": 1,
  "route": "plastic",
  "counts": {"plastic": 1, "other": 0}
}
```

This JSON illustrates the schema; actual messages in the panel carry their generated values. The Last Will payload is prepared at connection time; its `sent_at` value therefore does not measure the time an outage occurred. A stopped broker cannot broadcast a Last Will while it is offline. The displayed stale/connection state is what makes that exercise visible.

QoS 0 is intentionally simple and best effort [1]. It is not guaranteed delivery, exactly-once processing, financial evidence or a persistent event log. The broker keeps retained values only in memory and loses them when restarted. The publisher supplies a fresh status after reconnection; events skipped during an outage are not reconstructed.

## Start later in Codespaces

Stop an older preview with **Ctrl+C**, then:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Startup installs missing pinned packages into the cloud `.venv`, builds C and starts HTTP, Modbus and MQTT. It needs no Docker daemon, administrator package installation, public broker or broker account. The libraries have transitive Python dependencies; their installation stays in the cloud checkout. No model is downloaded and no new Windows/WSL setup is required.

Open **Ports → 8000 → Open in Browser**. Keep that preview private. **Do not forward ports 1502 or 1883.** MQTT binds to **127.0.0.1:1883** with anonymous/plain-TCP access for this single-user simulation. Loopback is not a substitute for identity, TLS or topic permissions in a real installation; see the [security map](security-boundaries.md).

If another application occupies a port, stop the older preview or choose explicit alternatives:

```sh
python3 tools/workbench.py serve --modbus-port 1503 --mqtt-port 1884
```

## Your later exercise — 10–15 minutes

1. Open the **MQTT: publish → broker → subscriber** panel. Within a few seconds, publisher/subscriber should connect and status should become fresh.
2. Expand the received messages. Queue one plastic and one other item, start and inspect a structured `item_sorted` event. Compare its route/counts to the HMI; allow up to a second for the status heartbeat.
3. Queue another item and click **Stop MQTT broker**. Keep the belt running. The MQTT panel must become stale while Modbus stays connected and the item still reaches a bin. The main HMI remains available because it uses HTTP.
4. Observe **Skipped events**. Events without a publisher connection, or beyond the bounded queue, are counted rather than saved indefinitely. A few startup events may also be skipped before the first connection.
5. Click **Restart MQTT broker**. Reconnection and subscription renewal take a few seconds. A new status brings the current bin counts; missed events are not replayed. This messaging exercise does not require a controller Reset.
6. Contrast that with **Disconnect Modbus**, which must stop the model, latch a fault and require reconnect/reset/separate Start.

The panel's status age is time since its subscriber received a status. It marks data stale when that age exceeds three seconds or any required broker/client/subscription connection is down. On this owned broker the producer sends a one-second heartbeat. This is a useful liveness check, **not authentication or a complete timestamp/replay defence** against a rogue publisher.

## Optional independent subscription

With the preview running, use a second Codespaces terminal:

```sh
python3 tools/workbench.py watch --seconds 5
```

The command subscribes over actual MQTT, collects at most 24 messages and prints JSON after the bounded observation window. It never publishes commands. Add `--mqtt-port 1884` if using a custom port. A late subscription sees retained status/availability, not old events. A failed/unavailable connection exits nonzero.

## Resource and evidence boundaries

- One broker thread, one telemetry worker and two library-managed client network threads.
- At most 24 application-queued events and 24 received messages; overflow/offline events are counted as skipped.
- Status is coalesced to the latest values and published at most once per second. The worker checks socket backpressure before queuing another normal publish.
- Payload/envelope checks protect this subscriber's display path; they do not make an anonymous broker authenticated or a full message firewall.
- No broker disk persistence, database, ML runtime or external cloud service is added.
- Ctrl+C shuts down this app's clients/broker. Separately **Stop codespace** when finished; closing a tab does not stop cloud compute.

The live development-cloud exercise sampled a peak **27.7 MiB RSS** for the preview application plus its native C child. This excludes the browser, IDE, SDK and the temporary verification process. It is one environment's observation, not a capacity guarantee for every Codespace.

At the Part 3 checkpoint, the development cloud passed **32 controller/protocol tests**, including six MQTT checks: received sorting/count messages, broker-loss independence and fresh recovery, retained data for a late independent subscriber, absence of an MQTT-to-control handler, invalid/oversized telemetry rejection, and bounded event queuing. The combined command also runs subsequent supervision/replay checks; see the checklist for current results. A live HTTP/independent-subscriber exercise and browser-script checks additionally validate the demo path. Test commands:

```sh
python3 tools/workbench.py test
```

Your guided review remains pending. QNX compilation/runtime remain unvalidated. The current broker, clients and gateway run on Linux; no MQTT stack port to QNX is claimed.

## Primary sources and licences

1. [OASIS MQTT 3.1.1 specification](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html): protocol semantics, retained messages and Will behaviour.
2. [aMQTT broker API](https://amqtt.readthedocs.io/en/latest/references/broker/) and [configuration](https://amqtt.readthedocs.io/en/latest/references/broker_config/): the reused broker implementation.
3. [Eclipse Paho Python client documentation](https://eclipse.dev/paho/clients/python/docs/): client callbacks, network loops and reconnection.
4. [NOTICE](../NOTICE): dependency versions and retained upstream licence texts.
