# Everyware: Garbage Collector — industrial learning notes

## What runs in Codespaces?

The learning workbench runs on cloud Linux. The browser is the operator screen; its terminal also executes on that cloud machine. The C controller, software conveyor, **real Modbus TCP device/gateway, real MQTT broker/clients and HMI/SCADA-style alarm view** are implemented and tested. [Modbus guide](modbus-tcp.md) · [MQTT guide](mqtt-telemetry.md) · [HMI guide](hmi-supervision.md) · [Current and two-city diagrams](architecture.md) · [Security/IT–OT notes](security-boundaries.md).

These names describe different jobs, rather than four interchangeable imported functions:

| Piece | What it is | What the exercise runs in the cloud |
| --- | --- | --- |
| PLC / control logic | A PLC is a programmable controller implemented on industrial hardware or a suitable software runtime. Its application repeatedly reads inputs, evaluates logic and updates outputs. | The native C program models states, timers and interlocks. The [PLC exercise](plc-controller.md) includes live scan values, editable timing and a [Structured Text reading comparison](../plc/ConveyorControl.st). A real PLC-language execution exercise needs an additional compiler/runtime. |
| Modbus TCP | A request/reply communications protocol for reading and writing device values such as coils and registers over TCP. | **Working:** pyModbusTCP client/device on loopback; sensor registers, actuator coils, status registers, actual frame capture and failure recovery. The protocol needs register mapping and integration, beyond an import statement. |
| MQTT | A publish/subscribe messaging protocol with clients and a broker that routes messages by topic. | **Working:** an aMQTT broker plus Paho publisher/subscriber report status, availability and events. The HMI panel shows actual received messages. A library import alone does not start a broker. |
| HMI | The human-machine interface: controls and process values shown to an operator. | The browser operates the model and shows a current item, historical decision, current coils and bin arrival. It marks all values stale if its HTTP connection fails. |
| SCADA | Supervisory control and data acquisition across equipment, typically combining monitoring, alarms, history and supervisory commands. | The small introductory subset now includes current alarms, acknowledgement independent of reset, recovery guidance, 40 alarm transitions and 32 signal observations. It is not a complete industrial SCADA deployment or durable historian. |
| QNX | A target operating system and development toolchain. | Prepared scripts can invoke real qcc after licensed SDK setup. A Linux Codespace is not itself the QNX operating system. Target OS execution is separate from cross-compilation. |

The user exercises for control logic, Modbus, MQTT, HMI and replay can all be performed in the Codespace and its browser preview. No physical PLC or laptop installation is needed for that scope. QNX SDK installation still depends on host compatibility and the user's private licence setup. A supported, licensed free cloud QNX OS target is not established.

## Impact on the conveyor, and what changes without each piece

The following applications and omission cases describe the workbench architecture and real-factory analogies. Modbus and MQTT are implemented. They do not imply every factory uses these particular technologies.

| Piece | Conveyor example | Without it in our exercise | Real factory implication or alternative | Useful later AI connection |
| --- | --- | --- | --- | --- |
| Control logic / PLC role | An item reaches the photoeye; apply the class input, time the gate, stop on a jam and require clear/reset/start. | No automatic sorting or interlock decisions unless another controller supplies them. | A PLC, embedded controller, industrial PC, relays or another appropriate control system supplies the sequence. Removing a specific PLC brand does not remove the need for control. | An AI classifier can propose a category while defined control logic performs timed actuation and fault handling. |
| Modbus TCP | Read item presence/class and write belt/gate commands through an explicit register map, with readback. | The current preview latches a link fault and stops when exchanges fail. A direct-I/O alternative would have to be designed explicitly; it is not an automatic fallback. | Another supported protocol or direct wiring can provide the link. Device register addresses, types and meanings must agree. Modbus is an interoperability choice, not a universal requirement. | An AI application or gateway can exchange bounded measurements/decisions with compatible equipment instead of controlling its private internal code. |
| MQTT | Publish sorted-item counts, running state and jam events to subscribers. | The local sorting loop can still operate; other subscribers lose this event feed. | A warehouse dashboard, maintenance service or other equipment needs another messaging/data path. MQTT does not replace the controller's timing/interlock loop. | Multiple monitoring or AI services can consume the same events without being embedded in the controller. |
| HMI | Start/stop, show the photoeye and commanded gate, inspect counts and explain a jam. | The controller can still run, but the operator needs buttons, indicators, a terminal or another screen to inspect/control it. | Operators lose this particular interface, not necessarily machine function; a different panel or controls can replace it. | People can inspect AI classifications, acknowledge exceptions and intervene. |
| SCADA-style supervision | Keep an alarm/event history and compare operating state and counts. | The single line may still sort, but there is less supervision and historical context. | Multi-line troubleshooting, downtime tracking and remote supervision need other tools. This demo's short in-memory log is not production record keeping. | Later analytics can identify repeated jams, changing reject rates or maintenance needs from appropriately collected data. |

