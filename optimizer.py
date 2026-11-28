"""Transparent rule-based conveyor speed recommendation."""
import math

def recommend_speed(speed_pct, current_a, temperature_c, load_pct,
                    current_limit_a=2.0, warning_temp_c=65.0,
                    shutdown_temp_c=80.0, fault_status="NORMAL"):
    try:
        speed_pct = float(speed_pct)
        current_a = float(current_a)
        temperature_c = float(temperature_c)
        load_pct = float(load_pct)
        current_limit_a = float(current_limit_a)
        warning_temp_c = float(warning_temp_c)
        shutdown_temp_c = float(shutdown_temp_c)
    except (TypeError, ValueError) as exc:
        raise ValueError("Optimizer inputs must be numeric.") from exc

    numeric_values = (
        speed_pct, current_a, temperature_c, load_pct,
        current_limit_a, warning_temp_c, shutdown_temp_c,
    )
    if not all(math.isfinite(value) for value in numeric_values):
        raise ValueError("Optimizer inputs must be finite numbers.")
    if current_limit_a <= 0 or shutdown_temp_c <= 0 or warning_temp_c <= 0:
        raise ValueError("Configured operating limits must be positive.")
    if warning_temp_c >= shutdown_temp_c:
        raise ValueError("Temperature warning limit must be below the shutdown limit.")

    speed_pct = max(0.0, min(100.0, speed_pct))
    load_pct = max(0.0, min(100.0, load_pct))

    if fault_status not in ("NORMAL", "None", None) or temperature_c >= shutdown_temp_c:
        return {"recommended_speed": 0.0, "action": "STOP", "reason": "Fault or shutdown temperature detected."}
    if current_a >= current_limit_a * 0.9 or temperature_c >= warning_temp_c:
        new_speed = max(15.0, speed_pct - 15.0)
        return {"recommended_speed": round(new_speed, 1), "action": "REDUCE", "reason": "Reduce stress because current or temperature is high."}
    if load_pct > 80:
        new_speed = max(20.0, speed_pct - 8.0)
        return {"recommended_speed": round(new_speed, 1), "action": "REDUCE", "reason": "High load detected; reduce speed to maintain operating margin."}
    if load_pct < 35 and current_a < current_limit_a * 0.55 and temperature_c < warning_temp_c - 10:
        new_speed = min(85.0, speed_pct + 5.0)
        return {"recommended_speed": round(new_speed, 1), "action": "INCREASE", "reason": "Operating margin appears available for a modest throughput increase."}
    return {"recommended_speed": round(float(speed_pct), 1), "action": "MAINTAIN", "reason": "Current conditions do not justify a speed change."}
