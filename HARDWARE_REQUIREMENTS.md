# Hardware Requirements

## Current Status

The application supports both **Simulation** and **Hardware (USB Serial)** modes.
With no ESP32 connected, Simulation continues to work and Hardware clearly reports
**OFFLINE**. Hardware changes to **ONLINE** only after a valid, fresh `DATA` frame
is received. Simulator and hardware histories are kept separate.

The user supplied the ESP32 sketch in chat; that firmware is not present as a
source file in this repository. The Python bridge implements the sketch's contract:

- 115200 baud
- `DATA,<millis>,<ir1>,<ir2>,<entry>,<exit>,<rpm>,<temperatureC>,<voltageV>,<currentmA>,<motorPWM>` parser
- `START`, `STOP`, and `PWM=0..255` acknowledgment
- `AUTO` COM-port detection or an explicit COM-port name
- 2.5-second heartbeat timeout
- Physical E-stop remains independent and is not software emulated

The bridge validates serial input before storing it. The sketch reports PWM command,
Hall RPM, INA219 voltage/current, LM35 temperature, IR states, and entry/exit counts.
It does **not** report actual belt speed, load, vibration, belt slip, energy, or a
fault state; these values stay unavailable rather than being fabricated.

**Important boot behavior:** the supplied sketch calls `setMotor(START_SPEED)` in
`setup()` after 500 ms. Opening USB Serial may reset the board and cause the motor to
start without a dashboard command. The Hardware page warns and requires confirmation
that motor power is physically isolated before connecting. Dashboard motor controls
remain locked until the firmware auto-start has been removed/disabled and the
independent E-stop and limits have been verified.

No ESP32 or COM port is connected in the current environment, so actual hardware
communication and motor behavior have not been tested. There are no motor ratings,
wiring schematic, sensor calibration records, or safety test results in the repository.

Hardware values must be collected from nameplates, datasheets, and measured tests. The simulator values in `simulator.py` must not be assumed to describe the user's hardware.

## Information Required Before Firmware or Motor Control

| Item | Missing information | Why it is required |
|---|---|---|
| ESP32 board/module | Exact part number, 3.3 V/5 V capability, ADC behavior, Wi-Fi/USB interfaces | Defines GPIO, ADC accuracy, power, and protocol options |
| DC motor | Part number, rated voltage, stall voltage, rated current, stall current, RPM, gearbox ratio, encoder | Defines driver, supply, protection, and speed calculation |
| Motor driver | Exact model, logic voltage, PWM interface, peak/continuous current, braking mode, enable/fault pins | Prevents GPIO overload and incorrect command wiring |
| Current sensor | Exact model, method, range, shunt or isolated link, voltage, gain, calibration | Defines ADC scaling and fault thresholds |
| Temperature sensor | Exact model/channel, type, range, accuracy, location, response time | Defines ADC or digital protocol and shutdown thresholds |
| Speed sensor | Hall encoder/IR/tachometer model, pulses/revolution, electrical output | Defines encoder pins and RPM calculation |
| Object sensor | Exact model, output type, sensing range, voltage, response time | Defines detection input and debouncing |
| Vibration sensor | Exact model and interface, if used beyond the current software proxy | Defines sampling and ML features |
| Belt-slip measurement | Method of detecting/estimating slip | The current software field is synthetic |
| Supply | Main supply voltage, peak current, wiring/fuse, ground topology | Protects ESP32 and motor circuits |
| ESP32 pin assignments | GPIO number for PWM, enable, direction, encoder, current, temperature, object sensor, E-stop | Required for schematic and firmware |
| ADC/reference | ADC reference, divider ratios, attenuation, filtering, channel mapping | Prevents measurement scaling and electrical damage |
| Emergency stop | Hardware E-stop type, normally-open/normally-closed contacts, power cutoff architecture | Independently removes motor power |
| Limit/protective switches | Positions and normally-open/normally-closed behavior | Prevents mechanical travel or jam damage |
| Enclosure | Safety rating, ingress protection, ventilation, isolation, grounding | Defines environmental and personnel safety |