An industrial machine's time-sensitive control commonly runs near the equipment. Cloud reporting can support it. This cloud-only project virtualizes both the equipment and controller for learning; it does not demonstrate controlling a physical factory through the public internet.

## Trace one item

1. **Create:** the Plastic/Other button places an item in the software queue and supplies its known category.
2. **Detect:** the photoeye input becomes present only when the moving item reaches the model's sensing zone.
3. **Read and decide:** the gateway reads presence/class over Modbus TCP; C evaluates these inputs, states and timers.
4. **Write and act:** the gateway writes belt/gate coils over TCP and checks readback. The plant routes by device coils; the reached destination increments its bin count.
5. **Report:** the HMI exposes actual register readback and a bounded frame tail. MQTT distributes status/events to a separate subscriber, whose received messages and freshness appear in another panel.
6. **Observe:** the HMI shows the running state and bounded logs. Future AI classification can replace the preset class input; it is not currently recognising plastic from pictures.

Movement is a constant-speed, one-active-item model and gate response is simplified. There is no actuator-position feedback or validated mechanical physics. Hardware, physical wiring and commissioning remain outside this submission scope.

## Your small learning exercises

- **PLC-style control:** follow the [Part 1 exercise](plc-controller.md): change a timer; stop before the eye; cause a jam or stuck eye; clear the cause, reset and restart. Compare the C and Structured Text examples.
- **Modbus:** follow the [Part 2 exercise](modbus-tcp.md): identify the presence/class registers, inspect coil writes/readback and actual frame pairs, then stop the TCP server and recover through reconnect/reset/Start. Stale values are labelled, rather than presented as current readings.
- **MQTT:** follow the [Part 3 exercise](mqtt-telemetry.md): subscribe to status/events, inspect a sorted-item message and stop/restart the actual broker. Sorting continues during this telemetry outage; MQTT is not the controller's input link. Current messages are best effort, not a durable audit trail.
- **HMI / SCADA:** follow the [Part 4 exercise](hmi-supervision.md): distinguish a current coil from a past decision, acknowledge a jam without resetting it, inspect its cause/transition history, then clear/reset/start. Contrast a stale HMI connection, Modbus loss and MQTT loss.
- **Play/import/replay:** use the [Part 5 Scenario lab](replay-scenarios.md). Components are already wired; load a JSON lesson, pause at checkpoints and inspect each component's contribution. Imported lessons are bounded data, not downloaded firmware or arbitrary code.
- **QNX (after SDK setup):** build the same C source with real qcc and inspect the resulting build report. Do not infer target OS execution from compilation alone.

## Primary references

- [Arduino: Opta PLC languages, I/O, cyclic tasks and connectivity](https://support.arduino.cc/hc/en-us/articles/13870453088924-FAQ-Arduino-Opta)
- [Modbus Organization: introduction to Modbus and register mapping](https://www.modbus.org/introduction-to-modbus)
- [MQTT: protocol and broker terminology](https://mqtt.org/faq/)
- [Siemens: HMI/SCADA visualisation and simulation](https://www.siemens.com/en-us/products/simatic-wincc/unified-engineering/)
- [QNX: qcc compiler](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html)

