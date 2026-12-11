# Railway public-host verification — 11 December 2026

Live URL: https://everyware-production.up.railway.app/

The public HTTPS interface drove the actual running C controller, loopback Modbus device/gateway and MQTT broker/independent clients. Each lesson completed and every expected/observed checkpoint passed.

| Lesson | Checkpoints | Result |
| --- | --- | --- |
| mixed-sort | 3 | Passed |
| mqtt-loss | 4 | Passed |
| modbus-loss | 4 | Passed |

[Observed check report](host-check.json) · [Healthy services after cleanup](health-after-check.json).

The test driver was tools/check_public_host.py from repository commit a4b2e5371be6844f90685843ced85cef9dabaa51. For the external network, its per-request timeout was increased from 5 to 20 seconds; the initial 5-second attempt timed out. The public service does not report its deployed Git revision, so that revision was not independently verified.

After the tests, Free play started a fresh trial. The controller was STOPPED, Modbus was connected, and MQTT broker/publisher/subscriber were connected with fresh status. These tests exercise a shared simulated line and reset its in-memory trial.

The internal HTTP port reported by the user is 8080. The Docker command reads PORT, so this is valid; external visitors use HTTPS normally. Protocol ports 1502/1883 remain local to the service.

This is Linux host execution, not QNX OS execution. The separate [QNX compile/link record](../qnx-2026-12-11/README.md) remains distinct. Free-host availability is subject to the account's trial/free usage limits.
