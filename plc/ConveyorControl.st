(* Structured Text reading comparison for src/controller.c.
   The workbench executes C, not this file. No PLC compile/runtime is claimed.
   Mode: 0 STOPPED, 1 RUNNING, 2 FAULT. Call with a monotonic millisecond clock.
   Explicit boolean edge memory is the idea normally provided by R_TRIG.
   Absolute timestamps make the C/ST timing comparison visible; this example
   does not instantiate the standard TON/TP timer blocks. *)
FUNCTION_BLOCK ConveyorControl
VAR_INPUT
    NowMs : ULINT;
    StartCmd, StopCmd, ResetCmd : BOOL;
    Jam, LinkOk, Photoeye : BOOL;
    ItemKind : INT; (* 1 plastic, 2 other, 0 unknown *)
    GateHoldMs : ULINT := 500;
    SensorTimeoutMs : ULINT := 3000;
END_VAR
VAR_OUTPUT
    Mode : INT := 0;
    BeltRun, GatePlastic, SensorRising : BOOL;
    Fault, Event : STRING[32];
END_VAR
VAR
    PreviousStart, StartRising, PreviousSensor : BOOL;
    LastMs, SensorSinceMs, GateUntilMs : ULINT;
    TripReason : STRING[32];
END_VAR

Event := '';
TripReason := '';
StartRising := StartCmd AND NOT PreviousStart;
PreviousStart := StartCmd;
SensorRising := FALSE;

IF NowMs < LastMs THEN
    TripReason := 'CLOCK_REGRESSION';
ELSE
    LastMs := NowMs;
    IF NOT LinkOk THEN
        TripReason := 'INPUT_LINK_LOST';
    ELSIF Jam THEN
        TripReason := 'JAM';
    ELSIF Mode = 2 THEN
        IF ResetCmd THEN
            IF Photoeye AND ((Fault = 'SENSOR_STUCK') OR
               ((Fault = 'UNKNOWN_ITEM_CLASS') AND (ItemKind <> 1) AND (ItemKind <> 2))) THEN
                Event := 'reset_blocked_sensor';
            ELSE
                Mode := 0;
                Fault := '';
                PreviousSensor := FALSE;
                GateUntilMs := 0;
                Event := 'fault_reset';
            END_IF;
        END_IF;
    ELSIF StopCmd THEN
        Mode := 0;
        GatePlastic := FALSE;
        PreviousSensor := FALSE;
        GateUntilMs := 0;
        Event := 'stopped';
    ELSE
        IF StartRising THEN
            Mode := 1;
            Event := 'started';
        END_IF;
        IF Mode = 1 THEN
            IF Photoeye AND NOT PreviousSensor THEN
                IF (ItemKind <> 1) AND (ItemKind <> 2) THEN
                    TripReason := 'UNKNOWN_ITEM_CLASS';
                ELSE
                    SensorRising := TRUE;
                    SensorSinceMs := NowMs;
                    GateUntilMs := NowMs + GateHoldMs;
                    GatePlastic := ItemKind = 1;
                    IF GatePlastic THEN
                        Event := 'plastic_detected';
                    ELSE
                        Event := 'other_detected';
                    END_IF;
                END_IF;
            ELSIF Photoeye AND ((NowMs - SensorSinceMs) >= SensorTimeoutMs) THEN
                TripReason := 'SENSOR_STUCK';
            END_IF;
            IF NowMs >= GateUntilMs THEN
                GatePlastic := FALSE;
            END_IF;
            PreviousSensor := Photoeye;
        ELSE
            PreviousSensor := FALSE;
            GatePlastic := FALSE;
        END_IF;
    END_IF;
END_IF;

IF TripReason <> '' THEN
    Mode := 2;
    Fault := TripReason;
    Event := TripReason;
    GatePlastic := FALSE;
    GateUntilMs := 0;
    PreviousSensor := FALSE;
    SensorRising := FALSE;
END_IF;
BeltRun := Mode = 1;
END_FUNCTION_BLOCK
