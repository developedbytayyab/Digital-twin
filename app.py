from datetime import datetime
from io import BytesIO
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from digital_twin import render_digital_twin
from ml_detector import FEATURES, load_model, predict_anomaly
from optimizer import recommend_speed
from simulator import ConveyorSimulator
from hardware_bridge import SerialHardwareBridge


st.set_page_config(
    page_title="Conveyor Digital Twin",
    page_icon="⚙",
    layout="wide",
    initial_sidebar_state="expanded",
)

HISTORY_LIMIT = 300
EVENT_LIMIT = 200
CHART_RANGE_LIMITS = {
    "Last 20 readings": 20,
    "Last 50 readings": 50,
    "Last 100 readings": 100,
    "All readings": None,
}
CSV_COLUMNS = [
    ("timestamp", "Timestamp"),
    ("source", "Data source"),
    ("elapsed_s", "Elapsed time (s)"),
    ("speed_pct", "PWM command (%)"),
    ("actual_speed_pct", "Actual belt speed (%)"),
    ("target_speed_pct", "Target speed (%)"),
    ("rpm", "Motor RPM"),
    ("current_a", "Current (A)"),
    ("voltage_v", "Voltage (V)"),
    ("power_w", "Power (W)"),
    ("energy_wh", "Energy (Wh)"),
    ("temperature_c", "Temperature (C)"),
    ("load_pct", "Load (%)"),
    ("vibration_mm_s", "Vibration (mm/s)"),
    ("belt_slip_pct", "Belt slip (%)"),
    ("object_detected", "Object detected"),
    ("object_count", "Products in"),
    ("exit_count", "Products out"),
    ("ir1", "IR1 entry sensor"),
    ("ir2", "IR2 exit sensor"),
    ("motor_pwm", "Motor PWM (0-255)"),
    ("objects_per_min_est", "Estimated objects/min"),
    ("overload", "Overload"),
    ("fault_injection", "Fault"),
    ("fault_status", "Fault status"),
    ("health_score", "Condition index"),
]
PAGES = [
    "Overview",
    "Digital Twin",
    "Live Monitoring",
    "AI Intelligence",
    "Optimization",
    "Hardware & IoT",
    "Fault Management",
    "Reports",
    "Settings",
]

LIGHT = {
    "bg": "#ffffff",
    "surface": "#f2f5f8",
    "surface_alt": "#e9eef3",
    "text": "#142b43",
    "muted": "#536a80",
    "line": "#ccd6df",
    "accent": "#1769d2",
    "accent_text": "#ffffff",
    "success": "#11744e",
    "warning": "#946000",
    "danger": "#ae3030",
    "plot": "#ffffff",
}
THEME_DARK = {
    "bg": "#081423",
    "surface": "#101f32",
    "surface_alt": "#172a40",
    "text": "#edf5ff",
    "muted": "#b2c2d3",
    "line": "#2b4057",
    "accent": "#58d8f5",
    "accent_text": "#071a27",
    "success": "#55d6a5",
    "warning": "#ffd078",
    "danger": "#ff8585",
    "plot": "#101f32",
}


def theme_css(dark: bool) -> str:
    """Return scoped, token-driven styles for the selected application theme."""
    palette = THEME_DARK if dark else LIGHT
    return f"""
    <style>
    :root {{
      --app-bg: {palette["bg"]};
      --app-surface: {palette["surface"]};
      --app-surface-alt: {palette["surface_alt"]};
      --app-text: {palette["text"]};
      --app-muted: {palette["muted"]};
      --app-line: {palette["line"]};
      --app-accent: {palette["accent"]};
      --app-accent-text: {palette["accent_text"]};
      --app-success: {palette["success"]};
      --app-warning: {palette["warning"]};
      --app-danger: {palette["danger"]};
    }}
    .stApp, [data-testid="stAppViewContainer"] {{
      background: var(--app-bg);
      color: var(--app-text);
      font-family: "Segoe UI", Arial, sans-serif;
    }}
    [data-testid="stHeader"] {{ background: var(--app-bg); }}
    [data-testid="stSidebar"] {{
      background: {palette["surface"]};
      border-right: 1px solid var(--app-line);
    }}
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{
      color: var(--app-text);
    }}
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"],
    [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
    [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
      color: var(--app-text);
    }}
    [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
      color: var(--app-muted);
    }}
    [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {{
      color: var(--app-muted);
    }}
    [data-testid="stMetric"] {{
      min-width: 0;
      height: 100%;
      padding: 1rem;
      background: var(--app-surface);
      border: 1px solid var(--app-line);
      border-radius: 0.8rem;
    }}
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {{
      color: var(--app-muted) !important;
    }}
    [data-testid="stMetricValue"] {{
      color: var(--app-text) !important;
      overflow-wrap: anywhere;
    }}
    [data-testid="stMetricValue"] [data-testid="stMarkdownContainer"] {{
      overflow: visible;
      text-overflow: clip;
      white-space: normal;
    }}
    [data-testid="stMetricValue"] [data-testid="stMarkdownContainer"] p {{
      margin: 0;
      color: var(--app-text) !important;
      font-size: clamp(1.05rem, 2vw, 1.4rem);
      line-height: 1.2;
      white-space: normal;
      overflow-wrap: anywhere;
    }}
    [data-testid="stMetricDelta"] {{ color: var(--app-muted) !important; }}
    [data-testid="stBaseButton-secondary"],
    [data-testid="stBaseButton-primary"] {{
      min-height: 2.7rem;
      height: auto;
      padding: 0.45rem 0.8rem;
      border-radius: 0.55rem;
      font-weight: 650;
      white-space: normal;
      overflow-wrap: anywhere;
    }}
    [data-testid="stBaseButton-secondary"] {{
      background: var(--app-surface);
      color: var(--app-text) !important;
      border: 1px solid var(--app-line);
    }}
    [data-testid="stBaseButton-primary"] {{
      background: var(--app-accent);
      color: var(--app-accent-text) !important;
      border: 1px solid var(--app-accent);
    }}
    [data-testid="stBaseButton-secondary"]:disabled,
    [data-testid="stBaseButton-primary"]:disabled {{
      color: var(--app-muted) !important;
      background: var(--app-surface-alt);
      border-color: var(--app-line);
      opacity: 0.75;
    }}
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
      color: var(--app-text);
      background: var(--app-surface);
      border-color: var(--app-line);
    }}
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stNumberInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {{
      color: var(--app-muted);
      opacity: 0.9;
    }}
    [data-testid="stSlider"] [data-testid="stTickBar"],
    [data-testid="stSlider"] [data-testid="stTickBar"] + div {{
      color: var(--app-muted);
    }}
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stToggle"] label {{
      color: var(--app-text);
    }}
    [data-testid="stSelectbox"] [role="option"],
    [data-baseweb="popover"] li {{
      color: var(--app-text);
      background: var(--app-surface);
    }}
    [data-testid="stDataFrame"], [data-testid="stTable"],
    [data-testid="stPlotlyChart"] {{
      border: 1px solid var(--app-line);
      border-radius: 0.7rem;
    }}
    [data-testid="stDataFrame"] *,
    [data-testid="stTable"] * {{
      color: var(--app-text);
    }}
    [data-testid="stAlert"] {{
      border-radius: 0.65rem;
      color: var(--app-text);
    }}
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] {{
      color: var(--app-text);
    }}
    [data-baseweb="tooltip"] {{
      color: var(--app-text);
      background: var(--app-surface-alt);
      border: 1px solid var(--app-line);
    }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
      color: var(--app-muted);
    }}
    .industrial-header {{
      display: flex;
      align-items: center;
      gap: 0.65rem;
      flex-wrap: wrap;
      color: var(--app-text);
    }}
    .status-chip {{
      display: inline-flex;
      align-items: center;
      border: 1px solid var(--app-line);
      border-radius: 999px;
      background: var(--app-surface);
      padding: 0.35rem 0.7rem;
      color: var(--app-text);
      font-size: 0.82rem;
      font-weight: 650;
    }}
    .status-good {{ color: var(--app-success); }}
    .status-warning {{ color: var(--app-warning); }}
    .status-danger {{ color: var(--app-danger); }}
    @media (max-width: 640px) {{
      [data-testid="stMetric"] {{ padding: 0.75rem; }}
    }}
    </style>
    """


