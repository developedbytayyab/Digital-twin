import math
from pathlib import Path

import pytest

from ml_detector import (
    FEATURES,
    MODEL_PATH,
    load_model,
    predict_anomaly,
    train_model,
)


NORMAL = {
    "speed_pct": 50,
    "rpm": 90,
    "current_a": 0.9,
    "temperature_c": 38,
    "load_pct": 35,
    "vibration_mm_s": 1.5,
    "belt_slip_pct": 0.2,
}


def test_feature_order_is_stable():
    assert FEATURES == [
        "speed_pct",
        "rpm",
        "current_a",
        "temperature_c",
        "load_pct",
        "vibration_mm_s",
        "belt_slip_pct",
    ]


def test_train_save_and_load_model(tmp_path, monkeypatch):
    monkeypatch.setattr("ml_detector.MODEL_DIR", tmp_path)
    monkeypatch.setattr("ml_detector.MODEL_PATH", tmp_path / "test_model.joblib")
    model = train_model(n_samples=300, random_state=7)
    assert (tmp_path / "test_model.joblib").exists()
    loaded = load_model()
    assert loaded is not None
    result = predict_anomaly(NORMAL, loaded)
    assert result["label"] in {"NORMAL", "ANOMALY"}
    assert math.isfinite(result["decision_score"])


def test_bundled_model_loads_or_can_be_trained():
    model = load_model()
    assert model is not None
    assert Path(MODEL_PATH).exists()
    result = predict_anomaly(NORMAL, model)
    assert set(result) == {"is_anomaly", "decision_score", "label", "ml_flag", "rule_flags"}


def test_rule_based_flags_are_distinct_from_ml_flag():
    abnormal = dict(NORMAL)
    abnormal.update({
        "current_a": 2.5,
        "temperature_c": 75,
        "vibration_mm_s": 4.0,
        "belt_slip_pct": 10.0,
    })
    result = predict_anomaly(abnormal, load_model())
    assert result["is_anomaly"] is True
    assert set(result["rule_flags"]) >= {
        "HIGH_VIBRATION",
        "BELT_SLIP",
        "HIGH_CURRENT",
        "HIGH_TEMPERATURE",
    }


def test_missing_feature_is_rejected():
    incomplete = dict(NORMAL)
    del incomplete["rpm"]
    with pytest.raises(ValueError, match="Missing feature"):
        predict_anomaly(incomplete, load_model())


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf"), "not-a-number"])
def test_invalid_feature_values_are_rejected(bad_value):
    invalid = dict(NORMAL)
    invalid["current_a"] = bad_value
    with pytest.raises(ValueError):
        predict_anomaly(invalid, load_model())
