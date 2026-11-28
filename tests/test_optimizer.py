import pytest

from optimizer import recommend_speed


def test_low_load_increases_speed_modestly():
    result = recommend_speed(50, 0.5, 35, 20)
    assert result["action"] == "INCREASE"
    assert 50 < result["recommended_speed"] <= 85


def test_normal_load_maintains_speed():
    result = recommend_speed(50, 0.8, 50, 50)
    assert result["action"] == "MAINTAIN"
    assert result["recommended_speed"] == 50


def test_high_load_reduces_speed():
    result = recommend_speed(60, 1.0, 50, 90)
    assert result["action"] == "REDUCE"
    assert result["recommended_speed"] < 60


def test_high_current_reduces_speed():
    result = recommend_speed(60, 1.9, 50, 50)
    assert result["action"] == "REDUCE"
    assert result["recommended_speed"] == 45


def test_high_temperature_reduces_speed():
    result = recommend_speed(60, 1.0, 66, 50)
    assert result["action"] == "REDUCE"


def test_shutdown_temperature_stops():
    result = recommend_speed(60, 1.0, 80, 50)
    assert result["action"] == "STOP"
    assert result["recommended_speed"] == 0


def test_motor_fault_stops():
    result = recommend_speed(60, 1.0, 50, 50, fault_status="FAULT")
    assert result["action"] == "STOP"
    assert result["recommended_speed"] == 0


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "bad"])
def test_invalid_values_are_rejected(value):
    with pytest.raises(ValueError):
        recommend_speed(value, 1.0, 50, 50)
