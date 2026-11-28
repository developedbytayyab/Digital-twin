"""Isolation Forest anomaly detector trained on synthetic normal readings."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import math
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "isolation_forest.joblib"
FEATURES = ["speed_pct", "rpm", "current_a", "temperature_c", "load_pct", "vibration_mm_s", "belt_slip_pct"]

def generate_normal_training_data(n_samples=3000, random_state=42):
    rng = np.random.default_rng(random_state)
    speed = rng.uniform(20, 85, n_samples)
    load = rng.uniform(5, 75, n_samples)
    rpm = speed * 1.8 + rng.normal(0, 3, n_samples)
    current = 0.35 + 0.008 * speed + 0.009 * load + rng.normal(0, 0.08, n_samples)
    temp = 25 + 0.16 * current * speed + 0.05 * load + rng.normal(0, 1.5, n_samples)
    vibration = 0.7 + 0.012 * load + 0.006 * speed + rng.normal(0, 0.12, n_samples)
    belt_slip = np.clip(rng.normal(0.5, 0.45, n_samples), 0, 2.0)
    return pd.DataFrame({
        "speed_pct": speed, "rpm": np.clip(rpm, 0, None),
        "current_a": np.clip(current, 0, None),
        "temperature_c": np.clip(temp, 20, None), "load_pct": load,
        "vibration_mm_s": np.clip(vibration, 0.1, None), "belt_slip_pct": belt_slip
    })[FEATURES]

def train_model(n_samples=3000, random_state=42):
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model = make_pipeline(
        StandardScaler(),
        IsolationForest(n_estimators=200, contamination=0.03, random_state=random_state)
    )
    model.fit(generate_normal_training_data(n_samples, random_state))
    joblib.dump(model, MODEL_PATH)
    return model

def load_model():
    if MODEL_PATH.exists():
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            pass
    return train_model()

def predict_anomaly(sensor_data, model=None):
    if model is None:
        model = load_model()
    if hasattr(sensor_data, "to_dict"):
        sensor_data = sensor_data.to_dict()
    missing = [k for k in FEATURES if k not in sensor_data]
    if missing:
        raise ValueError("Missing feature(s): " + ", ".join(missing))
    for key in FEATURES:
        try:
            sensor_data[key] = float(sensor_data[key])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Feature '{key}' must be numeric.") from exc
        if not math.isfinite(sensor_data[key]):
            raise ValueError("Sensor readings must be finite numbers.")
    values = pd.DataFrame([[float(sensor_data[k]) for k in FEATURES]], columns=FEATURES)
    if not np.isfinite(values.to_numpy()).all():
        raise ValueError("Sensor readings must be finite numbers.")
    pred = int(model.predict(values)[0])
    score = float(model.decision_function(values)[0])
    # Transparent demo guardrails complement ML for obvious engineered scenarios.
    # These thresholds are illustrative and must be calibrated before real use.
    rule_flags = []
    if float(sensor_data["vibration_mm_s"]) >= 3.0:
        rule_flags.append("HIGH_VIBRATION")
    if float(sensor_data["belt_slip_pct"]) >= 8.0:
        rule_flags.append("BELT_SLIP")
    if float(sensor_data["current_a"]) >= 2.0:
        rule_flags.append("HIGH_CURRENT")
    if float(sensor_data["temperature_c"]) >= 70.0:
        rule_flags.append("HIGH_TEMPERATURE")
    is_anomaly = pred == -1 or bool(rule_flags)
    return {"is_anomaly": is_anomaly, "decision_score": score,
            "label": "ANOMALY" if is_anomaly else "NORMAL",
            "ml_flag": pred == -1, "rule_flags": rule_flags}

if __name__ == "__main__":
    model = load_model()
    print("Model ready:", MODEL_PATH)
    print(predict_anomaly({"speed_pct": 50, "rpm": 90, "current_a": 0.9,
                           "temperature_c": 38, "load_pct": 35,
                           "vibration_mm_s": 1.5, "belt_slip_pct": 0.2}, model))
