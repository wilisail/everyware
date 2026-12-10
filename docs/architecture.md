# Everyware architecture: one line now, a recycling network later

[Workbench](../README.md) · [PLC](plc-controller.md) · [Modbus](modbus-tcp.md) · [MQTT](mqtt-telemetry.md) · [Security boundaries](security-boundaries.md)

Checkpoint: **10 December 2026**. Diagram 1 describes implemented cloud code. Diagram 2 is an imaginative extension, not additional implemented machinery, sites, integrations or AI. The current project remains one virtual plastic/other conveyor.

[Deferred single-line extension](future-expansion.md): three sequential gates for plastic, glass and metal, plus a residual/review destination. The note explains why application I/O maps, control logic, MQTT payloads and HMI/tests change while the underlying protocols and cloud services can be reused.

## Diagram 1 — the working stack

```mermaid
flowchart TD
    H["Browser HMI"] <-->|"HTTP controls and state, port 8000"| G["Python gateway and plant model"]
    G <-->|"Modbus TCP, loopback 1502"| D["Virtual device: registers and coils"]
    G <-->|"Input samples and decisions"| C["Native C controller: PLC-style scan"]
    G <-->|"Lesson commands, clock and checkpoints"| L["Optional scenario runner"]
    G -->|"MQTT status and events"| B["aMQTT broker: loopback 1883"]
    B -->|"MQTT subscription"| S["Separate Paho subscriber"]
    S -->|"Received messages via HTTP API"| H
    C -.->|"Same source; build evidence pending"| Q["QNX 8 target and qcc adapter"]
```

The **gateway and plant are logical roles in one Python process**. The plant publishes sensor/count values into the device's memory. The gateway reads that memory over actual Modbus TCP, passes an input sample to the separate C process, and writes/reads back its output coils over TCP. The plant moves and routes goods from those device coils. MQTT uses two distinct client connections plus a real broker; the subscriber panel shows actual received messages. The browser itself communicates over HTTP, not directly over MQTT.

| Piece | Job now | What it does not replace |
| --- | --- | --- |
| PLC-style C logic | Own states, gate timing, interlocks, jam/link faults and reset/start rules | A commissioned industrial PLC, mechanical safety design or executed PLC-language runtime |
| Modbus TCP | Carry sensor/register reads and belt/gate writes with readback | Control decisions, user identity or an authenticated industrial network |
| MQTT | Distribute best-effort status and events to independent subscribers | Gate timing, Modbus I/O, guaranteed delivery or a durable historian |
| HMI | Give the operator buttons, current process values, an item-specific signal trail and recovery guidance | Automatic control or a physical emergency-stop circuit |
| SCADA-style view | Combine state, counts, current alarms, independent acknowledgement and bounded transition history | Production SCADA, multi-site control or an audited database |
| Linux / QNX | Linux currently hosts the executed C program; QNX is a separate target/build milestone | Messaging, a PLC application, or evidence of QNX execution merely because an adapter exists |

**Different outages have different effects.** Loss of Modbus stops the model and latches an input-link fault. Loss of MQTT marks subscriber telemetry stale while healthy local sorting continues. Losing the browser does not issue a stop command. Stopping the Codespace stops all of this simulated equipment because the demo shares one cloud host. That host is not a production availability design.

No MQTT topic is handled as a control command. Start/Stop/Reset come from the HMI's HTTP path. The ST file is a reading comparison. QNX compilation and target OS execution remain unvalidated.

The [HMI guide](hmi-supervision.md) explains acknowledgement, cause removal, Reset and Start. Its 32-row signal trail and 40-row alarm history remain observations, not durable storage. The separate [Scenario lab](replay-scenarios.md) drives approved commands and virtual-time advances, checks actual states and exports bounded C traces. An independent host replay feeds those captured input rows to a fresh C process; it does not pretend to run QNX or replay every network packet.

## Diagram 2A — more belts inside each future factory

This material-flow sketch could be repeated in both cities. Thick arrows mean material movement, not data packets.

```mermaid
flowchart TD
    R["Recycling centre trucks"] ==>|"Batch ID and weigh-in"| IN["Receiving and inspection"]
    IN ==> A{"Belt A: plastic?"}
    A ==>|"Yes"| P["Plastic stock and quality check"]
    A ==>|"No"| B{"Belt B: glass?"}
    B ==>|"Yes"| GL["Glass stock and quality check"]
    B ==>|"No"| C{"Belt C: metal?"}
    C ==>|"Yes"| M["Metal stock and quality check"]
    C ==>|"No"| RE["Residual inspection and segregation"]
    RE ==>|"Approved fraction only"| W["Permitted energy recovery or disposal"]
    P ==> OUT["Weigh-out and outbound trucks"]
    GL ==> OUT
    M ==> OUT
    OUT ==> BUY["Material buyers"]
```

