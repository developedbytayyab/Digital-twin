"""Software-only conveyor digital twin with transparent synthetic physics."""
from dataclasses import dataclass
from datetime import datetime
import random
import math

@dataclass
class MotorConfig:
    max_rpm: float = 180.0
    nominal_voltage_v: float = 24.0
    normal_current_a: float = 0.55
    current_limit_a: float = 2.0
    warning_temp_c: float = 65.0
    shutdown_temp_c: float = 80.0
    ambient_temp_c: float = 25.0

class ConveyorSimulator:
    FAULTS = ["None", "High current", "Overheating", "Motor stall",
              "Temperature sensor fault", "Belt slip", "Bearing wear"]

    def __init__(self, seed=7):
        self.config = MotorConfig()
        self.rng = random.Random(seed)
        self.seed = seed
        self.elapsed_s = 0.0
        self.speed_pct = 45.0
        self.target_speed_pct = 45.0
        self.load_pct = 35.0
        self.temperature_c = 38.0
        self.object_count = 0
        self.fault_injection = "None"
        self.energy_wh = 0.0
        self.history = []

    def set_target_speed(self, speed):
        self.target_speed_pct = max(0.0, min(100.0, float(speed)))

    def set_load(self, load):
        self.load_pct = max(0.0, min(100.0, float(load)))

    def set_fault(self, fault):
        self.fault_injection = fault if fault in self.FAULTS else "None"

    def reset(self):
        self.__init__(seed=self.seed)

    def step(self, dt=1.0):
        try:
            dt = float(dt)
        except (TypeError, ValueError) as exc:
            raise ValueError("Simulation time step must be a finite number.") from exc
        if not math.isfinite(dt):
            raise ValueError("Simulation time step must be a finite number.")
        dt = max(0.05, min(dt, 5.0))
        self.elapsed_s += dt
        self.speed_pct += (self.target_speed_pct - self.speed_pct) * min(1.0, 0.25 * dt)
        fault = self.fault_injection
        effective_speed = 0.0 if fault == "Motor stall" else self.speed_pct
        belt_slip_pct = 0.0
        if fault == "Belt slip":
            belt_slip_pct = min(35.0, 18.0 + self.rng.random() * 5.0)
        actual_speed = effective_speed * (1.0 - belt_slip_pct / 100.0)
        rpm = (
            0.0
            if effective_speed <= 0
            else self.config.max_rpm * actual_speed / 100.0 + self.rng.gauss(0, 1.4)
        )
        current = 0.25 + 0.006 * effective_speed + 0.009 * self.load_pct + self.rng.gauss(0, 0.035)
        vibration = max(0.1, 0.7 + 0.012 * self.load_pct + 0.006 * effective_speed + self.rng.gauss(0, 0.12))
        if fault == "High current": current += 1.0
        if fault == "Motor stall": current += 1.25
        if fault == "Bearing wear":
            vibration += 3.0 + self.rng.random() * 0.8
            current += 0.25
        if fault == "Overheating": self.temperature_c += 0.8 * dt
        heat = max(0, current) * (0.012 * effective_speed + 0.08) - 0.025 * (self.temperature_c - self.config.ambient_temp_c)
        self.temperature_c += heat * dt
        self.temperature_c = max(self.config.ambient_temp_c, self.temperature_c)
        temperature_reading = self.temperature_c + (35 if fault == "Temperature sensor fault" else self.rng.gauss(0, 0.35))
        object_detected = self.rng.random() < (max(0, actual_speed) / 100) * (self.load_pct / 100) * 0.55
        if object_detected:
            self.object_count += 1
        current = max(0.0, current)
        power_w = self.config.nominal_voltage_v * current
        self.energy_wh += power_w * dt / 3600.0
        health_score = max(0, min(100, 100 - max(0, current / self.config.current_limit_a - 0.5) * 35
                                  - max(0, temperature_reading - 45) * 0.45
                                  - max(0, vibration - 1.5) * 8 - belt_slip_pct * 0.7))
        row = {
            "timestamp": datetime.now().astimezone().isoformat(timespec="microseconds"),
            "elapsed_s": round(self.elapsed_s, 1),
            "speed_pct": round(self.speed_pct, 1),
            "actual_speed_pct": round(actual_speed, 1),
            "target_speed_pct": round(self.target_speed_pct, 1),
            "rpm": round(max(0, rpm), 1),
            "current_a": round(current, 2),
            "voltage_v": self.config.nominal_voltage_v,
            "power_w": round(power_w, 2),
            "energy_wh": round(self.energy_wh, 4),
            "temperature_c": round(temperature_reading, 1),
            "vibration_mm_s": round(vibration, 2),
            "belt_slip_pct": round(belt_slip_pct, 1),
            "health_score": round(health_score, 1),
            "load_pct": round(self.load_pct, 1),
            "object_detected": bool(object_detected),
            "object_count": self.object_count,
            "objects_per_min_est": round(self.object_count / max(self.elapsed_s, 1) * 60, 1),
            "overload": current >= self.config.current_limit_a,
            "fault_injection": fault,
            "fault_status": "FAULT" if fault != "None" else "NORMAL",
        }
        self.history.append(row)
        if len(self.history) > 300:
            del self.history[:-300]
        return row
