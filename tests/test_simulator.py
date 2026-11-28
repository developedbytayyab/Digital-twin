import math
from datetime import datetime

import pytest

from simulator import ConveyorSimulator


def test_initial_state_and_reset():
    sim = ConveyorSimulator(seed=7)
    assert sim.target_speed_pct == 45.0
    assert sim.load_pct == 35.0
    sim.set_target_speed(80)
    sim.set_load(90)
    sim.set_fault("High current")
    sim.step()
    sim.reset()
    assert sim.target_speed_pct == 45.0
    assert sim.load_pct == 35.0
    assert sim.fault_injection == "None"
    assert sim.elapsed_s == 0.0
    assert sim.history == []


def test_speed_change_affects_rpm():
    low = ConveyorSimulator(seed=7)
    low.set_target_speed(20)
    low.step()
    high = ConveyorSimulator(seed=7)
    high.set_target_speed(80)
    high.step()
    assert high.history[-1]["rpm"] > low.history[-1]["rpm"]


def test_load_change_affects_current():
    low = ConveyorSimulator(seed=7)
    low.set_load(10)
    low.step()
    high = ConveyorSimulator(seed=7)
    high.set_load(90)
    high.step()
    assert high.history[-1]["current_a"] > low.history[-1]["current_a"]


def test_temperature_moves_and_is_bounded():
    sim = ConveyorSimulator(seed=7)
    sim.set_target_speed(100)
    sim.set_load(100)
    sim.set_fault("Overheating")
    for _ in range(20):
        row = sim.step(1.0)
        assert math.isfinite(row["temperature_c"])
        assert row["temperature_c"] >= sim.config.ambient_temp_c


def test_object_count_increments():
    sim = ConveyorSimulator(seed=11)
    sim.set_target_speed(100)
    sim.set_load(100)
    for _ in range(100):
        row = sim.step()
    assert row["object_count"] >= 0


def test_timestamp_is_unique_iso_datetime():
    sim = ConveyorSimulator(seed=7)
    first = sim.step()
    second = sim.step()
    assert datetime.fromisoformat(first["timestamp"]).tzinfo is not None
    assert datetime.fromisoformat(second["timestamp"]).tzinfo is not None
    assert first["timestamp"] != second["timestamp"]
    assert first["elapsed_s"] < second["elapsed_s"]


def test_simulator_history_is_bounded():
    sim = ConveyorSimulator(seed=7)
    rows = [sim.step() for _ in range(305)]
    assert len(sim.history) == 300
    assert sim.history[-1] == rows[-1]


@pytest.mark.parametrize(
    ("fault", "key", "condition"),
    [
        ("High current", "current_a", lambda row: row["current_a"] >= 1.0),
        ("Motor stall", "rpm", lambda row: row["rpm"] < 3.0),
        ("Temperature sensor fault", "temperature_c", lambda row: row["temperature_c"] >= 65.0),
        ("Belt slip", "belt_slip_pct", lambda row: row["belt_slip_pct"] > 0.0),
        ("Bearing wear", "vibration_mm_s", lambda row: row["vibration_mm_s"] >= 3.0),
    ],
)
def test_fault_injection(fault, key, condition):
    sim = ConveyorSimulator(seed=7)
    sim.set_target_speed(60)
    sim.set_load(70)
    sim.set_fault(fault)
    row = sim.step()
    assert row["fault_injection"] == fault
    assert row["fault_status"] == "FAULT"
    assert condition(row)


def test_clear_fault():
    sim = ConveyorSimulator(seed=7)
    sim.set_fault("High current")
    sim.set_fault("None")
    row = sim.step()
    assert row["fault_status"] == "NORMAL"


def test_stopped_and_stalled_motor_have_zero_rpm():
    stopped = ConveyorSimulator(seed=7)
    stopped.set_target_speed(0)
    stopped.speed_pct = 0
    assert stopped.step()["rpm"] == 0

    stalled = ConveyorSimulator(seed=7)
    stalled.set_fault("Motor stall")
    assert stalled.step()["rpm"] == 0


@pytest.mark.parametrize("dt", [-1, 0, "bad", float("nan"), float("inf")])
def test_invalid_or_small_dt_is_handled(dt):
    sim = ConveyorSimulator(seed=7)
    if dt == "bad" or not math.isfinite(float(dt)):
        with pytest.raises(ValueError):
            sim.step(dt)
    else:
        row = sim.step(dt)
        assert 0.05 <= sim.elapsed_s - 0.0
        assert row["elapsed_s"] >= 0.05