def initialize_state() -> None:
    defaults: dict[str, Any] = {
        "sim": ConveyorSimulator(),
        "history": [],
        "hardware_history": [],
        "baseline": None,
        "baseline_source": None,
        "compare_baseline": False,
        "running": False,
        "paused": False,
        "step_requested": False,
        "stop_requested": False,
        "event_history": [],
        "active_fault": "None",
        "mode": "Simulation",
        "hardware_bridge": SerialHardwareBridge(),
        "hardware_port": "AUTO",
        "hardware_control_allowed": True,
        "hardware_last_message": None,
        "hardware_running": False,
        "hardware_paused": False,
        "hardware_connect_safety_confirmed": False,
        "hardware_control_safety_confirmed": False,
        "hardware_heartbeat_stop_attempted": False,
        "dark_theme": False,
        "target_speed": 45,
        "material_load": 35,
        "update_interval": 1.0,
        "default_chart_range": "Last 50 readings",
        "csv_export_columns": [label for _, label in CSV_COLUMNS],
        "last_ml_result": None,
        "optimization_result": None,
        "ml_model": None,
        "ml_error": None,
        "action_notice": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.ml_model is None and st.session_state.ml_error is None:
        try:
            st.session_state.ml_model = load_model()
        except Exception as exc:
            st.session_state.ml_error = str(exc)


def log_event(message: str) -> None:
    events = st.session_state.event_history
    events.append(
        {"timestamp": datetime.now().astimezone().isoformat(timespec="seconds"), "event": message}
    )
    st.session_state.event_history = events[-EVENT_LIMIT:]


def record_telemetry(row: dict[str, Any]) -> None:
    history = st.session_state.history
    history.append(dict(row))
    st.session_state.history = history[-HISTORY_LIMIT:]


def record_hardware_telemetry(row: dict[str, Any]) -> None:
    history = st.session_state.hardware_history
    history.append(dict(row))
    st.session_state.hardware_history = history[-HISTORY_LIMIT:]


def poll_hardware_telemetry() -> None:
    if st.session_state.mode != "Hardware":
        return
    bridge = st.session_state.hardware_bridge
    try:
        row = bridge.read_available()
        if row is not None:
            record_hardware_telemetry(row)
            st.session_state.hardware_last_message = row
            st.session_state.hardware_running = bool(row.get("motor_pwm", 0))
            st.session_state.hardware_heartbeat_stop_attempted = False
    except Exception as exc:
        st.session_state.action_notice = f"Hardware polling error: {exc}"


def send_hardware_stop() -> None:
    bridge = st.session_state.hardware_bridge
    try:
        if bridge.status.connected:
            bridge.write_command("STOP")
            st.session_state.hardware_running = False
            st.session_state.hardware_paused = False
            st.session_state.action_notice = "ESP32 motor stopped."
    except Exception as exc:
        st.session_state.action_notice = f"Motor stop failed: {exc}"


def send_hardware_start() -> None:
    bridge = st.session_state.hardware_bridge
    if not st.session_state.hardware_control_safety_confirmed:
        st.session_state.action_notice = "Motor commands are locked until hardware safety is confirmed."
        return
    if not bridge.status.connected or bridge.last_message is None or bridge.heartbeat_expired():
        st.session_state.action_notice = "Hardware commands are disabled without fresh ESP32 telemetry."
        return
    try:
        speed_pct = float(st.session_state.get("target_speed", 0))
        pwm = max(0, min(255, round(speed_pct / 100.0 * 255.0)))
        bridge.write_command("STOP" if pwm == 0 else f"PWM={pwm}")
        st.session_state.hardware_running = pwm > 0
        st.session_state.hardware_paused = False
        st.session_state.action_notice = f"ESP32 PWM={pwm} acknowledged."
    except Exception as exc:
        st.session_state.action_notice = f"Motor start failed: {exc}"


def send_hardware_pwm() -> None:
    if (
        not st.session_state.hardware_control_safety_confirmed
        or st.session_state.hardware_paused
    ):
        return
    speed_pct = float(st.session_state.get("target_speed", 0))
    pwm = max(0, min(255, round(speed_pct / 100.0 * 255.0)))
    bridge = st.session_state.hardware_bridge
    if not bridge.status.connected or bridge.last_message is None or bridge.heartbeat_expired():
        st.session_state.action_notice = "PWM command blocked: no fresh ESP32 telemetry."
        return
    try:
        bridge.write_command("STOP" if pwm == 0 else f"PWM={pwm}")
        st.session_state.hardware_running = pwm > 0
        st.session_state.action_notice = f"ESP32 PWM={pwm} acknowledged."
    except Exception as exc:
        st.session_state.action_notice = f"PWM command failed: {exc}"


def stop_simulation() -> None:
    sim = st.session_state.sim
    if st.session_state.mode == "Hardware":
        bridge = st.session_state.hardware_bridge
        try:
            if bridge.status.connected:
                bridge.write_command("STOP")
                st.session_state.hardware_running = False
                st.session_state.hardware_paused = False
                st.session_state.action_notice = "ESP32 STOP command acknowledged."
        except Exception as exc:
            st.session_state.action_notice = f"Motor stop failed: {exc}"
        if not bridge.status.connected:
            st.session_state.action_notice = "ESP32 is disconnected; use the independent physical E-stop."
        return
    st.session_state.running = False
    st.session_state.paused = False
    sim.set_target_speed(0)
    sim.speed_pct = 0.0
    st.session_state.target_speed = 0
    st.session_state.stop_requested = True
    log_event("Simulation stopped")
    st.session_state.action_notice = "Simulation stopped; simulated motion is halted."


def reset_simulation() -> None:
    st.session_state.sim = ConveyorSimulator()
    st.session_state.history = []
    st.session_state.baseline = None
    st.session_state.baseline_source = None
    st.session_state.compare_baseline = False
    st.session_state.running = False
    st.session_state.paused = False
    st.session_state.step_requested = False
    st.session_state.stop_requested = False
    st.session_state.active_fault = "None"
    st.session_state.event_history = []
    st.session_state.optimization_result = None
    st.session_state.last_ml_result = None
    st.session_state.target_speed = 45
    st.session_state.material_load = 35
    st.session_state["sidebar-fault-choice"] = "None"
    st.session_state.action_notice = "Simulation reset."


def apply_saved_recommendation() -> None:
    recommendation = st.session_state.optimization_result
    if recommendation is None:
        return
    speed = float(recommendation["recommended_speed"])
    st.session_state.sim.set_target_speed(speed)
    st.session_state.target_speed = int(round(speed))
    st.session_state.action_notice = f"Simulator target set to {speed:.1f}%."


def empty_telemetry(sim: ConveyorSimulator) -> dict[str, Any]:
    return {
        "timestamp": "",
        "elapsed_s": 0.0,
        "speed_pct": sim.speed_pct,
        "actual_speed_pct": 0.0,
        "target_speed_pct": sim.target_speed_pct,
        "rpm": 0.0,
        "current_a": 0.0,
        "voltage_v": sim.config.nominal_voltage_v,
        "power_w": 0.0,
        "energy_wh": 0.0,
        "temperature_c": sim.config.ambient_temp_c,
        "vibration_mm_s": 0.0,
        "belt_slip_pct": 0.0,
        "health_score": 100.0,
        "load_pct": sim.load_pct,
        "object_detected": False,
        "object_count": 0,
        "objects_per_min_est": 0.0,
        "overload": False,
        "fault_injection": "None",
        "fault_status": "NORMAL",
    }


def empty_hardware_telemetry() -> dict[str, Any]:
    return {
        "timestamp": "",
        "source": "hardware",
        "elapsed_s": None,
        "speed_pct": None,
        "actual_speed_pct": None,
        "target_speed_pct": None,
        "rpm": None,
        "current_a": None,
        "voltage_v": None,
        "power_w": None,
        "energy_wh": None,
        "temperature_c": None,
        "vibration_mm_s": None,
        "belt_slip_pct": None,
        "health_score": None,
        "load_pct": None,
        "object_detected": None,
        "object_count": None,
        "exit_count": None,
        "objects_per_min_est": None,
        "overload": None,
        "fault_injection": "Not reported by firmware",
        "fault_status": "UNAVAILABLE",
    }


def active_history() -> list[dict[str, Any]]:
    if st.session_state.mode == "Hardware":
        return st.session_state.hardware_history
    return st.session_state.history


def latest_telemetry() -> dict[str, Any] | None:
    history = active_history()
    if not history:
        return None
    return history[-1]


def format_measurement(value: Any, number_format: str = ".1f") -> str:
    if value is None:
        return "Not measured"
    try:
        return format(float(value), number_format)
    except (TypeError, ValueError):
        return str(value)


def build_telemetry_csv(
    history: list[dict[str, Any]],
    selected_labels: list[str] | None = None,
) -> bytes:
    """Export telemetry with stable, human-readable columns and chronological rows."""
    selected_keys = {
        key for key, label in CSV_COLUMNS
        if selected_labels is None or label in selected_labels
    }
    selected_columns = [(key, label) for key, label in CSV_COLUMNS if key in selected_keys]
    if not history:
        return pd.DataFrame(columns=[label for _, label in selected_columns]).to_csv(index=False).encode("utf-8")
    frame = pd.DataFrame(history)
    if "source" not in frame:
        frame["source"] = "simulation"
    else:
        frame["source"] = frame["source"].fillna("simulation")
    if "timestamp" in frame.columns:
        frame["_timestamp_sort"] = pd.to_datetime(frame["timestamp"], errors="coerce", utc=True)
        frame = (
            frame.sort_values("_timestamp_sort", kind="stable", na_position="last")
            .drop(columns="_timestamp_sort")
        )
    ordered = [key for key, _ in selected_columns]
    known_columns = {key for key, _ in CSV_COLUMNS}
    additional = sorted(key for key in frame.columns if key not in known_columns)
    frame = frame.reindex(columns=ordered + additional)
    labels = dict(selected_columns)
    frame = frame.rename(columns={key: labels.get(key, key.replace("_", " ").title()) for key in frame.columns})
    return frame.to_csv(index=False).encode("utf-8")


def make_chart(
    history: pd.DataFrame,
    theme: dict[str, str],
    title: str,
    series: list[tuple[str, str]],
    y_title: str,
) -> go.Figure:
    figure = go.Figure()
    for key, label in series:
        figure.add_trace(
            go.Scatter(
                x=history["timestamp"],
                y=history[key],
                name=label,
                mode="lines+markers",
                line={"width": 2},
                marker={"size": 4},
            )
        )
    figure.update_layout(
        title=title,
        height=270,
        margin={"l": 12, "r": 12, "t": 48, "b": 12},
        paper_bgcolor=theme["plot"],
        plot_bgcolor=theme["plot"],
        font={"color": theme["text"]},
        legend={"orientation": "h", "y": 1.13},
        yaxis_title=y_title,
        xaxis_title="Sample time",
    )
    figure.update_xaxes(
        showgrid=True,
        gridcolor=theme["line"],
        tickformat="%H:%M:%S",
        hoverformat="%Y-%m-%d %H:%M:%S.%L",
    )
    figure.update_yaxes(showgrid=True, gridcolor=theme["line"])
    return figure


def build_pdf_report(
    history: list[dict[str, Any]],
    baseline: dict[str, Any] | None,
    current: dict[str, Any] | None,
) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    hardware_source = current is not None and current.get("source") == "hardware"
    source_notice = (
        "ESP32 USB Serial telemetry from the supplied firmware. Measurements not present in its "
        "DATA frame are labeled Not measured. This report is not safety-rated."
        if hardware_source
        else "Simulation telemetry only; this report does not contain hardware measurements "
        "and is not safety-rated."
    )
    story = [
        Paragraph("Conveyor Digital Twin Report", styles["Title"]),
        Paragraph(source_notice, styles["Normal"]),
        Spacer(1, 12),
    ]
    if not history or current is None:
        story.append(Paragraph("No telemetry records are available.", styles["Normal"]))
    else:
        rows = [
            ["Metric", "Current", "Baseline"],
            [
                "PWM command (%)" if hardware_source else "Speed (%)",
                format_measurement(current.get("speed_pct")),
                _baseline_value(baseline, "speed_pct"),
            ],
            ["Motor RPM", format_measurement(current.get("rpm")), _baseline_value(baseline, "rpm")],
            ["Motor current (A)", format_measurement(current.get("current_a"), ".2f"), _baseline_value(baseline, "current_a")],
            [
                "Temperature (C)",
                format_measurement(current.get("temperature_c")),
                _baseline_value(baseline, "temperature_c"),
            ],
            ["Objects counted", format_measurement(current.get("object_count"), ".0f"), _baseline_value(baseline, "object_count")],
            [
                "Vibration (mm/s)",
                format_measurement(current.get("vibration_mm_s"), ".2f"),
                _baseline_value(baseline, "vibration_mm_s"),
            ],
        ]
        table = Table(rows, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1769d2")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
                ]
            )
        )
        story.extend(
            [
                Paragraph("Current Values", styles["Heading2"]),
                table,
                Spacer(1, 12),
                Paragraph(f"Telemetry record count: {len(history)}", styles["Normal"]),
            ]
        )
    document.build(story)
    return buffer.getvalue()


