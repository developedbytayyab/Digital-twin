# Regression Test Report

## Automated tests

Command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Latest full run (2026-11-24): **49 passed**. The baseline prior to edits was **42 passed**. The expanded suite covers simulator dynamics, fault scenarios, bounded/valid telemetry, ESP32 Serial parsing and unavailable measurements, connection/heartbeat state, ML training and anomaly flags, optimizer decisions, report generation, component telemetry forwarding/pause behavior, and 3D source behavior/lifecycle.

Syntax checks previously passed:

```powershell
.\.venv\Scripts\python.exe -m py_compile app.py digital_twin.py simulator.py optimizer.py ml_detector.py
node --check digital_twin.js
```

## Startup and actual browser

- `streamlit run app.py --server.headless true --server.port 8504` started.
- `http://localhost:8504/_stcore/health` returned `200` and `ok`.
- The integrated Chromium browser rendered all nine sidebar routes, simulation controls, the pre-reading helpful empty state, and the 3D component.
- WebGL initialization and the Three.js CDN module load succeeded in Chromium; the component announced `3D scene ready` and exposed an interactive canvas with orbit instructions.
- Advancing one simulation step produced simulator-driven KPI values and six historical Plotly charts. Their x-axis labels included uniquely offset ISO timestamps.
- `docs/screenshots/light.png` exists; a dark-theme screenshot is not present and remains outstanding.
- Headless Streamlit `AppTest` rendered Hardware mode with an explicit OFFLINE state and firmware auto-start warning with zero app exceptions.
- `AppTest` switched back to Simulation, advanced a step, and observed the simulator KPI/step notice with zero app exceptions.
- Final all-page `AppTest` smoke run rendered all nine pages without app exceptions, verified Hardware OFFLINE, and verified a Simulation Next step.
- Simulated an open Serial port with stale telemetry in `AppTest`; the page showed `HEARTBEAT LOST` in both alert and status table and did not show `SERIAL ONLINE`.
- Hardware KPI `AppTest` confirmed Products in/out and verified energy, condition-index, and vibration cards are omitted; settings page rendered chart-history and CSV-column controls.
- CSV tests verify stable readable headers, chronological ordering, special-character preservation, and selected-column behavior.
- Fresh Streamlit startup on port 8507 returned HTTP 200 / `ok` from `/_stcore/health`.
- Python compilation passed for all 13 root and `tests/` Python files; `node --check digital_twin.js` passed.
- No ESP32/COM port was attached; parser and UI behavior are validated, but physical Serial, motor commands, and HIL behavior remain untested.

## Known test failures / iteration

- The original baseline suite passed completely.
- One intermediate new test assumed that selecting a zero target instantaneously stopped belt deceleration. The existing simulator intentionally ramps speed gradually; the test was corrected to represent the actual stopped state, rather than changing the ramp physics.
- During the first browser action, a stale Streamlit fragment session raised a missing `mode` session-state exception. The fragment now defensively initializes its shared state before rendering; a fresh actual-browser run successfully generated a step and charts.
- Browser/JS test logs initially showed a deprecated `THREE.Clock` warning. Animation timing was changed to a bounded `performance.now()` delta so the renderer does not use that deprecated API.
- A local Playwright npm module is not installed. Current dashboard route checks used Streamlit's headless `AppTest`; the earlier rework session exercised the Three.js canvas in an integrated browser.

## Criteria verified or outstanding

- **Verified by tests/browser:** light and dark palette values, theme switch interaction, complete sidebar navigation, clickable simulation actions, telemetry-backed charts/metrics, 3D WebGL canvas and successful scene initialization, interactive camera controls, component telemetry payload, component pause/motion gates, optimizer, ML detector, fault handling, CSV/PDF generation, and simulator history.
- **Must remain labeled as limitations:** physical ESP32/motor behavior and HIL are untested; unreported firmware fields remain unavailable; ML training is synthetic; CDN connectivity and WebGL are needed for the real 3D scene.
- The custom component source was parsed by Node; the canvas and perspective scene were loaded in a browser. Arbitrary visual/rotation changes for each industrial fault are validated through simulator-state and source tests plus browser scene status, not through an external hardware bench.
- No application exceptions occurred in the successful all-page smoke run. Physical hardware tests remain outstanding because no ESP32 is available.

## Manual commands

```powershell
Set-Location 'C:\Users\TAYYAB\Desktop\Roll 18\Conveyor_Digital_Twin_Ready_Project'
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```
