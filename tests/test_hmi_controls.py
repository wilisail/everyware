"""HMI interaction regressions; execute the actual browser renderer with a small DOM fixture."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

DOM = r"""
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync("web/index.html", "utf8");
let document;
class Element {
  constructor(tag) {this.tagName = tag; this.children = []; this.dataset = {};
    this.parent = null; this.textContent = ""; this.disabled = false; this.listeners = {};}
  appendChild(child) {child.parent = this; this.children.push(child); return child;}
  contains(node) {return this === node || this.children.some(child => child.contains(node));}
  replaceChildren() {
    if (this.children.some(child => child.contains(document.activeElement))) document.activeElement = null;
    this.children.forEach(child => {child.parent = null;});
    this.children = [];
  }
  addEventListener(event, listener) {this.listeners[event] = listener;}
  closest() {return {open: false};}
  setAttribute(name, value) {this[name] = value;}
  focus() {document.activeElement = this;}
}
const elements = new Map();
document = {
  activeElement: null,
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, new Element("div"));
    return elements.get(id);
  },
  createElement(tag) {return new Element(tag);},
  querySelectorAll(selector) {
    if (selector !== "[data-alarm-id]") return [];
    const result = [];
    function visit(node) {
      if (node.dataset.alarmId) result.push(node);
      node.children.forEach(visit);
    }
    visit(this.getElementById("activeAlarms"));
    return result;
  }
};
const sent = [];
const context = {document, connected: true, commandBusy: false, lastData: null,
  text(id, value) {document.getElementById(id).textContent = value;},
  sendCommand(command, extra) {sent.push({command, ...extra});}};
function extract(name, nextName) {
  const start = html.indexOf("function " + name + "(");
  const end = html.indexOf("\nfunction " + nextName + "(", start);
  assert.ok(start >= 0 && end > start);
  return html.slice(start, end);
}
vm.runInNewContext(extract("updateButtons", "connectionState") +
  extract("renderSupervision", "renderReplay"), context);
const alarm = {id: "A1", severity: "STOP", source: "controller", code: "JAM",
  raised_s: 300.4, condition: "Cause/interlock still active",
  acknowledged: false, action: "Clear jam → Reset fault → Start belt"};
const data = {item: null, modbus_io: {connected: true}, mqtt_io: {enabled: true, stale: false},
  actuators: {belt: false, gate_plastic: false},
  supervision: {guidance: {heading: "Conveyor jam", action: alarm.action, tone: "stop"},
    phase: "No active item", last_detection: null, last_sorted: null,
    alarms: {active: [alarm], count: 1, unacknowledged: 1, history: []}, trace: []}};
const body = document.getElementById("activeAlarms");
function button() {return body.children[0].children[3].children[0];}
"""

@unittest.skipUnless(shutil.which("node"), "Node is needed for DOM interaction regression checks")
class HmiControlTests(unittest.TestCase):
    def run_browser(self, case):
        result = subprocess.run(["node", "-e", DOM + case], cwd=ROOT,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_acknowledge_keeps_focus_and_click_target_while_snapshots_arrive(self):
        self.run_browser(r"""
context.renderSupervision(data);
const original = button();
original.focus();
for (let i = 0; i < 25; i++) {
  context.renderSupervision(JSON.parse(JSON.stringify(data)));
}
assert.equal(button(), original, "Polling must not replace an interactive alarm button");
assert.equal(document.activeElement, original, "Polling must preserve keyboard focus");
original.listeners.click();
assert.equal(sent.length, 1);
assert.equal(sent[0].command, "ack_alarm");
assert.equal(sent[0].alarm_id, "A1");
context.connected = false; context.updateButtons();
assert.equal(original.disabled, true);
context.connected = true; context.updateButtons();
assert.equal(original.disabled, false);
context.commandBusy = true; context.updateButtons();
assert.equal(original.disabled, true);
""")

    def test_acknowledgement_clear_and_new_alarm_still_update(self):
        self.run_browser(r"""
context.renderSupervision(data);
data.supervision.alarms.active[0].acknowledged = true;
context.renderSupervision(data);
assert.equal(button().textContent, "Acknowledged");
assert.equal(button().disabled, true);
data.supervision.alarms.active[0].condition = "Cause appears clear; controller fault remains latched";
context.renderSupervision(data);
assert.match(body.children[0].children[2].textContent, /Cause appears clear/);
data.supervision.alarms.active = [];
context.renderSupervision(data);
assert.equal(body.children[0].children[0].textContent, "No current alarms.");
data.supervision.alarms.active = [{...alarm, id: "A2", acknowledged: false}];
context.renderSupervision(data);
assert.equal(button().textContent, "Acknowledge");
button().listeners.click();
assert.equal(sent[0].alarm_id, "A2");
""")

if __name__ == "__main__":
    unittest.main()
