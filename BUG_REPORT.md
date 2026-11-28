# Bug Report

## Verification Status

No interactive browser or physical-hardware test was performed during this read-only audit. Reported UI callbacks are therefore prioritized by code inspection and may require browser automation to confirm full behavior.

## Findings

| # | Severity | File | Function/component | Problem | Root cause / evidence | Recommended solution | Priority |
|---:|---|---|---|---|---|---|---|
| 1 | High | `app.py` | Recommendation apply buttons | Applied target speed may be immediately overwritten or remain disconnected from the sidebar value on later reruns. | The sidebar slider has no explicit key and default value comes from `sim.target_speed_pct`, while the button then mutates `sim.target_speed_pct`. Streamlit reruns from top to bottom and recreates widget state; the old slider state can reset it. | Give every control an explicit key and separate the draft UI target from the current simulator target. Use a session-state command or pending-speed value, then set it once and synchronize all controls deliberately. | P0 |
| 2 | High | `app.py` | Reset simulation button | Resetting the simulator object may leave the sidebar slider and fault widget values at their previous states. | Reset replaces `st.session_state.sim`, history, and baseline but not widget keys/state. The next rerun calls `sim.set_target_speed(target)` and `sim.set_load(load)` using old widget values. | Reset widget keys explicitly or centralize reset of session-state keys. Add a rerun/tested acceptance check confirming 45% speed, 35% load, and `None` fault after reset. | P0 |
| 3 | Medium | `app.py` | `"ML Anomaly Detection"` model retry button | The retry button has no local exception handling around `load_model()`. | `load_model()` can raise on disk, permissions, serialization, or retraining failures; unlike initialization, the button block does not catch exceptions. | Wrap retry in `try/except`, persist a clear `ml_error`, and keep the UI stable with no model. | P1 |
| 4 | Medium | `app.py` | Initial sample/history logic | On a fresh session, it creates one synthetic sample even before the user clicks Run. | `if not st.session_state.history: row = sim.step(); append(row)` runs on every relevant page load. | Make first-run behavior explicit: either seed once in a session-state initialization block or show an empty state until first step, and document it. | P2 |
| 5 | Medium | `app.py` | Automatic rerun | Comment describes a "deterministic step per rerun," but reruns do not step unless the button is clicked. | Stale/misleading comment and `st.rerun()` behavior. | Remove or update the comment and define a step cadence if live mode is needed. | P3 |
| 6 | High | `app.py` / `ml_detector.py` | ML model loading | A corrupt or incompatible `joblib` file is only partially protected. | `load_model()` catches load exceptions and retrains, but corrupted retraining can still fail and model files may execute code on deserialization. | Validate model metadata/version, use a safe artifact format where possible, pin dependencies, verify checksums/signatures, and avoid loading untrusted model files. | P1 |
| 7 | High | `app.py` | 3D CDN script | The app can fail or become inconsistent when offline and trusts remote JavaScript without integrity verification. | `render_conveyor_3d()` imports Three.js directly from jsDelivr. | Pin and bundle the Three.js asset locally; add Subresource Integrity if using a CDN; CSP the components page. | P1 |
| 8 | Medium | `app.py` | HTML/CSS/JavaScript rendering | Arbitrary HTML is rendered with `unsafe_allow_html=True`, and dynamic values are string-substituted into JavaScript. | The application currently inserts internal numeric/status values, but future sensor strings may create script injection. | Keep dynamic values typed and escaped; migrate animation to React/Three Fiber or a controlled component; constrain CSP and sanitization. | P1 |
| 9 | High | `optimizer.py` | `recommend_speed` | The recommendation engine can be changed or called manually but is not a safe closed-loop controller. | It uses only threshold rules and no command authorization, actuator feedback, sensor freshness, or independent interlocks. | Use as advisory only until an enablement, watchdog, sensor-health, actuator-feedback, and E-stop design is implemented and safety-tested. | P0 |
| 10 | High | `optimizer.py` / `app.py` | Fault handling | A fault injection or anomaly can trigger a UI STOP recommendation, but no motor output exists. | This is a simulation-only state machine. | Define fail-safe firmware behavior and independent hardware shutdown; never implement ML as sole emergency logic. | P0 |
| 11 | Medium | `simulator.py` | `MotorConfig.reset` / `reset()` | `reset()` constructs a new simulator using seedless `__init__` default rather than resetting UI state itself. | `reset()` calls `__init__()` and uses the default seed. | If preserving simulator behavior, make reset explicit and test random seed/history/config; UI should clear related keys separately. | P2 |
| 12 | Medium | `simulator.py` | `step(dt)` | Input is float-coerced without catching invalid strings/`NaN`/`Infinity`. | `float(dt)` can raise or pass NaN/Inf before `min`/`max` returns. | Add explicit numeric validation and finite-number checks. | P2 |
| 13 | Medium | `ml_detector.py` | `predict_anomaly` | Sensor dictionaries are accepted without type/schema validation beyond finite conversion. | The missing-key check is present, but extra/unknown keys are ignored and booleans or strings may pass conversion unexpectedly. | Use a typed Pydantic/data-schema boundary and validate ranges, units, timestamps, and sequence freshness. | P1 |
| 14 | High | `ml_detector.py` | `generate_normal_training_data` | Normal-operation model is synthetic and not representative of real faults or motor characteristics. | The training distribution is generated from formulas with assumed coefficients. | Collect labeled real data by operating point, split temporally, establish baselines, and validate against unseen real faults. | P0 |
| 15 | Medium | `ml_detector.py` | `predict_anomaly` | Model decision score is presented as a score but cannot be interpreted as probability or calibrated risk. | Isolation Forest `decision_function` is implementation-specific. | Rename or document as decision score and report calibrated anomaly-risk outputs only after calibration. | P2 |
| 16 | Medium | `requirements.txt` | Dependency management | Requirements are lower bounds only, with no lockfile or supported Python matrix. | No exact pins or hashes are recorded. | Pin/lock exact versions and Python, add separate base/dev/test/production manifests, and test upgrades. | P1 |
| 17 | High | Repository | Tests/CI | There are no automated unit, integration, UI, or hardware tests. | No test directory or CI configuration exists in the audited files. | Add pytest unit tests, API/WebSocket tests, Streamlit UI tests, model tests, and hardware HIL/safety tests. | P0 |
| 18 | High | Repository | ESP32 integration | No firmware or protocol exists. | Only `esp32_firmware/README.txt` is present. | Add firmware only after hardware details, protocol, timing, and safety requirements are specified and reviewed. | P0 |

## Import and Dependency Problems

No source import or compile problem was found in the current environment. Potential problems:
- Bare lower bounds in `requirements.txt`.
- No Python version constraint.
- `.venv/` is machine/workspace-specific and should not be committed.
- Three.js is not a Python dependency and is loaded externally.
- The joblib model can be runtime/package-version sensitive.

## Duplicated or Unused Code

No clearly unused Python module was found in the audited source. `FEATURES` is reused by model and UI; `MotorConfig` values are reused; session state is used across pages.

Potential duplication:
- Health/status calculations and warnings are repeated in page branches.
- Rule thresholds are duplicated between UI text, `optimizer.py`, `ml_detector.py`, and `MotorConfig`.
- 3D status, sensor, and animation values are embedded independently in JavaScript.

These should be centralized in a shared backend data model and configuration service during migration.

