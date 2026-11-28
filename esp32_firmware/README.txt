ESP32 SERIAL INTEGRATION — HARDWARE NOT CONNECTED
==============================================
The Python app includes a USB Serial bridge for the user's sketch pasted in chat.
It stays OFFLINE until a valid, fresh DATA frame arrives from the ESP32.
The sketch source itself is not stored in this repository.

Serial contract:
- 115200 baud
- DATA,<millis>,<ir1>,<ir2>,<entry>,<exit>,<rpm>,<temperatureC>,<voltageV>,<currentmA>,<motorPWM>
- Commands: START, STOP, PWM=0..255; responses: ACK,...

Critical: the supplied sketch automatically calls setMotor(START_SPEED) after
setup. Opening Serial may reset the board and start the motor. Keep motor power
physically isolated during connection and do not enable dashboard motor controls
until firmware auto-start and independent safety protections have been verified.

No board or COM port is currently available. Sensor calibration, wiring, HIL,
physical motor control, and safety behavior have not been tested.
