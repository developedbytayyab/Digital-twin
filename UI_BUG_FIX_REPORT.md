# UI Bug Fix Report

## Observed root causes

- The original stylesheet forced a navy background and white heading/button text over Streamlit's appearance mode. The light theme could therefore show insufficient contrast, while the dark-mode metric CSS did not style Streamlit's nested value labels consistently.
- Broad selectors such as `[data-testid="stSidebar"] *` overwrote per-widget foregrounds. Buttons, disabled states, inputs, selectboxes, radios, alerts, and chart labels inherited incompatible colors.
- The first header/control grid and five-card KPI row left too little width on ordinary desktop browsers. Streamlit metric labels/values ellipsized; long control labels and the theme-switch label did not fit.
- Plotly layout colors were set to white independently of application theme, which obscured or mismatched chart labels and plot surfaces in dark mode.
- The selected hardware mode could still show simulator values. The empty state omitted CSV export, and baseline/optimizer actions gave only temporary UI effects.

## Repairs

- Added explicit light/dark industrial color tokens and a stable theme toggle. Theme CSS uses specific widget roles and matching text/background/border/disabled colors rather than styling every descendant.
- Theme-aware Plotly layout colors now follow the selected palette. Tables, metrics, buttons, inputs, sliders, alerts, selectboxes, sidebar navigation, and digital-twin overlays have dedicated contrast rules.
- Split KPI values into three-, two-, and two-column rows, shortened the top theme-toggle label, and reduced the header title hierarchy to avoid clipping in a desktop viewport with an expanded sidebar.
- Added explicit empty states for charts and for both report downloads.
- Simulation and hardware telemetry use separate histories. Hardware reports OFFLINE until a fresh valid ESP32 `DATA` frame is received; old simulation samples are never presented as hardware readings.
- Hardware-only charts and KPIs reflect the fields actually sent by the ESP32 sketch. Load, vibration, belt slip, energy, actual belt speed, and firmware fault state display as unavailable instead of as fabricated zeros.
- The Hardware page calls out the firmware's boot-time automatic motor start. Serial connection requires confirmation that motor power is isolated; dashboard motor commands require a separate confirmation that auto-start and independent safety protections have been addressed.
- Disconnect requires an acknowledged STOP command and reports failures instead of silently discarding them.
- The follow-up screenshot exposed a status mismatch: heartbeat loss was shown in a red alert while the subsystem table still said `CONNECTED`. The table now separates the open Serial port from telemetry freshness (`ONLINE`, `WAITING FOR DATA`, or `HEARTBEAT LOST`), reports firmware self-test as unavailable, and disables Connect while a port is already open.
- Hardware KPI cards no longer render unsupported accumulated energy, vibration, or condition index values. Hardware mode shows separate Products in (IR1 entry count) and Products out (IR2 exit count).
- The 3D twin labels the firmware's percentage as `PWM command`, not measured belt speed; its product counter uses the ESP32 exit count in hardware mode.
- CSV downloads now use stable readable column names/order, sort samples chronologically, offer selectable columns in Dashboard Settings, and retain blank values for unsupported sensor fields.
- Dashboard Settings now controls the default chart-history window (20/50/100/all) and selectable CSV export columns.
- Added shared reset/stop/recommendation callbacks and durable session state for optimization output, baseline comparison, and fault events.

## Browser check

The earlier rework session opened the local app in an integrated browser and inspected the overview, controls, chart empty state, theme switch, and digital-twin component. The current assets include `docs/screenshots/light.png`; a dark-theme screenshot is not present. Headless `AppTest` in this continuation confirmed the Hardware OFFLINE screen and switching back to Simulation with a successful step and no app exceptions.

## Hardware validation limitation

No ESP32 or COM port was available. The mode-selection, telemetry parser, offline state, and data separation are covered by source/tests, but physical Serial interaction remains unverified. Connecting the supplied sketch can reset it and start the motor; follow the safety gate and requirements before trying.

## Limitations

At very narrow mobile widths, Streamlit's navigation/control panel still requires normal page scrolling; this repair avoids clipped action labels and keeps the model, metric cards, and component responsive, but the page is not a separate native mobile application.
