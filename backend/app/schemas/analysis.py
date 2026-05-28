from pydantic import BaseModel, Field, HttpUrl


class AgentResult(BaseModel):
    confidence: float = Field(ge=0, le=1)
    reasoning_summary: str


class ResumeResult(AgentResult):
    candidate_name: str
    skills: list[str]
    years_experience: float
    companies: list[str]
    certifications: list[str]
    tools: list[str]
    education: list[str]
    job_titles: list[str]
    seniority_estimate: str
    experience_score: int
    ai_skill_summary: str


class GithubRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)


class GithubResult(AgentResult):
    username: str
    github_score: int
    engineering_maturity_score: int
    real_contribution_score: int
    languages: dict[str, float]
    repositories: list[dict]
    insights: list[str]


class PortfolioRequest(BaseModel):
    url: HttpUrl


class PortfolioResult(AgentResult):
    url: str
    creativity_score: int
    commercial_readiness_score: int
    ux_quality_score: int
    metadata: dict
    screenshots: list[str]
    insights: list[str]


class PricingRequest(BaseModel):
    expected_rate: float = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)
    country: str
    project_type: str
    experience_years: float = Field(ge=0)


class PricingResult(AgentResult):
    expected_rate: float
    currency: str
    fair_min: float
    fair_max: float
    status: str
    recommendation: str
    converted: dict[str, str]
    prediction_source: str
    model_version: str | None = None
    feature_drivers: list[str] = []
    fallback_reason: str | None = None


class CommunicationRequest(BaseModel):
    text: str = Field(min_length=20)


class CommunicationResult(AgentResult):
    professionalism_score: int
    clarity_score: int
    communication_maturity: str
    feedback: list[str]


class InterviewRequest(BaseModel):
    role: str
    skills: list[str] = []
    github_insights: list[str] = []
    portfolio_insights: list[str] = []


class InterviewResult(AgentResult):
    questions: list[dict[str, str]]


class ReportRequest(BaseModel):
    resume: ResumeResult | None = None
    github: GithubResult | None = None
    portfolio: PortfolioResult | None = None
    pricing: PricingResult | None = None
    communication: CommunicationResult | None = None


class ReportResult(BaseModel):
    overall_credibility_score: int
    pricing_fairness: str
    technical_depth: int
    risk_level: str
    recommendation: str
    ai_insights: list[str]
    risk_score: int
    trust_score: int
    authenticity_probability: float


class StoredReport(BaseModel):
    id: int
    freelancer_id: int | None = None
    name: str
    role: str
    score: int
    risk: str
    recommendation: str
    notes: str | None = None
    created_at: str