## Required ESP32 Electrical and Safety Interface

At minimum, document and test:
- PWM frequency and duty-cycle range
- Motor enable/disable behavior on boot and reset
- Motor direction interface
- Encoder A/B/pulse pin assignments
- Analog sensor channels and divider networks
- Digital sensor pull-up/pull-down requirements
- Hardware E-stop wired to remove driver enable/power independently
- Overcurrent and overtemperature thresholds
- Brownout, reset, watchdog, and disconnection behavior
- Ground isolation and common-ground plan
- 3.3 V logic and motor supply separation
- Fuse, circuit breaker, TVS, flyback, and EMI protection
- Optoisolation or galvanic isolation where required
- Reverse-polarity, short-circuit, and motor stall protection
- Safe boot and fail-safe default command

## Communication Requirements

Choose and document one or more approved transport options:

### Serial
- Baud rate
- USB/UART/RS-485 choice
- Isolation level
- Frame format
- Maximum payload and timeout
- Reconnect/recovery behavior

### Wi-Fi/HTTP
- Network topology
- Authentication
- TLS/HTTP choice
- API endpoint and retry behavior
- Offline queue behavior
- Security of credentials

### MQTT
- Broker, QoS, topic tree, retain policy
- Client certificate/token method
- Reconnect/LWT behavior
- Command authorization

The final protocol is not specified in this repository. It must include:
- Schema/version
- Device ID
- Sequence number
- Timestamp and clock source
- Unit fields
- Sensor validity/status fields
- Command ID and acknowledgement
- Freshness timeout
- Heartbeat/watchdog
- Reject behavior for malformed/out-of-range data

## Sensor Scaling and Calibration

Each sensor needs:
- Datasheet range and accuracy
- Zero and full-scale readings
- ADC/raw or digital unit
- Calibration equation
- Filter/window settings
- Unit
- Startup and fault state
- Repeatability test method
- Maximum/normal warning/shutdown thresholds

## Firmware Safety State Machine

Before motor actuation, specify at least:
- `DISCONNECTED`
- `SAFE_STOP`
- `IDLE`
- `STARTING`
- `RUNNING`
- `WARNING`
- `FAULT`
- `E_STOP`

Rules:
- Loss of command heartbeat enters safe stop.
- Loss of sensor telemetry enters safe stop or bounded advisory-only mode.
- Invalid sensor values must never be interpreted as normal.
- ML or optimizer output cannot bypass hardware limits.
- Firmware must enforce independent current, temperature, and command limits.
- E-stop must be independent of ESP32 software.
- Motor restart requires explicit manual/authorized reset after fault clearance.

## Proposed Data Contract

Example fields must be validated; exact units and ranges are to be supplied or calibrated:

```text
device_id
timestamp
sequence
speed_command_pct
actual_speed_pct
rpm
motor_current_a
motor_voltage_v
temperature_c
object_detected
object_count
vibration_mm_s
speed_pulses
belt_slip_pct
sensor_status
fault_status
firmware_version
heartbeat
command_ack
```

Do not add fields until the actual sensor model and interface are known.

## Required HIL and Commissioning Tests

- GPIO and pin map verification
- Motor-off sensor measurement and noise test
- PWM/enable safety test
- E-stop response-time test
- Encoder direction and scaling test
- Current sensor calibration test
- Temperature sensor calibration and alarm test
- Object sensor test with debounce
- Supply undervoltage/overvoltage test
- Power loss/reboot test
- Communication loss/watchdog test
- Motor stall test at a safely limited source
- Belt slip/jam test
- Overcurrent and overtemperature trip test
- Restart interlock test
- API/firmware malformed packet test
- Long-duration thermal and mechanical test

## Initial Operating Restrictions

- Do not connect the existing optimizer to a motor.
- Do not enable motor output from Streamlit until firmware boot behavior and independent protection are verified.
- Do not infer 24 V, 180 RPM, 2 A, 65 °C, or 80 °C limits as physical ratings.
- Do not claim real hardware integration until firmware, schematics, calibration, HIL, and safety testing exist.