def _baseline_value(baseline: dict[str, Any] | None, key: str) -> str:
    if baseline is None:
        return "Not captured"
    value = baseline.get(key, "")
    if value is None:
        return "Not measured"
    return f"{value:.2f}" if isinstance(value, (float, int)) else str(value)


def render_charts(
    history_rows: list[dict[str, Any]],
    theme: dict[str, str],
    limit: int | None = None,
    source: str = "Simulation",
) -> None:
    if not history_rows:
        st.info(
            "No readings yet. Connect the ESP32 and wait for telemetry."
            if source == "Hardware"
            else "No readings yet. Start the simulator and advance a step to populate live trends."
        )
        return
    history = pd.DataFrame(history_rows)
    if limit is not None:
        history = history.tail(limit)
    chart_columns = st.columns(2)
    if source == "Hardware":
        chart_specs = [
            ("Motor PWM command", [("speed_pct", "PWM duty command")], "%"),
            ("RPM", [("rpm", "Hall sensor RPM")], "RPM"),
            ("Current", [("current_a", "INA219 current")], "A"),
            ("Temperature", [("temperature_c", "LM35 temperature")], "C"),
            ("Object count", [("object_count", "IR1 entry count")], "Objects"),
        ]
    else:
        chart_specs = [
            ("Speed", [("speed_pct", "Conveyor speed"), ("target_speed_pct", "Target speed")], "%"),
            ("RPM", [("rpm", "Motor RPM")], "RPM"),
            ("Current", [("current_a", "Motor current")], "A"),
            ("Temperature", [("temperature_c", "Motor temperature")], "C"),
            ("Load", [("load_pct", "Material load")], "%"),
            ("Object count", [("object_count", "Objects counted")], "Objects"),
        ]
    for index, (title, series, unit) in enumerate(chart_specs):
        available_series = [
            (key, label)
            for key, label in series
            if key in history and history[key].notna().any()
        ]
        with chart_columns[index % 2]:
            if available_series:
                plot_history = history.dropna(subset=[key for key, _ in available_series], how="all")
                st.plotly_chart(
                    make_chart(plot_history, theme, title, available_series, unit),
                    key=f"history-chart-{title.lower().replace(' ', '-')}",
                    width="stretch",
                    config={"displaylogo": False, "responsive": True},
                )
            else:
                st.info(f"{title} is not reported by the connected firmware.")


