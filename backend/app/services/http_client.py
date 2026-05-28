import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


class ExternalHttpClient:
    def __init__(self) -> None:
        self.timeout = httpx.Timeout(20.0)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.4, min=0.4, max=3))
    async def get_json(self, url: str, headers: dict | None = None, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=0.4, min=0.4, max=2))
    async def post_json(self, url: str, payload: dict, headers: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
