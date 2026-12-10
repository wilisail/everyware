# Part 2 — real Modbus TCP for the virtual conveyor

[Workbench](../README.md) · [Protocol adapter](../app/modbus_io.py) · [PLC guide](plc-controller.md) · [Delivery checklist](assistant-first-checklist.md)

**Assistant preparation complete, 9 December 2026.** This part adds a running Modbus TCP server/device, a gateway client, a register map, output readback and actual frame inspection. The plant and equipment remain virtual. Everything runs in cloud Linux; no hardware, local installation, paid service or model download is required.

## What is actually connected

```mermaid
flowchart TD
    H["Browser HMI"] -->|"HTTP commands and state"| G["Cloud gateway"]
    P["Virtual conveyor plant"] -->|"Sensor and count memory"| D["Loopback Modbus device"]
    D -->|"TCP FC04 input reads"| G
    G -->|"Input sample"| C["Native C controller"]
    C -->|"Belt and gate commands"| G
    G -->|"TCP FC15 and FC16 writes"| D
    D -->|"TCP FC01 and FC03 readback"| G
    D -->|"Device coils"| P
```

The gateway and virtual device use `pyModbusTCP==0.3.1`, a small MIT-licensed Python library. They exchange real TCP messages on **127.0.0.1:1502, unit ID 1**. The C controller runs as a separate native process. Device and gateway live in the same Python application, connected through loopback sockets; no separate container stack is needed.

Each normal 100 ms model tick publishes plant inputs, reads them over TCP, calls C, writes its commands over TCP and reads the outputs back. Operator commands also trigger a scan. The plant advances/routes items using the device's coil memory, rather than directly applying the C return value. A failed exchange stops this path; there is no automatic direct-I/O fallback.

Start, Stop and Reset remain supervisory HTTP commands passed to C. They are **not** Modbus control registers in this version. The photoeye detects presence; the add-item button supplies the known category. There is no AI image classifier or mechanical actuator feedback.

## Register map

All API/HMI addresses are **zero based**. The three spaces are independent: input register 0 is not holding register 0 or coil 0. Traditional documentation may call these first addresses 30001, 40001 and 00001 respectively; use the zero-based address shown below with this client.

| Space | Address | Name | Values and meaning |
| --- | --- | --- | --- |
| Input | 0 | photoeye | 0 clear, 1 item present |
| Input | 1 | item_kind | 0 unknown, 1 plastic, 2 other; normally supplied at the eye |
| Input | 2 | jam | 0 clear, 1 simulated jam |
| Input | 3 | device_ready | 1 in this model; TCP reachability is checked separately |
| Input | 4 | plastic_count_high | High 16-bit word of unsigned 32-bit count |
| Input | 5 | plastic_count_low | Low 16-bit word |
| Input | 6 | other_count_high | High 16-bit word of unsigned 32-bit count |
| Input | 7 | other_count_low | Low 16-bit word |
| Input | 8 | queued | 0–12 waiting items |
| Holding | 0 | controller_state | 0 STOPPED, 1 RUNNING, 2 FAULT |
| Holding | 1 | fault_code | 0 none, 1 jam, 2 input link, 3 class, 4 stuck eye, 5 clock |
| Holding | 2 | gate_hold_ms | Configured gate pulse in milliseconds |
| Holding | 3 | gate_remaining_ms | Remaining pulse time |
| Holding | 4 | sensor_timeout_ms | Configured stuck-eye timeout |
| Holding | 5 | sensor_elapsed_ms | Current running-eye elapsed time |
| Coil | 0 | belt_run | 0 stop, 1 run |
| Coil | 1 | gate_plastic | 0 other branch, 1 plastic branch |

Input registers are owned by the plant; the gateway reads them with **FC04**. The gateway writes coils with **FC15** and status holding registers with **FC16**, then verifies them with **FC01** and **FC03**. The status registers report C's decisions; editing them externally does not reconfigure the controller. Change timer settings in `src/controller.h` and restart the preview to rebuild.

Counts decode as `high * 65536 + low`; their Modbus representation wraps at 2³². Timer fields saturate at 65535 ms instead of overflowing a 16-bit register. The native C timer values remain visible in the PLC panel. An unmapped address returns the library's Modbus illegal-data-address exception.

## Start later in your Codespace

