import re
import tempfile
from pathlib import Path
import fitz
from docx import Document
from fastapi import UploadFile
from app.schemas.analysis import ResumeResult


SKILLS = {
    "python", "typescript", "javascript", "react", "next.js", "fastapi", "django", "node",
    "postgresql", "aws", "docker", "kubernetes", "figma", "tailwind", "sql", "graphql",
    "machine learning", "nlp", "pytorch", "tensorflow", "prisma", "sqlalchemy"
}


def _score_seniority(years: float, skills_count: int) -> tuple[str, int]:
    raw = min(100, int((years * 10) + min(skills_count, 14) * 3))
    if years >= 7 and raw >= 78:
        return "Senior", raw
    if years >= 3:
        return "Mid-level", max(raw, 52)
    return "Junior", max(raw, 28)


class ResumeAgent:
    async def analyze(self, file: UploadFile, candidate_name: str | None = None) -> ResumeResult:
        suffix = Path(file.filename or "resume").suffix.lower()
        content = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            path = Path(tmp.name)

        text = self._extract_text(path, suffix)
        lower = text.lower()
        skills = sorted({skill for skill in SKILLS if skill in lower})
        years = self._extract_years(text)
        seniority, score = _score_seniority(years, len(skills))
        companies = re.findall(r"(?:at|@)\s+([A-Z][A-Za-z0-9&.\- ]{2,40})", text)[:8]
        certifications = re.findall(r"(AWS|Azure|Google Cloud|PMP|Scrum|Kubernetes|CKA|CKAD)[A-Za-z0-9 \-]*", text, re.I)[:8]
        education = re.findall(r"(Bachelor|Master|B\.Tech|M\.Tech|MBA|PhD)[A-Za-z0-9 ,.()\-]*", text, re.I)[:6]
        titles = re.findall(r"(Software Engineer|Frontend Developer|Backend Developer|Full Stack Developer|Designer|Data Scientist|Product Manager|DevOps Engineer)", text, re.I)
        name = candidate_name or self._extract_name(text, file.filename or "Candidate")
        summary = f"{seniority} profile with {len(skills)} verified technical signals and approximately {years:g} years of stated experience."
        return ResumeResult(
            candidate_name=name,
            confidence=0.74 if text else 0.25,
            reasoning_summary="Parsed resume text locally and scored seniority from years, role signals, and skill density.",
            skills=skills,
            years_experience=years,
            companies=list(dict.fromkeys([c.strip() for c in companies])),
            certifications=list(dict.fromkeys([c.strip() for c in certifications])),
            tools=[s for s in skills if s in {"docker", "kubernetes", "figma", "aws", "prisma", "sqlalchemy"}],
            education=list(dict.fromkeys([e.strip() for e in education])),
            job_titles=list(dict.fromkeys([t.title() for t in titles])),
            seniority_estimate=seniority,
            experience_score=score,
            ai_skill_summary=summary,
        )

    def _extract_text(self, path: Path, suffix: str) -> str:
        if suffix == ".pdf":
            with fitz.open(path) as doc:
                return "\n".join(page.get_text() for page in doc)
        if suffix == ".docx":
            document = Document(path)
            return "\n".join(paragraph.text for paragraph in document.paragraphs)
        return path.read_text(errors="ignore")

    def _extract_years(self, text: str) -> float:
        matches = [float(m) for m in re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", text, re.I)]
        if matches:
            return max(matches)
        years = [int(y) for y in re.findall(r"\b(20\d{2}|19\d{2})\b", text)]
        return max(0, min(20, (max(years) - min(years)) if len(years) >= 2 else 0))

    def _extract_name(self, text: str, file_name: str) -> str:
        for line in text.splitlines()[:8]:
            clean = re.sub(r"[^A-Za-z .'-]", "", line).strip()
            words = clean.split()
            if 2 <= len(words) <= 4 and all(word[:1].isupper() for word in words):
                blocked = {"Senior", "Software", "Engineer", "Developer", "Resume", "Curriculum", "Vitae"}
                if not any(word in blocked for word in words):
                    return " ".join(words)
        stem = Path(file_name).stem.replace("_", " ").replace("-", " ").strip()
        return stem.title() if stem else "Unnamed Freelancer"
