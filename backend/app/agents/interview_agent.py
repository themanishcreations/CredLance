from app.schemas.analysis import InterviewRequest, InterviewResult


class InterviewAgent:
    async def generate(self, payload: InterviewRequest) -> InterviewResult:
        skills = payload.skills[:5] or ["core delivery"]
        questions = []
        for skill in skills:
            questions.append({
                "type": "technical",
                "question": f"Walk me through a production problem where you used {skill}. What tradeoffs did you reject and why?",
            })
        questions.append({"type": "github", "question": "Pick one repository and explain the architecture, deployment path, and one weakness you would fix next."})
        questions.append({"type": "proof", "question": "Show evidence that you built the most impressive portfolio project, including commits, design files, or client feedback."})
        questions.append({"type": "scenario", "question": f"For a {payload.role} engagement, how would you estimate scope, risks, and milestones in the first 48 hours?"})
        return InterviewResult(questions=questions[:8], confidence=0.78, reasoning_summary="Generated role, skill, GitHub, portfolio, and proof-of-work questions.")