The category labels alone are not a material-recognition system. Real separation could use cameras, optical sensors, magnets, eddy-current separators, manual inspection or combinations appropriate to the stream. AI could provide a proposed class/confidence; local controls would still manage movement and exceptions. Unknown/hazardous materials need a hold/reject route. “Nonmetal” alone does not make a material suitable for incineration.

Each belt could have a local PLC/controller, photoeyes, speed sensing, gate-position feedback and bin-level signals. An occupied downstream belt or full bin would interlock its upstream feeder. Those interlocks address a problem the small demo does not model: sending more material into an already blocked stage.

## Diagram 2B — factories in Jakarta and Surabaya

These city names are illustrative. Solid arrows below represent approved operational/data exchanges; MQTT telemetry is explicitly labelled. Modbus remains inside each plant network.

```mermaid
flowchart TD
    CENTRE["Recycling centres and inbound truck bookings"] --> AIN
    CENTRE --> BIN
    subgraph JA["Jakarta factory: local operation"]
        AIN["Receiving, batch ID and weighbridge"] --> AL["Belts A to C: PLCs and local HMI"]
        AL --> AOUT["QA stock, loading and weigh-out"]
        AL <-->|"Local Modbus I/O"| AG["Site gateway and SCADA view"]
    end
    subgraph SU["Surabaya factory: local operation"]
        BIN["Receiving, batch ID and weighbridge"] --> BL["Belts A to C: PLCs and local HMI"]
        BL --> BOUT["QA stock, loading and weigh-out"]
        BL <-->|"Local Modbus I/O"| BG["Site gateway and SCADA view"]
    end
    AG -->|"Allowlisted MQTT over TLS"| MB["Cross-site broker at a controlled boundary"]
    BG -->|"Allowlisted MQTT over TLS"| MB
    MB --> OPS["Inventory, historian and dispatch planning"]
    OPS -->|"Approved work orders"| AIN
    OPS -->|"Approved work orders"| BIN
    AOUT -->|"Outbound trucks"| BUY["Plastic, glass and metal buyers"]
    BOUT -->|"Outbound trucks"| BUY
```

In a real design, receiving/warehouse applications and local gateways would exchange defined batch data; the diagram groups those interfaces to keep the site view readable. Gate timing and machinery interlocks stay local. A WAN connection or central planning service does not become a dependency for every gate movement.

| Situation as scale grows | Helpful layer | Concrete benefit and required extra information |
| --- | --- | --- |
| Glass belt is blocked while the first belt keeps feeding | Local PLC logic and line interlocks | Stop upstream feed before accumulation; use real downstream-ready, speed and jam feedback |
| A maintenance engineer replaces a sensor or drive | Modbus or another supported local device protocol | Maintain a documented map of measurements/commands; verify vendor types, scale and supported writes |
| Operator sees too many rejects or a full bin | Local HMI | Show the affected belt and cause; require an appropriate recovery sequence |
| Supervisor compares three lines and repeated stoppages | SCADA and historian | Link alarms, states and throughput by site/line/time; store records durably |
| Surabaya has spare capacity and Jakarta is backed up | MQTT plus planning application | Share fresh capacity/queue events; let dispatch propose truck allocation without remotely improvising PLC actuation |
| Buyer needs a truckload of clean glass | Inventory, QA and dispatch | Use accepted weight, purity, batch and location; item count alone cannot promise tonnes or quality |
| Reconcile inbound mixed waste with outbound products/residue | Weighbridge and batch accounting | Match batch IDs, calibrated weights, moisture/contamination and process losses; unexplained variance becomes an investigation signal |
| Deliver materials and close the commercial loop | Warehouse/transport/ERP integration | Record loading, weigh-out, proof of delivery and buyer acceptance; MQTT alone does not create invoices or settle payments |
| Add AI classification, maintenance or dispatch suggestions | AI service attached to defined interfaces | Supply classifications or recommendations with provenance and confidence; keep approved limits and human exception handling |

Example future topics could be `everyware/jakarta/line2/status`, `everyware/surabaya/line3/events` and a separately authorised shipment stream. Site, line, batch, event ID, timestamps and units help separate records. Durable storage, deduplication and reconciliation would be needed for financial/operational evidence; our current QoS-0 event stream does not provide them.

The benefit is coordination with explicit responsibilities: controllers handle immediate actions, device protocols carry I/O, people use HMIs, supervision explains the process, and messaging distributes selected information. The named technologies are examples, not requirements for every factory. Another fieldbus, broker or controller can fulfil a compatible role.

## Read the security layer next

The [security boundary diagram and tables](security-boundaries.md) show why an internet-facing app, engineering workstation, broker, controller, local protocol segment and physical sensor are all relevant weak points. These future-site drawings describe design ideas, not a claim of industrial safety, compliance or readiness to connect real machinery.