def render_metrics(
    row: dict[str, Any],
    sim: ConveyorSimulator,
    *,
    hardware: bool = False,
) -> None:
    columns = st.columns(3)
    columns[0].metric(
        "Motor PWM command" if hardware else "Belt speed",
        f'{format_measurement(row.get("speed_pct"))}%' if row.get("speed_pct") is not None else "Not measured",
        "PWM duty" if hardware else f'Target {row["target_speed_pct"]:.0f}%',
    )
    columns[1].metric(
        "Hall sensor RPM" if hardware else "Motor speed",
        f'{format_measurement(row.get("rpm"))} RPM' if row.get("rpm") is not None else "Not measured",
        "Measured" if hardware else f'Max {sim.config.max_rpm:.0f} RPM',
    )
    columns[2].metric(
        "INA219 current" if hardware else "Motor current",
        f'{format_measurement(row.get("current_a"), ".2f")} A' if row.get("current_a") is not None else "Not measured",
        "Measured" if hardware else f'Limit {sim.config.current_limit_a:.1f} A',
    )
    columns = st.columns(2)
    columns[0].metric(
        "LM35 temperature" if hardware else "Motor temperature",
        f'{format_measurement(row.get("temperature_c"))} C' if row.get("temperature_c") is not None else "Not measured",
        "Measured" if hardware else f'Warning {sim.config.warning_temp_c:.0f} C',
    )
    columns[1].metric(
        "Products in" if hardware else "Products counted",
        format_measurement(row.get("object_count"), ".0f"),
        "IR1 entry sensor" if hardware else f'{row["load_pct"]:.0f}% load',
    )
    if hardware:
        extra = st.columns(2)
        extra[0].metric(
            "Products out",
            format_measurement(row.get("exit_count"), ".0f"),
            "IR2 exit sensor",
        )
        extra[1].metric(
            "Electrical power",
            f'{format_measurement(row.get("power_w"))} W' if row.get("power_w") is not None else "Not measured",
        )
        return

    extra = st.columns(2)
    extra[0].metric("Estimated power", f'{row["power_w"]:.1f} W')
    extra[1].metric("Accumulated energy", f'{row["energy_wh"]:.3f} Wh')
    extra = st.columns(2)
    extra[0].metric("Vibration", f'{row["vibration_mm_s"]:.2f} mm/s')
    extra[1].metric("Condition index", f'{row["health_score"]:.0f}/100')


def calculate_recommendation(row: dict[str, Any], sim: ConveyorSimulator) -> dict[str, Any]:
    return recommend_speed(
        row["speed_pct"],
        row["current_a"],
        row["temperature_c"],
        row["load_pct"],
        current_limit_a=sim.config.current_limit_a,
        warning_temp_c=sim.config.warning_temp_c,
        shutdown_temp_c=sim.config.shutdown_temp_c,
        fault_status=row["fault_status"],
    )


def run_ml_detection(row: dict[str, Any]) -> None:
    model = st.session_state.ml_model
    if model is None:
        st.session_state.last_ml_result = None
        st.session_state.ml_error = st.session_state.ml_error or "The anomaly detection model is unavailable."
        return
    try:
        st.session_state.last_ml_result = predict_anomaly(dict(row), model)
        st.session_state.ml_error = None
    except Exception as exc:
        st.session_state.last_ml_result = None
        st.session_state.ml_error = str(exc)


def render_anomaly_result() -> None:
    result = st.session_state.last_ml_result
    if result is None:
        st.info("Run detection to classify the latest simulator reading.")
        if st.session_state.ml_error:
            st.error(f"Model unavailable: {st.session_state.ml_error}")
        return
    if result["is_anomaly"]:
        st.error(f'Anomaly flagged. Decision score: {result["decision_score"]:.4f}')
    else:
        st.success(f'Normal reading. Decision score: {result["decision_score"]:.4f}')
    st.caption("Lower decision scores are more unusual; the score is not a probability.")
    if result["rule_flags"]:
        st.warning("Rule flags: " + ", ".join(result["rule_flags"]))


