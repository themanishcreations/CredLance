from app.schemas.analysis import ReportRequest, ReportResult


class RiskAgent:
    def synthesize(self, payload: ReportRequest) -> ReportResult:
        scores: list[int] = []
        insights: list[str] = []
        if payload.resume:
            scores.append(payload.resume.experience_score)
            insights.append(payload.resume.ai_skill_summary)
        if payload.github:
            scores.extend([payload.github.github_score, payload.github.engineering_maturity_score, payload.github.real_contribution_score])
            insights.extend(payload.github.insights)
        if payload.portfolio:
            scores.extend([payload.portfolio.creativity_score, payload.portfolio.commercial_readiness_score, payload.portfolio.ux_quality_score])
            insights.extend(payload.portfolio.insights)
        if payload.communication:
            scores.extend([payload.communication.professionalism_score, payload.communication.clarity_score])
            insights.extend(payload.communication.feedback)
        credibility = round(sum(scores) / max(1, len(scores)))
        pricing = payload.pricing.status if payload.pricing else "Not Analyzed"
        risk = max(0, min(100, 100 - credibility + (12 if pricing == "Overpriced" else 0)))
        trust = max(0, min(100, credibility - (8 if pricing == "Overpriced" else 0)))
        if risk >= 65:
            level, rec = "High", "Risky Hire"
        elif payload.resume and payload.resume.seniority_estimate == "Junior" and payload.pricing and payload.pricing.status == "Overpriced":
            level, rec = "Medium", "Junior Pretending Senior"
        elif pricing == "Overpriced":
            level, rec = "Medium", "Overpriced but Skilled"
        elif credibility >= 78:
            level, rec = "Low", "Strong Hire"
        else:
            level, rec = "Medium", "Fairly Priced"
        return ReportResult(
            overall_credibility_score=credibility,
            pricing_fairness=pricing,
            technical_depth=payload.github.engineering_maturity_score if payload.github else 0,
            risk_level=level,
            recommendation=rec,
            ai_insights=insights[:8],
            risk_score=risk,
            trust_score=trust,
            authenticity_probability=round(trust / 100, 2),
        )
