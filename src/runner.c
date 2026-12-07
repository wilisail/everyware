#include "controller.h"
#include <stdio.h>

int main(void) {
    Controller c;
    char line[256], extra;
    controller_init(&c);
    while (fgets(line, sizeof line, stdin) != NULL) {
        unsigned long long now;
        int start, stop, reset, jam, link_ok, sensor, kind;
        int fields = sscanf(line, "%llu,%d,%d,%d,%d,%d,%d,%d %c",
                            &now, &start, &stop, &reset, &jam,
                            &link_ok, &sensor, &kind, &extra);
        if (fields != 8 || start < 0 || start > 1 || stop < 0 || stop > 1 ||
            reset < 0 || reset > 1 || jam < 0 || jam > 1 ||
            link_ok < 0 || link_ok > 1 || sensor < 0 || sensor > 1 ||
            kind < 0 || kind > 2) {
            puts("{\"error\":\"invalid input\"}");
            fflush(stdout);
            continue;
        }
        Inputs in = { .now_ms = (uint64_t)now, .start = start, .stop = stop,
            .reset = reset, .jam = jam, .link_ok = link_ok,
            .sensor = sensor, .item_kind = kind };
        controller_step(&c, &in);
        printf("{\"state\":\"%s\",\"belt\":%s,\"gate_plastic\":%s,"
               "\"fault\":\"%s\",\"event\":\"%s\",\"time_ms\":%llu}\n",
               controller_mode_name(c.mode), c.mode == RUNNING ? "true" : "false",
               c.gate_plastic ? "true" : "false", c.fault, c.event, now);
        fflush(stdout);
    }
    return 0;
}

