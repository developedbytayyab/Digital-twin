import pandas as pd
from app import build_pdf_report, build_telemetry_csv


def telemetry_csv(history):
    return build_telemetry_csv(history)


def test_csv_empty_history():
    csv_bytes = telemetry_csv([])
    assert isinstance(csv_bytes, bytes)
    frame = pd.read_csv(pd.io.common.BytesIO(csv_bytes))
    assert "Timestamp" in frame.columns
    assert "Motor RPM" in frame.columns


def test_pdf_empty_history():
    pdf_bytes = build_pdf_report([], None, {})
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_csv_columns_are_stable_rows_are_chronological_and_special_chars_survive():
    history = [{
        "timestamp": "2026-11-23T07:45:00+00:00",
        "speed_pct": 45.0,
        "current_a": 0.75,
        "temperature_c": 40.1,
        "fault_injection": "Test, sensor",
    }, {
        "timestamp": "2026-11-23T12:30:00+05:00",
        "speed_pct": 40.0,
        "current_a": 0.60,
        "temperature_c": 39.0,
        "fault_injection": "None",
    }]
    frame = pd.read_csv(pd.io.common.BytesIO(telemetry_csv(history)))
    assert list(frame.columns[:5]) == [
        "Timestamp",
        "Data source",
        "Elapsed time (s)",
        "PWM command (%)",
        "Actual belt speed (%)",
    ]
    assert frame.iloc[0]["Timestamp"] == "2026-11-23T12:30:00+05:00"
    assert frame.iloc[1]["Timestamp"] == "2026-11-23T07:45:00+00:00"
    assert frame.iloc[1]["Fault"] == "Test, sensor"
    assert frame.iloc[0]["Data source"] == "simulation"


def test_csv_column_selection_is_respected_in_fixed_order():
    history = [{"timestamp": "2026-11-23T12:30:00+05:00", "rpm": 120, "current_a": 0.8}]
    selected = build_telemetry_csv(
        history,
        ["Current (A)", "Motor RPM"],
    )
    frame = pd.read_csv(pd.io.common.BytesIO(selected))
    assert list(frame.columns) == ["Motor RPM", "Current (A)"]
