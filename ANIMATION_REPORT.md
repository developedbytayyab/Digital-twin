# Animation Report

## Technology

The Digital Twin uses inline SVG and CSS animations. It does not require:
- Three.js
- CDN assets
- WebGL
- Streamlit iframe components

This architecture minimizes dependencies and avoids iframe reload and remote asset risk.

## Physical-to-Digital Scene

The scene contains:
- A physical conveyor on the left
- A cyan digital wireframe model on the right
- A center transition bridge
- Moving belt and package groups
- Motor housing and shaft
- Object sensor
- Sensor connection lines
- Scanning effect
- Live metric panels

## State Mapping

| Simulator value | Animation behavior |
|---|---|
| `speed_pct` | Belt, box, and status speed |
| `rpm` | Motor shaft animation duration |
| `actual_speed_pct` | Package and actual-belt movement |
| `belt_slip_pct` | Belt-slip fault and mismatch display |
| `current_a` | Electrical state and overload indication |
| `temperature_c` | Temperature warning and thermal status |
| `object_detected` | Detector pulse and DETECTED/CLEAR state |
| `object_count` | Counter display |
| `fault_status` / `fault_injection` | Stall, overheat, current, sensor, slip, and bearing states |

## Pause and Stop

- Pause sets running false and pauses CSS animations.
- Stop sets target speed to zero and pauses the visual.
- Motor stall forces paused movement.
- Higher speed produces faster belt and shaft durations.

## Performance

The page uses bounded session history and CSS/SVG animation rather than a continuous JavaScript render loop. Timed advancement is bounded by the selected update interval and only runs while the simulation is active.

