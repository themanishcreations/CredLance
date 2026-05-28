from app.core.config import get_settings
from app.schemas.analysis import PortfolioResult
from app.services.http_client import ExternalHttpClient


class PortfolioAgent:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.http = ExternalHttpClient()

    async def analyze(self, url: str) -> PortfolioResult:
        metadata = {}
        screenshots: list[str] = []
        try:
            metadata = await self.http.get_json("https://api.microlink.io", params={"url": url})
            metadata = metadata.get("data", metadata)
        except Exception:
            metadata = {"title": url, "description": "Metadata unavailable"}
        if self.settings.screenshotone_api_key:
            screenshots.append(f"https://api.screenshotone.com/take?access_key={self.settings.screenshotone_api_key}&url={url}&viewport_width=1440&viewport_height=1100&format=png")
        title = f"{metadata.get('title', '')} {metadata.get('description', '')}".lower()
        ux = 72 + (8 if "case study" in title else 0) + (6 if "design" in title else 0)
        commercial = 70 + (8 if "client" in title or "brand" in title else 0)
        creativity = 68 + (10 if "behance" in url or "dribbble" in url else 0)
        return PortfolioResult(
            url=url,
            creativity_score=min(100, creativity),
            commercial_readiness_score=min(100, commercial),
            ux_quality_score=min(100, ux),
            metadata=metadata,
            screenshots=screenshots,
            insights=[
                "Metadata and screenshot capture prepared for visual review.",
                "Portfolio language suggests commercial positioning." if commercial > 72 else "Commercial proof should be validated with project outcomes.",
            ],
            confidence=0.66,
            reasoning_summary="Used Microlink metadata, portfolio source type, and copy signals. CLIP/HuggingFace can be enabled once screenshots are available.",
        )