def render_fault_alerts(row: dict[str, Any], sim: ConveyorSimulator) -> None:
    if row.get("source") == "hardware":
        st.info("Fault state is not included in this ESP32 firmware's DATA frame.")
        if row.get("object_detected"):
            st.info(f'Object detected by IR sensor. Entry count: {row.get("object_count")}.')
        return
    if row["fault_injection"] != "None":
        st.error(f'Simulated fault active: {row["fault_injection"]}')
    if row["temperature_c"] >= sim.config.warning_temp_c:
        st.warning("High simulated motor temperature.")
    if row["current_a"] >= sim.config.current_limit_a:
        st.warning("Simulated overcurrent.")
    if row["object_detected"]:
        st.info(f'Object detected. Cumulative counter: {row["object_count"]}.')


def render_workspace(page: str, mode: str, sim: ConveyorSimulator, theme: dict[str, str]) -> None:
    if (
        st.session_state.running
        and not st.session_state.paused
        and mode == "Simulation"
        and not st.session_state.step_requested
        and not st.session_state.stop_requested
    ):
        record_telemetry(sim.step())
    elif st.session_state.step_requested and mode == "Simulation":
        record_telemetry(sim.step())
        st.session_state.step_requested = False
    elif st.session_state.stop_requested and mode == "Simulation":
        record_telemetry(sim.step())
        st.session_state.stop_requested = False

    sim = st.session_state.sim
    row = latest_telemetry()
    bridge = st.session_state.hardware_bridge
    hardware_online = mode == "Hardware" and bridge.telemetry_state == "ONLINE"
    simulation_mode = mode == "Simulation"

    if mode == "Hardware":
        if not hardware_online:
            st.error(
                "HARDWARE OFFLINE — no current ESP32 telemetry. The simulator remains separate "
                "and is not substituted into hardware readings."
            )
        elif row is None:
            st.info("Serial connected. Waiting for the first valid ESP32 DATA frame.")
            row = empty_hardware_telemetry()
        if not hardware_online and row is None:
            row = empty_hardware_telemetry()
    elif row is None:
        row = empty_telemetry(sim)

    if page == "Overview":
        if row.get("source") == "hardware" and latest_telemetry() is not None:
            render_fault_alerts(row, sim)
            render_metrics(row, sim, hardware=True)
        elif simulation_mode and latest_telemetry() is not None:
            render_fault_alerts(row, sim)
            render_metrics(row, sim)
        elif simulation_mode:
            st.info("No telemetry yet. Start the simulator, then use Next step to capture a reading.")
        if mode == "Hardware" and latest_telemetry() is not None and not hardware_online:
            st.warning("Showing the last received hardware sample; it is stale and not a live reading.")
        with st.container(border=True):
            st.subheader("Physical system / digital twin")
            st.caption(
                "PWM drives only the illustrative animation. The ESP32 firmware does not report "
                "measured belt speed or fault state."
                if mode == "Hardware"
                else "Interactive simulation model; it is not a photograph or a model of a specific machine."
            )
            render_digital_twin(
                row,
                running=(
                    hardware_online and st.session_state.hardware_running
                    if mode == "Hardware"
                    else st.session_state.running and not st.session_state.paused
                ),
                paused=st.session_state.hardware_paused if mode == "Hardware" else st.session_state.paused,
                theme="dark" if st.session_state.dark_theme else "light",
                key="overview-digital-twin",
                height=445,
            )
        left, right = st.columns([1.5, 1])
        with left, st.container(border=True):
            st.subheader("Live trends")
            if mode == "Simulation":
                st.caption("Historical simulator readings only; not device telemetry.")
            render_charts(
                active_history(),
                theme,
                limit=CHART_RANGE_LIMITS[st.session_state.default_chart_range],
                source="Hardware" if mode == "Hardware" else "Simulation",
            )
        with right, st.container(border=True):
            st.subheader("AI anomaly detection")
            if simulation_mode and latest_telemetry() is not None:
                render_anomaly_result()
                if st.button("Run ML detection", key="overview-run-ml", width="stretch"):
                    run_ml_detection(row)
                    st.rerun(scope="app")
            else:
                st.info("ML detection uses simulation-only features; switch to Simulation.")
            st.subheader("Optimization")
            if simulation_mode and latest_telemetry() is not None:
                recommendation = calculate_recommendation(row, sim)
                st.metric("Recommended speed", f'{recommendation["recommended_speed"]:.1f}%')
                st.caption(recommendation["reason"])
                cols = st.columns(2)
                if cols[0].button("Run optimization", key="overview-run-optimization", width="stretch"):
                    st.session_state.optimization_result = recommendation
                    st.success("Recommendation calculated from the latest simulator reading.")
                cols[1].button(
                    "Apply recommendation",
                    key="overview-apply-optimization",
                    width="stretch",
                    disabled=st.session_state.optimization_result is None,
                    on_click=apply_saved_recommendation,
                )
            else:
                st.info("Run optimization when a simulator reading is available.")
        cols = st.columns(2)
        if cols[0].button(
            "Capture baseline",
            key="overview-capture-baseline",
            width="stretch",
            disabled=latest_telemetry() is None,
        ):
            st.session_state.baseline = dict(row)
            st.session_state.baseline_source = mode
            st.success(f"Current {mode.lower()} telemetry captured as the baseline.")
        if cols[1].button(
            "Compare baseline",
            key="overview-compare-baseline",
            width="stretch",
            disabled=(
                st.session_state.baseline is None
                or st.session_state.baseline_source != mode
                or latest_telemetry() is None
            ),
        ):
            st.session_state.compare_baseline = True
            st.success("Baseline comparison enabled on the Reports page.")

    elif page == "Digital Twin":
        st.subheader("Interactive 3D conveyor")
        st.caption(
            "Perspective 3D model with orbit, pan and zoom. Geometry is a labeled software model, "
            "not a photograph of your physical conveyor."
        )
        render_digital_twin(
            row,
            running=(
                hardware_online and st.session_state.hardware_running
                if mode == "Hardware"
                else st.session_state.running and not st.session_state.paused
            ),
            paused=st.session_state.hardware_paused if mode == "Hardware" else st.session_state.paused,
            theme="dark" if st.session_state.dark_theme else "light",
            key="dedicated-digital-twin",
            height=490,
        )
        if latest_telemetry() is not None:
            render_metrics(row, sim, hardware=mode == "Hardware")
            render_fault_alerts(row, sim)
        else:
            st.info("The scene is initialized and stationary until telemetry is available.")

    elif page == "Live Monitoring":
        st.subheader("Live sensor monitoring")
        if latest_telemetry() is not None:
            render_metrics(row, sim, hardware=mode == "Hardware")
        render_charts(
            active_history(),
            theme,
            source="Hardware" if mode == "Hardware" else "Simulation",
            limit=CHART_RANGE_LIMITS[
                st.selectbox(
                    "History range",
                    list(CHART_RANGE_LIMITS),
                    index=list(CHART_RANGE_LIMITS).index(st.session_state.default_chart_range),
                    key="live-history-range",
                )
            ],
        )
        if latest_telemetry() is not None:
            with st.expander("Latest telemetry record"):
                st.json(row)
        if active_history():
            st.caption("Simulation readings are generated by the software model and are not calibrated sensor data.")

    elif page == "AI Intelligence":
        st.subheader("Machine-learning anomaly detection")
        st.write(
            "The Isolation Forest evaluates speed, RPM, current, temperature, load, vibration, "
            "and estimated belt slip from the existing simulator."
        )
        if simulation_mode and latest_telemetry() is not None:
            if st.button("Run ML detection", key="ai-run-ml", type="primary"):
                run_ml_detection(row)
            render_anomaly_result()
            st.dataframe(
                pd.DataFrame([{"Feature": feature, "Current reading": row[feature]} for feature in FEATURES]),
                width="stretch",
                hide_index=True,
            )
        elif st.session_state.ml_error:
            st.error(f"Model unavailable: {st.session_state.ml_error}")
        st.warning("Training and readings are synthetic; results are not validated for maintenance or safety.")

    elif page == "Optimization":
        st.subheader("Conveyor speed optimization")
        if simulation_mode and latest_telemetry() is not None:
            recommendation = calculate_recommendation(row, sim)
            st.metric("Current speed", f'{row["speed_pct"]:.1f}%')
            st.markdown(f'### {recommendation["action"]}')
            st.write(recommendation["reason"])
            cols = st.columns(2)
            if cols[0].button("Run optimization", key="run-optimization", type="primary", width="stretch"):
                st.session_state.optimization_result = recommendation
                st.success("Recommendation calculated.")
            cols[1].button(
                "Apply recommendation",
                key="apply-optimization",
                width="stretch",
                disabled=st.session_state.optimization_result is None,
                on_click=apply_saved_recommendation,
            )
            if st.session_state.optimization_result:
                st.metric(
                    "Saved recommended speed",
                    f'{st.session_state.optimization_result["recommended_speed"]:.1f}%',
                )
        else:
            st.info("No simulator reading is available for optimization.")
        st.subheader("Operating limits")
        st.dataframe(
            pd.DataFrame(
                [
                    {"Parameter": "Motor current limit", "Value": f"{sim.config.current_limit_a} A"},
                    {"Parameter": "Temperature warning", "Value": f"{sim.config.warning_temp_c} C"},
                    {"Parameter": "Temperature shutdown", "Value": f"{sim.config.shutdown_temp_c} C"},
                ]
            ),
            width="stretch",
            hide_index=True,
        )
        st.caption("This transparent rule-based recommendation is a prototype, not certified control logic.")

    elif page == "Hardware & IoT":
        st.subheader("Hardware & IoT connection")
        previous_mode = st.session_state.mode
        mode = st.radio(
            "Telemetry source",
            ["Simulation", "Hardware (USB Serial)"],
            index=0 if st.session_state.mode == "Simulation" else 1,
            key="hardware-mode",
        )
        st.session_state.mode = "Simulation" if mode == "Simulation" else "Hardware"
        if st.session_state.mode != previous_mode:
            if st.session_state.mode == "Hardware":
                st.session_state.running = False
                st.session_state.paused = False
            st.rerun(scope="app")
        if st.session_state.mode == "Hardware":
            st.warning(
                "Your supplied firmware automatically starts the motor during setup. Opening Serial "
                "can reset the ESP32 and start it. Connect only with the motor power physically "
                "isolated, an independent E-stop available, and a safe test setup."
            )
            st.session_state.hardware_connect_safety_confirmed = st.checkbox(
                "I have isolated motor power and verified the area is safe before connecting.",
                key="hardware-connect-safety",
            )
            st.session_state.hardware_control_safety_confirmed = st.checkbox(
                "I have removed/disabled firmware auto-start and verified the independent E-stop and motor limits.",
                key="hardware-control-safety",
            )
            port = st.text_input(
                "ESP32 serial port",
                value=st.session_state.hardware_port,
                key="hardware-port-input",
                help="Use AUTO to detect the ESP32 USB serial port, or enter COM3/COM4.",
            )
            st.session_state.hardware_port = port.strip() or "AUTO"
            bridge = st.session_state.hardware_bridge
            connect_col, disconnect_col = st.columns(2)
            if connect_col.button(
                "Connect ESP32",
                key="connect-esp32",
                width="stretch",
                disabled=(
                    not st.session_state.hardware_connect_safety_confirmed
                    or bridge.status.connected
                ),
            ):
                bridge.requested_port = st.session_state.hardware_port
                try:
                    bridge.connect()
                    st.session_state.hardware_history = []
                    st.session_state.hardware_last_message = None
                    st.session_state.hardware_heartbeat_stop_attempted = False
                    st.success(f"Serial connected on {bridge.status.port}.")
                except Exception as exc:
                    st.error(f"Could not connect: {exc}")
            if disconnect_col.button(
                "Disconnect ESP32",
                key="disconnect-esp32",
                width="stretch",
                disabled=not bridge.status.connected,
            ):
                try:
                    if bridge.status.connected:
                        bridge.write_command("STOP")
                    bridge.disconnect(clear_error=True)
                    st.session_state.hardware_running = False
                    st.session_state.hardware_paused = False
                    st.warning("ESP32 disconnected after STOP acknowledgment.")
                except Exception as exc:
                    st.error(f"Could not safely disconnect: STOP was not acknowledged ({exc}). Use the independent physical E-stop.")
            link_state = bridge.telemetry_state
            if link_state == "HEARTBEAT LOST":
                if not st.session_state.hardware_heartbeat_stop_attempted:
                    st.session_state.hardware_heartbeat_stop_attempted = True
                    try:
                        bridge.write_command("STOP")
                        st.session_state.hardware_running = False
                        st.session_state.action_notice = "Telemetry timeout: ESP32 STOP command acknowledged."
                    except Exception as exc:
                        st.session_state.action_notice = f"Telemetry timeout; ESP32 STOP was not acknowledged: {exc}"
                st.error("SERIAL HEARTBEAT LOST — telemetry is stale and hardware is offline. Verify the physical E-stop.")
            elif link_state == "ONLINE":
                st.success(f"SERIAL ONLINE — {bridge.status.port} @ 115200 baud")
            elif link_state == "WAITING FOR DATA":
                st.info(f"SERIAL CONNECTED — waiting for valid ESP32 telemetry on {bridge.status.port}.")
            elif bridge.status.last_error:
                st.error(f"Serial error: {bridge.status.last_error}")
            else:
                st.warning("HARDWARE OFFLINE — no ESP32 is connected. Simulation mode remains available.")
            st.dataframe(
                pd.DataFrame(
                    {
                        "Connection check": [
                            "Serial port",
                            "Telemetry freshness",
                            "Last valid DATA frame",
                            "Firmware sensor/fault self-test",
                            "Emergency stop",
                        ],
                        "Status": [
                            "OPEN" if bridge.status.connected else "CLOSED",
                            link_state,
                            (
                                str(bridge.last_message["timestamp"])
                                if bridge.last_message is not None
                                else "Not received"
                            ),
                            "Not provided by firmware",
                            "Independent physical device; not reported over Serial",
                        ],
                    }
                ),
                width="stretch",
                hide_index=True,
            )
            st.caption(
                "Motor controls remain locked until the second safety confirmation is selected. "
                "PWM range is 0–255 and maps from the dashboard target speed."
            )
        else:
            st.success("SIMULATOR ONLINE — all new readings come from ConveyorSimulator.")
        st.caption("Hardware wiring and commissioning requirements are documented in HARDWARE_REQUIREMENTS.md.")

    elif page == "Fault Management":
        st.subheader("Fault management")
        st.caption("Fault injection affects the software simulator only; it is not a physical safety system.")
        choice = st.selectbox(
            "Fault to inject",
            ConveyorSimulator.FAULTS,
            index=ConveyorSimulator.FAULTS.index(st.session_state.active_fault),
            key="fault-management-choice",
            disabled=mode != "Simulation",
        )
        cols = st.columns(2)
        if cols[0].button(
            "Apply selected fault",
            key="fault-management-apply",
            width="stretch",
            disabled=mode != "Simulation",
        ):
            sim.set_fault(choice)
            st.session_state.active_fault = choice
            log_event(f"Fault applied: {choice}")
            st.success(f"Fault applied: {choice}")
        if cols[1].button(
            "Clear all faults",
            key="fault-management-clear",
            width="stretch",
            disabled=mode != "Simulation",
        ):
            sim.set_fault("None")
            st.session_state.active_fault = "None"
            log_event("Fault cleared")
            st.success("All simulated faults cleared.")
        if st.session_state.active_fault == "None":
            st.success("NORMAL — no injected fault.")
        else:
            st.error(f"ACTIVE SIMULATED FAULT — {st.session_state.active_fault}")
        if st.session_state.event_history:
            st.dataframe(
                pd.DataFrame(st.session_state.event_history),
                width="stretch",
                hide_index=True,
            )

    elif page == "Reports":
        st.subheader("Telemetry and reports")
        history = active_history()
        if not history:
            st.info(
                "No hardware readings are available yet. Connect the ESP32 to populate this report."
                if mode == "Hardware"
                else "No readings are available yet. Start the simulator to create a report."
            )
            csv_col, pdf_col = st.columns(2)
            csv_col.download_button(
                "Export CSV",
                build_telemetry_csv([], st.session_state.csv_export_columns),
                "conveyor_telemetry.csv",
                "text/csv",
                key="empty-csv-export",
                width="stretch",
            )
            pdf_col.download_button(
                "Export PDF",
                build_pdf_report([], None, None),
                "conveyor_report.pdf",
                "application/pdf",
                key="empty-pdf-export",
                width="stretch",
            )
        else:
            if mode == "Hardware":
                st.caption("Exported values are ESP32 Serial telemetry. Unsupported measurements remain blank.")
            else:
                st.caption("Exported values are simulation history, not hardware measurements.")
            st.dataframe(pd.DataFrame(history).tail(100), width="stretch", hide_index=True)
            csv_col, pdf_col, baseline_col, compare_col = st.columns(4)
            csv_col.download_button(
                "Export CSV",
                build_telemetry_csv(history, st.session_state.csv_export_columns),
                "conveyor_telemetry.csv",
                "text/csv",
                key="download-csv",
                width="stretch",
            )
            pdf_col.download_button(
                "Export PDF",
                build_pdf_report(history, st.session_state.baseline, row),
                "conveyor_report.pdf",
                "application/pdf",
                key="download-pdf",
                width="stretch",
            )
            if baseline_col.button(
                "Capture baseline",
                key="reports-capture-baseline",
                width="stretch",
                disabled=latest_telemetry() is None,
            ):
                st.session_state.baseline = dict(row)
                st.session_state.baseline_source = mode
                st.success("Baseline captured.")
            if compare_col.button(
                "Compare baseline",
                key="reports-compare-baseline",
                width="stretch",
                disabled=(
                    st.session_state.baseline is None
                    or st.session_state.baseline_source != mode
                ),
            ):
                st.session_state.compare_baseline = True
            if st.session_state.compare_baseline and st.session_state.baseline:
                baseline = st.session_state.baseline
                if st.session_state.baseline_source != mode:
                    st.info(f"Baseline belongs to {st.session_state.baseline_source}; capture a new {mode.lower()} baseline to compare.")
                else:
                    st.subheader(f"Baseline versus current {mode.lower()} reading")
                    st.dataframe(
                        pd.DataFrame(
                            [
                                {"Metric": "PWM / speed (%)", "Baseline": baseline.get("speed_pct"), "Current": row.get("speed_pct")},
                                {"Metric": "RPM", "Baseline": baseline.get("rpm"), "Current": row.get("rpm")},
                                {"Metric": "Current (A)", "Baseline": baseline.get("current_a"), "Current": row.get("current_a")},
                                {
                                    "Metric": "Temperature (C)",
                                    "Baseline": baseline.get("temperature_c"),
                                    "Current": row.get("temperature_c"),
                                },
                                {
                                    "Metric": "Objects counted",
                                    "Baseline": baseline.get("object_count"),
                                    "Current": row.get("object_count"),
                                },
                            ]
                        ),
                        width="stretch",
                        hide_index=True,
                    )

    elif page == "Settings":
        st.subheader("Dashboard settings")
        st.session_state.update_interval = st.select_slider(
            "Simulation update cadence",
            options=[0.5, 1.0, 2.0, 5.0],
            value=float(st.session_state.update_interval),
            format_func=lambda value: f"{value:g} second" + ("" if value == 1 else "s"),
            key="update-cadence",
        )
        st.session_state.default_chart_range = st.selectbox(
            "Default chart history",
            list(CHART_RANGE_LIMITS),
            index=list(CHART_RANGE_LIMITS).index(st.session_state.default_chart_range),
            key="default-chart-history",
        )
        st.session_state.csv_export_columns = st.multiselect(
            "CSV export columns",
            options=[label for _, label in CSV_COLUMNS],
            default=st.session_state.csv_export_columns,
            key="csv-export-columns",
        )
        if (
            st.session_state.running
            and not st.session_state.paused
            and st.session_state.mode == "Simulation"
            and fragment_interval is not None
            and st.session_state.update_interval != fragment_interval
        ):
            st.rerun(scope="app")
        st.caption(
            "Chart history selection affects the overview and Live Monitoring pages. "
            "Stored history is capped at 300 readings."
        )
        st.markdown("#### Software modules")
        st.markdown(
            "- **Digital twin:** Three.js model driven by `ConveyorSimulator` telemetry.\n"
            "- **Anomaly detection:** Isolation Forest plus transparent rule flags.\n"
            "- **Optimization:** deterministic speed recommendation rules.\n"
            "- **Exports:** simulator history as CSV and PDF."
        )
        st.warning(
            "No hardware is connected. Do not connect this prototype to a motor without engineered "
            "electrical protection, interlocks, and commissioning."
        )


