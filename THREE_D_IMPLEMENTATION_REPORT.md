# Three.js Digital Twin Implementation Report

## Component design

- `digital_twin.py` wraps a Streamlit Custom Components **v2** inline module. The app supplies simulator values, `running`, `paused`, `motion_enabled`, and the selected theme as serializable telemetry.
- `digital_twin.js` pins Three.js and matching `OrbitControls` to `0.187.0` and uses a perspective camera, hemispheric/key/rim lighting, responsive `ResizeObserver`, and a WebGL canvas. Drag to orbit, wheel to zoom, and OrbitControls' pan gestures are enabled.
- Two matching conveyor geometries are rendered in perspective: a physical-side illustrative steel model and an electric-cyan wireframe digital twin, with connecting telemetry lines. Neither is represented as an image of the user's actual machinery.
- The CCv2 renderer persists in a `WeakMap` for its stable `key`; new telemetry updates model fields and materials without re-creating the renderer or camera. Animation state and orbit position are retained for the mounted instance. A cleanup callback cancels animation, removes resize callbacks, disposes controls/geometry/materials/textures/renderer, and releases the WebGL context on unmount.

## Modeled components

- Conveyor frame, feet, rails, textured moving belt, cylindrical rollers, and end supports.
- Electric motor housing, coupler and rotating shaft.
- Three moving cardboard parcels on physical and digital sides.
- Product-detection laser crossing the belt with detection lamp.
- Distinct belt speed and RPM readouts, temperature/current warning indicator, material load, cumulative package count, and operating/fault status.
- Cyan telemetry connections and a scanning sweep.

## Simulator signal mapping

| Simulator field | Rendered behavior |
|---|---|
| `speed_pct` | Commanded belt speed and belt-slip mismatch reference |
| `actual_speed_pct` | Texture/package/belt motion |
| `rpm` | Motor shaft rotation speed |
| `current_a`, `overload` | Electrical warning light, highlighted motor/frame, telemetry value |
| `temperature_c` | Thermal warning color at the configured visual warning threshold |
| `load_pct` | Load readout |
| `object_detected`, `object_count` | Sensor detection lamp and cumulative counter |
| `fault_injection`, `fault_status` | Fault badge and motor/thermal/current/bearing/belt warning visuals |
| `belt_slip_pct` | Separately driven belt/roller mismatch and belt highlight |
| `motion_enabled`, `paused` | Freeze all motor, package, belt, and scan motion |

A motor-stall fault sets motor RPM to zero in the simulator and forces the component to stop all mechanical motion. A paused or stopped simulation also passes an explicit false `motion_enabled`; Hardware mode never substitutes simulator values into its dashboard display.

## ESP32 telemetry mode

The app also accepts the user's USB Serial data contract. Fresh ESP32 samples drive the same illustrative scene: the transmitted PWM duty controls the animation speed, Hall RPM controls shaft rotation, and object sensor/count fields update their indicators. The firmware does not provide actual belt speed or fault state, so the scene explicitly says fault status is not reported and does not infer a physical fault from the simulator's thresholds. Unreported load, vibration, slip, and energy remain unavailable.

No ESP32 was connected during verification. The supplied sketch automatically starts its motor during setup; its motor supply must remain isolated while connecting unless that behavior and the complete physical safety system have been changed and verified.

## Verification

- JavaScript parser: `node --check digital_twin.js` — passed.
- Python and component-adapter tests: included in `python -m pytest -q` — passed.
- Local Streamlit app/browser: canvas and `3D scene ready` status observed in Chromium, confirming successful WebGL and CDN module loading in the test environment.
- Screenshots for both dashboard themes are stored in `docs/screenshots/` when capture succeeds.

## Known limitations

- The two browser ES modules are fetched from jsDelivr at runtime. Blocked/offline external requests or WebGL restrictions produce an explicit accessible error rather than a static 2D fallback. Deployments requiring offline operation should vendor the same-version Three.js and OrbitControls source.
- This is an illustrative configurable conveyor model; no measured dimensions, CAD asset, machine photograph, force model, or actual fieldbus is supplied.
- Lighting/material shadows use standard real-time rendering, not expensive shadow-map baking, to keep desktop/mobile WebGL cost modest.
