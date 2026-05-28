from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.agents import CommunicationAgent, GithubAgent, InterviewAgent, PortfolioAgent, PricingAgent, ResumeAgent, RiskAgent
from app.core.database import get_db
from app.models import Freelancer, PricingAnalysis, Report, ResumeAnalysis
from app.schemas.analysis import (
    CommunicationRequest,
    CommunicationResult,
    GithubRequest,
    GithubResult,
    InterviewRequest,
    InterviewResult,
    PortfolioRequest,
    PortfolioResult,
    PricingRequest,
    PricingResult,
    ReportRequest,
    ReportResult,
    ResumeResult,
    StoredReport,
)

router = APIRouter(prefix="/api/v1", tags=["analysis"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "credlance-api"}


@router.post("/resume/analyze", response_model=ResumeResult)
async def analyze_resume(
    file: UploadFile = File(...),
    candidate_name: str | None = Form(default=None),
    db: AsyncSession = Depends(get_db),
) -> ResumeResult:
    result = await ResumeAgent().analyze(file, candidate_name)
    freelancer = Freelancer(
        name=result.candidate_name,
        title=result.job_titles[0] if result.job_titles else result.seniority_estimate,
    )
    db.add(freelancer)
    await db.flush()
    db.add(
        ResumeAnalysis(
            freelancer_id=freelancer.id,
            file_name=file.filename or "resume",
            parsed_text=result.ai_skill_summary,
            skills=result.skills,
            companies=result.companies,
            certifications=result.certifications,
            education=result.education,
            job_titles=result.job_titles,
            years_experience=result.years_experience,
            seniority=result.seniority_estimate,
            experience_score=result.experience_score,
            summary=result.ai_skill_summary,
            confidence=result.confidence,
        )
    )
    db.add(
        Report(
            freelancer_id=freelancer.id,
            title=f"{result.candidate_name} credibility report",
            overall_credibility_score=result.experience_score,
            recommendation="Strong Hire" if result.experience_score >= 78 else "Fairly Priced" if result.experience_score >= 58 else "Risky Hire",
            payload={
                "role": result.job_titles[0] if result.job_titles else result.seniority_estimate,
                "risk": "Low" if result.experience_score >= 78 else "Medium" if result.experience_score >= 58 else "High",
                "resume": result.model_dump(),
            },
        )
    )
    await db.commit()
    return result


@router.post("/github/analyze", response_model=GithubResult)
async def analyze_github(payload: GithubRequest) -> GithubResult:
    return await GithubAgent().analyze(payload.username)


@router.post("/portfolio/analyze", response_model=PortfolioResult)
async def analyze_portfolio(payload: PortfolioRequest) -> PortfolioResult:
    return await PortfolioAgent().analyze(str(payload.url))


@router.post("/pricing/analyze", response_model=PricingResult)
async def analyze_pricing(payload: PricingRequest, db: AsyncSession = Depends(get_db)) -> PricingResult:
    result = await PricingAgent().analyze(payload)
    db.add(
        PricingAnalysis(
            expected_rate=payload.expected_rate,
            currency=payload.currency.upper(),
            country=payload.country,
            project_type=payload.project_type,
            experience_years=payload.experience_years,
            fair_min=result.fair_min,
            fair_max=result.fair_max,
            status=result.status,
            recommendation=result.recommendation,
            converted=result.converted,
            confidence=result.confidence,
        )
    )
    await db.commit()
    return result


@router.post("/communication/analyze", response_model=CommunicationResult)
async def analyze_communication(payload: CommunicationRequest) -> CommunicationResult:
    return await CommunicationAgent().analyze(payload)


@router.post("/interviews/generate", response_model=InterviewResult)
async def generate_interview(payload: InterviewRequest) -> InterviewResult:
    return await InterviewAgent().generate(payload)


@router.post("/reports/synthesize", response_model=ReportResult)
async def synthesize_report(payload: ReportRequest) -> ReportResult:
    return RiskAgent().synthesize(payload)


@router.get("/reports", response_model=list[StoredReport])
async def list_reports(db: AsyncSession = Depends(get_db)) -> list[StoredReport]:
    statement = (
        select(Report, Freelancer)
        .join(Freelancer, Report.freelancer_id == Freelancer.id, isouter=True)
        .order_by(Report.created_at.desc())
    )
    rows = (await db.execute(statement)).all()
    return [
        StoredReport(
            id=report.id,
            freelancer_id=report.freelancer_id,
            name=freelancer.name if freelancer else report.title,
            role=(report.payload or {}).get("role") or (freelancer.title if freelancer else "Freelancer"),
            score=report.overall_credibility_score,
            risk=(report.payload or {}).get("risk", "Medium"),
            recommendation=report.recommendation,
            notes=freelancer.notes if freelancer else None,
            created_at=report.created_at.isoformat(),
        )
        for report, freelancer in rows
    ]
