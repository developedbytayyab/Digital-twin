# Conveyor Digital Twin — Rework Report

**Date:** 2026-11-22  
**Scope:** Streamlit Phase 3 repair and software integration for the ESP32 Serial protocol supplied by the user. No physical hardware was available for HIL validation.

## Repair checklist

- [x] Inspect app, simulator, optimizer, detector, requirements, tests, component code, previous reports, and available design assets.
- [x] Preserve a pre-edit source archive outside the project folder.
- [x] Repair light/dark theme tokens and readable responsive controls.
- [x] Wire controls to simulator/session state and explicit offline hardware status.
- [x] Replace the SVG-only visualization with a state-driven Three.js component.
- [x] Repair chart history, timestamps, initial empty states, and bounded storage.
- [x] Add an ESP32 USB Serial bridge with separate hardware telemetry history and explicit offline/online state.
- [x] Mark unsupported ESP32 measurements unavailable and gate connection/motor actions behind safety confirmations.
- [x] Run regression tests, syntax checks, application health check, and browser validation.
- [x] Record implementation, UI, 3D, and regression findings in separate reports.

## Files changed

- `app.py` — removed conflicting static SVG/CSS pages; added themed command center, simulator callbacks, explicit hardware-offline status, reusable charts, ML and optimization actions, baselines, CSV/PDF reports, and nine consistent pages.
- `hardware_bridge.py` — validated ESP32 Serial parser, AUTO COM detection, ACK command transport, freshness checking, and explicit unavailable values for telemetry not in the firmware contract.
- `digital_twin.py` — Streamlit Custom Components v2 adapter with stable instance keys and live telemetry updates.
- `digital_twin.js` — interactive Three.js/OrbitControls conveyor scene.
- `simulator.py` — unique ISO timestamped telemetry, bounded history, and zero RPM at true stop/stall.
- `.streamlit/config.toml` — industrial light-theme base values.
- `requirements.txt` — raised Streamlit minimum to 1.50 for the v2 component API.
- `tests/test_digital_twin.py` — component payload, pause, orbit, animation, and cleanup tests.
- `tests/test_simulator.py` — timestamp, history, and stopped/stalled motor regression coverage.
- `tests/test_hardware_bridge.py` — ESP32 data validation, timezone-aware sample timestamps, unavailable sensor values, and preserved disconnect errors.
- `HARDWARE_REQUIREMENTS.md` — actual Serial contract, missing sensor fields, and supplied firmware auto-start warning.
- `tests/test_animation.py` — removed tests for the retired SVG renderers.
- `REWORK_REPORT.md`, `UI_BUG_FIX_REPORT.md`, `THREE_D_IMPLEMENTATION_REPORT.md`, `REGRESSION_TEST_REPORT.md` — requested reports.
- `docs/screenshots/light.png` — available light-theme screenshot. A dark-theme screenshot is not present.

A backup of the 28 original project files is stored at `%USERPROFILE%\.copilot\session-state\e70bdc6c-a05e-4516-a69a-b0a296016fcd\files\ConveyorDigitalTwin-pre-rework-20261120.zip`.

## Root causes addressed

1. A page-wide dark CSS palette was applied regardless of Streamlit's active light appearance; hard-coded text and button colors, plus global widget descendant overrides, disagreed with Streamlit's generated widget colors.
2. The “3D” implementation was an SVG/CSS picture and a legacy second SVG renderer. Animation used CSS durations rather than a persistent orbitable 3D model.
3. The app initialized just one sample while most trend charts were gated on at least two rows. Timestamps were only second-resolution strings, so rapidly repeated samples were indistinguishable and x-axis values treated time as categories.
4. Controls were spread among oversized widget grids and a fragment reran the entire app. Reset and recommendation writes conflicted with widget keys, hardware selection did not provide a single authoritative telemetry source, and some reports had no export when history was empty.
5. Prior hardware handling either always displayed offline or risked presenting simulator data as hardware; the updated app now uses separate data histories and requires fresh Serial telemetry for ONLINE state.

Details and limitations are in the companion UI, 3D, and regression reports.

## Features implemented

- Light industrial theme, dark industrial theme, and a working labeled theme toggle.
- Overview, Digital Twin, Live Monitoring, AI Intelligence, Optimization, Hardware & IoT, Fault Management, Reports, and Settings navigation.
- Functional start, pause/resume, stop, next-step, reset, speed/load, fault apply/clear, optimization/apply, ML detection, baseline capture/compare, theme toggle, and CSV/PDF exports.
- A 3D frame, moving belt/packages/rollers, RPM-driven motor shaft, product sensor, current/thermal/fault indicators, telemetry overlays, cyan twin and sensor connections, scanning beam, and camera orbit/pan/zoom.
- Six historical charts with a useful pre-telemetry empty state and unique millisecond-offset ISO timestamps.
- A software-only status; no physical sensor reading or motor connection is claimed.
- ESP32 USB Serial mode for the user's `DATA`/`ACK` contract. The UI shows offline until valid telemetry arrives and does not substitute simulation values.
- Hardware reports and 3D overlays use only fields supplied by the firmware; load, actual belt speed, vibration, belt slip, energy, and fault state remain unavailable.
- Hardware KPI cards show Products in/out using the firmware's IR1 entry and IR2 exit counters; unsupported energy, vibration, and condition-index cards are omitted in hardware mode. The 3D overlay labels command percentage as PWM, not measured belt speed.
- Dashboard Settings control default chart history length and CSV selected columns. CSV headings/order are standardized and samples are sorted chronologically.
- A boot-safety notice and separate connection/control confirmations reflect the firmware's automatic motor start behavior.

## Validation performed

- Baseline before changes: `42 passed`.
- Latest suite after Serial path corrections: `47 passed`.
- Python `py_compile`: passed.
- Node.js `node --check digital_twin.js`: passed.
- Streamlit server smoke test: `/_stcore/health` returned HTTP 200 / `ok`.
- Actual browser: the earlier rework session rendered the 3D scene and exercised simulator controls. In this continuation, headless `AppTest` confirmed Hardware OFFLINE and a successful return to Simulation/Next step with zero app exceptions. Only a light-theme screenshot asset exists; dark-theme screenshot capture remains incomplete.

The exact regression output, browser exercises, initial UI issue encountered while iterating, and unavailable hardware criteria are listed in `REGRESSION_TEST_REPORT.md`.

## Dependencies and run commands

Python dependencies are listed in `requirements.txt`; the Streamlit minimum is now 1.50. Three.js 0.187.0 and its matching OrbitControls module are browser ESM imports from jsDelivr; no additional Python or npm package is required for this inline component.

```powershell
Set-Location 'C:\Users\TAYYAB\Desktop\Roll 18\Conveyor_Digital_Twin_Ready_Project'
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Run regression tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Remaining limitations

- ESP32 Serial transport and motor-command support are implemented in software, but a physical board, COM port, sensor calibration, and HIL validation are unavailable. The firmware supplied in chat starts the motor during setup; do not connect it to a powered motor until boot behavior and independent protection are made safe and verified.
- Three.js and OrbitControls are fetched from pinned jsDelivr URLs; offline use or a restrictive CSP prevents the 3D model from loading. The component shows an accessible explicit error. Bundle the same-version modules locally for offline deployment.
- The physical-side model is an illustrative, labeled software model—not a supplied machine photograph or a model of a specific machine.
- Synthetic ML data and heuristic limits are uncalibrated and must not be used for safety or maintenance decisions.
