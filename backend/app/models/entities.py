from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    clerk_user_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(320), index=True)
    name: Mapped[str | None] = mapped_column(String(180))
    preferred_currency: Mapped[str] = mapped_column(String(3), default="USD")
    freelancers: Mapped[list["Freelancer"]] = relationship(back_populates="owner")


class Freelancer(Base, TimestampMixin):
    __tablename__ = "freelancers"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    email: Mapped[str | None] = mapped_column(String(320))
    country: Mapped[str | None] = mapped_column(String(80))
    title: Mapped[str | None] = mapped_column(String(160))
    notes: Mapped[str | None] = mapped_column(Text)
    bookmarked: Mapped[bool] = mapped_column(default=False)
    owner: Mapped[User | None] = relationship(back_populates="freelancers")


class ResumeAnalysis(Base, TimestampMixin):
    __tablename__ = "resume_analysis"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    file_name: Mapped[str] = mapped_column(String(255))
    parsed_text: Mapped[str] = mapped_column(Text)
    skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    companies: Mapped[list[str]] = mapped_column(JSON, default=list)
    certifications: Mapped[list[str]] = mapped_column(JSON, default=list)
    education: Mapped[list[str]] = mapped_column(JSON, default=list)
    job_titles: Mapped[list[str]] = mapped_column(JSON, default=list)
    years_experience: Mapped[float] = mapped_column(Float, default=0)
    seniority: Mapped[str] = mapped_column(String(80))
    experience_score: Mapped[int] = mapped_column(Integer)
    summary: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)


class GithubAnalysis(Base, TimestampMixin):
    __tablename__ = "github_analysis"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    username: Mapped[str] = mapped_column(String(120), index=True)
    github_score: Mapped[int] = mapped_column(Integer)
    engineering_maturity_score: Mapped[int] = mapped_column(Integer)
    real_contribution_score: Mapped[int] = mapped_column(Integer)
    languages: Mapped[dict] = mapped_column(JSON, default=dict)
    repositories: Mapped[list[dict]] = mapped_column(JSON, default=list)
    insights: Mapped[list[str]] = mapped_column(JSON, default=list)
    reasoning: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)


class PortfolioAnalysis(Base, TimestampMixin):
    __tablename__ = "portfolio_analysis"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    url: Mapped[str] = mapped_column(String(500))
    creativity_score: Mapped[int] = mapped_column(Integer)
    commercial_readiness_score: Mapped[int] = mapped_column(Integer)
    ux_quality_score: Mapped[int] = mapped_column(Integer)
    page_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    screenshots: Mapped[list[str]] = mapped_column(JSON, default=list)
    reasoning: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)


class PricingAnalysis(Base, TimestampMixin):
    __tablename__ = "pricing_analysis"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    expected_rate: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3))
    country: Mapped[str] = mapped_column(String(80))
    project_type: Mapped[str] = mapped_column(String(120))
    experience_years: Mapped[float] = mapped_column(Float)
    fair_min: Mapped[float] = mapped_column(Float)
    fair_max: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(80))
    recommendation: Mapped[str] = mapped_column(Text)
    converted: Mapped[dict] = mapped_column(JSON, default=dict)
    confidence: Mapped[float] = mapped_column(Float)


class RiskScore(Base, TimestampMixin):
    __tablename__ = "risk_scores"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    trust_score: Mapped[int] = mapped_column(Integer)
    risk_score: Mapped[int] = mapped_column(Integer)
    authenticity_probability: Mapped[float] = mapped_column(Float)
    flags: Mapped[list[str]] = mapped_column(JSON, default=list)
    reasoning: Mapped[str] = mapped_column(Text)


class Interview(Base, TimestampMixin):
    __tablename__ = "interviews"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    questions: Mapped[list[dict]] = mapped_column(JSON, default=list)
    confidence: Mapped[float] = mapped_column(Float)


class Report(Base, TimestampMixin):
    __tablename__ = "reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    freelancer_id: Mapped[int | None] = mapped_column(ForeignKey("freelancers.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(220))
    overall_credibility_score: Mapped[int] = mapped_column(Integer)
    recommendation: Mapped[str] = mapped_column(String(120))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    share_token: Mapped[str | None] = mapped_column(String(80), unique=True)
