#include "controller.h"

void controller_init(Controller *c) {
    *c = (Controller){ .mode = STOPPED, .fault = "", .event = "ready" };
}
const char *controller_mode_name(ControlMode mode) {
    switch (mode) {
        case RUNNING: return "RUNNING";
        case FAULT: return "FAULT";
        default: return "STOPPED";
    }
}
static void trip(Controller *c, const char *reason) {
    c->mode = FAULT;
    c->gate_plastic = false;
    c->fault = reason;
    c->event = reason;
    c->previous_sensor = false;
}
void controller_step(Controller *c, const Inputs *in) {
    c->event = "";
    if (in->now_ms < c->last_ms) {
        trip(c, "CLOCK_REGRESSION");
        return;
    }
    c->last_ms = in->now_ms;
    if (!in->link_ok) { trip(c, "INPUT_LINK_LOST"); return; }
    if (in->jam) { trip(c, "JAM"); return; }
    if (c->mode == FAULT) {
        if (in->reset) {
            c->mode = STOPPED;
            c->fault = "";
            c->previous_sensor = false;
            c->event = "fault_reset";
        }
        return; /* Reset never restarts movement. */
    }
    if (in->stop) {
        c->mode = STOPPED;
        c->gate_plastic = false;
        c->previous_sensor = false;
        c->event = "stopped";
        return; /* Stop wins over a simultaneous start. */
    }
    if (in->start) { c->mode = RUNNING; c->event = "started"; }
    if (c->mode != RUNNING) {
        c->previous_sensor = false;
        c->gate_plastic = false;
        return;
    }
    if (in->sensor && !c->previous_sensor) {
        if (in->item_kind != 1 && in->item_kind != 2) {
            trip(c, "UNKNOWN_ITEM_CLASS");
            return;
        }
        c->sensor_since_ms = in->now_ms;
        c->gate_until_ms = in->now_ms + 500;
        c->gate_plastic = in->item_kind == 1;
        c->event = in->item_kind == 1 ? "plastic_detected" : "other_detected";
    } else if (in->sensor && in->now_ms - c->sensor_since_ms >= 3000) {
        trip(c, "SENSOR_STUCK");
        return;
    }
    if (in->now_ms >= c->gate_until_ms) c->gate_plastic = false;
    c->previous_sensor = in->sensor;
}