If a previous preview is running, stop it with **Ctrl+C** first. Then:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Startup prepares an isolated `.venv` and installs the pinned protocol library if needed, builds C and starts both services. This is cloud workspace setup, not a Windows/WSL installation. Open **Ports → 8000 → Open in Browser**. Keep the preview private. **Do not forward port 1502**; the protocol stays on loopback. If a port is occupied, stop the old preview or choose `--modbus-port 1503`.

## Your later exercise — 15–20 minutes

1. Open **Modbus TCP: device values and actual frames**, then expand the register map.
2. Queue one plastic bottle and start. Queuing alone must not change the gate. Watch input 0 become 1 at the photoeye, input 1 become 1 and coil 1 select plastic. The bin count then changes. A 200 ms browser poll can miss a short transition; **Hold photoeye** makes the input easier to inspect, but release it before the stuck-eye timeout.
3. Expand the frame tail. Pair TX/RX rows by transaction ID and identify FC04, FC15 and the readback functions. These are actual library callbacks; the browser samples the last 16 gateway frames rather than logging all traffic indefinitely.
4. While an item is moving, click **Disconnect Modbus**. This closes the client and stops the real TCP server. The controller latches `INPUT_LINK_LOST`; movement stops. The register panel retains the last completed readback and marks it **stale**.
5. The current HMI makes Reset unavailable while disconnected; C also rejects a direct Reset with link loss active. Click **Reconnect Modbus**. Communication recovers, but the fault stays latched. Click **Reset fault**, check STOPPED, then click **Start belt** separately.
6. Repeat with an other item. Confirm the other branch and count.

The simulation has a deliberate local fail-stop: when communication fails, it clears the device's output coils directly. This is labelled as local model behaviour, **not an acknowledged Modbus write**. A physical device would need its own engineered communications-loss response and safety design; stopping a network server does not by itself guarantee that real outputs switch off.

The register table is a last-completed-exchange record. During a failure it can therefore show the old ON command marked stale while the separate **Device belt / gate** display shows the model's cleared output memory. This distinction avoids inventing a successful read/write during an outage.

## Optional independent observer

Keep the preview running and open a second Codespaces terminal:

```sh
python3 tools/workbench.py inspect
```

This uses a separate client to read all mapped spaces over TCP without writing outputs. Its JSON includes the actual TX/RX frames. It exits nonzero if the device is unavailable. For a custom port add `--modbus-port 1503`. The observer reads spaces in separate requests, so a moving device can change between them.

The browser remains the primary learning interface; the observer is optional evidence that another client can read the same device values.

## Verification

Reproduce all controller and protocol checks:

```sh
python3 tools/workbench.py test
```

At the 9 December checkpoint, **26 tests passed** with native C warnings treated as errors. Eight protocol tests cover independent sensor/coil reads, real frame structure and bounded capture, actual server disconnect/reconnect, failed-write fail-stop, counts above 65535, illegal addresses, separate address spaces and a read-only observer. The existing controller/model tests also use the new I/O path where applicable.

A live HTTP/protocol exercise checks both bins, map values, real server loss, stale readback and clear/reset/separate-start recovery. JavaScript syntax and a browser-script DOM harness check the register/trace display; these do not establish a new rendered-browser visual review.

**Part 2 delivery checkpoint: 23/100.** Your guided exercise is pending. Later guides add [MQTT](mqtt-telemetry.md), [HMI/SCADA](hmi-supervision.md) and [browser scenario/replay lessons](replay-scenarios.md); see the [checklist](assistant-first-checklist.md) for current progress. QNX compilation and OS execution are not validated. Modbus runs on cloud Linux, and no QNX port of this adapter or library is claimed.

## Why this is useful later

In a factory, warehouse or shop, a documented I/O map lets separate systems agree on the meaning of measurements and commands. A later vision classifier could supply a category to an appropriate gateway while the controller owns timing and interlocks. An AI monitor could inspect counts and faults. This exercise teaches that interface and its failure behaviour; connecting production equipment would require its actual protocol map, access controls and commissioning.

## Primary references

- [pyModbusTCP 0.3.1 source and examples](https://github.com/sourceperl/pyModbusTCP/tree/v0.3.1)
- [Pinned package release](https://pypi.org/project/pyModbusTCP/0.3.1/)
- [Modbus Organization introduction](https://www.modbus.org/introduction-to-modbus)
- [Retained library licence](../third_party/pyModbusTCP-LICENSE.txt)
