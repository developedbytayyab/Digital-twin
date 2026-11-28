# Button and Control Fix Report

## Sidebar Controls

| Control | State change | Verification |
|---|---|---|
| Target speed | Updates `sim.target_speed_pct` | Keyed widget: `target_speed` |
| Material load | Updates `sim.load_pct` | Keyed widget: `material_load` |
| Select test fault | Updates selected UI value only | Keyed widget: `selected_fault` |
| Apply fault | Applies selected fault to simulator and event history | Implemented |
| Clear fault | Clears active simulator fault | Implemented |
| Start | Sets running true and paused false | Implemented |
| Pause | Sets running false and paused true | Implemented |
| Resume | Sets running true and paused false; label changes dynamically | Implemented |
| Stop | Stops animation and sets target speed to 0 | Implemented |
| Reset | Recreates simulator and clears history, baseline, fault, and run state | Implemented |
| Run next simulation step | Advances exactly once while running | Implemented |

## Application Buttons

| Page/control | Result | Status |
|---|---|---|
| Apply recommendation | Applies simulator target and synchronizes slider | Implemented |
| Capture baseline | Captures current telemetry row | Implemented |
| Retry model load | Reloads/retrains and shows success or error | Implemented |
| Apply suggestion | Applies optimizer recommendation | Implemented |
| Download CSV | Exports current history | Implemented |
| Download PDF | Generates simulation-only PDF | Implemented |
| Apply/Clear Fault page controls | Applies or clears active fault and event | Implemented |

## Page Navigation

Navigation names are keyed and branch explicitly:
- Overview
- Digital Twin
- Live Monitoring
- AI Intelligence
- Optimization
- Hardware & IoT
- Fault Management
- Reports & Analytics
- Settings

No duplicate widget keys were identified for the implemented controls.

## Manual Browser Verification

Browser click sequencing was not fully automated. The following remain manual:
- Visual button feedback
- Pause-to-Resume label transition
- Repeated Stop/Reset/Run-step sequencing
- CSV/PDF browser download behavior

