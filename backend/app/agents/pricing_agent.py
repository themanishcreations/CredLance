from babel.numbers import format_currency
from app.core.config import get_settings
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
        project_key = next((key for key in BASE_RATES_USD if key in payload.project_type.lower()), "web")
        base = BASE_RATES_USD[project_key]
        seniority_multiplier = 1 + min(payload.experience_years, 10) * 0.065
        country_multiplier = COUNTRY_MULTIPLIER.get(payload.country.lower(), 0.9)
        fair_usd = base * seniority_multiplier * country_multiplier
        rates = await self._rates("USD")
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
            confidence=0.76,
            reasoning_summary="Applied market heuristics by project type, experience, country, and live/fallback currency conversion.",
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
