# Future expansion — one line, three sorting gates

Recorded **10 December 2026 (WIB)**. This is a future design note, not implemented scope. The working demonstration remains **one virtual conveyor line, one diverter and two bins: plastic and other**. Finish the current QNX preparation and guided learning batch first.

## Proposed material flow

Three successive gates could extract plastic, glass and metal, with remaining material reaching a fourth residual/review destination. These are stations on one conveyor line; they need not be three independent belts or three cloud machines.

```mermaid
flowchart TD
    IN["Mixed items"] --> P{"Gate 1: plastic?"}
    P -->|"Divert"| PB["Plastic bin"]
    P -->|"Pass"| G{"Gate 2: glass?"}
    G -->|"Divert"| GB["Glass bin"]
    G -->|"Pass"| M{"Gate 3: metal?"}
    M -->|"Divert"| MB["Metal bin"]
    M -->|"Pass"| R["Residual / review bin"]
```

Unknown classifications would have an explicit hold/review behaviour. Material at the final destination is not automatically approved for incineration. The separate [larger architecture diagrams](architecture.md) describe a possible multi-belt, multi-city extension.

## Why several application layers change

Modbus and MQTT themselves do not need to be rewritten. Our current application hard-codes two classes, one photoeye, one gate and two counters. Its shared data definitions, controls and expected results would need to represent additional equipment consistently.

| Existing layer | Extension | Learning benefit |
| --- | --- | --- |
| C controller / PLC-style logic | Per-station sensor edges and gate timers; item tracking through pass/divert decisions; station-specific faults | See why queuing an item is separate from sensing it and actuating the right gate later |
| Virtual plant | Three sensor locations and gate outputs; move an item according to output readback | Observe an item pass the first station and be diverted at a later one |
| Modbus map | Add sensor/status values and counters; expand from belt + one gate to belt + three gate coils | Trace each station's input and output; the same protocol functions still carry them |
| MQTT payloads | Add station IDs, gate observations and material counts to status/events | Identify which station produced an event using the same broker and clients |
| HMI / SCADA view | Draw three gates and four destinations; show station signals, counts and fault location | Diagnose the affected station from the operator screen |
| Replay/tests/docs | Add material routes, pass-through and fault recovery checks; update recorded input/output format where needed | Verify control behaviour rather than merely drawing extra gates |

**MQTT's message envelope could carry extra fields; a new broker is not required.** Modbus's register/coil map is our application contract, so readers, writers and displayed names must agree after changing it. Recorded traces and lessons also need versioning or migration if their field layout changes.

## Effort and runtime projection

Allow approximately **4–6 hours of assistant implementation/testing and 20–30 minutes of user review**. This is an estimate, not a completed milestone or a fixed delivery guarantee. It adds roughly two three-hour sessions to the earlier plan.

Keep one moving item, a queue of at most 12, the current polling rates and bounded histories initially. The existing C process, Python gateway, Modbus server and MQTT broker/clients can be reused. Additional booleans, timers, register values and SVG elements should add modest runtime work; this has not been benchmarked. The larger cost is implementation and verification, not a need to triple cloud machines. No new paid API, database or ML runtime is proposed.

This would improve familiarity with sequential control and station diagnostics. Image-based material recognition, physical actuator feedback and industrial commissioning remain separate future work.
