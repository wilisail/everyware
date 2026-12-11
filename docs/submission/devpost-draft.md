# Devpost draft — Everyware: Garbage Collector

**DRAFT, updated 11 December 2026 (WIB): genuine QNX cross-compilation verified.** This is prepared text, not a submitted entry. User review and the public video remain pending. The verified QNX build and the Linux demonstration have distinct scopes.

**Project name:** Everyware: Garbage Collector  
**Tagline:** See the signal. Follow the decision. Test control behaviour before hardware arrives.  
**Category:** Developer Tooling & Host Tools  
**Repository:** https://github.com/wilisail/everyware  
**Public YouTube video:** PENDING

## Inspiration

Connected-equipment projects are easier to understand when developers can see how a sensor reading becomes a decision, an output and an observable outcome. We built Everyware as a small workbench for learning and testing that path before physical equipment is available. Waste sorting provides an accessible example: a plastic item and another material move along a virtual conveyor and reach separate bins.

## What it does

The browser shows one conveyor line, a photoeye, a diverter, two bins, operator controls and faults. Items and machinery are virtual; the controller, protocol exchanges and observations run real code on the Linux host.

A shared C controller manages STOPPED, RUNNING and FAULT states, a timed gate pulse, sensor timeout, interlocks and deliberate reset/start recovery. A gateway reads simulated sensor/class values over loopback Modbus TCP, passes them to C, writes its decisions back to device coils and verifies readback. The virtual plant moves using those device outputs.

MQTT reports status and events through a real local broker and separate publisher/subscriber clients. The HMI exposes actual received messages, register values, frame observations, item-specific signals and bounded alarm history. Losing Modbus faults control; losing MQTT makes telemetry stale while healthy local sorting continues.

Five data-only lessons let a learner play, pause and step through sorting, jam recovery, Modbus loss, MQTT loss and a stuck photoeye. Expected/observed checks and exported controller inputs make failures inspectable. Recorded-C verification runs a fresh host controller; it does not pretend to replay QNX or every network packet.

## How we built it

The lightweight host stack uses C, Python, an SVG/JavaScript HMI, pyModbusTCP, Eclipse Paho MQTT and aMQTT. The original integration includes the plant/controller interface, I/O map, failure behaviour, supervisory observations, scenario runner and evidence tooling. Third-party licences and notices are retained.

The QNX adapter selects qcc and an explicit QNX CPU variant, checks the documented QNX target macro, guards the compilation path, rejects failed/stale artifacts, records compiler output and verifies source/binary hashes. The same controller sources are used for Linux development and the QNX target build.

### Verified QNX build

On 11 December 2026, [GitHub Actions workflow #1](https://github.com/wilisail/everyware/actions/runs/48762054325) installed the official QNX SDP 8 baseline on Ubuntu 24.04 x86-64 and compiled the shared C controller with real qcc, selecting gcc_ntox86_64. The compiler reported GCC toolchain version 12.2.0; the QNX target probe reported macro 800. Compilation/linking exited successfully, and all seven source/report/binary/architecture consistency checks passed. [Reviewed reports](../evidence/qnx-2026-12-11/README.md) retain the source commit, exact baseline IU, commands and hashes. The precise SDP patch release was not separately captured and is not inferred from the compiler version.

The browser workbench also displays the latest remote workflow status and links to its exact build result. This demonstrates QNX-target cross-compilation of the shared controller. The controller was not executed on QNX OS; the HMI, gateway, Modbus/MQTT services and virtual conveyor demonstration run on Linux.

## Challenges

The main integration challenge was preserving the difference between commanding a gate, reading back device outputs and observing an item arrive. We also kept alarm acknowledgement separate from cause removal and controller reset. Connection-loss exercises stop actual local services, so their different effects can be tested. QNX downloads repeatedly timed out in Codespaces. Moving the official SDK setup and controller build to a separately triggered GitHub runner resolved that observed installation blocker; the first remote build passed in 2 minutes 39 seconds. The adapter keeps setup, compile results and target execution separate.

## What we learned

Control decisions, device communication, telemetry and operator supervision have different responsibilities. Real protocol messages can be used with entirely simulated equipment. A clear test workflow helps learners understand how those responsibilities interact, while separating host simulation, cross-compilation and target execution.

## What's next

A deferred extension would add three sequential plastic/glass/metal gates and a residual/review destination. A future validated classifier could provide class/confidence input; local control would still manage timing and exceptions. These extensions are not part of the current demonstration.

## Built with

C; Python; JavaScript; HTML/SVG; Modbus TCP; MQTT; pyModbusTCP; Eclipse Paho; aMQTT; GitHub Codespaces; GitHub Actions; QNX SDP 8 baseline; qcc gcc_ntox86_64. Exact SDP patch release is not separately recorded.

## Claim boundaries to retain

Preset labels supply the item class; the photoeye is a presence sensor. There is no runtime AI classifier, physical hardware, commissioned PLC, executed PLC-language runtime, validated industrial safety system or calibrated conveyor physics model. The supplied Structured Text is an explanatory comparison. AI-assisted implementation does not make the sorter an AI material-recognition system. Host tests and synthetic adapter fixtures do not establish QNX execution.
