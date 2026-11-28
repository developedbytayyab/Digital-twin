# Project Audit

**Audit date:** 2026-11-19

## Scope and Constraints

This was a read-only initial audit. No application, firmware, model, dependency, or configuration file was modified.

Inspected source and documentation:
- `app.py`
- `simulator.py`
- `optimizer.py`
- `ml_detector.py`
- `train_model.py`
- `requirements.txt`
- `README.txt`
- `UPGRADE_NOTES.txt`
- `esp32_firmware/README.txt`
- `models/isolation_forest.joblib`

The `.venv/` directory contains a local generated Python environment and was not audited package-by-package. It is not source or firmware. The user's ESP32 sketch was supplied in chat, not stored as firmware in this repository; a Serial parser/bridge and parser tests were added afterward. No physical hardware tests were available.

## Executive Summary

The repository is a coherent software-only Streamlit demonstration. Syntax compilation, module import, direct module exercise, model loading, and a Streamlit health-endpoint startup check passed. The simulation, rule-based optimizer, synthetic Isolation Forest, plots, 3D view, and CSV export are implemented.

It is not physically integrated, real-time hardware telemetry, or safety-rated control. There is no ESP32 source, serial/Wi-Fi protocol, sensor input, motor command path, physical safety interlock, or hardware test evidence.

## File Inventory

| File/folder | Purpose | Audit result |
|---|---|---|
| `app.py` | Streamlit UI and page routing | Implemented; several state/model/architecture concerns |
| `simulator.py` | Synthetic conveyor physics | Implemented software-only; assumptions are not calibrated |
| `optimizer.py` | Rule-based speed recommendation | Implemented; not closed-loop control |
| `ml_detector.py` | Isolation Forest training/inference | Implemented; synthetic data and illustrative rules |
| `train_model.py` | Model training entry point | Implemented |
| `requirements.txt` | Python dependencies | Minimal but unbounded and incomplete for deployment |
| `models/isolation_forest.joblib` | Bundled trained model | Loads successfully in the current environment |
| `esp32_firmware/README.txt` | Integration limitation notice | No firmware source |
| `README.txt` | Installation and demo guide | Accurate about simulation-only status |
| `UPGRADE_NOTES.txt` | Enhancement and limitations notes | Accurate but does not define hardware requirements |
| `.venv/` | Local virtual environment | Present in workspace; generated and not portable |

## Existing Functions

### `simulator.py`
- `MotorConfig`: Dataclass with synthetic electrical and thermal defaults.
- `ConveyorSimulator.__init__`
- `set_target_speed`
- `set_load`
- `set_fault`
- `reset`
- `step`

### `optimizer.py`
- `recommend_speed`

### `ml_detector.py`
- `generate_normal_training_data`
- `train_model`
- `load_model`
- `predict_anomaly`

### `train_model.py`
- `train_model` entry point

### `app.py`
- `render_conveyor_3d`
- Streamlit page branches for Dashboard, 3D Simulation, Live Monitoring, ML Anomaly Detection, Optimization, Data & Reports, and System Information.

No separate user-facing functions exist beyond these modules. The 3D scene logic is embedded JavaScript inside `app.py`.

## UI and Callback Inventory

Working according to static exercise and startup:
- Page radio navigation
- Speed/load/fault controls
- Run next simulation step
- Reset button
- Baseline capture
- Recommendation display
- Model retry control
- CSV download
- Three.js camera controls in the browser view

State-dependent or potentially broken callbacks:
- Apply recommendation buttons in Dashboard and Optimization
- Reset simulation controls
- Model retry load
- Initial and rerun history behavior

Browser interaction beyond navigation and callback state could not be fully validated in this phase.

## Dependency and Import Assessment

`py_compile` passed for all Python source files. Direct imports and direct module calls passed. The model loaded successfully. A Streamlit server health check returned HTTP 200.

The installed environment reported:
- Streamlit 1.66.1
- pandas 3.1.0
- NumPy 2.5.4
- Plotly 7.1.0
- scikit-learn 1.9.1
- joblib 1.6.0

The requirements use lower bounds only and omit a Python version, lockfile, test dependencies, API dependencies, serial/Wi-Fi dependencies, and Android packaging dependencies. This permits uncontrolled future upgrades and model/runtime compatibility drift.

## Simulator and ML Integration

The simulator and UI are integrated through `st.session_state`. Each step creates a row, appends it to the in-memory history, and recomputes the ML result and recommendation.

Confirmed integration strengths:
- Feature names match the simulator keys used by inference.
- Missing/invalid feature handling exists.
- Model can be retrained if missing or load fails.
- Synthetic rule flags complement Isolation Forest flags.

Integration concerns:
- ML training data and runtime simulation use the same conceptual synthetic process, creating optimistic self-validation.
- Most faults are injected but some are not fully represented in physical equations.
- Vibration and belt slip are proxies, not sensor measurements.
- Power is estimated using a fixed simulated voltage and current.
- Object detection probability is a software random variable.
- Health score is a heuristic, not a validated condition index.
- The decision score is not calibrated or probabilistic.
- No real labels, confusion matrix, drift detection, precision/recall, or holdout validation are implemented.

## Architecture Assessment

### Strengths
- Small and understandable module boundaries.
- Rule optimizer is transparent and isolated.
- Simulator is separable from Streamlit.
- ML model loading/training is isolated.
- CSV export works from in-memory history.
- 3D rendering is independent from the Python physics module.

### Weaknesses
- UI, routing, state, CSS, JavaScript, and data processing are all in `app.py`.
- State uses many reruns and no keyed widget controls.
- History is process/session memory and capped at 300 rows.
- No persistence, authentication, multi-user isolation, background ingestion, or API contract.
- External 3D script loading depends on internet access and lacks integrity protection.
- No repository or service boundary is present.
- No tests or CI configuration are present.

## Missing Functionality

The following features required to reach the stated final goal do not exist:
- ESP32 firmware
- Serial, HTTP, MQTT, WebSocket, or other telemetry protocol
- Sensor calibration and scaling
- Motor command path
- Hardware connection and connection-health state
- Independent emergency stop and limit/interlock handling
- Real-time event ingestion and persistent time-series storage
- Authentication and authorization
- Device registration and API security
- Real ML model validation
- Closed-loop control mode
- Production logging and monitoring
- Automated tests
- React and FastAPI frontend/backend
- Android APK or TWA packaging

## Overall Readiness

| Area | Readiness |
|---|---:|
| Software prototype/demo | Good |
| Streamlit UI | Moderate |
| Python logic separation | Moderate |
| ML demonstration | Moderate |
| Real-time hardware | Not implemented |
| Safety control | Not implemented |
| Production web application | Not implemented |
| Android application | Not implemented |

