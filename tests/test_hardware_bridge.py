from datetime import datetime

from hardware_bridge import (
    HEARTBEAT_TIMEOUT_SECONDS,
    HardwareStatus,
    SerialHardwareBridge,
    parse_data_line,
)


def test_parse_real_esp32_data_contract():
    row = parse_data_line(
        "DATA,12345,1,0,7,6,180.5,42.3,24.10,850.0,150"
    )
    assert row is not None
    assert row["elapsed_s"] == 12.345
    assert row["rpm"] == 180.5
    assert row["temperature_c"] == 42.3
    assert row["voltage_v"] == 24.1
    assert row["current_a"] == 0.85
    assert row["object_detected"] is True
    assert row["object_count"] == 7
    assert row["exit_count"] == 6
    assert row["motor_pwm"] == 150
    assert row["speed_pct"] == 58.8
    assert row["source"] == "hardware"
    assert datetime.fromisoformat(row["timestamp"]).tzinfo is not None
    assert row["fault_status"] == "UNAVAILABLE"
    assert row["load_pct"] is None
    assert row["vibration_mm_s"] is None
    assert row["belt_slip_pct"] is None
    assert row["energy_wh"] is None


def test_parser_does_not_infer_faults_missing_from_firmware_contract():
    row = parse_data_line(
        "DATA,5000,0,0,1,0,0.0,70.0,24.0,2200.0,0"
    )
    assert row is not None
    assert row["overload"] is None
    assert row["fault_status"] == "UNAVAILABLE"
    assert row["fault_injection"] == "Not reported by firmware"


def test_parse_rejects_malformed_and_out_of_range_lines():
    assert parse_data_line("HELLO,1,2") is None
    assert parse_data_line("DATA,1000,2,0,1,0,100,40,24,100,100") is None
    assert parse_data_line("DATA,bad,0,0,1,0,100,40,24,100,100") is None
    assert parse_data_line("DATA,1000,0,0,-1,0,100,40,24,100,100") is None
    assert parse_data_line("DATA,-1000,0,0,1,0,100,40,24,100,100") is None


def test_disconnect_preserves_error_until_explicit_clear():
    bridge = SerialHardwareBridge()
    bridge.status = HardwareStatus(last_error="serial link failed")

    bridge.disconnect()
    assert bridge.status.last_error == "serial link failed"

    bridge.disconnect(clear_error=True)
    assert bridge.status.last_error == ""


def test_telemetry_state_distinguishes_open_port_from_fresh_data(monkeypatch):
    now = [100.0]
    monkeypatch.setattr("hardware_bridge.time.monotonic", lambda: now[0])
    bridge = SerialHardwareBridge()

    assert bridge.telemetry_state == "DISCONNECTED"

    bridge.status = HardwareStatus(connected=True, last_heartbeat_s=now[0])
    assert bridge.telemetry_state == "WAITING FOR DATA"

    bridge.last_message = {"timestamp": "sample"}
    assert bridge.telemetry_state == "ONLINE"

    now[0] += HEARTBEAT_TIMEOUT_SECONDS
    assert bridge.telemetry_state == "HEARTBEAT LOST"
