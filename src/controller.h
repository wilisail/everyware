#ifndef EVERYWARE_CONTROLLER_H
#define EVERYWARE_CONTROLLER_H
#include <stdbool.h>
#include <stdint.h>

typedef enum { STOPPED, RUNNING, FAULT } ControlMode;
typedef struct {
    uint64_t now_ms;
    bool start, stop, reset, jam, link_ok, sensor;
    int item_kind; /* 1 = plastic, 2 = other; 0 = unknown */
} Inputs;
typedef struct {
    ControlMode mode;
    bool previous_sensor;
    uint64_t sensor_since_ms, gate_until_ms, last_ms;
    const char *fault, *event;
    bool gate_plastic;
} Controller;

void controller_init(Controller *controller);
void controller_step(Controller *controller, const Inputs *inputs);
const char *controller_mode_name(ControlMode mode);
#endif

