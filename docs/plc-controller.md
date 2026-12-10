# Part 1 — PLC-style conveyor controller

[Workbench](../README.md) · [C settings](../src/controller.h) · [C logic](../src/controller.c) · [Structured Text comparison](../plc/ConveyorControl.st)

**Assistant preparation complete, 9 December 2026.** The executed controller is native C on cloud Linux. The Structured Text file is a reading/comparison example; it has not been compiled or run in a PLC runtime. No physical hardware or new laptop installation is required.

## What this part delivers

- A repeated input → logic → output scan, with STOPPED/RUNNING/FAULT states.
- A photoeye rising edge that captures the current class and commands the gate.
- A configurable 500 ms gate pulse and 3,000 ms stuck-photoeye timeout.
- Stop precedence, latched faults, cause-aware reset and a separate fresh Start press.
- Live input/output and timer values in the browser, plus a stuck-photoeye exercise.
- A Structured Text function-block comparison and a short hands-on exercise.

## The actual sequence

1. **Queue:** the Plastic/Other button adds an item with a known category. It does not operate the gate.
2. **Move:** the virtual plant advances that item when the C controller's belt output is on.
3. **Sense:** presence becomes true when the item enters the virtual photoeye zone. Normally the class input is supplied only while the eye sees that item.
4. **Scan:** C reads that input sample, evaluates its state/interlocks/timers and produces belt/gate outputs.
5. **Route:** the plant reads the commanded gate when the item reaches the branch. The selected bin increments when the item reaches its end.

The normal model tick advances simulated time by 100 ms. Operator commands also cause a scan at the current simulated time. Timers compare this clock; they do not sleep/block the controller. This is a constant-speed, one-active-item model, not validated mechanical physics or a real-time scheduler measurement.

The **Hold photoeye** button deliberately overrides the position-based input for learning, using the current item's class or `other` when no item is active. The screen labels the override. It is not camera recognition.

**Part 2 transport update:** sensor inputs now reach C through real Modbus TCP reads; commands return through coil writes and verified readback. The plant uses device coils for movement/routing. Start/Stop/Reset remain supervisory commands. See the [Modbus guide](modbus-tcp.md); the control rules below are unchanged.

## States and priorities

```mermaid
stateDiagram-v2
    [*] --> STOPPED
    STOPPED --> RUNNING: Fresh Start with healthy inputs
    RUNNING --> STOPPED: Stop
    STOPPED --> FAULT: Clock, link or jam fault
    RUNNING --> FAULT: Clock, link, jam or sensor fault
    FAULT --> STOPPED: Cause cleared and Reset
```

| Priority | Rule | Why |
| --- | --- | --- |
| 1 | Reject a backward clock; stop on input-link loss or jam | Do not continue the sequence with invalid timing or these active fault inputs |
| 2 | A fault stays latched; Reset requires the relevant cause to be cleared | Acknowledgement must not bypass an unresolved problem |
| 3 | Stop beats a simultaneous Start | A start request must not override stop |
| 4 | Start requires a rising edge (released → pressed) | Holding Start through stop/reset must not restart the belt |
| 5 | While running, capture class once on the photoeye rising edge | A held signal must not keep extending the pulse or reclassifying the item |

Jam and link loss must be cleared before Reset. SENSOR_STUCK additionally requires the photoeye to be released. UNKNOWN_ITEM_CLASS requires the eye to clear or a valid class to be restored. Reset leaves STOPPED; a subsequent fresh Start is still required.

## Read the PLC scan panel

| Value | Meaning |
| --- | --- |
| Scan | Number of input samples processed by the C controller |
| Photoeye | The actual presence input passed to C, including a labelled exercise override |
| Class input | 1 plastic, 2 other, or unknown; `none` when the eye is clear |
| Belt / gate output | Commands from the controller, not actuator feedback |
| Gate hold | Configured pulse length |
| Gate remaining | Remaining active plastic-gate pulse time |
| Eye elapsed while running | Time since the eye rose during RUNNING; resets/displays zero outside that timing condition |
| Eye timeout | Time a continuously held eye may remain active before SENSOR_STUCK |

