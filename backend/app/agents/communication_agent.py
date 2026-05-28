import re
from app.schemas.analysis import CommunicationRequest, CommunicationResult


class CommunicationAgent:
    async def analyze(self, payload: CommunicationRequest) -> CommunicationResult:
        text = payload.text.strip()
        sentences = max(1, len(re.findall(r"[.!?]", text)))
        avg_len = len(text.split()) / sentences
        has_scope = any(word in text.lower() for word in ["timeline", "scope", "deliverable", "milestone", "budget"])
        has_proof = any(word in text.lower() for word in ["case study", "github", "portfolio", "client", "built"])
        clarity = min(100, 55 + (20 if 8 <= avg_len <= 28 else 5) + (15 if has_scope else 0))
        professionalism = min(100, 58 + (18 if has_proof else 0) + (12 if has_scope else 0) - text.count("!") * 2)
        maturity = "Executive" if professionalism >= 82 and clarity >= 82 else "Professional" if professionalism >= 70 else "Needs Review"
        return CommunicationResult(
            professionalism_score=professionalism,
            clarity_score=clarity,
            communication_maturity=maturity,
            feedback=[
                "Mentions delivery or scope signals." if has_scope else "Ask for clearer timeline, scope, and milestone commitments.",
                "Includes proof signals." if has_proof else "Ask for links to work samples and ownership proof.",
            ],
            confidence=0.72,
            reasoning_summary="Scored proposal clarity, proof signals, delivery specificity, and tone markers.",
        )
