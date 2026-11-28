# Known Limitations

## Hardware

- The ESP32 firmware was supplied in chat but is not checked into this repository.
- A PySerial bridge and parser for that sketch's protocol are implemented; no physical ESP32/COM port is connected or HIL-tested.
- No real sensors or motor are connected.
- Hardware mode remains OFFLINE until it receives a fresh valid DATA frame; simulator values are kept separate.
- The supplied sketch automatically starts the motor during setup. Motor power must remain isolated while connecting unless that behavior and all independent protections are changed and verified.
- The supplied protocol does not contain actual belt speed, load, vibration, belt slip, energy, or firmware fault state. These remain unavailable in hardware mode.
- GPIO, sensor models, voltage, current ratings, pin assignments, and wiring remain unspecified.
- An independent physical emergency stop and electrical protection are required but have not been verified.

## ML

- The model is trained on synthetic normal-operation data.
- The anomaly score is not a probability.
- No independently labeled real dataset or accuracy claim exists.

## Simulator

- Telemetry remains synthetic.
- Vibration and belt slip may be proxies.
- Power and energy remain estimates.
- Health score remains heuristic.

## Animation

- Browser animation was not fully automated.
- The physical asset and digital model are visual representations, not CAD geometry.
- CSS layout can vary across browser widths.
- The legacy SVG compatibility function remains in `app.py` but is not used by the current Digital Twin page.

## Persistence and Deployment

- History remains session/process memory.
- No database or persistent time-series storage was added.
- No public deployment or Android APK was added.
- No React or FastAPI migration was performed.
