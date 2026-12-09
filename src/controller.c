#include "controller.h"
#include <string.h>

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
    c->sensor_rising = false;
    c->gate_until_ms = 0;
}
void controller_step(Controller *c, const Inputs *in) {
    c->scan_count++;
    c->event = "";
    c->start_rising = in->start && !c->previous_start;
    c->previous_start = in->start;
    c->sensor_rising = false;
    if (in->now_ms < c->last_ms) {
        trip(c, "CLOCK_REGRESSION");
        return;
    }
    c->last_ms = in->now_ms;
    if (!in->link_ok) { trip(c, "INPUT_LINK_LOST"); return; }
    if (in->jam) { trip(c, "JAM"); return; }
    if (c->mode == FAULT) {
        if (in->reset) {
            /* Reset acknowledges a cleared cause; it does not bypass it. */
            if (in->sensor &&
                (strcmp(c->fault, "SENSOR_STUCK") == 0 ||
                 (strcmp(c->fault, "UNKNOWN_ITEM_CLASS") == 0 &&
                  in->item_kind != 1 && in->item_kind != 2))) {
                c->event = "reset_blocked_sensor";
                return;
            }
            c->mode = STOPPED;
            c->fault = "";
            c->previous_sensor = false;
            c->gate_until_ms = 0;
            c->event = "fault_reset";
        }
        return; /* Reset never restarts movement. */
    }
    if (in->stop) {
        c->mode = STOPPED;
        c->gate_plastic = false;
        c->previous_sensor = false;
        c->gate_until_ms = 0;
        c->event = "stopped";
        return; /* Stop wins over a simultaneous start. */
    }
    /* A held Start must be released and pressed again after stop/reset. */
    if (c->start_rising) { c->mode = RUNNING; c->event = "started"; }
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
        c->sensor_rising = true;
        c->sensor_since_ms = in->now_ms;
        c->gate_until_ms = in->now_ms + EVERYWARE_GATE_HOLD_MS;
        c->gate_plastic = in->item_kind == 1;
        c->event = in->item_kind == 1 ? "plastic_detected" : "other_detected";
    } else if (in->sensor && in->now_ms - c->sensor_since_ms >= EVERYWARE_SENSOR_TIMEOUT_MS) {
        trip(c, "SENSOR_STUCK");
        return;
    }
    if (in->now_ms >= c->gate_until_ms) c->gate_plastic = false;
    c->previous_sensor = in->sensor;
}


