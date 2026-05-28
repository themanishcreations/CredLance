from app.core.config import get_settings
from app.schemas.analysis import GithubResult
from app.services.http_client import ExternalHttpClient


class GithubAgent:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.http = ExternalHttpClient()

    async def analyze(self, username: str) -> GithubResult:
        headers = {"Accept": "application/vnd.github+json"}
        if self.settings.github_token:
            headers["Authorization"] = f"Bearer {self.settings.github_token}"
        try:
            repos = await self.http.get_json(f"https://api.github.com/users/{username}/repos", headers=headers, params={"sort": "updated", "per_page": 20})
        except Exception:
            return GithubResult(
                username=username,
                github_score=42,
                engineering_maturity_score=38,
                real_contribution_score=35,
                languages={},
                repositories=[],
                insights=[
                    "GitHub API could not be reached from this environment.",
                    "Add GITHUB_TOKEN or retry when network access is available.",
                    "Scores are conservative until live repository data is available.",
                ],
                confidence=0.28,
                reasoning_summary="Returned a conservative fallback because live GitHub data was unavailable.",
            )
        languages: dict[str, float] = {}
        normalized = []
        for repo in repos:
            lang = repo.get("language") or "Unknown"
            languages[lang] = languages.get(lang, 0) + 1
            normalized.append({
                "name": repo.get("name"),
                "stars": repo.get("stargazers_count", 0),
                "forks": repo.get("forks_count", 0),
                "language": lang,
                "updated_at": repo.get("updated_at"),
                "has_readme_signal": repo.get("description") is not None,
                "complexity": self._complexity(repo),
            })
        repo_count = len(normalized)
        stars = sum(r["stars"] for r in normalized)
        recent = sum(1 for r in normalized if (r["updated_at"] or "")[:4] >= "2025")
        github_score = min(100, repo_count * 4 + min(stars, 80) + recent * 4)
        maturity = min(100, int(sum(r["complexity"] for r in normalized) / max(repo_count, 1)))
        contribution = min(100, recent * 12 + repo_count * 3)
        insights = [
            f"{repo_count} public repositories analyzed.",
            f"{len(languages)} language families detected.",
            "Recent activity is visible." if recent else "Limited recent public activity detected.",
        ]
        return GithubResult(
            username=username,
            github_score=github_score,
            engineering_maturity_score=maturity,
            real_contribution_score=contribution,
            languages=languages,
            repositories=normalized,
            insights=insights,
            confidence=0.82,
            reasoning_summary="Scored repository volume, recency, README/description signal, language breadth, stars, and architecture hints from GitHub REST data.",
        )

    def _complexity(self, repo: dict) -> int:
        score = 35
        if repo.get("size", 0) > 1000:
            score += 20
        if repo.get("stargazers_count", 0) > 5:
            score += 15
        if repo.get("forks_count", 0) > 2:
            score += 10
        if repo.get("description"):
            score += 10
        return min(100, score)
