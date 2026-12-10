#ifndef EVERYWARE_CONTROLLER_H
#define EVERYWARE_CONTROLLER_H
#include <stdbool.h>
#include <stdint.h>

/* The QNX build path cannot silently substitute a Linux compiler. */
#if defined(EVERYWARE_QNX_BUILD) && (!defined(__QNX__) || __QNX__ < 800 || __QNX__ >= 900)
#error "Everyware QNX builds require the QNX 8 target compiler"
#endif

/* Learning settings in milliseconds. Rebuild/restart after changing a value. */
#ifndef EVERYWARE_GATE_HOLD_MS
#define EVERYWARE_GATE_HOLD_MS 500
#endif
#ifndef EVERYWARE_SENSOR_TIMEOUT_MS
#define EVERYWARE_SENSOR_TIMEOUT_MS 3000
#endif
#if EVERYWARE_GATE_HOLD_MS <= 0 || EVERYWARE_SENSOR_TIMEOUT_MS <= 0
#error "Controller timers must be positive milliseconds"
#endif

typedef enum { STOPPED, RUNNING, FAULT } ControlMode;
typedef struct {
    uint64_t now_ms;
    bool start, stop, reset, jam, link_ok, sensor;
    int item_kind; /* 1 = plastic, 2 = other; 0 = unknown */
} Inputs;
typedef struct {
    ControlMode mode;
    bool previous_sensor;
    bool previous_start, start_rising, sensor_rising;
    uint64_t scan_count;
    uint64_t sensor_since_ms, gate_until_ms, last_ms;
    const char *fault, *event;
    bool gate_plastic;
} Controller;

void controller_init(Controller *controller);
void controller_step(Controller *controller, const Inputs *inputs);
const char *controller_mode_name(ControlMode mode);
#endif


