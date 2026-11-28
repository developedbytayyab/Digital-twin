# Conveyor Digital Twin

A Streamlit conveyor simulation dashboard with a Three.js digital twin, simulator telemetry, charts, CSV/PDF reports, anomaly detection, and a USB Serial bridge for the ESP32 protocol.

## Run locally

Windows PowerShell:

```powershell
cd 'C:\path\to\Conveyor_Digital_Twin_Ready_Project'
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

Run tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Deploy to Streamlit Community Cloud

1. Push this project to a GitHub repository. Keep `app.py`, `requirements.txt`, `.streamlit/config.toml`, `digital_twin.js`, `models/isolation_forest.joblib`, and the Python modules at the repository root.
2. Sign in at [share.streamlit.io](https://share.streamlit.io/) with GitHub and select **Create app**.
3. Choose the repository, branch, and `app.py` as the entry point; select Python 3.12 in Advanced settings if offered.
4. Deploy and wait for the build to complete.

No Streamlit secrets are required by the current app. Never commit `.streamlit/secrets.toml` or credentials.

## Hardware limitation on cloud

Community Cloud runs the app on a remote server. It cannot access an ESP32 connected to a USB/COM port on your own computer, so Hardware mode will remain offline there. Use Simulation mode for the hosted demo. For direct USB Serial control, run the app locally on the computer connected to the ESP32. The supplied firmware auto-starts its motor during setup; keep motor power isolated until the firmware behavior and physical safety protections are verified.

The Three.js component downloads its pinned modules from jsDelivr, so the deployed browser needs access to that CDN.