initialize_state()
theme_dark = st.session_state.dark_theme
theme_palette = THEME_DARK if theme_dark else LIGHT
st.html(theme_css(theme_dark))
sim = st.session_state.sim

with st.sidebar:
    st.markdown("## Conveyor Digital Twin")
    st.caption("Industrial monitoring · simulation and USB hardware")
    page = st.radio("WORKSPACE", PAGES, key="workspace-page")
    st.divider()
    st.markdown("**Simulation controls**")
    hardware_mode = st.session_state.mode == "Hardware"
    hardware_bridge = st.session_state.hardware_bridge
    hardware_controls_ready = (
        hardware_mode
        and hardware_bridge.telemetry_state == "ONLINE"
        and st.session_state.hardware_control_safety_confirmed
    )
    target_speed = st.slider(
        "Target speed (%)",
        0,
        100,
        step=1,
        key="target_speed",
        disabled=hardware_mode and not hardware_controls_ready,
        on_change=send_hardware_pwm if hardware_mode else None,
    )
    material_load = st.slider(
        "Material load (%)",
        0,
        100,
        step=1,
        key="material_load",
        disabled=hardware_mode,
    )
    sim.set_target_speed(target_speed)
    sim.set_load(material_load)
    selected_fault = st.selectbox(
        "Test fault",
        ConveyorSimulator.FAULTS,
        key="sidebar-fault-choice",
        disabled=hardware_mode,
    )
    fault_apply, fault_clear = st.columns(2)
    if fault_apply.button("Apply fault", key="sidebar-apply-fault", width="stretch", disabled=hardware_mode):
        sim.set_fault(selected_fault)
        st.session_state.active_fault = selected_fault
        log_event(f"Fault applied: {selected_fault}")
        st.session_state.action_notice = f"Fault applied: {selected_fault}"
    if fault_clear.button("Clear fault", key="sidebar-clear-fault", width="stretch", disabled=hardware_mode):
        sim.set_fault("None")
        st.session_state.active_fault = "None"
        log_event("Fault cleared")
        st.session_state.action_notice = "Fault cleared."
    sim.set_fault(st.session_state.active_fault)

    start_col, pause_col = st.columns(2)
    hardware_controls_enabled = hardware_controls_ready
    if start_col.button(
        "Start",
        key="sidebar-start",
        width="stretch",
        disabled=hardware_mode and not hardware_controls_enabled,
        on_click=send_hardware_start if hardware_mode else None,
    ):
        if not hardware_mode:
            st.session_state.running = True
            st.session_state.paused = False
            log_event("Simulation started")
            st.session_state.action_notice = "Simulation started."
    pause_label = (
        "Resume" if st.session_state.hardware_paused else "Pause"
    ) if hardware_mode else ("Resume" if st.session_state.paused else "Pause")
    if pause_col.button(
        pause_label,
        key="sidebar-pause-resume",
        width="stretch",
        disabled=(
            hardware_mode and (
                not hardware_controls_enabled
                or not st.session_state.hardware_running and not st.session_state.hardware_paused
            )
        ) or (
            not hardware_mode and not st.session_state.running and not st.session_state.paused
        ),
    ):
        message = None
        if hardware_mode:
            next_paused = not st.session_state.hardware_paused
            try:
                if next_paused:
                    st.session_state.hardware_bridge.write_command("STOP")
                    st.session_state.hardware_running = False
                else:
                    pwm = max(0, min(255, round(float(st.session_state.target_speed) / 100.0 * 255.0)))
                    st.session_state.hardware_bridge.write_command("STOP" if pwm == 0 else f"PWM={pwm}")
                    st.session_state.hardware_running = pwm > 0
                st.session_state.hardware_paused = next_paused
                message = "Hardware motor paused." if next_paused else "Hardware motor resumed."
            except Exception as exc:
                st.session_state.action_notice = f"Motor command failed: {exc}"
        else:
            st.session_state.paused = not st.session_state.paused
            st.session_state.running = not st.session_state.paused
            message = "Simulation paused." if st.session_state.paused else "Simulation resumed."
        if message:
            log_event(message)
            st.session_state.action_notice = message

    stop_col, step_col = st.columns(2)
    stop_col.button(
        "Stop",
        key="sidebar-stop",
        width="stretch",
        disabled=(hardware_mode and not st.session_state.hardware_bridge.status.connected)
        or (not hardware_mode and not st.session_state.running and not st.session_state.paused),
        on_click=stop_simulation,
    )
    if step_col.button("Next step", key="sidebar-next-step", width="stretch", disabled=hardware_mode):
        st.session_state.step_requested = True
        st.session_state.action_notice = "Simulation advanced by one step."

    st.button("Reset simulation", key="reset-simulation", width="stretch", on_click=reset_simulation)
    if st.session_state.action_notice:
        st.success(st.session_state.action_notice)
        st.session_state.action_notice = None
    st.divider()
    st.caption(
        "USB SERIAL · Motor commands require safety confirmation"
        if hardware_mode
        else "SIMULATION ONLY · No physical motor control"
    )

