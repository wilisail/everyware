# Industrial class — what wiring to expect

Prepared **10 December 2026 (WIB)**. This connects the virtual workbook to the proposed four-day course. It is not a description of a lab setup we have inspected.

The [IDN course outline](https://www.idn.id/training/industrial-iot-automation/) explicitly includes electrical drawing and practical wiring. Its equipment list includes a **24 V DC / 5 A supply** and an **AC 220 V / 0.75 kW inverter**, alongside PLCs, HMI, sensors and motors. It does not specify which circuits trainees wire, whether panels arrive prewired or how mains circuits are segregated.

| Likely comparison | Meaning for the learner |
| --- | --- |
| Earlier Arduino breadboard exercises | Small signal/power connections and jumper wires made the input/output path visible |
| Industrial control exercises — inference | Expect reading labelled diagrams and connecting or checking device terminals, sensor signals and PLC I/O, possibly on prepared trainers |
| Mains/motor sections — unconfirmed trainee role | Equipment ratings do not establish permission or competence to rewire energised power circuits |

The underlying idea still transfers: input → logic → output. The hardware interfaces and energy involved can differ substantially. Do not assume every PLC terminal is 24 V or that a circuit is isolated because a machine has stopped.

Before the practical, ask the trainer to identify the trainee-accessible control circuits and the mains/motor sections, explain isolation, and state who checks and energises the circuit. Connect/reconfigure only under the instructed isolation and verification procedure. Novices need competent supervision; electricity is only one energy source where motors, pressure or stored energy are present. An emergency stop is not proof of electrical isolation, and dry hands/ordinary rubber footwear are not substitutes for that procedure. [HSE general electrical-work principles](https://www.hse.gov.uk/electricity/withequip.htm) and [safe isolation FAQ](https://www.hse.gov.uk/electricity/faq.htm) inform this guidance; these links are not a statement of Indonesian law or IDN's actual lab arrangements.

Everyware's simulated photoeye, coil, interlock, alarm and reset give you familiar terms for the class. The course adds actual equipment, vendor programming tools and wiring. MQTT, QNX, PCB design and AI integration are not explicitly promised by the published industrial outline; keep them as separate learning topics unless the trainer confirms otherwise.
