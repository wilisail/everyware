# Languages, protocols and a future classifier

Arduino sketches normally compile as C++. A PLC is an industrial controller, not a programming language: common PLC languages include Structured Text and Ladder. This workbench implements PLC-style states, timers and interlocks in C on Linux; its ST file is a reading comparison.

| Part | This project's implementation | Responsibility |
| --- | --- | --- |
| Control logic | `src/controller.c` / C | STOPPED, RUNNING, FAULT, edge detection and timer/interlock decisions |
| PLC comparison | `plc/ConveyorControl.st` / Structured Text | Reading example; not compiled or executed here |
| Modbus TCP | `app/modbus_io.py` / Python + pyModbusTCP | Sensor registers, output coils, readback and actual request/reply frames |
| MQTT | `app/mqtt_io.py` / Python + Paho + aMQTT | Broker, publisher and independent subscriber; reports only |
| HMI | `web/index.html` / HTML, JavaScript and SVG; `app/server.py` / Python | Operator display and supervisory HTTP controls |
| Scenario lessons | `scenarios/*.json` / data | Approved actions, waits and expected/observed checkpoints |

Modbus and MQTT are protocols, so they can be implemented through libraries in several languages. An HMI is an interface role, and Linux/QNX are operating systems. Importing a Python library does not replace the C controller or turn Python into a PLC runtime.

A future classifier can be imported into the same Python project and supply validated `class` and `confidence` inputs. Keep slower inference outside the control scan. The control layer should handle timeouts, invalid/unknown classes, states and fault recovery without waiting for an unbounded model call. A camera/ML model would still need an explicit input adapter and tested behaviour when predictions are late or unavailable.

One large Python file is technically possible, but separate controller, protocol, HMI and classifier modules make the boundaries easier to test. **No runtime ML inference is implemented in the current workbench.** Item classes are preset simulation inputs.

References: [Arduino sketch build process](https://docs.arduino.cc/arduino-cli/sketch-build-process), [CODESYS Structured Text](https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_f_programming_language_st.html).