header_title, header_status, header_theme = st.columns([3, 2.8, 1], vertical_alignment="center")
with header_title:
    st.subheader("Conveyor Digital Twin")
    st.caption("Industrial command center · simulation and hardware")
with header_status:
    connection_status = st.empty()
with header_theme:
    st.toggle("Dark", key="dark_theme", help="Switch between light and dark industrial themes.")

def render_connection_status() -> None:
    if st.session_state.mode == "Hardware":
        bridge = st.session_state.hardware_bridge
        online = bridge.telemetry_state == "ONLINE"
        source_label = "HARDWARE ONLINE" if online else "HARDWARE OFFLINE"
        operation_label = (
            "RUNNING" if st.session_state.hardware_running else
            "PAUSED" if st.session_state.hardware_paused else
            "CONNECTED / STOPPED" if bridge.status.connected and online else
            "TELEMETRY STALE" if bridge.telemetry_state == "HEARTBEAT LOST" else
            "WAITING FOR DATA" if bridge.status.connected else
            "NO DEVICE"
        )
    else:
        source_label = "SIMULATION ONLINE"
        operation_label = (
            "PAUSED" if st.session_state.paused else
            "RUNNING" if st.session_state.running else "STOPPED"
        )
    connection_status.markdown(
        '<div class="industrial-header"><span class="status-chip">'
        + source_label
        + '</span><span class="status-chip">'
        + operation_label
        + '</span></div>',
        unsafe_allow_html=True,
    )

render_connection_status()

if st.session_state.mode == "Hardware":
    st.session_state.running = False
    st.session_state.paused = False
else:
    st.session_state.mode = "Simulation"

if st.session_state.mode == "Hardware":
    fragment_interval = 0.5
elif st.session_state.paused:
    fragment_interval = None
elif st.session_state.running and st.session_state.mode == "Simulation":
    fragment_interval = float(st.session_state.update_interval)
else:
    fragment_interval = None


@st.fragment(run_every=fragment_interval)
def active_workspace() -> None:
    initialize_state()
    poll_hardware_telemetry()
    render_connection_status()
    render_workspace(
        page,
        st.session_state.get("mode", "Simulation"),
        st.session_state.sim,
        theme_palette,
    )


active_workspace()
