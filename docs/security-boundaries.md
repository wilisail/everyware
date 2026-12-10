# Everyware security: endpoints, links and operating decisions

[Workbench](../README.md) · [Architecture diagrams](architecture.md) · [MQTT exercise](mqtt-telemetry.md)

These are **our own learning notes and design analysis**, prepared on 10 December 2026. The [IDN ICS/IOT Industrial Security syllabus](https://www.idn.id/training-ics-iot-industrial-security/) supplies the learning themes; its wording is not reproduced here. The mappings below apply those themes to Everyware. They are not a penetration-test report, a finding of exploitable vulnerabilities or a compliance assessment.

## Does vulnerability come from endpoints or the network?

**Both, plus identity, software changes, physical access and process logic.** A locked-down network cannot make an authorised but compromised engineering workstation trustworthy. Encrypted transport cannot correct a sensor wired to the wrong input, a bad control sequence or a legitimate credential allowed to issue too many commands.

IoT security is part of cybersecurity; industrial OT security applies that work to systems affecting physical operations. OT is broader than internet-connected equipment: a local PLC/SCADA installation may have no public-internet connection. NIST's OT guidance explicitly includes operational performance, reliability and safety in its security context [1]. Its IoT device baseline provides a starting point for selecting capabilities in devices being built or acquired [2].

## Diagram 3 — potential weak points and trust boundaries

This is a future-site threat map. B1–B8 are places to assess, not proof that an attack path currently exists. The current demo has one cloud host, not these separated industrial zones.

```mermaid
flowchart TD
    REM["Remote operator or vendor"] -->|"B1: identity and session"| H["HMI and engineering workstation"]
    UP["Repository, packages and updates"] -.->|"B8: change provenance"| H
    H -->|"B2: authorised program changes"| C["Controller and firmware"]
    H -->|"B3: supervisory API"| G["Site gateway"]
    subgraph OT["Local control zone"]
        C <-->|"B4: device protocol segment"| IO["Sensors, drives and diverters"]
        C -->|"Selected process values"| G
    end
    PHY["Physical access and calibration"] -.->|"B7: field integrity"| IO
    G -->|"B5: topics and freshness"| B["Boundary MQTT broker"]
    B <-->|"B6: site-to-enterprise boundary"| IT["Inventory, dispatch, historian and AI"]
```

| Point | Example of what can go wrong | What to check or design for | Relevance to this demo |
| --- | --- | --- | --- |
| B1: identity/session | Stolen operator/vendor credentials or an exposed control screen | Strong authentication, scoped roles, bounded vendor access, session expiry and access records | HMI has no application login; keep its Codespaces preview private behind the platform's access controls |
| B2: controller/engineering endpoint | Unreviewed logic download, wrong run/program mode or altered firmware | Approved changes, known-good backups, restricted engineering access and appropriate device update controls | Native C is rebuilt from source; no real PLC programming-mode protection or secure boot is implemented |
| B3: HMI/API endpoint | Unauthorised Start/Reset, malformed requests or resource exhaustion | Authentication, command permissions, input limits, rate limits, origin/session controls and logging | JSON/content-type/body-size checks exist; they do not supply user authentication, roles or full API hardening |
| B4: local protocol/network | Unauthorised register/coil writes or loss of device communication | Restrict who can reach/write devices; allowlist necessary traffic; validate values and timeouts; use supported secure transport where available | Plain Modbus TCP on loopback has no app-level identity/TLS; readback checks values, not who wrote them |
| B5: gateway/broker endpoint and messages | Rogue publisher, overly broad subscription, misleading retained data, message flood | Device identity, topic ACLs, freshness/provenance checks, bounded resources and separate command authority | Anonymous MQTT on loopback; receive history/queue limits and age display exist, but publisher authenticity and topic ACLs do not |
| B6: WAN/IT-to-OT boundary | A compromised office/cloud service reaches local controls | Separate zones and explicitly permitted communications; outbound telemetry where possible; controlled remote-maintenance path | Modbus/MQTT ports are not intended to be forwarded; no production firewall/DMZ or site bridge is implemented |
| B7: physical/sensor path | Spoofed/blocked photoeye, changed calibration, disconnected cable or power loss | Access control, inspection, plausibility checks and independently engineered protection as appropriate | Hold-eye/jam/link exercises teach symptoms and recovery; a network alarm alone cannot distinguish an attack from an ordinary fault |
| B8: software supply/change chain | Compromised package, repository account, build secret or update image | Review dependencies/changes, preserve provenance, manage secrets and test rollback | Top-level runtime versions are pinned and licences retained; dependency audit, signed firmware and protected deployment are separate work |

Modbus Security is a distinct TLS/certificate-based specification [3]. We do not implement it by choosing a different plain-TCP port. MQTT likewise needs an intentionally configured security policy; enabling a broker does not establish authenticated devices. A hypothetical multi-site deployment should use appropriate transport protection and topic permissions rather than forwarding the demo's anonymous listener.

**Loopback reduces remote exposure; it does not authenticate processes sharing that host.** A compromised Codespace process could reach the demo services. Likewise, Windows network labels such as Public/Private do not establish that a machine or network is trustworthy. These are different concepts from application identity, encryption and authorisation.

## Ordinary IT cybersecurity versus IoT and industrial OT

This comparison is an application of common security concepts to our system. IT systems also have availability/safety implications; the difference is in the process constraints and consequences, not that IT security ignores them.

| Area | Skills shared with web/backend/IT security | Added IoT/OT context | Everyware example |
| --- | --- | --- | --- |
| Identity and access | Accounts, least privilege, MFA, secrets and audit trails | Individual device/vendor identities and authority to change a physical process | Viewing counts should not automatically grant Start or program-download permission |
| Endpoint software | OS hardening, dependency handling, configuration and patching | Firmware lifecycle, constrained/legacy devices, engineering workstations and vendor support | A gateway patch and a PLC firmware update have different deployment/rollback procedures |
| APIs and data | Validation, authentication, database integrity and application testing | Register maps, engineering units, safe command ranges and timing | A valid integer at the wrong coil address can operate the wrong actuator |
| Networks | Firewalls, TLS, segmentation, remote access and monitoring | Separate control cells, site boundaries, latency needs and limited protocol protections | Do not expose local Modbus to link two cities; exchange selected site telemetry through controlled gateways |
| Visibility | Inventory, configuration history, logs and detection | Include PLCs, HMIs, sensors, firmware/modes and expected physical process behaviour | Correlate an unusual write with a gate change and an approved operator action |
| Vulnerability management | CVEs, severity, exposure, testing and remediation | Weigh process/safety impact, vendor guidance, maintenance windows and compensating controls | A fragile live controller is not an ordinary web test target |
| Incident response | Preparation, evidence, containment, recovery and lessons | Coordinate with operators so containment does not create a more dangerous process state | Blocking a link can intentionally stop a line; incident containment must account for that outcome |
| Physical integrity | Physical access and tamper protection | Sensor placement, calibration, actuators, power and independent protective systems | A held eye may be malicious, broken or obstructed; diagnosis needs context |
| Governance | Risk ownership, policies and supplier responsibilities | Operational roles, engineering change control and lifecycle security | ISA/IEC 62443 connects asset owners, integrators and suppliers; using its vocabulary alone is not compliance [4] |

## How the course themes map to our learning

The left column below is our short thematic grouping of the public syllabus. The right columns are our own proposed exercises, not claims about the trainer's labs or a substitute for the course.

| Learning theme | Where it fits | Useful next exercise or observation |
| --- | --- | --- |
| OT/IT foundations and past incidents | Whole system | Explain the operational effect of a wrong gate command versus a lost report |
| Industrial components and control applications | Controller, field I/O and HMI | Identify inputs, outputs, application state and who may change them |
| Zones and permitted communications | Site/control/enterprise boundaries | Draw allowed data flows and mark which must not reach control writes |
| Inventory and changes | Devices, firmware and network services | Record versions, owners, expected ports and a baseline map |
| Risk and remediation | Endpoint plus process consequence | Prioritise an exposed write path by consequence, not score alone |
| Public exposure and intelligence | Published assets and supplier information | Review only our own public repository, configuration and preview exposure |
| Detection and recovery | Traffic, host events and physical symptoms | Compare Modbus loss, MQTT loss and a held eye; recover without bypassing faults |
| Standards and accountability | Design and operations | Map a requirement to an owner and evidence; confirm applicable sector/jurisdiction separately |
| Authorised security validation | Isolated test environment | Use our disposable virtual services to validate controls; do not scan a live training/production network |

Active scans, exploitation, patches and restarts can have different consequences on live OT than on a disposable web lab. For this learning project, use the owned simulation. A factory test needs an authorised scope, operator coordination and a suitable test/maintenance plan. We have not run scans against IDN or third parties.

## AI has a role, but does not repair trust automatically

A later AI monitor could help correlate missing heartbeats, unusual writes, repeated jams or mass-balance discrepancies. Those are investigation signals, not proof of an attacker or fraud. It still needs trustworthy inputs and access boundaries. A vision model or LLM with write access could also become a new endpoint to protect. Keep proposed classifications/recommendations separate from permission to bypass interlocks.

Current protections are deliberately limited to an isolated teaching workbench: loopback protocols, a private preview recommendation, bounded application queues/history, basic request/envelope checks, stale-telemetry display and **no MQTT-to-control handler**. These checks do not establish production security or independent machine safety.

## Public primary sources

1. [NIST SP 800-82 Rev. 3: OT security](https://csrc.nist.gov/pubs/sp/800/82/r3/final). The referenced final publication is Rev. 3; NIST's page also links a Rev. 4 draft. We are not treating that draft as a final standard.
2. [NIST IR 8259A: IoT device cybersecurity baseline](https://csrc.nist.gov/pubs/ir/8259/a/final).
3. [Modbus Organization: application and security specifications](https://www.modbus.org/modbus-specifications).
4. [ISA: public overview of ISA/IEC 62443](https://www.isa.org/standards/isa-62443-series-of-standards). No licensed standard text is included here.
5. [IDN: public course outline](https://www.idn.id/training-ics-iot-industrial-security/), used to select the learning themes only.
