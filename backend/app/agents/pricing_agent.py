from babel.numbers import format_currency
from app.core.config import get_settings
from app.ml.pricing_service import pricing_ml_service
from app.schemas.analysis import PricingRequest, PricingResult
from app.services.http_client import ExternalHttpClient


BASE_RATES_USD = {
    "web": 45,
    "mobile": 52,
    "ai": 75,
    "design": 38,
    "data": 62,
    "devops": 70,
}

COUNTRY_MULTIPLIER = {
    "united states": 1.35,
    "canada": 1.15,
    "united kingdom": 1.18,
    "india": 0.58,
    "uae": 1.05,
    "singapore": 1.12,
    "australia": 1.2,
}

CURRENCIES = ["USD", "INR", "EUR", "GBP", "AED", "CAD", "AUD", "SGD", "JPY"]
FALLBACK_RATES = {"USD": 1, "INR": 83.2, "EUR": 0.92, "GBP": 0.79, "AED": 3.67, "CAD": 1.36, "AUD": 1.52, "SGD": 1.34, "JPY": 155.0}


class PricingAgent:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.http = ExternalHttpClient()

    async def analyze(self, payload: PricingRequest) -> PricingResult:
        rates = await self._rates("USD")
        expected_usd = self._to_usd(payload.expected_rate, payload.currency, rates)
        heuristic_usd = self._heuristic_rate_usd(payload)
        prediction = pricing_ml_service.predict(
            country=payload.country,
            project_type=payload.project_type,
            experience_years=payload.experience_years,
            expected_rate_usd=expected_usd,
        )
        fallback_reason = pricing_ml_service.load_error
        prediction_source = "heuristic_fallback"
        model_version = pricing_ml_service.model_version
        feature_drivers = [
            f"Heuristic project category: {self._project_key(payload.project_type)}",
            f"Country multiplier: {COUNTRY_MULTIPLIER.get(payload.country.lower(), 0.9):.2f}",
            f"Experience multiplier: {1 + min(payload.experience_years, 10) * 0.065:.2f}",
        ]
        fair_usd = heuristic_usd
        confidence = 0.68
        if prediction and prediction.fallback_reason is None and prediction.fair_rate_usd > 0:
            fair_usd = (prediction.fair_rate_usd * 0.72) + (heuristic_usd * 0.28)
            prediction_source = "ml_ensemble"
            model_version = prediction.model_version
            feature_drivers = prediction.feature_drivers
            fallback_reason = None
            confidence = prediction.confidence
        elif prediction and prediction.fallback_reason:
            fallback_reason = prediction.fallback_reason
        fair_min = self._convert(fair_usd * 0.82, payload.currency, rates)
        fair_max = self._convert(fair_usd * 1.22, payload.currency, rates)
        if payload.expected_rate < fair_min:
            status = "Underpriced"
        elif payload.expected_rate > fair_max:
            status = "Overpriced"
        else:
            status = "Fairly Priced"
        converted = {
            code: format_currency(self._convert(fair_usd, code, rates), code, locale="en_US")
            for code in CURRENCIES
        }
        return PricingResult(
            expected_rate=payload.expected_rate,
            currency=payload.currency.upper(),
            fair_min=round(fair_min, 2),
            fair_max=round(fair_max, 2),
            status=status,
            recommendation=f"Target a negotiation band of {payload.currency.upper()} {fair_min:.2f}-{fair_max:.2f} for this market and project type.",
            converted=converted,
            confidence=confidence,
            reasoning_summary="Used ML ensemble pricing when available, with live/fallback currency conversion and heuristic stabilization.",
            prediction_source=prediction_source,
            model_version=model_version,
            feature_drivers=feature_drivers,
            fallback_reason=fallback_reason,
        )

    async def _rates(self, base: str) -> dict:
        try:
            data = await self.http.get_json(f"{self.settings.exchangerate_base_url}/latest", params={"base": base, "symbols": ",".join(CURRENCIES)})
            rates = data.get("rates", {})
            if not isinstance(rates, dict) or "INR" not in rates or "JPY" not in rates:
                return FALLBACK_RATES
            return {**FALLBACK_RATES, **rates}
        except Exception:
            return FALLBACK_RATES

    def _convert(self, usd: float, currency: str, rates: dict) -> float:
        return usd * float(rates.get(currency.upper(), 1))

    def _to_usd(self, amount: float, currency: str, rates: dict) -> float:
        rate = float(rates.get(currency.upper(), 1))
        return amount / rate if rate else amount

    def _project_key(self, project_type: str) -> str:
        return next((key for key in BASE_RATES_USD if key in project_type.lower()), "web")

    def _heuristic_rate_usd(self, payload: PricingRequest) -> float:
        project_key = self._project_key(payload.project_type)
        base = BASE_RATES_USD[project_key]
        seniority_multiplier = 1 + min(payload.experience_years, 10) * 0.065
        country_multiplier = COUNTRY_MULTIPLIER.get(payload.country.lower(), 0.9)
        return base * seniority_multiplier * country_multiplier
