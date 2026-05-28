from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import joblib
except Exception:  # pragma: no cover - handled as runtime fallback
    joblib = None

try:
    import pandas as pd
except Exception:  # pragma: no cover - handled as runtime fallback
    pd = None


ARTIFACT_PATH = Path(__file__).resolve().parent / "artifacts" / "pricing_ensemble.joblib"


@dataclass
class PricingPrediction:
    fair_rate_usd: float
    confidence: float
    model_version: str
    feature_drivers: list[str]
    fallback_reason: str | None = None


class MLPricingService:
    def __init__(self, artifact_path: Path = ARTIFACT_PATH) -> None:
        self.artifact_path = artifact_path
        self.artifact: dict[str, Any] | None = None
        self.load_error: str | None = None
        self._load()

    @property
    def available(self) -> bool:
        return self.artifact is not None

    @property
    def model_version(self) -> str | None:
        if not self.artifact:
            return None
        return str(self.artifact.get("model_version", "unknown"))

    def _load(self) -> None:
        if not self.artifact_path.exists():
            self.load_error = f"Missing model artifact: {self.artifact_path.name}"
            return
        if joblib is None or pd is None:
            missing = "joblib" if joblib is None else "pandas"
            self.load_error = f"{missing} is not installed"
            return
        try:
            self.artifact = joblib.load(self.artifact_path)
            self.load_error = None
        except Exception as exc:
            self.artifact = None
            self.load_error = f"Could not load model artifact: {exc}"

    def predict(self, country: str, project_type: str, experience_years: float, expected_rate_usd: float) -> PricingPrediction | None:
        if not self.artifact:
            return None
        record = {
            "country": country,
            "project_text": project_type,
            "experience_years": float(experience_years),
            "expected_rate_usd": float(expected_rate_usd),
        }
        try:
            frame = pd.DataFrame([record])
            preprocessor = self.artifact.get("preprocessor")
            if preprocessor is not None:
                model_input = preprocessor.transform(frame)
            else:
                model_input = frame
            price_models = self.artifact.get("price_models")
            price_model = self.artifact.get("price_model")
            status_model = self.artifact.get("status_model")
            if price_models:
                fair_rate_usd = max(3.0, float(sum(float(model.predict(model_input)[0]) for model in price_models) / len(price_models)))
            elif price_model is not None:
                fair_rate_usd = max(3.0, float(price_model.predict(model_input)[0]))
            else:
                raise ValueError("artifact does not contain price_models")
            confidence = float(self.artifact.get("metrics", {}).get("confidence", 0.78))
            drivers = self._drivers(record, fair_rate_usd)
            if status_model is not None:
                status_model.predict(model_input)
            return PricingPrediction(
                fair_rate_usd=fair_rate_usd,
                confidence=max(0.35, min(0.95, confidence)),
                model_version=str(self.artifact.get("model_version", "pricing-ensemble-v1")),
                feature_drivers=drivers,
            )
        except Exception as exc:
            return PricingPrediction(
                fair_rate_usd=0,
                confidence=0,
                model_version=self.model_version or "unavailable",
                feature_drivers=[],
                fallback_reason=f"ML inference failed: {exc}",
            )

    def _drivers(self, record: dict[str, Any], fair_rate_usd: float) -> list[str]:
        drivers = [
            f"Experience signal: {record['experience_years']:.1f} years",
            f"Market location: {record['country']}",
            f"Role/skills text: {record['project_text']}",
        ]
        if fair_rate_usd >= 70:
            drivers.append("Model detected premium pricing pattern")
        elif fair_rate_usd <= 25:
            drivers.append("Model detected lower-cost market pattern")
        else:
            drivers.append("Model detected mid-market pricing pattern")
        return drivers


pricing_ml_service = MLPricingService()
