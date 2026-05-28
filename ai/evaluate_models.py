from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "processed" / "pricing_training.csv"
MODEL_PATH = ROOT.parent / "backend" / "app" / "ml" / "artifacts" / "pricing_ensemble.joblib"


def main() -> None:
    if not MODEL_PATH.exists():
        raise SystemExit("Missing model artifact. Run python ai/train_pricing_ensemble.py first.")
    if not DATA_PATH.exists():
        raise SystemExit("Missing processed data. Run python ai/train_pricing_ensemble.py first.")
    artifact = joblib.load(MODEL_PATH)
    data = pd.read_csv(DATA_PATH)
    features = data[["country", "project_text", "experience_years", "expected_rate_usd"]]
    target = data["hourly_rate_usd"]
    model_input = artifact["preprocessor"].transform(features)
    price_models = artifact.get("price_models") or [artifact["price_model"]]
    predictions = sum(model.predict(model_input) for model in price_models) / len(price_models)
    metrics = {
        "rows": int(len(data)),
        "mae": float(mean_absolute_error(target, predictions)),
        "r2": float(r2_score(target, predictions)),
        "model_version": artifact.get("model_version"),
    }
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
