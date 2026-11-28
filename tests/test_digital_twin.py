from pathlib import Path

import digital_twin
from simulator import ConveyorSimulator


def test_component_passes_simulator_telemetry_and_motion(monkeypatch):
    captured = {}
    monkeypatch.setattr(digital_twin, "_CONVEYOR_COMPONENT", lambda **kwargs: captured.update(kwargs))
    row = ConveyorSimulator(seed=7).step()

    digital_twin.render_digital_twin(
        row,
        running=True,
        paused=False,
        theme="dark",
        key="test-twin",
        height=445,
    )

    assert captured["data"]["speed_pct"] == row["speed_pct"]
    assert captured["data"]["rpm"] == row["rpm"]
    assert captured["data"]["object_count"] == row["object_count"]
    assert captured["data"]["motion_enabled"] is True
    assert captured["data"]["theme"] == "dark"
    assert captured["key"] == "test-twin"
    assert captured["height"] == 445


def test_component_stops_motion_when_paused(monkeypatch):
    captured = {}
    monkeypatch.setattr(digital_twin, "_CONVEYOR_COMPONENT", lambda **kwargs: captured.update(kwargs))

    digital_twin.render_digital_twin(
        {"speed_pct": 70, "rpm": 120},
        running=False,
        paused=True,
        theme="light",
        key="paused-twin",
    )

    assert captured["data"]["motion_enabled"] is False
    assert captured["data"]["paused"] is True
    assert captured["data"]["theme"] == "light"


def test_threejs_scene_contains_orbit_and_state_driven_animation():
    source = Path(digital_twin.__file__).with_suffix(".js").read_text(encoding="utf-8")

    assert "OrbitControls" in source
    assert "new THREE.PerspectiveCamera" in source
    assert "telemetry.motion_enabled" in source
    assert 'valueOr(telemetry, "rpm"' in source
    assert 'valueOr(data, "belt_slip_pct"' in source
    assert 'fault === "Belt slip"' in source
    assert 'labels.actual_speed_pct.textContent = hardwareSource ? "PWM command" : "Belt speed"' in source
    assert 'valueOr(data, hardwareSource ? "exit_count" : "object_count", NaN)' in source
    assert "renderer.dispose()" in source
    assert "new ResizeObserver" in source
    assert "https://cdn.jsdelivr.net/npm/three@0.187.0" in source
