# Architecture Plan: React + FastAPI Migration

## Migration Goal

Preserve the proven Python simulator, optimizer, and ML inference logic while replacing Streamlit's monolithic UI and session reruns with a React web application and FastAPI backend.

The hardware phase must remain advisory and simulation-only until independent safety interlocks, sensor validation, watchdog behavior, and fail-safe firmware are implemented and tested.

## Recommended Target Architecture

```text
React Web / Android WebView
        |
        | HTTPS REST + WebSocket
        v
FastAPI API and Ingestion Gateway
        |
        +-- Auth and device authorization
        +-- Telemetry validation/service
        +-- Simulator service
        +-- Optimizer service
        +-- ML inference service
        +-- Command authorization and audit
        |
        +-- PostgreSQL/SQL for devices, users, jobs, events
        +-- TimescaleDB or PostgreSQL time-series tables
        +-- Redis for transient latest readings/pub-sub
        +-- Object storage for exports/model artifacts

ESP32 -> Gateway/Broker -> FastAPI ingestion
```

The ESP32 may initially communicate by documented serial or HTTP/MQTT. WebSocket should be used for backend-to-client live updates, not as the primary safety command path.

## Existing Logic Mapping

| Existing Python | Migration ownership | Notes |
|---|---|---|
| `MotorConfig` | Backend configuration domain model | Values must become calibrated, versioned configuration |
| `ConveyorSimulator` | Backend simulator service | Keep for demo; isolate from hardware mode |
| `ConveyorSimulator.step` | Simulator endpoint/task | Preserve deterministic seed option and append to history |
| `recommend_speed` | Backend optimizer/advisor service | Keep advisory in first hardware releases |
| `generate_normal_training_data` | Training pipeline module | Replace synthetic-only job with real data pipeline |
| `train_model` | Offline training job | Version, validate, register, and sign artifacts |
| `load_model` | Model registry/inference service | Safe allowlisted loading and health check |
| `predict_anomaly` | ML inference service | Add typed input/output and model version metadata |
| Streamlit session state | Backend database/cache/client state | Eliminate process-local authoritative state |
| 3D HTML/JavaScript | React Three.js view | Bundle assets locally and isolate telemetry props |
| CSV export | Backend report endpoint | Enforce user/device authorization |

## API Shape

Use versioned REST endpoints, for example:
- `GET /api/v1/system/health`
- `GET /api/v1/simulator/status`
- `POST /api/v1/simulator/reset`
- `POST /api/v1/simulator/step`
- `PUT /api/v1/simulator/config`
- `POST /api/v1/optimizer/recommend`
- `POST /api/v1/ml/predict`
- `POST /api/v1/telemetry/ingest`
- `GET /api/v1/telemetry/history`
- `GET /api/v1/reports/telemetry.csv`
- `POST /api/v1/devices/{device_id}/command` only after a command safety design is approved

Use Pydantic models for every request/response and reject unknown or out-of-range fields.

Use WebSocket or Server-Sent Events only for UI updates:
- `telemetry.updated`
- `device.status`
- `anomaly.detected`
- `recommendation.updated`
- `system.alert`

## React Structure

```text
src/
  app/
  components/
  features/
    dashboard/
    monitoring/
    anomaly/
    optimizer/
    digital-twin/
    reports/
    devices/
  services/
  types/
  hooks/
  tests/
```

Use TanStack Query or equivalent for server state, a typed WebSocket hook for streaming, and a 3D component for the digital twin.

## FastAPI Structure

```text
backend/
  app/
    api/
    core/
    domain/
    models/
    services/
      simulator/
      optimizer/
      ml/
      telemetry/
      devices/
    repositories/
  tests/
```

Separate pure Python logic from FastAPI route code. Preserve `ConveyorSimulator`, `recommend_speed`, and inference functions under service/domain modules, but add typed input, validation, logging, and unit tests.

## Data and Security

- Use PostgreSQL for device, user, configuration, audit, and report metadata.
- Use TimescaleDB or partitioned PostgreSQL tables for telemetry if required.
- Add authentication and role-based authorization before exposing the app to a network.
- Store only necessary device credentials and rotate MQTT/API credentials.
- Authenticate ESP32 devices with unique credentials.
- Never place secrets in firmware or React source.
- Add audit records for configuration changes and any actuator commands.
- Implement API rate limits, request limits, CORS allowlists, CSP, TLS, and dependency scanning.
- Treat uploaded/model files as untrusted and verify signatures/checksums.

## Android Strategy

Recommended MVP:
- Responsive React PWA first.
- Trusted Web Activity (TWA) wrapper for Android, subject to HTTPS/domain verification.

If native offline BLE/serial/device control is later required:
- Evaluate React Native or a native Android wrapper.
- Keep hardware commands behind the backend and never embed direct motor logic in the APK.

## Migration Sequence

1. Define API schemas and data contracts.
2. Add pytest unit tests around existing Python logic.
3. Expose simulator, optimizer, and ML endpoints through FastAPI.
4. Build React dashboard against mocked and then live API contracts.
5. Add PostgreSQL persistence and WebSocket telemetry.
6. Add authentication and role/device authorization.
7. Replace Three.js CDN with a bundled React 3D implementation.
8. Add simulator-to-hardware adapter behind a feature flag.
9. Implement firmware protocol and HIL testing.
10. Implement command authorization and independent safety interlocks.
11. Package PWA/TWA Android application.
12. Conduct acceptance, load, penetration, and hardware safety testing.

## Key Migration Rules

- Preserve legacy simulator behavior as demo/simulation mode.
- Do not send ML recommendations directly to an actuator.
- Keep independent E-stop, current limit, temperature limit, watchdog, and firmware failsafe behavior.
- Version sensor schemas and ML models.
- Use monotonic timestamps and explicit units.
- Reject stale or invalid telemetry.
- Record model and configuration versions with every prediction and command.