The event log records detections and faults. A browser poll may not display every single-scan edge; the native runner also emits `start_rising` and `sensor_rising` for detailed inspection.

## Your later exercise — about 15–20 minutes

### Open the update

If the old preview is running, press **Ctrl+C** in its Codespaces terminal first. Then:

```sh
git pull --ff-only
python3 tools/workbench.py serve
```

Open **Ports → 8000 → Open in Browser**, or refresh the existing preview. All compilation and simulation run in the cloud.

### Follow one decision

Queue one plastic bottle and one other item, then start. Watch the eye/class values and the commanded gate in the PLC scan panel. Confirm one item reaches each bin. The gate should not change merely because a plastic item was queued.

### Stop and recover

Stop a moving item. Simulate a jam and try Reset while the jam remains active. Then use **Clear jam → Reset fault → Start belt**. Reset alone must not restart movement.

### Observe a timer fault

With the belt running, click **Hold photoeye**. After about three seconds of simulated running time, the controller must show SENSOR_STUCK and stop. The current HMI disables Reset while the eye remains held; C also rejects a direct Reset command with that cause active. Recover with **Release photoeye → Reset fault → Start belt**.

### Change one timer

1. Stop the preview with Ctrl+C.
2. Open `src/controller.h` in the Codespaces file explorer.
3. Change `#define EVERYWARE_GATE_HOLD_MS 500` to `#define EVERYWARE_GATE_HOLD_MS 800` and save.
4. Run `python3 tools/workbench.py serve` again. Startup rebuilds the C controller.
5. Refresh the browser. The PLC panel must show **800 ms**. Follow a plastic item and watch its gate pulse.
6. Restore 500 and restart when finished.

Editing the ST reading example alone does not change this preview. The active settings are the C header values compiled into the native controller.

An automated test also compiles a deliberately short **50 ms** pulse: in this model it expires before branch capture, so a plastic item reaches the other bin. That demonstrates a real timing dependency in the simulation, not a recommended equipment setting.

## Read C and Structured Text side by side

| C | ST reading example | PLC idea |
| --- | --- | --- |
| `controller_init` | Function-block initial values | Retained instance state starts stopped |
| `controller_step` | One function-block call | Input → logic → output scan |
| `start && !previous_start` | `StartCmd AND NOT PreviousStart` | Rising edge; commonly provided by R_TRIG |
| `gate_until_ms` and `now_ms` | `GateUntilMs` and `NowMs` | Non-blocking pulse timing |
| `sensor_since_ms` | `SensorSinceMs` | Elapsed active-input time; on-delay concept |
| Latched FAULT mode | `Mode = 2` | Cause-aware acknowledgement and separate restart |

The ST file uses explicit timestamps to keep the comparison readable. It does not instantiate TON/TP blocks. Adapting and executing it in an actual PLC compiler/runtime is a separate optional exercise.

## Verification

On 9 December 2026, the development cloud environment passed:

- Native C compilation with warnings treated as errors.
- **18 controller/simulation tests**, including held Start, unresolved sensor faults, independent queue/photoeye decisions and changed-timer routing.
- A live HTTP exercise: both bins, PLC values, held-eye timeout, blocked reset, clear/reset/separate start and invalid-command rejection.
- Browser JavaScript syntax checking. A new full visual browser review is not claimed by those checks.

Reproduce the code checks in the Codespace:

```sh
python3 tools/workbench.py test
```

This records the first controller/PLC-concepts preparation milestone (**15% on the agreed delivery scale**). Your guided exercise remains pending. Parts 2–4 subsequently add Modbus TCP, MQTT and [HMI/SCADA supervision](hmi-supervision.md), bringing assistant delivery to **36%**. Genuine QNX compilation and QNX OS execution retain their separate pending statuses. The combined test command above now runs all 39 controller/protocol/supervision tests.

## Primary references

- [CODESYS: R_TRIG rising-edge function block](https://content.helpme-codesys.com/en/libs/Standard/3.5.17.0/Trigger/R_TRIG.html)
- [Arduino: Opta PLC languages and cyclic tasks](https://support.arduino.cc/hc/en-us/articles/13870453088924-FAQ-Arduino-Opta)

This is a learning controller, not a commissioned or safety-certified machine control system.
