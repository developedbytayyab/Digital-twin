"""Validated serial transport adapter for the ESP32 conveyor firmware."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from datetime import datetime

import serial
from serial.tools import list_ports


BAUD_RATE = 115200
HEARTBEAT_TIMEOUT_SECONDS = 2.5


@dataclass
class HardwareStatus:
    connected: bool = False
    port: str = ""
    last_error: str = ""
    last_heartbeat_s: float = 0.0


def detect_esp32_port() -> str | None:
    """Select a likely ESP32 USB serial port without claiming hardware."""
    ports = list(list_ports.comports())
    likely = (
        p for p in ports
        if (
            str(getattr(p, "vid", "") or "").upper() in {"303A", "10C4", "1A86"}
            or any(
                token in f"{getattr(p, 'description', '')} {getattr(p, 'manufacturer', '')}".lower()
                for token in ("cp210", "ch340", "ch341", "esp32", "silicon labs")
            )
        )
    )
    return getattr(next(likely, None), "device", None)


class SerialHardwareBridge:
    def __init__(self, port: str = "AUTO", baud: int = BAUD_RATE) -> None:
        self.requested_port = port
        self.baud = baud
        self.connection: serial.Serial | None = None
        self.status = HardwareStatus()
        self.last_message: dict[str, object] | None = None

    def connect(self) -> None:
        port = detect_esp32_port() if self.requested_port.upper() == "AUTO" else self.requested_port
        if not port:
            raise ConnectionError("No ESP32 serial port was found.")
        if self.connection is not None and self.connection.is_open:
            return
        try:
            self.connection = serial.Serial(
                port=port,
                baudrate=self.baud,
                timeout=0.05,
                write_timeout=0.5,
            )
        except (serial.SerialException, OSError) as exc:
            self.status = HardwareStatus(last_error=str(exc))
            raise
        self.status = HardwareStatus(
            connected=True,
            port=port,
            last_heartbeat_s=time.monotonic(),
        )
        self.last_message = None

    def disconnect(self, *, clear_error: bool = False) -> None:
        if self.connection is not None:
            try:
                if self.connection.is_open:
                    self.connection.close()
            finally:
                self.connection = None
        self.status.connected = False
        if clear_error:
            self.status.last_error = ""

    def write_command(self, command: str) -> str:
        if not self.status.connected or self.connection is None or not self.connection.is_open:
            raise ConnectionError("ESP32 is not connected.")
        if command not in ("START", "STOP") and not command.startswith("PWM="):
            raise ValueError("Unsupported ESP32 motor command.")
        if command.startswith("PWM="):
            try:
                pwm = int(command.split("=", 1)[1])
            except (TypeError, ValueError) as exc:
                raise ValueError("PWM value must be an integer.") from exc
            if not 0 <= pwm <= 255:
                raise ValueError("PWM value must be between 0 and 255.")
        self.connection.reset_input_buffer()
        self.connection.write((command + "\n").encode("ascii"))
        deadline = time.monotonic() + 0.8
        while time.monotonic() < deadline:
            line = self.connection.readline().decode("ascii", errors="replace").strip()
            if line:
                if line.startswith("ACK,"):
                    return line
                if line.startswith("ERROR,"):
                    raise RuntimeError(line)
        raise TimeoutError("ESP32 did not acknowledge the motor command.")

    def read_available(self) -> dict[str, object] | None:
        if not self.status.connected or self.connection is None or not self.connection.is_open:
            return None
        latest_row = None
        try:
            while True:
                raw = self.connection.readline()
                if not raw:
                    break
                line = raw.decode("ascii", errors="replace").strip()
                if not line:
                    continue
                if line == "ESP32_CONVEYOR_READY":
                    self.status.last_heartbeat_s = time.monotonic()
                    continue
                if line.startswith("ERROR,"):
                    self.status.last_error = line
                    continue
                if line.startswith("DATA,"):
                    parsed = parse_data_line(line)
                    if parsed is not None:
                        self.last_message = parsed
                        self.status.last_heartbeat_s = time.monotonic()
                        self.status.last_error = ""
                        latest_row = parsed
        except (serial.SerialException, OSError) as exc:
            self.status.last_error = str(exc)
            self.disconnect()
        return latest_row

    def heartbeat_expired(self) -> bool:
        if not self.status.connected:
            return False
        return time.monotonic() - self.status.last_heartbeat_s >= HEARTBEAT_TIMEOUT_SECONDS

    @property
    def telemetry_state(self) -> str:
        if not self.status.connected:
            return "DISCONNECTED"
        if self.heartbeat_expired():
            return "HEARTBEAT LOST"
        if self.last_message is None:
            return "WAITING FOR DATA"
        return "ONLINE"


def parse_data_line(line: str) -> dict[str, object] | None:
    """Parse and validate the exact ESP32 DATA CSV contract."""
    fields = [field.strip() for field in line.split(",")]
    if len(fields) != 11 or fields[0] != "DATA":
        return None
    try:
        millis_s = int(fields[1]) / 1000.0
        ir1 = int(fields[2])
        ir2 = int(fields[3])
        entry_count = int(fields[4])
        exit_count = int(fields[5])
        rpm = float(fields[6])
        temperature_c = float(fields[7])
        voltage_v = float(fields[8])
        current_a = float(fields[9]) / 1000.0
        motor_pwm = int(fields[10])
    except (TypeError, ValueError):
        return None
    if ir1 not in (0, 1) or ir2 not in (0, 1):
        return None
    if entry_count < 0 or exit_count < 0 or motor_pwm < 0 or motor_pwm > 255:
        return None
    numeric = (millis_s, rpm, temperature_c, voltage_v, current_a)
    if not all(math.isfinite(value) for value in numeric):
        return None
    if (
        millis_s < 0
        or rpm < 0
        or temperature_c < -40
        or temperature_c > 200
        or voltage_v < 0
        or current_a < 0
    ):
        return None

    speed_pct = motor_pwm / 255.0 * 100.0
    return {
        "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "source": "hardware",
        "elapsed_s": round(millis_s, 3),
        "speed_pct": round(speed_pct, 1),
        "actual_speed_pct": None,
        "target_speed_pct": round(speed_pct, 1),
        "rpm": round(rpm, 1),
        "current_a": round(current_a, 3),
        "voltage_v": round(voltage_v, 2),
        "power_w": round(voltage_v * current_a, 2),
        "energy_wh": None,
        "temperature_c": round(temperature_c, 1),
        "vibration_mm_s": None,
        "belt_slip_pct": None,
        "health_score": None,
        "load_pct": None,
        "object_detected": bool(ir1 or ir2),
        "object_count": entry_count,
        "exit_count": exit_count,
        "objects_per_min_est": None,
        "overload": None,
        "fault_injection": "Not reported by firmware",
        "fault_status": "UNAVAILABLE",
        "ir1": ir1,
        "ir2": ir2,
        "motor_pwm": motor_pwm,
    }
